import {cpSync,mkdirSync,mkdtempSync,readFileSync,writeFileSync,rmSync} from 'node:fs';
import {join,dirname} from 'node:path';
import {createRequire} from 'node:module';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
const base='/usr/local/renovate';
const load=p=>import(base+'/dist/'+p);
const {init}=await load('logger/index.js'); await init();
const {getConfig}=await load('config/defaults.js');
const {GlobalConfig}=await load('config/global.js');
const {applyPackageRules}=await load('util/package-rules/index.js');
const {initRepo,syncGit}=await load('util/git/index.js');
const {default:execute}=await load('workers/repository/update/branch/execute-post-upgrade-commands.js');
const {parse}=createRequire(base+'/package.json')('yaml');
const repo=JSON.parse(readFileSync('/source/renovate.json'));
const env=parse(readFileSync('/source/.github/workflows/renovate.yml','utf8')).jobs.renovate.steps.find(s=>s.name==='Self-hosted Renovate').env;
const scratch=mkdtempSync('/tmp/issue3362-'), localDir=join(scratch,'checkout'), seed=join(scratch,'master');
cpSync('/seed',seed,{recursive:true});mkdirSync(localDir);
const git=(...a)=>execFileSync('git',['-C',seed,...a]);
git('init','-b','master');git('add','.');git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','previous Core');
GlobalConfig.set({...getConfig(),localDir,baseDir:scratch,cacheDir:join(scratch,'cache'),containerbaseDir:join(scratch,'containerbase'),binarySource:'install',allowedCommands:JSON.parse(env.RENOVATE_ALLOWED_COMMANDS),allowShellExecutorForPostUpgradeCommands:false});
await initRepo({url:seed,defaultBranch:'master',currentBranch:'master',fullClone:true});await syncGit();
const name='ghcr.io/home-assistant/home-assistant', path='pyproject.toml';
const {extractPackageFile}=await load('modules/manager/custom/regex/index.js');
const {filterVersions}=await load('workers/repository/process/lookup/filter.js');
const {api:docker}=await load('modules/versioning/docker/index.js');
const read=p=>readFileSync(join(seed,p),'utf8');
const matches=(file,r)=>r.managerFilePatterns?.some(p=>new RegExp(p.slice(1,-1)).test(file));
const getCore=async (file,body)=>{
  let result=[];
  for (const rule of repo.customManagers.filter(r=>matches(file,r))) {
    const extracted=await extractPackageFile(body,file,rule);
    result.push(...(extracted?.deps??[]).filter(d=>d.depName===name));
  }
  return result;
};
const upgraded=[], updates=[];
const files=git('ls-files').toString().trim().split('\n').filter(f=>f==='pyproject.toml'||f.startsWith('.github/workflows/')||f.startsWith('tests/')&&f.endsWith('.py'));
for(const file of files){
  const raw=read(file), pins=await getCore(file,raw);
  if(!pins.length) continue;
  let contents=raw;
  for(const pin of pins){
    assert.equal(pin.currentValue,'2026.12.0');
    const matched=await applyPackageRules({...getConfig(),...repo,...pin,manager:'custom.regex',packageFile:file});
    assert.equal(matched.ignoreUnstable,true);
    const candidates=(current,beta,latest)=>filterVersions(matched,current,latest,[current,beta,latest].map(version=>({version})),docker).map(r=>r.version);
    // At the previous monthly transition the real beta was newer than the installed stable.
    assert.deepEqual(candidates('2026.11.3','2026.12.0b3','2026.12.0'),['2026.12.0']);
    const releases=filterVersions(matched,pin.currentValue,'2026.12.1',['2026.12.0','2026.12.1'].map(version=>({version})),docker);
    assert.deepEqual(releases.map(r=>r.version),['2026.12.1']);
    const newValue=releases[0].version;
    contents=contents.replace(pin.replaceString,pin.replaceString.replace(pin.currentValue,newValue));
    upgraded.push({...matched,currentValue:pin.currentValue,newValue,constraints:{...matched.constraints,python:'3.14.2'}});
  }
  assert.notEqual(contents,raw);
  updates.push({type:'addition',path:file,contents});
  console.log('Core pin:',file,'count:',pins.length);
}
assert.ok(upgraded.length>=7);
assert.ok(updates.some(f=>f.path===path));
assert.ok(!updates.some(f=>f.path.includes('e2e-beta-tests')));
console.log('Across all extracted Core pins: stable 2026.11.3 rejected 2026.12.0b3, accepted 2026.12.0; actual 2026.12.0 -> 2026.12.1 selected.');
for(const file of ['.github/workflows/e2e-beta-tests.yml','.github/workflows/haos-e2e-beta-tests.yml']){
  assert.match(read(file),/version\.home-assistant\.io\/beta\.json/);
}
const host=JSON.parse(readFileSync('/opt/ha-mcp-image/stable.json'));
assert.equal(host.core,'2026.12.1');
const {existsSync}=await import('node:fs');assert.equal(existsSync('/var/run/docker.sock'),false);
console.log('Host snapshot',host.core,'no Docker socket in executor; replaying merged PR #3339');
const config=upgraded.find(d=>d.packageFile===path);
const result=await execute({...config,branchName:'renovate/ghcr.io-home-assistant-home-assistant-2026.x',baseBranch:'master',upgrades:upgraded,updatedPackageFiles:updates,updatedArtifacts:[],artifactErrors:[]});
console.log('Executor artifactErrors:',JSON.stringify(result.artifactErrors));
assert.deepEqual(result.artifactErrors,[]);
cpSync('/seed','/result',{recursive:true});
for(const f of [...updates,...result.updatedArtifacts]){const target=join('/result',f.path);if(f.type==='deletion')rmSync(target,{force:true});else{mkdirSync(dirname(target),{recursive:true});writeFileSync(target,f.contents)}}
console.log('Collected',result.updatedArtifacts.map(f=>f.path));
console.log('Committed snapshot version',JSON.parse(readFileSync('/result/scripts/component-image-pins.json')).core);


assert.equal(JSON.parse(readFileSync('/result/scripts/component-image-pins.json')).core,host.core);
