import importlib
import logging
import sys
import traceback
from importlib import metadata
from pathlib import Path

async def observe(hass, label, vendor):
    result = {"build":label,"public_distributions":{}}
    for name in ("ha-mcp","ha-mcp-dev"):
        try:
            dist=metadata.distribution(name)
        except metadata.PackageNotFoundError:
            continue
        result["public_distributions"][name]=[dist.version,str(dist.locate_file(""))]
    try:
        log=logging.getLogger("fastmcp")
        handler=next(h for h in log.handlers if getattr(h,"rich_tracebacks",False))
        suppressed=tuple(str(s) for s in handler.tracebacks_suppress)
        dirs={n:str(Path(importlib.import_module(vendor+"."+n if n!="pydantic" else n).__file__).parent) for n in ("fastmcp","mcp","pydantic")}
        result["handler_paths"]={n:d in suppressed for n,d in dirs.items()}
        run=importlib.import_module(vendor+".fastmcp.utilities.async_utils").call_sync_fn_in_threadpool
        dump=importlib.import_module(vendor+".mcp.shared.peer").dump_params
        try:
            await run(dump,None,"invalid-metadata-for-trace-comparison")
        except Exception as exc:
            result["error"]=type(exc).__name__
            frames=traceback.extract_tb(exc.__traceback__)
            result["framework_frames"]=[(n,str(Path(f.filename).relative_to(root)),f.name,any(f.filename.startswith(s) for s in suppressed)) for f in frames for n,root in dirs.items() if Path(f.filename).is_relative_to(root)]
            with handler.console.capture() as captured:
                log.exception("3353 comparison of the same invalid MCP metadata")
            result["rendered_exception"]="ValidationError" in captured.get()
    except Exception as exc:
        result["observation_error"]=repr(exc)[:200]
    hass.loop.call_soon_threadsafe(hass.states.async_set,"sensor.ha_mcp_3353_package_research",label,result)
