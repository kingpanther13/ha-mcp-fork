from pathlib import Path
import json,subprocess,sys,os
case,phase=sys.argv[1:]
def run(*args,ok=True):
 r=subprocess.run(args,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 print(r.stdout[-1700:],flush=True)
 if ok:r.check_returncode()
 return r
p=Path("custom_components/ha_mcp_tools")
def mutate(f,a,b):
 s=f.read_text();assert a in s;f.write_text(s.replace(a,b,1))
def test(node):return run("uv","run","--locked","pytest","-q","-o","addopts=-p no:pytest_homeassistant -p no:respx","-o","log_cli=false","--tb=short",node,ok=False).returncode
if case in ("guard","setup"):
 if case=="guard":
  node="tests/src/unit/test_server_access_switch.py::test_read_only_write_never_cold_imports_the_server_package"
  f=p/"embedded_read_only.py";prefix="    with _RUNTIME_LOCK:"
  bad='    from .bundled_server import server_module\n    server_module("runtime_config")\n'
 else:
  node="tests/src/unit/test_embedded_setup_repairs.py::TestBringUpRepairs::test_incomplete_marketplace_download_can_report_its_own_import_error[missing-wheel]"
  f=p/"__init__.py";prefix="async def async_setup_entry(";bad="async def async_setup(hass, config):\n    return False\n\n"
 assert test(node)==0
 mutate(f,prefix,bad+prefix)
 rc=test(node)
 print("MUTATION DETECTED",bool(rc));assert rc==(0 if phase=="before" else 1)
elif case=="skills":
 sub="src/ha_mcp/resources/skills-vendor"
 recorded=run("git","rev-parse",":"+sub).stdout.strip()
 run("git","-C",sub,"fetch","--depth=80","origin",recorded)
 older=run("git","-C",sub,"rev-list","-n","2",recorded,"--","skills").stdout.splitlines()[-1]
 assert older!=recorded
 run("git","-C",sub,"checkout","--detach",older)
 run("uv","run","--no-project","--with","packaging","--with","pyyaml","python","-I","scripts/bundle_component.py")
 found=run("git","-C",sub,"rev-parse","HEAD").stdout.strip()
 run("git","submodule","update","--init","--",sub)
 check=run("uv","run","--no-project","--with","packaging","--with","pyyaml","python","-I","scripts/bundle_component.py","--check",ok=False)
 print("index",recorded,"built",found,"check",check.returncode)
 assert (found==recorded)==(phase=="after")
 assert (check.returncode==0)==(phase=="after")
elif case=="snapshot":
 pins=Path("scripts/component-image-pins.json")
 with open("scripts/component_image.py","rb") as script:
  facts=json.loads(subprocess.check_output(["docker","run","--rm","--network=none","--entrypoint","python","-i","ghcr.io/home-assistant/home-assistant:2026.12.0","-"],stdin=script))
 pins.write_text(json.dumps({"core":facts["core"],"exact":sorted(facts["exact"])},indent=2)+"\n");run("git","add",str(pins))
 run("uv","run","--no-project","--with","packaging","--with","pyyaml","python","-I","scripts/bundle_component.py")
 doc=Path("docs/dev-ha-env.md").read_text().split("after changing \x60src/ha_mcp\x60",1)[1].split("Push your commit",1)[0]
 run("git","add","custom_components/ha_mcp_tools/bundle","uv.lock",".github/dependabot.yml")
 if str(pins) in doc:run("git","add",str(pins))
 run("git","restore","--worktree",str(pins))
 check=run("uv","run","--no-project","--with","packaging","--with","pyyaml","python","-I","scripts/bundle_component.py","--check",ok=False)
 print("Documented commit snapshot",json.loads(pins.read_text())["core"],"check",check.returncode)
 assert (check.returncode==0)==(phase=="after")
elif case=="monty":
 engine=next(l.strip().split()[-1] for l in Path(".github/workflows/renovate.yml").read_text().splitlines() if l.strip().startswith("renovate-version:")).strip("'\"")
 chunk=Path("tests/renovate/vendoring.mjs").read_text().split("async function exercise(")[0]
 Path("r3-monty.mjs").write_text(chunk+"""
for(const depName of ['pydantic_monty','watchfiles']){
 const r=await applyPackageRules({...getConfig(),...repository,manager:'custom.regex',datasource:'pypi',depName,packageName:depName,packageFile:wheelFile});
 console.log(depName,'enabled',r.enabled); assert.equal(r.enabled!==false,depName==='watchfiles');
}
""")
 run("docker","run","--rm","--volume",str(Path.cwd())+":/source:ro","-e","RENOVATE_TEST_ROOT=/usr/local/renovate","ghcr.io/renovatebot/renovate:"+engine,"node","/source/r3-monty.mjs")
 section=Path("docs/agents/github-workflow.md").read_text().split("Renovate also owns",1)[1].split("The dev webhook",1)[0]
 print("Documented ownership:",section,flush=True);assert ("monty" in section.lower())==(phase=="after")
