import asyncio,contextlib,importlib,json,os,platform,secrets,shutil,socket,struct,subprocess,sys,tempfile,traceback,zipfile
from datetime import timedelta
from pathlib import Path
from types import MappingProxyType
from importlib import metadata
SRC=Path("/config/custom_components/ha_mcp_tools")
P="custom_components.ha_mcp_tools"
CASES=("cache_user",)
def m(n): return importlib.import_module(P+"."+n)
async def probe(case,root):
    target=root/"custom_components"/"ha_mcp_tools"
    shutil.copytree(SRC,target,copy_function=os.link)
    (target.parent/"__init__.py").touch()
    sys.path.insert(0,str(root))
    b=target/"bundle";idx=b/"wheels.json"; rows=json.loads(idx.read_text()); out={}
    if case=="diag_missing":next((b/"common").glob("packaging-*.whl")).unlink()
    if case=="zip_name":
        wheel=next((b/"common").glob("ruamel_yaml-*.whl"));raw=bytearray(wheel.read_bytes())
        with zipfile.ZipFile(wheel) as z:
            pivot=z.start_dir;info=z.infolist()[0];out["original_utf8"]=bool(info.flag_bits & 2048)
        raw[pivot+46]=255;struct.pack_into("<H",raw,pivot+8,info.flag_bits|2048)
        wheel.unlink();wheel.write_bytes(raw)
    if case=="yaml_syntax":
        extract=zipfile.ZipFile.extract
        def partial(self,member,path=None,pwd=None):
            loc=extract(self,member,path,pwd)
            if member=="ruamel/yaml/comments.py":Path(loc).write_bytes(b"from ")
            return loc
        zipfile.ZipFile.extract=partial
    from homeassistant.core import HomeAssistant
    from homeassistant.config_entries import ConfigEntries,ConfigEntry
    from homeassistant.helpers import issue_registry as ir,device_registry as dr
    from homeassistant.auth import auth_manager_from_config
    from homeassistant.auth.const import GROUP_ID_ADMIN
    from homeassistant.auth.models import TOKEN_TYPE_LONG_LIVED_ACCESS_TOKEN
    hass=HomeAssistant(str(root));hass.config_entries=ConfigEntries(hass,{})
    await hass.config_entries.async_initialize();await ir.async_load(hass,load_empty=True)
    dr.async_setup(hass);await dr.async_load(hass,load_empty=True)
    hass.auth=await auth_manager_from_config(hass,[],[])
    user=await hass.auth.async_create_user("Disposable",group_ids=[GROUP_ID_ADMIN])
    refresh=await hass.auth.async_create_refresh_token(user,client_name="Probe",token_type=TOKEN_TYPE_LONG_LIVED_ACCESS_TOKEN,access_token_expiration=timedelta(days=1))
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
    try:c=m("const")
    except Exception as e:return dict(out,integration_import=type(e).__name__,repair=None,detail=str(e)[:120])
    entry=ConfigEntry(version=1,minor_version=1,domain=c.DOMAIN,title="Probe",source="user",unique_id=None,subentries_data=(),discovery_keys=MappingProxyType({}),data={c.CONF_ENTRY_TYPE:c.ENTRY_TYPE_SERVER,c.DATA_SECRET_PATH:"/disposable",c.DATA_WEBHOOK_ID:secrets.token_hex(16),c.DATA_DCR_SIGNING_KEY:secrets.token_hex(32),c.DATA_ACCESS_ENABLED:case!="switch","admin_token":hass.auth.async_create_access_token(refresh)},options={"server_port":port,"bind_host":"127.0.0.1","server_url":"http://127.0.0.1:1",c.OPT_ENABLE_WEBHOOK:False,c.OPT_ENABLE_LLM_API:False})
    hass.config_entries._entries[entry.entry_id]=entry
    def repairs():return [(i.translation_key,str((i.translation_placeholders or i.data or {}).get("detail",""))[:180]) for (domain,_),i in ir.async_get(hass).issues.items() if domain==c.DOMAIN]
    if case in ("yaml_syntax","zip_name","diag_missing"):
        loaded=await importlib.import_module(P).async_setup_entry(hass,entry)
        out.update(setup=loaded,repairs=repairs())
        if case!="diag_missing":return out
        try:out["manager_absent_running"]=m("embedded_entry").server_running(hass)
        except Exception as e:out["manager_check_error"]=type(e).__name__
        try:
            from homeassistant import loader
            loader.async_setup(hass)
            inte=await loader.async_get_integration(hass,c.DOMAIN)
            diag=await inte.async_get_platform("diagnostics")
            data=await diag.async_get_config_entry_diagnostics(hass,entry)
            out["download_summary"]=(data["server"]["running"],data["server"]["startup_error"])
        except Exception as e:out["platform_error"]=type(e).__name__+": "+str(e)[:180]
        return out
    setup=m("embedded_setup");bs=m("bundled_server")
    if case=="cache_user":
        native=m("native_bundle");os.chdir(root)
        root.chmod(0o711);parent=root/"userconfig";parent.mkdir();os.chown(parent,65534,65534)
        os.chdir(parent);os.seteuid(65534)
        try:
            cache=parent/"native";old=cache/"native-stale";sub=old/"wheel"
            sub.mkdir(parents=True);(sub/"module").touch();sub.chmod(0o500)
            (cache/"permitted-sibling").mkdir();out.update(euid=os.geteuid(),sibling=True)
            try:
                with native.native_directory(cache) as d:out["fresh"]=Path(d).is_dir()
            except OSError as e:out.update(error=type(e).__name__,detail=str(e),frames=[(Path(x.filename).name,x.lineno) for x in traceback.extract_tb(e.__traceback__)[-5:]])
            if sub.exists():sub.chmod(0o700)
        finally:os.seteuid(0)
        return out
    if case=="cache":
        cache=root/"native-root";old=cache/"native-stale";sub=old/"wheel"
        sub.mkdir(parents=True);(sub/"module").touch();sub.chmod(0o500)
        try:
            with m("native_bundle").native_directory(cache) as d:out.update(euid=os.geteuid(),fresh=Path(d).exists(),reclaimed=not old.exists())
        finally:
            if sub.exists():sub.chmod(0o700)
        return out
    if case in ("export","psutil","listen"):
        bs.prepare_server();roots=[Path(d) for d in m("_bundled").__path__]
        if case=="export":
            f=next(d/"ha_mcp/settings_transfer.py" for d in roots if (d/"ha_mcp/settings_transfer.py").is_file());f.write_bytes(b"from ")
            resp=await m("settings_transfer")._transfer(hass,{},True)
            return {"status":resp.status,"error":json.loads(resp.body).get("error")}
        if case=="psutil":
            lib=next(f for d in roots for f in d.glob("psutil/_psutil_linux*.so"));lib.unlink()
            listen=m("embedded_listen")
            async def unresponsive(reader,writer):
                await reader.readline();writer.close();await writer.wait_closed()
            srv=await asyncio.start_server(unresponsive,"127.0.0.1",0)
            async with srv:
                probe=listen.LoopbackProbe(srv.sockets[0].getsockname()[1])
                await probe.async_answered(hass);await asyncio.sleep(30.2)
                try:await probe.async_answered(hass)
                except Exception as e:out["error"]=type(e).__name__+": "+str(e)[:130]
            out["message"]=probe.failure;return out
        f=next(d/"ha_mcp/listen_sockets.py" for d in roots if (d/"ha_mcp/listen_sockets.py").is_file());f.unlink()
        # Check the real listener's socket selection without exposing a listener.
        try:
            direct=m("embedded_listen").DirectListener(c.BIND_HOST_ALL,port)
            out["uses_ipv6_helper"]=direct.wrap(None)[1] is False
            direct.close()
        except Exception as e:out["error"]=type(e).__name__+": "+str(e)[:160]
        return out
    if case=="alias":
        original=subprocess.run;calls=[]
        def slow(args,*a,**kw):
            if isinstance(args,list) and args[1:3]==["-I","-c"] and "import homeassistant" in args[-1]:
                calls.append(1);kw["timeout"]=0.000001
            return original(args,*a,**kw)
        subprocess.run=slow
        try:await setup.async_bring_up_server(hass,entry,announce=False)
        finally:subprocess.run=original
        out.update(attempts=len(calls),repairs=repairs())
        await setup.async_bring_up_server(hass,entry,announce=False)
        man=hass.data.get(c.DOMAIN,{}).get(c.DATA_MANAGER);out["retry_running"]=bool(man and man.is_running)
        if man:await setup.async_teardown_server(hass)
        return out
    if case in ("rich","rich_tool"):
        import logging,io
        await setup.async_bring_up_server(hass,entry,announce=False)
        man=hass.data.get(c.DOMAIN,{}).get(c.DATA_MANAGER)
        log=logging.getLogger("fastmcp.tools.tool_manager");sink=io.StringIO();h=logging.StreamHandler(sink);logging.getLogger().addHandler(h)
        fast=bs.server_module("_vendor.fastmcp");app=fast.FastMCP("review")
        @app.tool
        def unicode_error()->str:raise RuntimeError("\u706f")
        try:await app.call_tool("unicode_error",{})
        except Exception as e:out["tool_exception"]=type(e).__name__
        out.update(running=bool(man and man.is_running),logged="\u706f" in sink.getvalue(),actual_tool="unicode_error" in sink.getvalue(),handlers=[type(x).__name__ for x in logging.getLogger("fastmcp").handlers],propagates=logging.getLogger("fastmcp").propagate)
        if man:await setup.async_teardown_server(hass)
        return out
    assert bs.BUNDLE==b
    if case=="diag":
        z=b/"server.whl";raw=bytearray(z.read_bytes())
        with zipfile.ZipFile(z) as f:
            info=f.getinfo("ha_mcp/server.py");out["methods"]=sorted({i.compress_type for i in f.infolist()});p=info.header_offset
            n,e=struct.unpack_from("<HH",raw,p+26);p+=30+n+e
        raw[p:p+8]=b"\xff"*8;z.unlink();z.write_bytes(raw)
        setup.create_server_issue(hass,entry,"package","Damaged server wheel")
        resp=await m("diagnostics").async_get_config_entry_diagnostics(hass,entry)
        out.update(version=resp["server"]["installed_server_version"],repair=resp["server"]["startup_error"])
        return out
    if case=="switch":
        cache=root/".cache";cache.mkdir(exist_ok=True);blocked=cache/"ha_mcp_tools";blocked.touch()
        entity=m("switch").ServerReadOnlyModeSwitch(hass,entry);entity.hass=hass;entity.entity_id="switch.test_read_only"
        entity.async_write_ha_state=lambda: hass.states.async_set(entity.entity_id,"on" if entity.is_on else "off")
        await entity.async_update();out["available"]=entity.available
        try:
            await entity.async_turn_on();await entity.async_update();out["persisted_on"]=entity.is_on
            await entity.async_turn_off();await entity.async_update();out["persisted_off"]=not entity.is_on
        except Exception as e: out["turn_error"]=str(e)[:230]
        out["access_enabled"]=entry.data[c.DATA_ACCESS_ENABLED]
        blocked.unlink();bs.prepare_server();out["same_helper"]=m("embedded_read_only")._runtime_config() is bs.server_module("runtime_config");bs.verify_private_modules()
        return out
    if case=="missing_pair":out["image_watchfiles"]=next((d.version for d in metadata.distributions(name="watchfiles")),None)
    es=m("embedded_server")
    if case in ("origin","shadow"):
        oldclose=es.shutdown_server_resources_bounded
        async def close(s):
            await oldclose(s);out["server_closed"]=True
        es.shutdown_server_resources_bounded=close
        out["server_closed"]=False
    if case=="shadow":
        class SecondCopy:
            def find_spec(self,fullname,path=None,target=None):
                if fullname==P+"._bundled.ha_mcp.server":
                    candidate=next(Path(d)/"server.py" for d in path if (Path(d)/"server.py").is_file())
                    other=root/"other_install"/"server.py";other.parent.mkdir();shutil.copyfile(candidate,other)
                    return importlib.util.spec_from_file_location(fullname,other)
        sys.meta_path.insert(0,SecondCopy())
    if case in ("origin","shadow","compat"):
        orig=es.verify_private_modules
        def verify():
            names=[name for name in sys.modules if name.startswith(P+"._bundled.")]
            orig();out.setdefault("origin_checks",[]).append(len(names))
            if case=="compat" and len(out["origin_checks"])==1:
                paths=m("_bundled").__path__
                f=next(Path(d)/"ha_mcp/tools/tools_filesystem.py" for d in paths if (Path(d)/"ha_mcp/tools/tools_filesystem.py").is_file())
                f.write_bytes(f.read_bytes()[:19]+b"\n(")
        es.verify_private_modules=verify
        prev=setup._read_min_component_version
        def read():
            out["before_advisory_running"]=hass.data[c.DOMAIN][c.DATA_MANAGER].is_running
            out["filesystem_preloaded"]=P+"._bundled.ha_mcp.tools.tools_filesystem" in sys.modules
            try:return prev()
            except Exception as e:out["advisory_error"]=type(e).__name__;raise
        setup._read_min_component_version=read
    await setup.async_bring_up_server(hass,entry,announce=False)
    man=hass.data.get(c.DOMAIN,{}).get(c.DATA_MANAGER)
    out["running"]=bool(man and man.is_running)
    out["repairs"]=[(i.translation_key,(i.translation_placeholders or {}).get("detail","")[:210]) for (domain,_),i in ir.async_get(hass).issues.items() if domain==c.DOMAIN]
    if man: await setup.async_teardown_server(hass)
    return out
if len(sys.argv)>1:
    with tempfile.TemporaryDirectory(dir="/config/.cache") as d:
        try:r=asyncio.run(probe(sys.argv[1],Path(d)))
        except Exception as e:r={"fixture_error":type(e).__name__,"reason":str(e)[:250],"frames":[(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(e.__traceback__)[-4:]]}
    print(json.dumps(r),flush=True)
else:
    result={}
    for case in CASES:
        try:
            p=subprocess.run([sys.executable,"-IB",__file__,case],timeout=80,text=True,capture_output=True)
            result[case]=json.loads(p.stdout.splitlines()[-1])
        except Exception as e:result[case]={"fixture_error":type(e).__name__}
    print(json.dumps(result))