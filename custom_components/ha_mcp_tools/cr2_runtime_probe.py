"""Failure-path checks against the installed component, in disposable interpreters."""
import asyncio
import importlib
import json
import logging
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch
from zipfile import ZIP_DEFLATED, ZipFile
SRC=Path('/config/custom_components/ha_mcp_tools')
PREFIX='custom_components.ha_mcp_tools'
CASES=('6','7missing','7invalid','8','10','11','16')
def mod(name): return importlib.import_module(PREFIX+('.'+name if name else ''))
def damage(path, member):
    with ZipFile(path) as z:
        info=z.getinfo(member)
    assert info.compress_type==ZIP_DEFLATED and info.compress_size>0
    with path.open('r+b') as f:
        f.seek(info.header_offset+26)
        n,e=struct.unpack('<HH',f.read(4))
        pos=info.header_offset+30+n+e
        f.seek(pos)
        b=f.read(1)[0]
        f.seek(pos)
        f.write(bytes([b|6]))
def stage(tmp,case):
    root=tmp/'custom_components'; dest=root/'ha_mcp_tools'
    dest.mkdir(parents=True); (root/'__init__.py').touch()
    for obj in SRC.iterdir():
        if obj.name not in ('bundle','__pycache__'):
            (dest/obj.name).symlink_to(obj)
    bundle=dest/'bundle'; bundle.mkdir()
    for obj in (SRC/'bundle').iterdir():
        new=bundle/obj.name
        if obj.name=='wheels.json' and case.startswith('7'):
            if case=='7invalid': new.write_text('[')
        elif case=='11' and obj.name=='common':
            new.mkdir()
            for w in obj.iterdir():
                if not w.name.startswith('ruamel_yaml-'): (new/w.name).symlink_to(w)
        elif case in ('10','16') and obj.name=='server.whl':
            shutil.copyfile(obj,new)
            member='ha_mcp/server.py'
            if case=='16':
                with ZipFile(new) as z, ZipFile(SRC/'bundle/private-imports.zip') as overlay:
                    relocated=set(overlay.namelist())
                    member=next(i.filename for i in z.infolist() if i.filename not in relocated and i.compress_type==ZIP_DEFLATED and i.file_size>200)
            damage(new,member)
        else: new.symlink_to(obj)
    sys.path.insert(0,str(tmp))
    return dest
async def observe(case,tmp):
    dest=stage(tmp,case)
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers import issue_registry as ir
    hass=HomeAssistant(str(tmp))
    await ir.async_load(hass,load_empty=True)
    entry=SimpleNamespace(data={'entry_type':'tools' if case in ('6','11') else 'server','secret_path':'dev-probe'},options={'server_url':'http://127.0.0.1:8123'},entry_id='cr2',disabled_by=None,state='loaded')
    if case=='6':
        with patch.object(tempfile,'tempdir','/proc'):
            try: component=mod('')
            except Exception as exc: return {'component_import':type(exc).__name__,'repair':None}
    else: component=mod('')
    if case in ('6','11'):
        result=await component.async_setup_entry(hass,entry)
        issue=ir.async_get(hass).async_get_issue('ha_mcp_tools',mod('const').ISSUE_PACKAGE_FAILED)
        strings=json.loads((dest/'strings.json').read_text())['issues']
        return {'setup':result,'issue':issue.translation_key if issue else None,'title':strings[issue.translation_key]['title'] if issue else None,'detail_mentions_ruamel':bool(issue and 'ruamel' in str(issue.translation_placeholders))}
    if case.startswith('7'):
        transfer=mod('settings_transfer')
        with patch.object(transfer,'_entries',return_value={'server':entry}):
            response=await transfer._transfer(hass,{},True)
        return {'status':response.status,'code':json.loads(response.body)['error']}
    if case=='8':
        mod('bundled_server').prepare_server()
        pkg=mod('_bundled.ha_mcp')
        source=Path(pkg.__file__).parent/'log_filters.py'
        assert source.is_relative_to(Path(tempfile.gettempdir())) and not source.is_symlink()
        source.unlink()
        name=pkg.__name__+'.log_filters'
        sys.modules.pop(name,None)
        module=mod('embedded_server')
        with patch.object(module._LOGGER,'warning') as warn:
            module._install_log_filters_if_available()
            missing=warn.call_count
            details=[str(c.args[1]) for c in warn.call_args_list if len(c.args)>1]
            warn.reset_mock()
            source.write_text('import issue3353_absent_dependency\n')
            importlib.invalidate_caches()
            module._install_log_filters_if_available()
            return {'optional_absent_warnings':missing,'missing':details,'transitive_warnings':warn.call_count}
    if case=='10':
        try: summary=await mod('diagnostics')._async_server_summary(hass,entry)
        except Exception as exc: return {'diagnostics':type(exc).__module__+'.'+type(exc).__name__}
        return {'diagnostics':'available','version':summary['installed_server_version']}
    if case=='16':
        emb=mod('embedded_server')
        manager=emb.EmbeddedServerManager(hass,entry)
        manager._secret_path='dev-probe'
        with patch.object(manager,'async_access_token',AsyncMock(return_value='unused')):
            try: await manager.async_start()
            except Exception as exc: return {'error':type(exc).__module__+'.'+type(exc).__name__,'kind':getattr(exc,'kind',None)}
        return {'unexpected':'started'}
def main():
    if len(sys.argv)==2:
        assert sys.argv[1] in CASES
        with tempfile.TemporaryDirectory(prefix='cr2-snapshot-') as d:
            try: out=asyncio.run(observe(sys.argv[1],Path(d)))
            except Exception as exc:
                import traceback
                tr=traceback.extract_tb(exc.__traceback__)[-1]
                out={'fixture_error':str(exc)[:260],'where':[Path(tr.filename).name,tr.name,tr.lineno]}
        print(json.dumps(out))
        return
    output={}
    for case in CASES:
        r=subprocess.run([sys.executable,'-I','-B',__file__,case],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=100,check=True)
        output[case]=json.loads(r.stdout.splitlines()[-1])
    print(json.dumps(output))
if __name__=='__main__': main()
