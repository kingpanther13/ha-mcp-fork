"""Fork-only client checks. Log only public revision identifiers and booleans."""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

step, wanted = sys.argv[1:]
temp = Path(os.environ['RUNNER_TEMP'])
report = temp / f'{step}.json'
urls = temp / 'runner-urls.txt'
envlog = Path('../env.log')
ref = 'refs/dev-ha-env/' + os.environ['GITHUB_RUN_ID']
start = time.monotonic()
data = {"step": step, "wanted": wanted}

def save(**fields):
    data.update(fields)
    data["seconds"] = int(time.monotonic()-start)
    report.write_text(json.dumps(data,sort_keys=True))

def call(name, args, url_file=urls):
    p = subprocess.run([sys.executable, '.github/dev-ha-env/mcpshim.py', str(url_file),
                        'call', name, json.dumps(args)], capture_output=True, text=True, timeout=55)
    if p.returncode:
        raise RuntimeError(f"no transport for {name}")
    packet = json.loads(p.stdout)
    if packet.get('isError'):
        raise RuntimeError(f"{name} error")
    protocol = re.search(r'\[protocol ([0-9-]+)\]', p.stderr)
    if protocol:
        data['protocol'] = protocol[1]
    return packet['structuredContent']

def events():
    lines = [line.split('STATUS ',1)[1] for line in envlog.read_text(errors='replace').splitlines() if 'STATUS {' in line]
    result=[]
    for line in lines:
        try:
            result.append(json.loads(line))
        except ValueError:
            continue
    return result

def observe():
    status = call("ha_dev_manage_server",{"action":"info"})["data"]
    fields = {k:status.get(k) for k in ['deployment_mode','ha_version','running_server_source','installed_server_source']}
    save(**fields, file_check_errors=sum(1 for event in events() if event.get("component_check_failed")))
    for source in ['error_log','system']:
        try:
            logs=call('ha_get_logs',{'source':source,'search':'dev-ha-env'})
            s=json.dumps(logs)
            save(**{source:{
                "found_requested_sha":wanted in s,
                "contains_outcome": "dev-ha-env:" in s,
                "reports_switch": "now runs" in s,
                "reports_failure": "could not switch" in s,
                "restored": "again" in s,
                "last_shas":re.findall(r'\b[0-9a-f]{40}\b',s)[-4:],
            }})
        except RuntimeError:
            save(**{source:"unavailable"})
    try:
        probe = call('ha_read_file',{'path':'custom_components/ha_mcp_tools/dev_switch_probe.py'})
        save(component_marker="Fork-only marker" in json.dumps(probe))
    except RuntimeError:
        save(component_marker=False)
    if step == 'boot':
        path = Path('../tunnel-mcp.published')
        route = path.read_text().strip() if path.exists() else 'down'
        save(dns_ready=route!='down')
        if route != 'down':
            other=temp/'public-url.txt'
            other.write_text("MCP: " + route + Path('../mcp-path').read_text().strip()+"\n")
            try:
                public = call("ha_dev_manage_server",{"action":"info"},other)["data"]
                save(public_mcp_same_tree=public.get("running_server_source")==status['running_server_source'])
            except (RuntimeError,subprocess.TimeoutExpired):
                save(public_mcp_same_tree=False)

