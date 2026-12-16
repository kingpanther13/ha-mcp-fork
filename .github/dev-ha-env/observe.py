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


def skills():
    call("ha_get_skill_guide",{})
    call("ha_get_skill_guide",{"file":"references/safe-refactoring.md"})

def busy():
    result=call("ha_call_service",{"ws_command":"supervisor/api","data":{"endpoint":"/jobs/info","method":"get"}})
    def pending(jobs):
        names=[]
        for job in jobs:
            name=job.get("name") or ""
            if not job.get("done") and re.fullmatch(r"home_assistant_core_[a-z_]+",name):
                names.append(name)
            names.extend(pending(job.get("child_jobs",[])))
        return names
    packet=result.get("result",{})
    if not isinstance(packet,dict) or "jobs" not in packet:
        raise ValueError("no jobs from server")
    return pending(packet["jobs"])

def record():
    if os.environ.get("DOCKER_FIXTURE"):
        return
    now=round(time.monotonic()-start,1)
    try:
        jobs=busy()
        report_list=data.get("sample",[])
        if not report_list or jobs!=report_list[-1][1]:
            report_list.append([now,jobs])
        save(sample=report_list, polls=data.get("polls",0)+1, last_poll=now)
    except (RuntimeError,ValueError,KeyError,subprocess.TimeoutExpired) as err:
        save(unsuccessful_polls=data.get("unsuccessful_polls",0)+1,poll_issue=type(err).__name__)

def log_review():
    for source in ("supervisor","error_log"):
        try:
            packet=call("ha_get_logs",{"source":source,"limit":250})
            s=json.dumps(packet).lower()
            save(**{source+"_feedback":{
              "restart_job": "home_assistant_core_restart" in s,
              "job_in_progress": any(c in s for c in ["another job", "job is running", "already running", "another task","already in progress", "job group", "still running", "job for the current asyncio task"]),
              "refusal": any(c in s for c in ["blocked from execution","rejected","restart failed","failed to restart","can't be executed","cannot be executed","joberror"]),
              "core_restart": "/core/restart" in s,
              "service_error": "error" in s and "homeassistant.restart" in s,
            }})
        except (RuntimeError,ValueError,KeyError,subprocess.TimeoutExpired):
            save(**{source+"_feedback":"unavailable"})

def switch_result(tail):
    matches=[i for i,line in enumerate(tail) if line.get("switching_to")==wanted]
    if not matches:
        return False
    idx=matches[-1]
    if step=='return' and not any(e.get("switching_to")=="2bfc96c829daa596906e16b110225396d71a052c" for e in tail[:idx]):
        return False
    lines=tail[idx+1:]
    failures=[e for e in lines if e.get("error")]
    ready=next((e.get("sha") for e in lines if e.get("ready")),None)
    save(attempted=True, ready_sha=ready, failure_shas=[e.get("sha") for e in failures],
         errors=[e["error"].split(":")[0][:25] for e in failures if re.match("^[A-Za-z]+:",e["error"])],
         http_statuses=[code for e in failures for code in re.findall(r"\b([45][0-9]{2})\b",e["error"])],
         switch_success=ready==wanted, previous_fallback=bool(ready and ready!=wanted),
         seen_switches=[e["switching_to"] for e in tail if e.get("switching_to")])
    return ready or len(failures)>=2

def observe_core_outage():
    attempted_at=None
    last_ping=-100
    while time.monotonic()-start < 1120:
        tail=events()
        finished=switch_result(tail)
        now=time.monotonic()
        if not data.get("attempted"):
            time.sleep(2)
            continue
        if attempted_at is None:
            attempted_at=now
            save(switch_at=round(now-start,1))
        log=envlog.read_text(errors='replace')
        errors=[e.get("error","") for e in tail if e.get("error")]
        status={
          "core_api_timeout": any("Home Assistant did not come back" in s for s in errors),
          "webhook_timeout": any("embedded server did not come back" in s for s in errors),
          "ws_failure": any(name in log for name in ["InvalidMessage","ConnectionResetError","ConnectionRefusedError","Timed out opening","handshake response","did not receive a valid HTTP response","opening handshake","WS handshake"]),
          "holder_failed": "FAILED" in log and "test_hold_dev_ha_env" in log,
          "ha_log_unavailable": any(e.get("ha_log_failed") for e in tail),
        }
        save(**status)
        if finished and not data.get("outcome_at"):
            save(outcome_at=round(now-start,1))
        if now-last_ping>21 or (finished and not data.get("checked_outcome")):
            last_ping=now
            if finished: save(checked_outcome=True)
            try:
                call("ha_get_skill_guide",{})
                if now-attempted_at>35 and (finished or status["holder_failed"] or now-attempted_at>720):
                    skills()
                    observe()
                    if data.get("running_server_source"):
                        save(reconnected_at=round(time.monotonic()-start,1))
                        try:
                            result=call("ha_get_logs",{"source":"error_log","search":"Dev HAOS fixture"})
                            rows=json.dumps(result)
                            save(fixture_closed="fixture paused HTTP listener" in rows, fixture_reopened="fixture restored HTTP listener" in rows)
                        except (RuntimeError,subprocess.TimeoutExpired,KeyError,ValueError):
                            save(fixture_logs_unavailable=True)
                        record()
                        save(complete=True)
                        return
            except (RuntimeError,subprocess.TimeoutExpired,KeyError,ValueError) as err:
                save(unavailable_calls=data.get('unavailable_calls',0)+1,last_unavailable_at=round(now-start,1),client_failure=type(err).__name__)
        time.sleep(4)
    save(complete=False,observation_timeout=True)


def main():
    save()
    if step=='outage':
        return observe_core_outage()
    deadline=start+840
    if step=='boot':
        while time.monotonic()<deadline and not any(e.get("ready") for e in events()):
            time.sleep(2)
        save(initial_ready=any(e.get("ready") for e in events()))
    else:
        while time.monotonic()<deadline:
            tail=events()
            if switch_result(tail):
                save(transition_seconds=round(time.monotonic()-start,1))
                break
            if step=='rapid':
                record()
            time.sleep(1)
        else:
            save(transition_timeout=True)
    if step=="slow":
        record()
    for attempt in range(22):
        try:
            skills()
            if step in ("boot","slow","rapid","ordinary","return"):
                record()
            observe()
            if data.get("running_server_source"):
                break
        except (RuntimeError,subprocess.TimeoutExpired,KeyError,ValueError) as err:
            save(observation_error=type(err).__name__)
        time.sleep(4)
    if step=='rapid' and not data.get("switch_success"):
        log_review()
    if step=='badbuild' and isinstance(data.get("system"),dict):
        save(previous_in_memory_log_retained="2bfc96c829daa596906e16b110225396d71a052c" in data['system']['last_shas'] and data['system']['reports_switch'])
    if step=='rapid':
        until=time.monotonic()+180
        while time.monotonic()<until and data.get("sample") and data["sample"][-1][1]:
            time.sleep(4)
            record()
        save(settled=bool(data.get("sample")) and not data["sample"][-1][1])
        try:
            observe()
        except (RuntimeError,ValueError,KeyError,subprocess.TimeoutExpired):
            save(after_settle_unavailable=True)
    save(complete=True)

try:
    main()
except Exception as exc:
    save(failure=type(exc).__name__,complete=False)
    sys.exit(1)
