"""Fixed diagnostics for the isolated HAOS review environment; each case is a new Core process."""
import asyncio
import importlib
from importlib import metadata
import json
import shutil
import sys
import tempfile
import traceback
from pathlib import Path
from types import SimpleNamespace

CASES = ("downgrade", "stock", "upgrade", "flow")
PREFIX = "custom_components.ha_mcp_tools"
SOURCE = Path("/config/custom_components/ha_mcp_tools")

def certifi_change(tmp, downgrade):
    old = "2024.12.14"
    good = metadata.version("certifi")
    public = metadata.distribution("certifi")
    site = tmp / "site"
    package = site / "certifi"
    shutil.copytree(public.locate_file("certifi"), package)
    init = package / "__init__.py"
    original = init.read_text()
    assert good in original
    def install(v):
        init.write_text(original.replace(good, v))
        dist = site / ("certifi-" + v + ".dist-info")
        dist.mkdir()
        (dist / "METADATA").write_text(f"Metadata-Version: 2.1\nName: certifi\nVersion: {v}\n")
        (dist / "RECORD").write_text("certifi/__init__.py,,\n")
        return dist
    loaded, installed = (good, old) if downgrade else (old, good)
    first = install(loaded)
    sys.path.insert(0, str(site))
    assert "certifi" not in sys.modules
    certifi = importlib.import_module("certifi")
    assert certifi.__version__ == loaded
    shutil.rmtree(first)
    install(installed)
    assert metadata.version("certifi") == installed
    if downgrade:
        pin = tmp / "custom_components" / "cr2_pinner"
        pin.mkdir(parents=True)
        (pin / "manifest.json").write_text(json.dumps(dict(domain=pin.name,name="Audit pin fixture",requirements=["certifi=="+old])))
    return {"loaded":loaded, "installed":installed, "disk_changed_in_disposable_site":True}

async def check(case,tmp):
    sys.path.insert(0,"/config")
    out = certifi_change(tmp, case == "downgrade") if case in ("downgrade","upgrade") else {}
    from homeassistant.const import __version__ as coreversion
    from homeassistant.core import HomeAssistant
    from homeassistant.config_entries import ConfigEntries
    from homeassistant.helpers import issue_registry as ir
    out["core"] = str(coreversion)
    hass = HomeAssistant(str(tmp))
    if case == "flow":
        assert PREFIX not in sys.modules
        flow_module = importlib.import_module(PREFIX+".config_flow")
        loader = importlib.import_module(PREFIX+".bundled_server")
        hass.config_entries = ConfigEntries(hass,{})
        await hass.config_entries.async_initialize()
        flow = flow_module.HaMcpToolsConfigFlow()
        flow.hass = hass
        flow.context = {"source":"user"}
        flow.handler = "ha_mcp_tools"
        flow.flow_id = "cr2_audit_flow"
        out["entries_before"] = len(hass.config_entries.async_entries("ha_mcp_tools"))
        out["server_prepared_before"] = loader._server_runtime.cache_info().currsize
        result = await flow.async_step_server()
        out.update(type=str(result["type"]),step=result.get("step_id"),schema=sorted(str(x) for x in result["data_schema"].schema),server_prepared_after=loader._server_runtime.cache_info().currsize)
        return out
    loader = importlib.import_module(PREFIX+".bundled_server")
    loader.prepare_server()
    embedded=importlib.import_module(PREFIX+".embedded_server")
    entry=SimpleNamespace(entry_id="audit3353",data={"entry_type":"server"},options={"server_url":"http://127.0.0.1:8123"})
    manager=embedded.EmbeddedServerManager(hass,entry)
    await ir.async_load(hass,load_empty=True)
    if case=="stock":
        import httpx
        out.update(httpx_module=httpx.__name__,shared_socksio=metadata.version("socksio"),private_socksio=loader.private_distribution("socksio").version,
                   http_status=(await hass.async_add_executor_job(httpx.get,"http://127.0.0.1:8123/")).status_code)
    try:
        await manager.async_check_dependency_conflicts()
        out["startup_audit"]="accepted"
    except embedded.EmbeddedServerError as err:
        repairs=importlib.import_module(PREFIX+".repairs")
        repairs.create_server_issue(hass,entry,err.kind,str(err))
        reg=ir.async_get(hass)
        issue=reg.async_get_issue("ha_mcp_tools",repairs._ISSUE_BY_KIND[err.kind])
        out.update(startup_audit="refused",kind=err.kind,repair=issue.translation_key,detail=issue.translation_placeholders["detail"])
    return out

if __name__=="__main__":
    import subprocess
    if len(sys.argv)>1:
        assert sys.argv[1] in CASES
        with tempfile.TemporaryDirectory(prefix="cr2_audit_") as scratch:
            try:
                print(json.dumps(asyncio.run(check(sys.argv[1],Path(scratch)))))
            except Exception as exc:
                print(json.dumps({"fixture_error":type(exc).__name__,"reason":str(exc)[:350],"frames":[(Path(f.filename).name,f.lineno,f.name) for f in traceback.extract_tb(exc.__traceback__)[-3:]]}))
    else:
        rows={}
        for case in CASES:
            run=subprocess.run([sys.executable,"-IB",__file__,case],capture_output=True,text=True,timeout=120,check=True)
            rows[case]=json.loads(run.stdout.splitlines()[-1])
        print(json.dumps(rows))
