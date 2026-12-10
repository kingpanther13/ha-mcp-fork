from pathlib import Path
import os,subprocess,yaml
jobs=yaml.safe_load(Path('.github/workflows/publish-dev.yml').read_text())['jobs']
for s in jobs['create-prerelease']['steps']:
    if s.get('name')=='Create pre-release': break
    if 'run' in s:
        print('Executing pre-tag step:',s.get('name'),flush=True)
        subprocess.run(['bash','-eo','pipefail','-c',s['run']],check=True)
