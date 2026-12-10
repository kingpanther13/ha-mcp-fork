"""Prepare isolated fork-runner evidence against the checked-out runtime."""
import sys, os
from pathlib import Path
case=sys.argv[1]
tests=Path('tests/src/e2e/workflows/embedded')
path=tests/'test_embedded_dependency_conflict.py'
s=path.read_text()
def replace_once(s,a,b):
    assert s.count(a)==1, (a,s.count(a))
    return s.replace(a,b)
if case in ('slow','threads','order'):
    if case=='slow':
        # Simulate a slow worker that is genuinely still in Core's supported
        # startup window, keeping observable progress within the stall budget.
        server=Path('custom_components/ha_mcp_tools/embedded_server.py')
        data=server.read_text()
        hook='        self._note_startup_phase("importing the server package")'
        server.write_text(replace_once(data,hook,
            '        for tick in range(35):\n'
            '            self._note_startup_phase(f"probe cold startup, step {tick}")\n'
            '            await asyncio.sleep(10)\n'+hook))
        hook='        session = _wait_for_embedded(base)'
        s=replace_once(s,hook,'''        started = time.monotonic()
        try:
            session = _wait_for_embedded(base)
        except AssertionError as first:
            print(f"ROW9 conflict test rejected at {time.monotonic()-started:.1f}s: {first}", flush=True)
            until = time.monotonic() + 130
            while time.monotonic() < until:
                ready, session = _initialize(base)
                if ready:
                    tools = _parse_mcp(_mcp_post(base, {"jsonrpc":"2.0","id":4,"method":"tools/list"},session_id=session))
                    print(f"ROW9 same process initialized at {time.monotonic()-started:.1f}s; tools={len(tools['result']['tools'])}", flush=True)
                    break
                time.sleep(2)
            else:
                raise RuntimeError("Independent readiness check also failed")
            raise
        print(f"ROW9 conflict test accepted at {time.monotonic()-started:.1f}s", flush=True)''')
    if case in ('threads','order'):
        import ast
        setup=ast.literal_eval(next(n.value for n in ast.parse(s).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='_SETUP' for t in n.targets)))
        if case=='threads':
            # Observe execution at the two imports and distribution metadata
            # call from the fixture module, without changing its scheduling.
            import re
            def seen(m):
                indent=m[1]; name=m[2] or m[3]
                return indent+f'_observe("{name}")\n'+m[0]
            setup=re.sub(r'(?m)^([ ]+)(?:import (uncalled_for)|from (beartype.claw) import beartype_package)$',seen,setup)
            setup=setup.replace('version("uncalled-for")','_observed_version("uncalled-for")')
            setup='''import asyncio, sys, threading
_events = {}
def _observe(name):
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        loop = False
    else:
        loop = True
    _events[name] = {"on_loop":loop,"thread":threading.current_thread().name, "already_imported":name in sys.modules}
def _observed_version(name):
    _observe("metadata.version")
    return version(name)
'''+setup
            # Adding a separate probe sensor preserves both the original
            # sensor payload and the normal service and test assertions.
            setup=setup.replace('    return True\n\nasync def async_setup_entry','    hass.states.async_set("sensor.cr2_threads", "sampled", dict(_events))\n    return True\n\nasync def async_setup_entry')
            hook='        assert state["state"] == "0.2.0"'
            s=replace_once(s,hook,hook+'''
        threads=requests.get(f"{base}/api/states/sensor.cr2_threads",headers=_HEADERS,timeout=5).json()["attributes"]
        print("ROW15 real foreign fixture execution:",threads,flush=True)
        for name in ("uncalled_for","beartype.claw","metadata.version"):
            assert threads[name]["on_loop"] is False, (name,threads)''')
        else:
            setup=setup.replace('async def async_setup(hass, config):','''async def async_setup(hass, config):
    import asyncio
    # A slow external integration can yield during its own startup.
    await asyncio.sleep(40)''')
            setup=setup.replace('    return True\n\nasync def async_setup_entry','    hass.states.async_set("sensor.cr2_order", "foreign-ready", {"time": __import__("time").monotonic()})\n    return True\n\nasync def async_setup_entry')
            server=Path('custom_components/ha_mcp_tools/embedded_server.py')
            data=server.read_text()
            hook='        self._thread.start()'
            server.write_text(replace_once(data,hook,'        self._hass.states.async_set("sensor.cr2_worker", "starting", {"time": __import__("time").monotonic()})\n'+hook))
            hook='        assert result and result["result"]["tools"]'
            s=replace_once(s,hook,hook+'''
        def timestamp(sensor):
            return requests.get(f"{base}/api/states/sensor.{sensor}",headers=_HEADERS,timeout=5).json()["attributes"]["time"]
        foreign_at,worker_at=timestamp("cr2_order"),timestamp("cr2_worker")
        print(f"ROW17 original tools/type assertions passed; foreign ready={foreign_at:.3f}; worker start={worker_at:.3f}; requested other_first={other_first}",flush=True)
        assert (foreign_at < worker_at) == other_first, "Actual startup order violates the case being tested"''')
        s=replace_once(s,'\ndef _stage_other_integration(', '\n_SETUP = '+repr(setup)+'\n\ndef _stage_other_integration(')
    path.write_text(s)
elif case in ('stable','archive'):
    p=tests/'test_embedded_update_path.py'
    s=p.read_text()
    if case=='archive':
        s=replace_once(s,'_STABLE_TAG = "stable"','_STABLE_TAG = '+repr(os.environ['CHECKED_HEAD']))
    hook='        _seed_config(config_path, component_src)'
    s=replace_once(s,hook,'''        manifest=json.loads((component_src/'manifest.json').read_text())
        print("ROW18 exported ref",_STABLE_TAG,"version",manifest["version"],"pip requirements",manifest["requirements"],flush=True)
        if (component_src/"bundled_server.py").exists():
            bundle=component_src/"bundle"
            index=json.loads((bundle/"wheels.json").read_text())
            for name in [*index,"wheels.json","server.whl","private-imports.zip"]:
                tracked=subprocess.check_output(["git","-C",str(_REPO_ROOT),"show",f"{_STABLE_TAG}:custom_components/ha_mcp_tools/bundle/{name}"])
                assert (bundle/name).read_bytes()==tracked,name
            print("ROW18 exported all",len(index),"tracked wheels plus inventory, overlay, and server; all bytes match",flush=True)
        else:
            assert manifest["requirements"]
            print("ROW18 exported historical installer-only component with declared pip requirements",flush=True)
'''+hook)
    p.write_text(s)
elif case=='discovery':
    p=Path('tests/src/unit/test_ha_dev_server_entry_component_routing.py');s=p.read_text()
    hook='    assert "server_port" in current'
    s=replace_once(s,hook,hook+'\n    assert "pip_spec" not in current\n    print("ROW20 selected real server entry; actual form keys",sorted(current),flush=True)')
    p.write_text(s)
else:
    raise ValueError(case)
