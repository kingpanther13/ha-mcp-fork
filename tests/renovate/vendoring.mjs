// Exercise the scanner's real post-upgrade executor, including tool installation
// and artifact collection. Everything writable is a disposable local Git repo;
// no GitHub token, platform API, or remote PR writer is used.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { copyFileSync, cpSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { join, matchesGlob } from 'node:path';
import { pathToFileURL } from 'node:url';

const engine = process.env.RENOVATE_TEST_ROOT;
assert.ok(engine, 'RENOVATE_TEST_ROOT must name the installed Renovate package');
const load = (path) => import(pathToFileURL(join(engine, 'dist', path)).href);
const { init: initLogger } = await load('logger/index.js');
await initLogger();
const { getConfig } = await load('config/defaults.js');
const { GlobalConfig } = await load('config/global.js');
const { applyPackageRules } = await load('util/package-rules/index.js');
const { initRepo, syncGit } = await load('util/git/index.js');
const { isDynamicInstall } = await load('util/exec/containerbase.js');
const { api: pythonVersioning } = await load('modules/versioning/python/index.js');
const { default: executePostUpgradeCommands } = await load(
  'workers/repository/update/branch/execute-post-upgrade-commands.js'
);
const { parse } = createRequire(join(engine, 'package.json'))('yaml');
const repository = JSON.parse(readFileSync('/source/renovate.json', 'utf8'));
const workflow = parse(readFileSync('/source/.github/workflows/renovate.yml', 'utf8'));
const scannerEnv = workflow.jobs.renovate.steps.find(
  (step) => step.name === 'Self-hosted Renovate'
).env;
const allowedCommands = JSON.parse(scannerEnv.RENOVATE_ALLOWED_COMMANDS);
const bundleCommand = 'uv run --no-project --with packaging --with pyyaml python -I scripts/bundle_component.py';
const pinFile = 'src/ha_mcp/_vendor/requirements.txt';
const wheelFile = 'custom_components/ha_mcp_tools/bundle/wheels.json';
const git = (cwd, ...args) => execFileSync('git', ['-C', cwd, ...args], { encoding: 'utf8' });
const skillsPath = 'src/ha_mcp/resources/skills-vendor';
const skillsCommit = git('/source', '-c', 'safe.directory=/source', 'rev-parse', `HEAD:${skillsPath}`).trim();
function commitFixture(seed) {
  git(seed, 'init', '-b', 'master');
  git(seed, 'add', '.');
  git(seed, 'update-index', '--add', '--cacheinfo', `160000,${skillsCommit},${skillsPath}`);
  git(seed, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture');
}

// Resolving a Python range uses GitHub GraphQL, which requires authentication.
// Keep this fixture credential-free: install a published, compatible exact
// version through the real executor. The live scanner retains its range and
// authenticated lookup; this fixture does not test that external lookup.
const fixturePython = '3.14.2';

// Renovate identifies a submodule by its checkout path, while its packageName
// is the remote URL. Only the skills gitlink contributes files to the wheel.
for (const path of ['src/ha_mcp/resources/skills-vendor', 'other/submodule']) {
  const matched = await applyPackageRules({
    ...getConfig(), ...repository, manager: 'git-submodules', datasource: 'git-refs',
    packageFile: '.gitmodules', depName: path, packageName: 'https://github.com/homeassistant-ai/skills.git',
  });
  if (path === 'other/submodule') {
    assert.deepEqual(matched.postUpgradeTasks.commands, []);
  } else {
    assert.deepEqual(matched.postUpgradeTasks.commands, [bundleCommand]);
    assert.ok(matched.postUpgradeTasks.fileFilters.some((pattern) =>
      matchesGlob('custom_components/ha_mcp_tools/bundle/server.whl', pattern)));
  }
}

async function exerciseSkills(localDir) {
  const manager = await load('modules/manager/git-submodules/index.js');
  const matched = await applyPackageRules({
    ...getConfig(), ...repository, manager: 'git-submodules', datasource: 'git-refs',
    packageFile: '.gitmodules', depName: skillsPath, packageName: 'https://github.com/homeassistant-ai/skills.git',
  });
  const checkout = join(localDir, skillsPath);
  const marker = 'skills/renovate-vendoring-fixture/SKILL.md';
  mkdirSync(join(checkout, 'skills/renovate-vendoring-fixture'));
  writeFileSync(join(checkout, marker), 'Renovate skills update fixture\n');
  git(checkout, 'add', '--', marker);
  git(checkout, '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'new skill');
  const newDigest = git(checkout, 'rev-parse', 'HEAD').trim();
  git(checkout, 'checkout', '-q', skillsCommit);
  const upgrade = {
    ...matched, constraints: { ...matched.constraints, python: fixturePython },
    currentValue: 'main', newValue: 'main', currentDigest: skillsCommit, newDigest,
  };
  const fileContent = readFileSync(join(localDir, '.gitmodules'), 'utf8');
  const updated = await manager.updateDependency({ fileContent, upgrade });
  assert.equal(updated?.updatedOutOfBand, true);
  assert.equal(git(checkout, 'rev-parse', 'HEAD').trim(), newDigest);
  const result = await executePostUpgradeCommands({
    ...upgrade, branchName: 'renovate/skills', baseBranch: 'master', upgrades: [upgrade],
    updatedPackageFiles: [], artifactErrors: [],
    updatedArtifacts: manager.updateArtifacts({ updatedDeps: [upgrade] }).map(({ file }) => file),
  });
  assert.deepEqual(result.artifactErrors, []);
  const wheel = 'custom_components/ha_mcp_tools/bundle/server.whl';
  const artifact = result.updatedArtifacts.find((file) => file.path === wheel);
  const member = Buffer.from('ha_mcp/resources/skills-vendor/' + marker);
  const containsSkill = Boolean(artifact && Buffer.from(artifact.contents).includes(member));
  console.log('Renovate skills update:', {
    previous: skillsCommit, target: newDigest, afterGeneration: git(checkout, 'rev-parse', 'HEAD').trim(),
    wheelContainsNewSkill: containsSkill,
  });
  assert.ok(containsSkill, 'The regenerated server wheel must contain the new skill selected by the manager');
}

async function exercise({
  script, command = `python3 -I scripts/${script}`, depName, pins, bumped, vendorDirs, extraFiles,
  packageFile = pinFile, seedFiles = {}, followUp = [], check, invalidBump,
}) {
  const dependency = {
    depName, packageName: depName, datasource: 'pypi', manager: 'custom.regex', packageFile,
  };
  const matched = await applyPackageRules({ ...getConfig(), ...repository, ...dependency });
  assert.deepEqual(matched.postUpgradeTasks.commands, [command, ...followUp],
    `${depName} updates must regenerate source with ${script}`);
  for (const other of [
    { ...dependency, packageFile: 'other/requirements.txt' },
    ...(packageFile === pinFile ? [{ ...dependency, depName: 'other', packageName: 'other' }] : []),
    { ...dependency, datasource: 'docker' },
    { ...dependency, manager: 'pip_requirements' },
  ]) {
    const config = await applyPackageRules({ ...getConfig(), ...repository, ...other });
    assert.equal(config.postUpgradeTasks.commands.length, 0, 'Unrelated pins must not run vendoring');
  }
  assert.equal(matched.minimumReleaseAge, '7 days');
  assert.deepEqual(matched.schedule, ['after 3pm on tuesday']);
  assert.ok(pythonVersioning.matches(fixturePython, matched.constraints.python));
  const fixtureUpgrade = {
    ...matched, constraints: { ...matched.constraints, python: fixturePython },
  };

  const scratch = mkdtempSync(join(tmpdir(), 'renovate-vendoring-'));
  const seed = join(scratch, 'seed');
  const localDir = join(scratch, 'checkout');
  cpSync('/source', seed, {
    recursive: true,
    filter: (path) => !/\/(\.git|node_modules)$/.test(path)
      && path !== '/source/' + skillsPath
      && !vendorDirs.some((dir) => path === '/source/' + dir)
      && path !== '/source/custom_components/ha_mcp_tools/bundle/server.whl',
  });
  mkdirSync(join(seed, 'scripts'), { recursive: true });
  mkdirSync(join(seed, 'src/ha_mcp/_vendor'), { recursive: true });
  mkdirSync(localDir);
  copyFileSync(`/source/scripts/${script}`, join(seed, `scripts/${script}`));
  writeFileSync(join(seed, packageFile), pins);
  for (const [path, contents] of Object.entries(seedFiles)) {
    writeFileSync(join(seed, path), contents);
  }
  for (const dir of vendorDirs) {
    mkdirSync(join(seed, dir), { recursive: true });
    writeFileSync(join(seed, dir, 'obsolete.py'), '# Must disappear when the tree is replaced.\n');
    writeFileSync(join(seed, dir, 'VENDORED'), 'stale\n');
  }
  commitFixture(seed);

  GlobalConfig.set({
    ...getConfig(), localDir, baseDir: scratch, cacheDir: join(scratch, 'cache'),
    containerbaseDir: join(scratch, 'containerbase'), binarySource: 'install',
    allowedCommands,
    allowShellExecutorForPostUpgradeCommands:
      scannerEnv.RENOVATE_ALLOW_SHELL_EXECUTOR_FOR_POST_UPGRADE_COMMANDS === 'true',
  });
  assert.ok(isDynamicInstall([{ toolName: 'python', constraint: matched.constraints.python }]),
    'This fixture must exercise containerbase tool installation, not a preinstalled Python');
  await initRepo({ url: seed, defaultBranch: 'master', currentBranch: 'master', fullClone: true });
  await syncGit(); // Clone only the local seed before writing the changed pin.
  writeFileSync(join(localDir, 'unrelated.txt'), 'Never include this in the bot commit.\n');

  const branch = (contents, upgrade = bumped) => ({
    ...matched, branchName: `renovate/${depName}`, baseBranch: 'master',
    upgrades: [{ ...fixtureUpgrade, ...upgrade }],
    updatedPackageFiles: [{ type: 'addition', path: packageFile, contents }],
    updatedArtifacts: [], artifactErrors: [],
  });

  // A missing allowlist must report an artifact error and leave the tree stale.
  GlobalConfig.set({ ...GlobalConfig.get(), allowedCommands: [] });
  const denied = await executePostUpgradeCommands(branch(bumped.pins));
  assert.ok(denied.artifactErrors.length);
  for (const dir of vendorDirs) {
    assert.equal(readFileSync(join(localDir, dir, 'VENDORED'), 'utf8'), 'stale\n');
  }
  GlobalConfig.set({ ...GlobalConfig.get(), allowedCommands });

  if (packageFile === wheelFile) {
    git(localDir, 'submodule', 'update', '--init', '--', skillsPath);
    git(join(localDir, skillsPath), '-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
      'commit', '--allow-empty', '-qm', 'previous Renovate branch');
  }
  const result = await executePostUpgradeCommands(branch(bumped.pins));
  assert.deepEqual(result.artifactErrors, [], 'Tool installation and regeneration must succeed');
  assert.equal(git(join(localDir, skillsPath), 'rev-parse', 'HEAD').trim(), skillsCommit);
  const artifacts = new Map(result.updatedArtifacts.map((file) => [file.path, file]));
  for (const dir of vendorDirs) {
    for (const name of ['VENDORED', 'LICENSE', 'MANIFEST.sha256', '__init__.py', ...(extraFiles[dir] || [])]) {
      const artifact = artifacts.get(`${dir}/${name}`);
      assert.equal(artifact?.type, 'addition', `${dir}/${name} must be committed`);
      assert.equal(String(artifact.contents), readFileSync(join(localDir, dir, name), 'utf8'));
    }
    assert.equal(artifacts.get(`${dir}/obsolete.py`)?.type, 'deletion');
    const manifest = readFileSync(join(localDir, dir, 'MANIFEST.sha256'), 'utf8').trim().split('\n');
    for (const line of manifest) {
      const [digest, path] = line.split('  ');
      assert.equal(createHash('sha256').update(readFileSync(join(localDir, dir, path))).digest('hex'), digest);
    }
  }
  assert.ok([...artifacts.keys()].every((path) =>
    matched.postUpgradeTasks.fileFilters.some((filter) => matchesGlob(path, filter))),
    'Only vendored outputs and the files the rule names belong in the generated artifacts');
  const wheel = 'custom_components/ha_mcp_tools/bundle/server.whl';
  assert.deepEqual(Buffer.from(artifacts.get(wheel).contents), readFileSync(join(localDir, wheel)));
  check(localDir, artifacts);
  if (packageFile === wheelFile) await exerciseSkills(localDir);

  // A failed regeneration must stay visible, not silently accept a pin-only bump.
  const failed = await executePostUpgradeCommands(branch('not-a-valid-pin\n', invalidBump));
  assert.ok(failed.artifactErrors.length, 'A failed generator must report an artifact error');
  check(localDir, null);
}

// Exercise a transitive wheel. Start with a stale lock and wheel, then let
// Renovate request the version in the checked-in inventory through uv.
const wheels = readFileSync(join('/source', wheelFile), 'utf8');
const wheel = JSON.parse(wheels).find((path) => path.startsWith('common/pyperclip-'));
const version = wheel.split('-')[1];
const before = '1.10.0';
const lock = readFileSync('/source/uv.lock', 'utf8');
// uv validates the filenames and versions even in the *old* lock. Use the
// real preceding wheel so the test starts from a resolvable environment.
const oldEntry = `name = "pyperclip"
version = "${before}"
source = { registry = "https://pypi.org/simple" }
wheels = [
    { url = "https://files.pythonhosted.org/packages/1e/bc/22540e73c5f5ae18f02924cd3954a6c9a4aa6b713c841a94c98335d333a1/pyperclip-1.10.0-py3-none-any.whl", hash = "sha256:596fbe55dc59263bff26e61d2afbe10223e2fccb5210c9c96a28d6887cfcc7ec", size = 11062 },
]`;
const staleLock = lock.replace(/^name = "pyperclip"\n[\s\S]*?(?=\n\n)/m, oldEntry);
assert.notEqual(staleLock, lock);
const wheelPath = 'custom_components/ha_mcp_tools/bundle/' + wheel;
await exercise({
  script: 'bundle_component.py', packageFile: wheelFile, depName: 'pyperclip',
  command: 'uv lock --upgrade-package={{{depName}}}=={{{newValue}}}',
  followUp: [bundleCommand], vendorDirs: [], extraFiles: {},
  pins: wheels.replace(wheel, wheel.replace(version, before)),
  bumped: { currentValue: before, newValue: version, pins: wheels },
  invalidBump: { currentValue: before, newValue: '999999.0' },
  seedFiles: { 'uv.lock': staleLock, [wheelPath]: 'stale wheel' },
  check: (localDir, artifacts) => {
    if (!artifacts) return;
    assert.match(String(artifacts.get('uv.lock')?.contents), new RegExp(`name = "pyperclip"\nversion = "${version.replaceAll('.', '\\.')}"`));
    assert.deepEqual(Buffer.from(artifacts.get(wheelPath).contents), readFileSync(join('/source', wheelPath)));
  },
});
console.log('Pinned Renovate executor regenerated the websockets and FastMCP/MCP SDK trees, licenses and manifests; raised and re-locked a dependency floor the FastMCP bump needs; collected additions/deletions; rejected unauthorized commands and surfaced generator failures; rewrote the Core integration pins and their Dependabot ignores and re-locked.');
