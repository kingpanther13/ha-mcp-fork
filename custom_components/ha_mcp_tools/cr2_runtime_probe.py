"""Exercise the installed integration in disposable official-image Core processes."""
import asyncio, importlib, json, logging, os, shutil, struct, subprocess, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

SRC=Path('/config/custom_components/ha_mcp_tools')
PREFIX='custom_components.ha_mcp_tools'
def mod(name=''):
    return importlib.import_module(PREFIX+('.'+name if name else ''))
def stage(tmp,case):
    root=tmp/'custom_components'
    dest=root/'ha_mcp_tools'
    dest.mkdir(parents=True); (root/'__init__.py').touch()
    for obj in SRC.iterdir():
        if obj.name not in ('bundle','__pycache__'): (dest/obj.name).symlink_to(obj)
    bundle=dest/'bundle'; bundle.mkdir()
    for obj in (SRC/'bundle').iterdir():
        new=bundle/obj.name
        if obj.name!='common':
            new.symlink_to(obj); continue
        new.mkdir()
        for w in obj.iterdir():
            target=new/w.name
            if case=='converter' and w.name.startswith('voluptuous_openapi-'):
                with ZipFile(w) as original, ZipFile(target,'w') as changed:
                    for entry in original.infolist():
                        if '.dist-info/' in entry.filename:
                            changed.writestr(entry,original.read(entry))
            elif case=='zip' and w.name.startswith('ruamel_yaml-'):
                shutil.copyfile(w,target)
                with ZipFile(target) as z:
                    member=next(i for i in z.infolist() if '.dist-info/METADATA' in i.filename)
                    pos=z.start_dir
                with target.open('r+b') as f:
                    while True:
                        f.seek(pos); h=f.read(46); assert h[:4]==b'PK\x01\x02'
                        n,e,c=struct.unpack_from('<HHH',h,28)
                        name=f.read(n).decode()
                        if name==member.filename: break
                        pos+=46+n+e+c
                    for offset in (pos+8,member.header_offset+6):
                        f.seek(offset); flags=struct.unpack('<H',f.read(2))[0];f.seek(offset);f.write(struct.pack('<H',flags|1))
            else: target.symlink_to(w)
    sys.path.insert(0,str(tmp))
async def observe(tmp,case):
    stage(tmp,case)
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers import issue_registry as ir
    hass=HomeAssistant(str(tmp)); await ir.async_load(hass,load_empty=True)
    try: component=mod()
    except Exception as exc: return {'integration_import':type(exc).__name__,'detail':str(exc)[:200],'repair':None}
    entry=SimpleNamespace(data={'entry_type':'tools' if case=='zip' else 'server','secret_path':'test'},options={},entry_id='case',disabled_by=None,state='loaded')
    if case=='native':
        root=tmp/'.cache'; root.mkdir(exist_ok=True); (root/'ha_mcp_tools').touch()
        t=mod('settings_transfer')
        with patch.object(t,'_entries',return_value={'server':entry}): response=await t._transfer(hass,{},True)
        return {'status':response.status,'code':json.loads(response.body)['error']}
    if case=='zip':
        success=await component.async_setup_entry(hass,entry)
        i=ir.async_get(hass).async_get_issue('ha_mcp_tools',mod('const').ISSUE_PACKAGE_FAILED)
        return {'integration_import':'ok','setup':success,'repair':i.translation_key if i else None,'detail':str(i.translation_placeholders)[:240] if i else None}
    llm=mod('llm_api')
    with patch.object(llm._LOGGER,'warning') as warn:
        schema=llm.convert_to_voluptuous({'type':'object','properties':{'text':{'type':'string'}}})
        validated=schema({'text':'passed'})
        return {'validated':validated,'warning':warn.call_args.args[0]}
if len(sys.argv)>1:
    with tempfile.TemporaryDirectory() as d:
        print(json.dumps(asyncio.run(observe(Path(d),sys.argv[1]))))
else:
    out={}
    for case in ('converter','zip','native'):
        p=subprocess.run([sys.executable,'-I','-B',__file__,case],text=True,capture_output=True,timeout=90)
        out[case]=json.loads(p.stdout.splitlines()[-1]) if not p.returncode else {'fixture_error':p.stderr.splitlines()[-1][:240]}
    print(json.dumps(out))
