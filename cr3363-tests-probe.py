from pathlib import Path
import os, subprocess, sys, textwrap
part, phase=sys.argv[1:]
e2=Path("tests/src/e2e/workflows/embedded/test_embedded_dependency_conflict.py")
e2test=str(e2.relative_to("tests"))
unit=Path("tests/src/unit")
def pytest(files, expected=0):
    p=subprocess.run(["uv","run","--locked","pytest","-o","addopts=","-o","log_cli=false","-vs","--tb=short",*files],cwd="tests")
    assert p.returncode==expected, (part,phase,p.returncode,expected)
def change(path,old,new):
    s=path.read_text()
    assert s.count(old)==1,(path,old)
    path.write_text(s.replace(old,new))
def add(path,code):
    path.write_text(path.read_text()+"\n"+textwrap.dedent(code))
if part=="0741":
    f=unit/"test_review_component_override.py"
    f.write_text("""
import json
from pathlib import Path
import pytest
from tests.src.e2e import _conftest_testcontainer as stage

@pytest.mark.parametrize("case",["missing","blank","no-manifest"])
def test_staging(case,tmp_path,monkeypatch):
    cwd=tmp_path/"caller"
    cwd.mkdir()
    (cwd/"cwd-marker").touch()
    monkeypatch.chdir(cwd)
    target=tmp_path/case
    if case=="no-manifest": target.mkdir()
    monkeypatch.setenv("HA_MCP_TEST_COMPONENT", "" if case=="blank" else str(target))
    config=tmp_path/"config"
    config.mkdir()
    original=stage._install_embedded_server
    samples=[]
    class ProbeComplete(Exception): pass
    def after_staging(path):
        original(path)
        rows=json.loads((path/".storage"/"core.config_entries").read_text())["data"]["entries"]
        installed=path/"custom_components"/"ha_mcp_tools"
        samples.append((any(e["entry_id"]==stage._install_embedded_server.__globals__.get("EMBEDDED_ENTRY_ID", "ha_mcp_server_e2e_entry") or e.get("data",{}).get("entry_type")=="server" for e in rows),(installed/"manifest.json").exists(),(installed/"cwd-marker").exists()))
        print("STAGING",case,"seed/manifest/CWD file",samples,flush=True)
        raise ProbeComplete
    monkeypatch.setattr(stage,"_install_embedded_server",after_staging)
    try:
        stage._prepare_testcontainer_config(True,config)
    except ProbeComplete: pass
    except (ValueError,FileNotFoundError) as ex:
        print("REFUSED",case,str(ex),flush=True)
        assert case!="blank" and str(target) in str(ex)
        return
    assert case=="blank" and samples==[(True,True,False)]
""")
    pytest([str(f.relative_to("tests"))],1 if phase=="before" else 0)
elif part=="0747":
    change(e2,"def test_both_integrations_use_their_own_dependency(tmp_path, other_first):",'''def test_both_integrations_use_their_own_dependency(tmp_path, other_first, caplog, monkeypatch):
    import logging
    import sys
    caplog.set_level(logging.DEBUG,logger=__name__)
    old_init=_initialize
    old_get=requests.get
    pending={"init","get"}
    def tip_init(*args,**kwargs):
        if "init" in pending:
            pending.remove("init")
            raise requests.Timeout("CR3363-MCP transient probe")
        return old_init(*args,**kwargs)
    def tip_get(url,*args,**kwargs):
        if "get" in pending and "/api/states/sensor.foreign_dependency" in url:
            pending.remove("get")
            raise requests.ConnectionError("CR3363-STATE transient probe")
        return old_get(url,*args,**kwargs)
    monkeypatch.setattr(sys.modules[__name__],"_initialize",tip_init)
    monkeypatch.setattr(requests,"get",tip_get)''')
    add(e2,'') # preserve indentation when appending to the function
    e2.write_text(e2.read_text()+'''
    assert not pending
    lines=[r for r in caplog.records if r.name==__name__ and r.levelname=="DEBUG"]
    print("Observed debug records",[(r.getMessage(),str(r.exc_info[1]) if r.exc_info else "") for r in lines],flush=True)
    for text in ("CR3363-MCP","CR3363-STATE"):
        assert any(text in r.getMessage() or (r.exc_info and text in str(r.exc_info[1])) for r in lines), text
''')
    pytest([e2test,"-k","other-first"],1 if phase=="before" else 0)
elif part=="0754":
    if phase=="after":
        pytest([e2test])
    change(e2,"    async def check(call):",'''    async def check(call):
        import sys
        from custom_components.ha_mcp_tools.bundled_server import bundled_module
        sys.modules["uncalled_for"] = await hass.async_add_executor_job(bundled_module, "uncalled_for")
        assert hasattr(sys.modules["uncalled_for"], "CallArgument")''')
    pytest([e2test],0 if phase=="before" else 1)