def install_published_fixture():
    """Replace from a published ZIP outside the holder's process, then restart over MCP."""
    import hashlib
    import types
    import zipfile
    save(phase="prepare fixture")
    artifact=temp/'marketplace.zip'
    profile=Path.cwd()
    subprocess.run(['curl','-fsSL','--retry','3','--max-time','100','-o',str(artifact),
       'https://github.com/homeassistant-ai/ha-mcp/releases/download/v10.0.0.dev4057/ha_mcp_tools.zip'], check=True)
    if hashlib.sha256(artifact.read_bytes()).hexdigest() != '55cf2544129497dae690026be186a269a94c4b70ce30727e3f1d927d8632e3aa':
        raise ValueError("wrong artifact")
    save(phase="fixture verified",zip_sha256_verified=True)
    sys.path[:0] = [str(profile),str(profile/'tests'),str(profile/'tests/src')]
    with open(profile/'tests/src/e2e/_switch_fixture.py','wb') as output:
        subprocess.run(['git','show','050a778c4b63a300bcba143b83f778ffdde7b98e:.github/dev-ha-env/hold.py'],stdout=output,check=True)
    from tests.src.e2e import _switch_fixture as installer
    installer.SRC = temp/'other'
    with zipfile.ZipFile(artifact) as z:
        z.extractall(installer.SRC/installer.COMPONENT)
    save(phase="independent deployment")
    # Use the original workflow's copy helper exclusively to seed this ZIP.
    setup = installer.Instance.__new__(installer.Instance)
    setup.haos = bool(os.environ.get('RUNNER_OS') and not os.environ.get('DOCKER_FIXTURE'))
    if not setup.haos:
        import docker
        [container] = [c for c in docker.from_env().containers.list() if '8123/tcp' in c.ports]
        setup.env = {'container': types.SimpleNamespace(get_wrapped_container=lambda:container)}
    setup.replace_component()
    save(phase="observing disk")
    call("ha_get_skill_guide",{})
    call("ha_get_skill_guide",{"file":"references/safe-refactoring.md"})
    before=call("ha_dev_manage_server",{"action":"info"})["data"]
    save(before_restart_running=before.get("running_server_source"), before_restart_installed=before.get("installed_server_source"))
    if before.get("installed_server_source") != '854e756ac121a419d0fc3174a879323b813389eb':
        raise RuntimeError('unexpected artifact')
    save(phase="requesting restart")
    call("ha_restart", {"confirm":True})
    save(phase="waiting for new version")
    deadline=time.monotonic()+475
    time.sleep(12)
    while time.monotonic()<deadline:
        try:
            call("ha_get_skill_guide",{})
            info = call("ha_dev_manage_server",{"action":"info"})["data"]
            if info.get("running_server_source") == before["installed_server_source"]:
                save(phase="published release active",version=info.get("server_version"))
                return
        except (RuntimeError,subprocess.TimeoutExpired):
            pass
        time.sleep(4)
    raise RuntimeError("release not running")

def main():
    save()
    if step=='boot':
        deadline = time.monotonic()+600
        while time.monotonic()<deadline and not any(e.get("ready") for e in events()):
            time.sleep(2)
        if not any(e.get("ready") for e in events()):
            raise RuntimeError("initial status")
        save(initial_ready=True)
    elif step == 'external':
        install_published_fixture()
    else:
        offset = len(events())
        deadline = time.monotonic()+1100
        while time.monotonic()<deadline:
            p = subprocess.run(["git","ls-remote","origin",ref],capture_output=True,text=True,timeout=25)
            if p.returncode==0 and p.stdout.split("\t")[0]==wanted:
                break
            time.sleep(4)
        else:
            raise RuntimeError("ref not seen")
        save(ref_seen=True)
        first=time.monotonic()
        if step=='baseline':
            time.sleep(35)
        else:
            while time.monotonic()<first+1020:
                tail=events()
                idx = next((i for i,e in enumerate(tail) if e.get("switching_to")==wanted and (step!='badbuild' or i >= offset)),None)
                if idx is not None and any(e.get("ready") for e in tail[idx+1:]):
                    break
                time.sleep(3)
            else:
                raise RuntimeError("switch incomplete")
            time.sleep(3)
        tail=events()
        save(switch_attempts=sum(e.get("switching_to")==wanted for e in tail),
             switch_seconds=round(time.monotonic()-first),
             status_ready=[e.get('sha') for e in tail if e.get('ready')],
             failure_shas=[e.get('sha') for e in tail if e.get('error')],
             errors=[e['error'].split(':')[0][:30] for e in tail if e.get('error') and re.match(r'^[A-Za-z]+:',e['error'])])
    call("ha_get_skill_guide",{})
    call("ha_get_skill_guide",{"file":"references/safe-refactoring.md"})
    observe()
    if step == 'badbuild':
        previous = json.loads((temp/'good.json').read_text())
        save(previous_in_memory_log_retained=previous['wanted'] in data['system']['last_shas'] and data['system']['reports_switch'],
             build_failure_logged=data['system']['reports_failure'] and data['system']['found_requested_sha'],
             same_working_tree=data['running_server_source']==previous['running_server_source'])
    if step == "fallback":
        boot=json.loads((temp/'boot.json').read_text())
        prev=boot["wanted"]
        save(holder_reports_previous=data["status_ready"][-1]==prev and prev in data["system"]["last_shas"],
             actual_matches_previous=data["running_server_source"]==boot["running_server_source"],
             installed_matches_previous=data["installed_server_source"]==boot["installed_server_source"])
    save(complete=True)
try:
    main()
except Exception as exc:
    save(failure=type(exc).__name__,complete=False)
    sys.exit(1)
