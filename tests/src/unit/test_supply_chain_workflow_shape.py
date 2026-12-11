"""Guard supply-chain hardening that cannot be exercised by PR workflows."""

import hashlib
import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any
from zipfile import ZipFile

import pytest
import yaml

from tests.haos_image_build import python_base

_REPO_ROOT = Path(__file__).resolve().parents[3]
_WORKFLOW_DIR = _REPO_ROOT / ".github" / "workflows"


def _workflow(path: Path) -> dict[Any, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _triggers(data: dict[Any, Any]) -> set[str]:
    on_node = data.get(True) or data.get("on") or {}
    if isinstance(on_node, str):
        return {on_node}
    if isinstance(on_node, list):
        return set(on_node)
    return set(on_node)


def _assert_checkout_credentials_are_not_persisted(
    path: Path, repo_root: Path, visited: set[Path] | None = None
) -> int:
    path = path.resolve()
    visited = visited or set()
    if path in visited:
        return 0
    visited.add(path)

    data = _workflow(path)
    checked = 0
    for job in data["jobs"].values():
        for step in job.get("steps", []):
            if "actions/checkout" not in str(step.get("uses", "")):
                continue
            checked += 1
            persist_credentials = (step.get("with") or {}).get("persist-credentials")
            assert persist_credentials is False or persist_credentials == "false", (
                f"{path.relative_to(repo_root)} persists checkout credentials in a "
                "pull_request workflow"
            )

        uses = job.get("uses")
        if isinstance(uses, str) and uses.startswith("./.github/workflows/"):
            called_path = repo_root / uses.removeprefix("./")
            checked += _assert_checkout_credentials_are_not_persisted(
                called_path, repo_root, visited
            )

    return checked


def test_pr_workflows_do_not_persist_checkout_credentials() -> None:
    checked_workflows = 0
    checked_checkouts = 0
    workflow_paths = sorted(
        path for path in _WORKFLOW_DIR.iterdir() if path.suffix in {".yml", ".yaml"}
    )
    for path in workflow_paths:
        data = _workflow(path)
        if "pull_request" not in _triggers(data):
            continue

        checked_workflows += 1
        checked_checkouts += _assert_checkout_credentials_are_not_persisted(
            path, _REPO_ROOT
        )

    assert checked_workflows, "trigger derivation matched no pull_request workflow"
    assert checked_checkouts, "pull_request workflows contained no checkout steps"


def test_pr_checkout_guard_follows_reusable_workflows(tmp_path: Path) -> None:
    workflow_dir = tmp_path / ".github" / "workflows"
    workflow_dir.mkdir(parents=True)
    caller = workflow_dir / "caller.yml"
    caller.write_text(
        "jobs:\n  delegated:\n    uses: ./.github/workflows/reusable.yaml\n",
        encoding="utf-8",
    )
    reusable = workflow_dir / "reusable.yaml"
    reusable.write_text(
        "jobs:\n  build:\n    steps:\n      - uses: actions/checkout@v4\n"
        '        with:\n          persist-credentials: "false"\n',
        encoding="utf-8",
    )
    assert _assert_checkout_credentials_are_not_persisted(caller, tmp_path) == 1

    reusable.write_text(
        "jobs:\n  build:\n    steps:\n      - uses: actions/checkout@v4\n",
        encoding="utf-8",
    )
    with pytest.raises(AssertionError, match=r"reusable\.yaml persists"):
        _assert_checkout_credentials_are_not_persisted(caller, tmp_path)


def test_renovate_token_can_read_vulnerability_alerts() -> None:
    steps = _workflow(_WORKFLOW_DIR / "renovate.yml")["jobs"]["renovate"]["steps"]
    token_step = next(
        step
        for step in steps
        if "actions/create-github-app-token" in str(step.get("uses", ""))
    )

    token_inputs = token_step["with"]
    assert token_inputs.get("client-id") == "${{ secrets.RENOVATE_APP_ID }}"
    assert "app-id" not in token_inputs
    assert token_inputs.get("permission-vulnerability-alerts") == "read", (
        "the Renovate token lists permission-* inputs and so drops every "
        "permission it does not name; without vulnerability_alerts read the "
        "vulnerabilityAlerts carve-out in renovate.json cannot fire"
    )


def test_renovate_engine_uses_a_full_version_pin() -> None:
    steps = _workflow(_WORKFLOW_DIR / "renovate.yml")["jobs"]["renovate"]["steps"]
    renovate_step = next(
        step
        for step in steps
        if "renovatebot/github-action" in str(step.get("uses", ""))
    )

    version = str((renovate_step.get("with") or {}).get("renovate-version", ""))
    assert re.fullmatch(r"\d+\.\d+\.\d+", version), (
        "the action version and Renovate engine version are separate pins; a "
        "major-only engine tag changes behavior without a workflow diff"
    )

    config = json.loads((_REPO_ROOT / "renovate.json").read_text(encoding="utf-8"))
    engine_manager = next(
        manager
        for manager in config["customManagers"]
        if manager.get("depNameTemplate") == "renovatebot/renovate"
    )
    assert engine_manager.get("datasourceTemplate") == "github-releases", (
        "the engine self-update must use a datasource with release timestamps so "
        "the global age gate can eventually release it"
    )


def test_renovate_age_gate_does_not_freeze_timestamp_less_updates() -> None:
    config = json.loads((_REPO_ROOT / "renovate.json").read_text(encoding="utf-8"))

    assert config.get("minimumReleaseAge") == "7 days", (
        "the release-age gate from #2196 is part of the supply-chain contract"
    )
    assert config.get("minimumReleaseAgeBehaviour") == "timestamp-optional", (
        "timestamp-required permanently freezes updates from registries that do "
        "not publish release timestamps"
    )
    required_rules = [
        rule
        for rule in config["packageRules"]
        if rule.get("minimumReleaseAgeBehaviour") == "timestamp-required"
    ]
    assert not required_rules, (
        "package-level timestamp requirements can recreate the permanent freeze "
        "fixed by #2200"
    )


def test_renovate_log_levels_make_failures_actionable_without_warning_noise() -> None:
    config = json.loads((_REPO_ROOT / "renovate.json").read_text(encoding="utf-8"))
    remaps = config.get("logLevelRemap", [])

    host_error_levels = [
        remap.get("newLogLevel")
        for remap in remaps
        if "External host error causing abort - skipping"
        in str(remap.get("matchMessage", ""))
    ]
    assert host_error_levels == ["error"], (
        "an aborted repository scan must fail the workflow instead of finishing green"
    )

    git_error_levels = [
        remap.get("newLogLevel")
        for remap in remaps
        if remap.get("matchMessage") == "Git error - aborting"
    ]
    assert git_error_levels == ["error"], (
        "a Git 5xx abort also returns external-host-error and must fail the workflow"
    )

    timestamp_warning_levels = [
        remap.get("newLogLevel")
        for remap in remaps
        if "minimumReleaseAgeBehaviour=timestamp-optional"
        in str(remap.get("matchMessage", ""))
    ]
    assert timestamp_warning_levels == ["info"], (
        "the expected warning for timestamp-less sources should not pollute the "
        "dependency dashboard"
    )


def _tracked_dockerfiles() -> set[Path]:
    """Every Dockerfile Renovate can see, which is exactly the tracked ones.

    Enumerated through Git rather than walking the filesystem. This project's
    workflow tells contributors to keep worktrees under `worktree/` (AGENTS.md)
    and agents place theirs under `.claude/worktrees/`, so a walk finds whole
    nested copies of the repository and the assertion below fails on any
    machine following those instructions.

    Excluding those by directory NAME is the wrong instrument: `.claude` also
    holds the tracked `.claude/skills/` tree, so a Dockerfile added there later
    would be invisible to this guard while Renovate still applied its rules to
    it. Tracked-ness is the property that actually matters, so ask Git for it.

    Raises rather than degrading if Git cannot answer: silently scanning
    nothing would let this guard pass while asserting about an empty set.
    """
    listing = subprocess.run(
        [
            "git",
            # The unit-test job runs inside a container with the workspace
            # bind-mounted from the host, so the checkout is owned by a
            # different uid than the process and Git's dubious-ownership
            # check refuses to read the index at all. Scoped to this one
            # invocation; no Git config is written anywhere.
            "-c",
            "safe.directory=*",
            "-C",
            str(_REPO_ROOT),
            "ls-files",
            "-z",
            "Dockerfile",
            "*/Dockerfile",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    # Carry Git's own stderr into the failure. ``check=True`` would raise
    # ``CalledProcessError`` naming only the exit status, which says nothing
    # about why Git refused.
    assert listing.returncode == 0, (
        "cannot enumerate tracked Dockerfiles, so this guard cannot run: "
        f"git exited {listing.returncode}: {listing.stderr.strip()}"
    )
    return {_REPO_ROOT / rel for rel in listing.stdout.split("\0") if rel}


_PYTHON_IMAGE_MIRROR = "public.ecr.aws/docker/library/python"


def test_python_runtime_automation_is_digest_only() -> None:
    config = json.loads((_REPO_ROOT / "renovate.json").read_text(encoding="utf-8"))
    package_rules = config["packageRules"]
    python_rules = [
        rule
        for rule in package_rules
        if "dockerfile" in rule.get("matchManagers", [])
        and "python" in rule.get("matchPackageNames", [])
    ]
    # The runtime is pulled from the ECR Public mirror of the Docker Hub
    # official image (same digests, no anonymous rate limit); Renovate tracks
    # it under that name.
    assert all(
        _PYTHON_IMAGE_MIRROR in rule["matchPackageNames"] for rule in python_rules
    )

    version_rule = next(
        rule
        for rule in python_rules
        if rule.get("allowedVersions") == "/^3\\.14-slim$/"
    )
    assert "matchFileNames" not in version_rule, (
        "every Python Dockerfile must inherit the coordinated 3.14-slim baseline"
    )

    proxy_rule = next(rule for rule in python_rules if rule.get("enabled") is False)
    assert proxy_rule.get("matchFileNames") == [
        "homeassistant-addon-webhook-proxy/Dockerfile"
    ], "the stable webhook-proxy image changes only through the promotion workflow"
    # The dev proxy's version guard fails any change to the app without a
    # version bump, so its base updates must carry one.
    dev_proxy_rule = next(
        rule
        for rule in python_rules
        if rule.get("matchFileNames")
        == ["homeassistant-addon-webhook-proxy-dev/Dockerfile"]
    )
    assert dev_proxy_rule.get("enabled", True)

    # The runtime stage takes the PYTHON_BASE build arg, whose default is the
    # pin (CI may point it at Docker Hub); a bare FROM is the pre-arg form.
    def _uses_python_runtime(text: str) -> bool:
        return (
            f"ARG PYTHON_BASE={_PYTHON_IMAGE_MIRROR}:" in text
            and "FROM ${PYTHON_BASE}" in text
        ) or (f"FROM {_PYTHON_IMAGE_MIRROR}:" in text or "FROM python:" in text)

    python_dockerfiles = {
        path.relative_to(_REPO_ROOT).as_posix()
        for path in _tracked_dockerfiles()
        if _uses_python_runtime(path.read_text(encoding="utf-8"))
    }
    assert python_dockerfiles - set(proxy_rule["matchFileNames"]) == {
        "Dockerfile",
        "homeassistant-addon/Dockerfile",
        "homeassistant-addon-dev/Dockerfile",
        "homeassistant-addon-webhook-proxy-dev/Dockerfile",
        "tests/haos_image_build/screenshot_engine_mock/Dockerfile",
    }
    assert not any("matchUpdateTypes" in rule for rule in python_rules), (
        "a pre-lookup enabled=false rule cannot be overridden later for digest updates"
    )
    assert "asdf" not in config.get("enabledManagers", [])
    assert not any("asdf" in rule.get("matchManagers", []) for rule in package_rules), (
        "Python minor-version changes span independent runtime contracts and must "
        "not be rewritten by the old dead asdf task"
    )
    assert [rule for rule in python_rules if "postUpgradeTasks" in rule] == [
        dev_proxy_rule
    ]


def test_debian_security_refresh_reruns_for_every_build_version() -> None:
    """A published image must not ship the base image's stale Debian packages.

    The base image lags Debian security fixes until upstream rebuilds it
    (#3333), so each image CI publishes upgrades its packages at build time.
    The layer cache keys a RUN on the build args declared before it, so the
    upgrade misses the cache only when BUILD_VERSION, which every publish
    sets, is declared ahead of it. Supervisor builds the webhook proxy apps on
    each install, where an upgrade would give one version different packages
    per install, so they take Debian's fixes through Renovate's digest updates.
    """
    upgrading = set()
    for path in _tracked_dockerfiles():
        text = path.read_text(encoding="utf-8")
        *_, runtime_from = re.finditer(r"^FROM ", text, re.MULTILINE)
        runtime = text[runtime_from.start() :]
        if "apt-get upgrade" not in runtime:
            continue
        upgrading.add(path.relative_to(_REPO_ROOT).as_posix())
        before = runtime[: runtime.index("apt-get upgrade")]
        assert re.search(r"^ARG BUILD_VERSION\b", before, re.MULTILINE), path
        # Without it an unreachable mirror is only a warning, and the image
        # builds with the base image's stale packages.
        assert "apt-get update --error-on=any" in before, path
    assert upgrading >= {
        "Dockerfile",
        "homeassistant-addon/Dockerfile",
        "homeassistant-addon-dev/Dockerfile",
    }
    assert upgrading.isdisjoint(
        {
            "homeassistant-addon-webhook-proxy/Dockerfile",
            "homeassistant-addon-webhook-proxy-dev/Dockerfile",
        }
    )


_FAKE_GH = """#!{python}
import json, os, sys
from pathlib import Path

state = Path(os.environ["FAKE_GH"])
if sys.argv[1] == "auth":
    raise SystemExit(0)
path = sys.argv[2].removeprefix("repos/o/r/")
if path.endswith("/zip"):
    sys.stdout.buffer.write((state / "artifact.zip").read_bytes())
else:
    print(json.dumps(json.loads((state / "api.json").read_text())[path]))
"""


@pytest.mark.skipif(sys.platform == "win32", reason="The publisher runs on Linux")
@pytest.mark.parametrize(
    ("defect", "outcome"),
    [
        (None, "Published refs/heads/marketplace/pr-7"),
        ("other_workflow", "Unexpected build provenance"),
        ("head_moved", "superseded"),
        ("digest", "Artifact digest mismatch"),
        ("symlink", "ordinary files"),
        ("extra_member", "Unexpected archive members"),
        ("missing_wheel", "Unexpected archive members"),
        ("wheel_outside_the_bundle", "Unexpected wheel inventory"),
    ],
)
def test_preview_publisher_writes_only_a_verified_build(
    tmp_path: Path, defect: str | None, outcome: str
) -> None:
    """Run the publisher's own script against a local repository and a fake ``gh``."""
    publisher = _workflow(_WORKFLOW_DIR / "publish-marketplace-bundle.yml")
    script = publisher["jobs"]["preview"]["steps"][0]["run"]
    origin, work, state = (tmp_path / name for name in ("origin.git", "work", "gh"))
    component = "custom_components/ha_mcp_tools"
    env = {
        "PATH": f"{state}{os.pathsep}{os.environ['PATH']}",
        "HOME": str(tmp_path),
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_COUNT": "1",
        "GIT_CONFIG_KEY_0": f"url.{origin}.insteadOf",
        "GIT_CONFIG_VALUE_0": "https://github.com/o/r.git",
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@example.invalid",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@example.invalid",
        "FAKE_GH": str(state),
        "GITHUB_REPOSITORY": "o/r",
        "PR_NUMBER": "7",
        "RUN_ID": "1",
    }

    def git(*args: str, cwd: Path = tmp_path, data: bytes | None = None) -> str:
        done = subprocess.run(
            ["git", *args],
            cwd=cwd,
            env=env,
            input=data,
            check=True,
            capture_output=True,
        )
        return done.stdout.decode().strip()

    git("init", "--bare", "-q", str(origin))
    git("init", "-q", str(work))
    wheels = [
        "common/dep-1.0-py3-none-any.whl",
        "cp314-musl-x86_64/native-1.0-cp314-cp314-musllinux_1_2_x86_64.whl",
    ]
    listed = ["../../evil.whl"] if defect == "wheel_outside_the_bundle" else wheels
    (work / component / "bundle").mkdir(parents=True)
    (work / component / "manifest.json").write_text("{}")
    (work / component / "bundle/wheels.json").write_text(json.dumps(listed))
    release = {"zip_release": True, "filename": "x.zip", "hide_default_branch": True}
    (work / "hacs.json").write_text(json.dumps({"name": "n", **release}))
    git("add", ".", cwd=work)
    if defect == "symlink":
        target = git("hash-object", "-w", "--stdin", cwd=work, data=b"/etc/passwd")
        entry = f"120000,{target},{component}/link"
        git("update-index", "--add", "--cacheinfo", entry, cwd=work)
    git("commit", "-qm", "head", cwd=work)
    sha = git("rev-parse", "HEAD", cwd=work)
    git("push", "-q", str(origin), "HEAD:refs/pull/7/head", cwd=work)

    state.mkdir()
    gh = state / "gh"
    gh.write_text(_FAKE_GH.format(python=sys.executable))
    gh.chmod(0o755)
    members = ["server.whl", "private-imports.zip", *listed]
    if defect == "missing_wheel":
        members.pop()
    with ZipFile(state / "artifact.zip", "w") as archive:
        for name in [*members, *(["run.sh"] if defect == "extra_member" else [])]:
            archive.writestr(name, name)
    payload = (state / "artifact.zip").read_bytes()
    workflow = (
        "pr.yml"
        if defect == "other_workflow"
        else "embedded-component-compatibility.yml"
    )
    api = {
        "actions/runs/1": {
            "path": f".github/workflows/{workflow}",
            "event": "pull_request",
            "conclusion": "success",
            "repository": {"full_name": "o/r"},
            "head_sha": sha,
            "head_branch": "feature",
            "head_repository": {"id": 2},
            "run_attempt": 1,
        },
        "pulls/7": {
            "state": "open",
            "base": {"repo": {"full_name": "o/r"}},
            "head": {
                "sha": "f" * 40 if defect == "head_moved" else sha,
                "ref": "feature",
                "repo": {"id": 2},
            },
        },
        "actions/runs/1/artifacts?name=marketplace-preview-1": {
            "artifacts": [
                {
                    "name": "marketplace-preview-1",
                    "expired": False,
                    "id": 5,
                    "size_in_bytes": len(payload),
                    "digest": "sha256:"
                    + (
                        "0" * 64
                        if defect == "digest"
                        else hashlib.sha256(payload).hexdigest()
                    ),
                }
            ]
        },
    }
    (state / "api.json").write_text(json.dumps(api))

    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert outcome in result.stdout + result.stderr
    preview = "refs/heads/marketplace/pr-7"
    if defect is None:
        assert result.returncode == 0, result.stderr
        assert git("rev-parse", f"{preview}^", cwd=origin) == sha
        assert git(
            "ls-tree", "-r", "--name-only", preview, cwd=origin
        ).splitlines() == [
            f"{component}/bundle/common/dep-1.0-py3-none-any.whl",
            f"{component}/bundle/cp314-musl-x86_64/native-1.0-cp314-cp314-musllinux_1_2_x86_64.whl",
            f"{component}/bundle/private-imports.zip",
            f"{component}/bundle/server.whl",
            f"{component}/bundle/wheels.json",
            f"{component}/manifest.json",
            "hacs.json",
        ]
        # A branch is installed from its tree, never from a release's ZIP.
        assert json.loads(git("show", f"{preview}:hacs.json", cwd=origin)) == {
            "name": "n"
        }
    else:
        assert not git("ls-remote", str(origin), preview)
        # A superseded build is not an error; every other refusal fails the job.
        assert (result.returncode == 0) == (defect == "head_moved")


def test_marketplace_preview_build_and_write_have_separate_credentials() -> None:
    build = _workflow(_WORKFLOW_DIR / "embedded-component-compatibility.yml")
    assert "pull_request" in _triggers(build)
    assert "pull_request_target" not in _triggers(build)
    assert build["permissions"] == {"contents": "read"}
    preview = build["jobs"]["preview"]
    assert "permissions" not in preview
    assert "secrets." not in str(preview)
    checkout = preview["steps"][0]["with"]
    assert checkout["persist-credentials"] is False
    assert checkout["ref"] == "${{ github.event.pull_request.head.sha }}"

    publisher = _workflow(_WORKFLOW_DIR / "publish-marketplace-bundle.yml")
    assert publisher[True]["workflow_run"]["workflows"] == [build["name"]]
    trusted = publisher["jobs"]["preview"]
    assert trusted["permissions"]["contents"] == "write"
    assert "matrix.number" in trusted["concurrency"]["group"]
    assert all("uses" not in step for step in trusted["steps"])
    script = trusted["steps"][0]["run"]
    assert 'git("init", "--bare"' in script
    assert 'git("checkout"' not in script
    assert 'artifact["digest"]' in script

    # Nothing built is committed to master: a release ships it in its ZIP.
    assert set(publisher["jobs"]) == {"identify", "preview", "sweep"}
    assert "secrets." not in str(publisher)
    uploaded = preview["steps"][-1]["with"]["path"].split()
    assert uploaded == [
        f"custom_components/ha_mcp_tools/bundle/{name}"
        for name in ("server.whl", "private-imports.zip", "*/*.whl")
    ]
    # GitHub restricts pull_request_target on public repositories by default.
    assert "pull_request_target" not in _triggers(publisher)
    sweep = publisher["jobs"]["sweep"]
    assert all("uses" not in step for step in sweep["steps"])
    assert '"$state" = closed' in sweep["steps"][0]["run"]


def test_dev_release_tag_cleanup_uses_authenticated_github_api() -> None:
    jobs = _workflow(_WORKFLOW_DIR / "publish-dev.yml")["jobs"]
    create_run = next(
        step["run"]
        for step in jobs["create-prerelease"]["steps"]
        if step.get("name") == "Create pre-release"
    )
    cleanup_run = next(
        step["run"]
        for step in jobs["cleanup-old-prereleases"]["steps"]
        if step.get("name") == "Delete old dev releases (keep last 5)"
    )

    assert (
        'gh api -X DELETE "repos/${GITHUB_REPOSITORY}/git/refs/tags/$TAG"' in create_run
    )
    assert (
        'gh api -X DELETE "repos/${GITHUB_REPOSITORY}/git/refs/tags/$tag"'
        in cleanup_run
    )
    assert "git push origin --delete" not in create_run + cleanup_run


def test_the_dev_release_tags_the_component_stamped_for_its_build() -> None:
    # The Marketplace installs a pre-release from the commit its tag names (#2763), so that
    # commit must pin the ha-mcp-dev build the release installs, not master's
    # stable pin.
    job = _workflow(_WORKFLOW_DIR / "publish-dev.yml")["jobs"]["create-prerelease"]
    steps = job["steps"]
    names = [step.get("name") for step in steps]
    # Publish prereleases for master builds.
    assert "publish-pypi-dev" in job["needs"]
    assert job["if"] == "github.ref == 'refs/heads/master'"
    stamp = steps[names.index("Stamp the component for this build")]["run"]
    create = steps[names.index("Create pre-release")]["run"]

    assert names.index("Stamp the component for this build") < names.index(
        "Create pre-release"
    )
    assert "stamp_component_version.py" in stamp
    assert "--dist ha-mcp-dev" in stamp
    assert 'git tag -f "$TAG" HEAD' in create
    assert "git push --quiet --force" in create
    assert "--verify-tag" in create
    # The Marketplace installs the release's ZIP: it is built after the stamp and
    # goes up with the release, under the name hacs.json gives it.
    asset = json.loads((_REPO_ROOT / "hacs.json").read_text(encoding="utf-8"))[
        "filename"
    ]
    built = _workflow(_WORKFLOW_DIR / "publish-dev.yml")["jobs"]["prepare"]["steps"]
    build = next(
        s["run"] for s in built if "stamp_component_version.py" in s.get("run", "")
    )
    assert build.index("stamp_component_version.py") < build.index(asset)
    assert asset in create[create.index("gh release create") :]


def test_every_release_ships_the_zip_its_hacs_manifest_names(monkeypatch) -> None:
    manifest = json.loads((_REPO_ROOT / "hacs.json").read_text(encoding="utf-8"))
    assert manifest["zip_release"] is True and manifest["hide_default_branch"] is True
    asset = manifest["filename"]

    # Git ignores everything the bundle build writes, so none of it is committed.
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "safe.directory")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", str(_REPO_ROOT))
    bundle = "custom_components/ha_mcp_tools/bundle"
    wheels = json.loads((_REPO_ROOT / bundle / "wheels.json").read_text())
    built = [asset, f"{bundle}/server.whl", f"{bundle}/private-imports.zip"]
    built += [f"{bundle}/{wheel}" for wheel in wheels]
    ignored = subprocess.run(
        ["git", "check-ignore", "--no-index", *built],
        cwd=_REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    ).stdout.split()
    assert sorted(ignored) == sorted(built)

    # An immutable release takes no asset once published: the stable job builds
    # the ZIP hacs.json names and attaches it to the draft.
    stable = _workflow(_WORKFLOW_DIR / "semver-release.yml")["jobs"]["semantic-release"]
    position = {
        "draft": next(
            i for i, s in enumerate(stable["steps"]) if "--draft" in s.get("run", "")
        ),
        "publish": next(
            i
            for i, s in enumerate(stable["steps"])
            if "--draft=false" in s.get("run", "")
        ),
    }
    assert asset in stable["steps"][position["draft"]]["run"]
    assert position["draft"] < position["publish"]
    project = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    command = project["tool"]["semantic_release"]["build_command"]
    assert asset in command
    assert not re.search(r"git add[^\n]*bundle/", command)

    # The mirror's release takes the asset's name from its own hacs.json and has
    # the file before it creates the release.
    mirror = _workflow(
        _REPO_ROOT / ".github/integration-mirror-workflows/release-on-tag.yml"
    )
    create = next(
        s["run"]
        for s in mirror["jobs"]["release"]["steps"]
        if "gh release create" in s.get("run", "")
    )
    assert ".zip_release" in create and ".filename" in create
    assert create.index("gh release download") < create.index("gh release create")

    # The nightly lanes boot what git does not hold: the checkout's bundle is
    # built whatever started the run, and a release is installed from the ZIP
    # its hacs.json names.
    lanes = _workflow(_WORKFLOW_DIR / "embedded-component-compatibility.yml")
    steps = lanes["jobs"]["install"]["steps"]
    build = next(s for s in steps if "bundle_component.py" in s.get("run", ""))
    assert "github." not in build["if"]
    unpack = next(s for s in steps if "released/hacs.json" in s.get("run", ""))
    assert ".zip_release" in unpack["run"] and ".filename" in unpack["run"]


def test_renovate_can_write_the_status_check_it_publishes() -> None:
    """Renovate must not abort its whole run right after writing a branch.

    ``minimumReleaseAge`` makes Renovate publish a stability status check on
    every branch it writes. GitHub answers a commit-status call from a token
    without that permission with 404, not 403, and Renovate reads 404 there as
    the repository having changed underneath it and aborts the ENTIRE run,
    before opening the PR, before updating the dependency dashboard, and
    before processing any other dependency. That is silent: the abort logs
    below error level, so the workflow still reports success.

    This pins the workflow half only. The app installation must grant
    ``statuses`` as well, which no test here can see: an installation token
    can only narrow the permissions the installation already holds.
    """
    steps = _workflow(_WORKFLOW_DIR / "renovate.yml")["jobs"]["renovate"]["steps"]
    token_step = next(
        step for step in steps if "create-github-app-token" in str(step.get("uses", ""))
    )
    assert token_step["with"].get("permission-statuses") == "write", (
        "Renovate needs commit-status write, and a token listing any "
        "permission-* input drops every permission it does not name"
    )


def test_a_renovate_abort_fails_the_workflow() -> None:
    """A run that dies mid-way must not report success.

    Renovate exits non-zero only when some record is logged at error level or
    above, so a fatal abort logged at info leaves the workflow green. This one
    hid two weeks of dead runs.
    """
    config = json.loads((_REPO_ROOT / "renovate.json").read_text(encoding="utf-8"))
    promoted = {
        remap["matchMessage"]
        for remap in config["logLevelRemap"]
        if remap["newLogLevel"] == "error"
    }
    assert "Repository has changed during renovation - aborting" in promoted, (
        "this abort ends the whole repository run, so it cannot stay at info"
    )


_PYTHON_BASE_FALLBACK = ".github/actions/docker-build-python-base-fallback"


def test_buildx_image_builds_fall_back_from_the_mirror_for_the_python_base() -> None:
    """Every buildx image build goes through the fallback action, which builds
    from the GHCR mirror of the pinned base and repeats from ECR Public, then
    Docker Hub, when a build fails; the buildx docker-container builder pulls
    on its own, so a host pull would not reach it."""
    direct: list[str] = []
    through_action: list[str] = []
    for path in sorted(_WORKFLOW_DIR.glob("*.yml")):
        for job in _workflow(path)["jobs"].values():
            for step in job.get("steps", []):
                uses = step.get("uses", "")
                if uses.startswith("docker/build-push-action@"):
                    direct.append(f"{path.name}: {step.get('name')}")
                if uses == f"./{_PYTHON_BASE_FALLBACK}":
                    through_action.append(f"{path.name}: {step.get('name')}")
    assert direct == [], f"buildx builds must use {_PYTHON_BASE_FALLBACK}: {direct}"
    assert through_action, "no workflow uses the fallback action"

    action = yaml.safe_load(
        (_REPO_ROOT / _PYTHON_BASE_FALLBACK / "action.yml").read_text(encoding="utf-8")
    )
    builds = [
        step
        for step in action["runs"]["steps"]
        if step.get("uses", "").startswith("docker/build-push-action@")
    ]
    assert len(builds) == 3
    mirror, ecr, dockerhub = builds
    assert mirror["id"] == "mirror" and mirror["continue-on-error"] is True
    assert "if" not in mirror
    assert ecr["id"] == "ecr" and ecr["continue-on-error"] is True
    assert ecr["if"] == "steps.mirror.outcome == 'failure'"
    assert dockerhub["if"] == "steps.ecr.outcome == 'failure'"
    assert mirror["uses"] == ecr["uses"] == dockerhub["uses"]

    def passthrough(step: dict) -> dict:
        return {k: v for k, v in step["with"].items() if k != "build-args"}

    assert passthrough(mirror) == passthrough(ecr) == passthrough(dockerhub)
    # The ECR attempt builds from the Dockerfile's own pin.
    assert ecr["with"]["build-args"] == "${{ inputs.build-args }}"
    for step, output in ((mirror, "mirror"), (dockerhub, "dockerhub")):
        assert "${{ inputs.build-args }}" in step["with"]["build-args"]
        assert (
            step["with"]["build-args"]
            .rstrip()
            .endswith(f"PYTHON_BASE=${{{{ steps.base.outputs.{output} }}}}")
        )


def test_every_python_base_consumer_pulls_the_mirror_the_workflow_fills() -> None:
    """A consumer naming another repository would never find a digest and
    silently fall back to the rate-limited registries on every run."""
    sources = {
        "mirror workflow": ".github/workflows/mirror-python-base.yml",
        "pr.yml pull step": ".github/workflows/pr.yml",
        "buildx fallback action": f"{_PYTHON_BASE_FALLBACK}/action.yml",
    }
    named = {
        label: set(
            re.findall(
                r"ghcr\.io/homeassistant-ai/ha-mcp-python[\w-]*(?:/[\w.-]+)*",
                (_REPO_ROOT / rel).read_text(encoding="utf-8"),
            )
        )
        for label, rel in sources.items()
    }
    named["HAOS bake"] = {python_base.MIRROR_PYTHON}
    assert all(names == named["mirror workflow"] for names in named.values()), named
    assert len(named["mirror workflow"]) == 1
