import asyncio,contextlib,importlib,json,os,platform,secrets,shutil,socket,struct,subprocess,sys,tempfile,traceback,zipfile
from datetime import timedelta
from pathlib import Path
from types import MappingProxyType
from importlib import metadata
SRC=Path("/config/custom_components/ha_mcp_tools")
P="custom_components.ha_mcp_tools"
CASES=("diag_tag_server","diag_tag_metadata","diag_lzma_control","shadow")
def m(n): return importlib.import_module(P+"."+n)
async def probe(case,root):
    target=root/"custom_components"/"ha_mcp_tools"
    shutil.copytree(SRC,target,copy_function=os.link)
    (target.parent/"__init__.py").touch()
    sys.path.insert(0,str(root))
    b=target/"bundle";idx=b/"wheels.json"; rows=json.loads(idx.read_text()); out={}
    if case in ("null","cut_index","missing","missing_pair"):
        match=next(x for x in rows if x.startswith("cp314-musl-"+platform.machine()+"/watchfiles-"))
        if case.startswith("missing"): (b/match).unlink()
        if case=="missing_pair": rows.remove(match)
        if case=="null": rows[rows.index(match)]=None
        if case!="missing":
            idx.unlink();idx.write_text(json.dumps(rows)[:-1] if case=="cut_index" else json.dumps(rows))
    if case in ("compat","origin","shadow"):
        os.environ["ENABLED_TOOL_MODULES"]="tools_areas"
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
    c=m("const")
    entry=ConfigEntry(version=1,minor_version=1,domain=c.DOMAIN,title="Probe",source="user",unique_id=None,subentries_data=(),discovery_keys=MappingProxyType({}),data={c.CONF_ENTRY_TYPE:c.ENTRY_TYPE_SERVER,c.DATA_SECRET_PATH:"/disposable",c.DATA_WEBHOOK_ID:secrets.token_hex(16),c.DATA_DCR_SIGNING_KEY:secrets.token_hex(32),c.DATA_ACCESS_ENABLED:case!="switch","admin_token":hass.auth.async_create_access_token(refresh)},options={"server_port":port,"bind_host":"127.0.0.1","server_url":"http://127.0.0.1:1",c.OPT_ENABLE_WEBHOOK:False,c.OPT_ENABLE_LLM_API:False})
    hass.config_entries._entries[entry.entry_id]=entry
    setup=m("embedded_setup");bs=m("bundled_server")
    assert bs.BUNDLE==b
    if case.startswith("diag_"):
        z=b/"server.whl";original=z.read_bytes()
        with zipfile.ZipFile(z) as wheel:
            member="ha_mcp/server.py" if case!="diag_tag_metadata" else next(s for s in wheel.namelist() if s.endswith(".dist-info/METADATA"))
            if case=="diag_lzma_control":
                py=wheel.read(member);mi=next(s for s in wheel.namelist() if s.endswith(".dist-info/METADATA"));meta=wheel.read(mi)
        z.unlink()
        if case=="diag_lzma_control":
            with zipfile.ZipFile(z,"w",compression=zipfile.ZIP_LZMA) as fixture:
                fixture.writestr(member,py);fixture.writestr(mi,meta)
            raw=bytearray(z.read_bytes())
            with zipfile.ZipFile(z) as f: off=f.getinfo(member).header_offset
            n,e=struct.unpack_from("<HH",raw,off+26);off+=30+n+e
            props=struct.unpack_from("<H",raw,off+2)[0]
            raw[off+4+props]=255
        else:
            raw=bytearray(original)
            import io
            with zipfile.ZipFile(io.BytesIO(original)) as f: offset=f.start_dir
            while True:
                assert raw[offset:offset+4]==b"PK\x01\x02"
                n,e,cmt=struct.unpack_from("<HHH",raw,offset+28)
                if raw[offset+46:offset+46+n].decode()==member: break
                offset+=46+n+e+cmt
            struct.pack_into("<H",raw,offset+10,zipfile.ZIP_LZMA)
        z.write_bytes(raw)
        setup.create_server_issue(hass,entry,"package","Damaged server wheel")
        try:
            resp=await m("diagnostics").async_get_config_entry_diagnostics(hass,entry)
            out.update(version=resp["server"]["installed_server_version"],repair=resp["server"]["startup_error"])
        except Exception as exc:out["exception"]=type(exc).__name__
        return out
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
        observed=[];out["close_method_returned"]=False
        class SecondCopy:
            def find_spec(self,fullname,path=None,target=None):
                if fullname==P+"._bundled.ha_mcp.server":
                    candidate=next(Path(d)/"server.py" for d in path if (Path(d)/"server.py").is_file())
                    other=root/"other_install"/"server.py";other.parent.mkdir();shutil.copyfile(candidate,other)
                    from importlib.machinery import SourceFileLoader
                    class Observer(SourceFileLoader):
                        def exec_module(self,module):
                            super().exec_module(module)
                            cls=module.HomeAssistantSmartMCPServer
                            init=cls.__init__
                            async_close=cls.close
                            def observe_init(self,*args,**kwargs):
                                init(self,*args,**kwargs)
                                observed.append(self.client.httpx_client)
                            async def observe_close(self):
                                await async_close(self);out["close_method_returned"]=True
                            cls.__init__=observe_init;cls.close=observe_close
                    return importlib.util.spec_from_file_location(fullname,other,loader=Observer(fullname,str(other)))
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
    if case=="shadow":out["http_clients_closed"]=[client.is_closed for client in observed]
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