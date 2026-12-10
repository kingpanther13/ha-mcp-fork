from pathlib import Path
import os,subprocess,yaml,shutil
env=os.environ.copy()
jobs=yaml.safe_load(Path('.github/workflows/publish-dev.yml').read_text())['jobs']
# prepare and create-prerelease are separate Actions checkouts. Copy only the
# configured artifact paths between them, keeping the fork probe read-only.
prep=Path(env['RUNNER_TEMP'])/'prepare'
subprocess.run(['git','worktree','add','--quiet','--detach',str(prep),'HEAD'],check=True)
subprocess.run(['git','-C',str(prep),'submodule','update','--init'],check=True)
out=Path(env['RUNNER_TEMP'])/'dev-version'
out.mkdir()
env['GITHUB_OUTPUT']=str(Path(env['RUNNER_TEMP'])/'prepare-output')
for step in jobs['prepare']['steps']:
    if 'run' in step:
        script=step['run'].replace('${{ github.sha }}',env['GITHUB_SHA'])
        local_env=dict(env)
        for k,v in step.get('env',{}).items():
            local_env[k]=str(v).replace('${{ steps.version.outputs.dev_version }}',env['VERSION'])
        subprocess.run(['bash','-eo','pipefail','-c',script],env=local_env,cwd=prep,check=True)
    if 'upload-artifact' in step.get('uses',''):
        for name in step['with']['path'].splitlines():
            shutil.copy2(prep/name.strip(),out)
print('Artifact files:',sorted(p.name for p in out.iterdir()),flush=True)
assert (out/'dev-version.txt').read_text().strip()==env['VERSION']
for s in jobs['create-prerelease']['steps']:
    if s.get('name')=='Create pre-release': break
    if 'run' in s:
        print('Executing pre-tag step:',s.get('name'),flush=True)
        subprocess.run(['bash','-eo','pipefail','-c',s['run']],check=True)
