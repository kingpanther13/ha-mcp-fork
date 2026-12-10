"""Run the three fixed review cases in isolated Core children on HAOS."""
import asyncio
import contextlib
from datetime import timedelta
import importlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from types import SimpleNamespace

CASES=("fresh","omission","contention")
PREFIX="custom_components.ha_mcp_tools"
SOURCE=Path("/config/custom_components/ha_mcp_tools")
def install_copy(root,case):
    target=root/"custom_components"/"ha_mcp_tools"
    shutil.copytree(SOURCE,target,copy_function=os.link)
    bundle=target/"bundle"
    if case=="fresh":
        next((bundle/"common").glob("packaging-*.whl")).unlink()
    if case=="omission":
        index=bundle/"wheels.json"
        old=json.loads(index.read_text())
        match=next(x for x in old if x.startswith("cp314-musl-"+platform.machine()+"/watchfiles-"))
        assert (bundle/match).is_file()
        index.unlink()
        index.write_text(json.dumps([x for x in old if x!=match]))
    sys.path.insert(0,str(root))
    return target
async def run(case,root):
    target=install_copy(root,case)
    removed_public=None
    if case=="omission":
        try:
            dist=metadata.distribution("watchfiles")
        except metadata.PackageNotFoundError:
            pass
        else:
            removed_public=dist.version
            site=Path(dist.locate_file("")).resolve()
            overlay=root/"image-site"
            overlay.mkdir()
            for child in site.iterdir():
                if child.name not in ("watchfiles","watchfiles.py") and not child.name.startswith("watchfiles-"):
                    (overlay/child.name).symlink_to(child,target_is_directory=child.is_dir())
            for i,item in enumerate(sys.path):
                if Path(item).resolve()==site:
                    sys.path[i]=str(overlay)
    
    from homeassistant.core import HomeAssistant
    from homeassistant.config_entries import ConfigEntries
    from homeassistant.helpers import issue_registry as ir
    from homeassistant.const import __version__ as coreversion
    hass=HomeAssistant(str(root))
    hass.config_entries=ConfigEntries(hass,{})
    await hass.config_entries.async_initialize()
    await ir.async_load(hass,load_empty=True)
    component=importlib.import_module(PREFIX)
    assert Path(component.__file__).parent==target
    report={"core":coreversion,"entries":len(hass.config_entries.async_entries("ha_mcp_tools"))}
    if case=="fresh":
        flowmod=importlib.import_module(PREFIX+".config_flow")
        flow=flowmod.HaMcpToolsConfigFlow()
        flow.hass=hass;flow.context={"source":"user"};flow.handler="ha_mcp_tools";flow.flow_id="review-fresh"
        report["component_error"]=str(component.yaml_rt.BUNDLE_ERROR)
        try:
            result=await flow.async_step_server()
            report.update(result=str(result["type"]),reason=result.get("reason"),detail=result.get("description_placeholders"))
        except ImportError as ex:
            report.update(result=type(ex).__name__,detail=str(ex))
        return report
    from homeassistant.auth import auth_manager_from_config
    from homeassistant.auth.const import GROUP_ID_ADMIN
    from homeassistant.auth.models import TOKEN_TYPE_LONG_LIVED_ACCESS_TOKEN
    from homeassistant.helpers import device_registry as dr
    dr.async_setup(hass)
    await dr.async_load(hass,load_empty=True)
    hass.auth=await auth_manager_from_config(hass,[],[])
    user=await hass.auth.async_create_user("Scratch probe",group_ids=[GROUP_ID_ADMIN])
    refresh=await hass.auth.async_create_refresh_token(user, client_name="Scratch",token_type=TOKEN_TYPE_LONG_LIVED_ACCESS_TOKEN,access_token_expiration=timedelta(days=1))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
    entry=SimpleNamespace(entry_id="review-3363",data={"secret_path":"/review-3363-disposable","admin_token":hass.auth.async_create_access_token(refresh),"entry_type":"server"},options={"server_url":"http://127.0.0.1:1","server_port":port,"enable_webhook":False})
    setup=importlib.import_module(PREFIX+".embedded_setup")
    if case=="omission":
        try: report["public_watchfiles"]=metadata.version("watchfiles")
        except metadata.PackageNotFoundError: report["public_watchfiles"]=None
        report["removed_from_child_search_path"]=removed_public
        report["watchfiles_wheel_on_disk"]=any((target/"bundle"/("cp314-musl-"+platform.machine())).glob("watchfiles-*.whl"))
    async def attempt():
        await setup.async_bring_up_server(hass,entry,announce=False)
    peer=None
    if case=="contention":
        parent=root/".cache"/"ha_mcp_tools";parent.mkdir(parents=True,exist_ok=True)
        peer=subprocess.Popen([sys.executable,"-IB","-c","import fcntl,os,sys; fcntl.flock(os.open(sys.argv[1],os.O_DIRECTORY),fcntl.LOCK_EX); print('ready',flush=True); sys.stdin.readline()",str(parent)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        assert peer.stdout.readline().strip()=="ready"
        waiting=threading.Event()
        def observe(event,args):
            if event=="fcntl.flock":
                waiting.set()
        sys.addaudithook(observe)
    try:
        start=time.monotonic()
        task=asyncio.create_task(attempt())
        if case=="contention":
            report["entered_flock"]=await asyncio.to_thread(waiting.wait,12)
            assert report["entered_flock"] or task.done()
        await asyncio.wait({task},timeout=15)
        report["completed"]=task.done()
        report["elapsed_s"]=round(time.monotonic()-start,1)
        if not task.done():
            report["cancelled_while_peer_locked"]=peer is not None and peer.poll() is None
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError): await task
        else: await task
        report["repairs"]=[{"key":issue.translation_key,"detail":(issue.translation_placeholders or {}).get("detail")} for (domain,_),issue in ir.async_get(hass).issues.items() if domain=="ha_mcp_tools"]
    finally:
        if peer is not None: peer.communicate("release\n",timeout=8)
    return report

if __name__=="__main__":
    if len(sys.argv)>1:
        assert sys.argv[1] in CASES
        with tempfile.TemporaryDirectory(prefix="cr3363-proof-",dir="/config/.cache") as workspace:
            try: print(json.dumps(asyncio.run(run(sys.argv[1],Path(workspace)))))
            except Exception as ex:
                print(json.dumps({"fixture_error":type(ex).__name__,"reason":str(ex)[:350],"frames":[(Path(f.filename).name,f.lineno,f.name) for f in traceback.extract_tb(ex.__traceback__)[-5:]]}))
    else:
        out={}
        for case in CASES:
            sub=subprocess.run([sys.executable,"-IB",__file__,case],capture_output=True,text=True,timeout=100)
            try: out[case]=json.loads(sub.stdout.splitlines()[-1])
            except Exception: out[case]={"fixture_exit":sub.returncode,"stderr":sub.stderr.splitlines()[-1:]}
        print(json.dumps(out))