elif part=="0763":
    f=unit/"test_review_worker_cleanup.py"
    f.write_text("""
import sys,threading,importlib,itertools
import pytest
from . import _embedded_server_core as core
from ._embedded_server_core import embedded_server_env, import_hook
from custom_components.ha_mcp_tools.bundled_server import server_module
name=core.PRIVATE_SERVER+".log_filters"
stop=threading.Event()
started=threading.Event()
@pytest.fixture(scope="module", autouse=True)
def warm():
    global old
    old=server_module("log_filters")
    yield
    stop.set()
def test_worker_stays_alive_during_teardown(embedded_server_env,import_hook,monkeypatch):
    def wait_for_cleanup(module):
        started.set()
        stop.wait(30)
    import_hook.after("ha_mcp.log_filters",wait_for_cleanup)
    monkeypatch.setattr(core,"_WORKER_JOIN_SECONDS",0.2)
    global worker
    worker=threading.Thread(target=importlib.import_module,args=(name,),name=core.WORKER_THREAD,daemon=True)
    worker.start()
    assert started.wait(10)
    assert sys.modules[name] is not old
def test_after_teardown():
    try:
        print("LIVE WORKER:",worker.is_alive(),"OLD MODULE RESTORED:",sys.modules.get(name) is old,flush=True)
        assert worker.is_alive()
        assert (sys.modules.get(name) is old) == BEFORE
    finally:
        stop.set()
        worker.join(10)
""".replace("== BEFORE","== "+str(phase=="before")))
    # Pytest's expected teardown error is intentional; the follow-up assertion must pass.
    p=subprocess.run(["uv","run","--locked","pytest","-o","addopts=","-o","log_cli=false","-vs","--tb=short",str(f.relative_to("tests"))],cwd="tests",stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    print(p.stdout[-4400:],flush=True)
    assert p.returncode==1 and "2 passed, 1 error" in p.stdout and "OLD MODULE RESTORED: "+str(phase=="before") in p.stdout
elif part=="0773":
    f=unit/"test_bundled_state_store.py"
    change(f,'# Delay both imports', '''import builtins
original_import=builtins.__import__
def enforce_public_boundary(name,*arguments,**options):
    caller=sys._getframe(1)
    if caller.f_code.co_filename=="<string>" and "._bundled." in name:
        tail=name.partition("._bundled.")[2]
        if any(piece.startswith("_") for piece in tail.split(".")):
            raise AssertionError("Test subprocess directly called a private vendored path: "+tail)
    return original_import(name,*arguments,**options)
builtins.__import__=enforce_public_boundary
# Delay both imports''')
    pytest([str(f.relative_to("tests")),"-k","integrations_keep"],1 if phase=="before" else 0)
elif part=="0778":
    f=Path("custom_components/ha_mcp_tools/diagnostics.py")
    change(f,'            wheel.read("ha_mcp/server.py")','            pass  # Mutant: omit the compressed member check')
    pytest(["src/unit/test_component_diagnostics.py","-k","damaged_server_wheel"],0 if phase=="before" else 1)
elif part=="0791":
    f=unit/"test_haos_component_staging.py"
    add(f,'''
def test_guestfish_received_core_storage(guest_disk):
    from homeassistant.config_entries import STORAGE_KEY, STORAGE_VERSION, STORAGE_VERSION_MINOR
    from homeassistant.helpers.json import json_bytes
    from pytest_homeassistant_custom_component.common import MockConfigEntry
    image,component,_=guest_disk
    actual=json.loads((component.parents[1]/".storage/core.config_entries").read_text())
    entry=MockConfigEntry(domain="ha_mcp_tools",entry_id=_conftest_haos.HA_MCP_SERVER_ENTRY_ID,data={"entry_type":"server"})
    keys=set(json.loads(json_bytes(entry.as_storage_fragment)))
    stored=actual["data"]["entries"][0]
    print("Envelope",list(actual),"stored keys",sorted(stored),"missing entry keys",sorted(keys-set(stored)),flush=True)
    assert (actual.get("key"),actual.get("version"),actual.get("minor_version"))==(STORAGE_KEY,STORAGE_VERSION,STORAGE_VERSION_MINOR)
    assert set(stored)==keys
'''.replace("pytest_homeassistant_custom_component.common","pytest_homeassistant.common"))
    pytest([str(f.relative_to("tests"))],1 if phase=="before" else 0)
else:
    raise ValueError(part)
