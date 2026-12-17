"""Native-contract ratchet: no new handwritten copy of a Home Assistant rule.

#2632 moves the tools onto what Home Assistant serves. ``native_contract_scan``
finds the copies a tool keeps by hand (a Core value compared or listed, a
string-list constant, a refusal the server raises itself, prose written into a
result); ``native_contract_ratchet`` grandfathers the ones already there and
fails a new or edited one. Each test builds a small repository and runs the
script's entry point against it, with Core's vocabularies read from the
installed Core.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest
from homeassistant.config_entries import ConfigEntryState

from ._ratchet_repo import commit, make_ratchet_repo

SCRIPTS = Path(__file__).resolve().parents[4] / "scripts"


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


ratchet = _load("native_contract_ratchet")
TOOL = "src/ha_mcp/tools/tool_under_test.py"
OUTSIDE = "src/ha_mcp/settings_ui/page.py"
# A value Core declares, so the test fails if the scan stops reading Core.
RETRY = ConfigEntryState.SETUP_RETRY.value


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return make_ratchet_repo(tmp_path, ratchet.BASELINE_NAME)


def _write(repo: Path, files: dict[str, str]) -> None:
    for path, text in files.items():
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        (repo / path).write_text(text, encoding="utf-8")
    subprocess.run(["git", "add", *files], cwd=repo, check=True)


def _grandfather(repo: Path, files: dict[str, str]) -> None:
    """Write ``files`` and a baseline listing every finding in them."""
    _write(repo, files)
    sources = {path: text.encode() for path, text in files.items()}
    findings = ratchet.scan.scan(sources)
    _write(repo, {ratchet.BASELINE_NAME: ratchet.baseline_text(findings)})


def _base(repo: Path, files: dict[str, str]) -> str:
    """Commit ``files`` with every finding in them grandfathered; return the
    commit."""
    _grandfather(repo, files)
    commit(repo)
    return (
        subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True
        )
        .stdout.decode()
        .strip()
    )


def _check(repo: Path, base: str, capsys: pytest.CaptureFixture[str]) -> str:
    """Run the pull-request check; return its report, empty when it passed."""
    status = ratchet.main(["--base", base], repo=repo)
    report = capsys.readouterr().err
    assert (status == 0) == (report == ""), report
    return report


def _exceptions(
    repo: Path, exceptions: list[dict[str, str]], routes: list[dict[str, str]]
) -> None:
    import yaml

    _write(
        repo,
        {
            ratchet.EXCEPTIONS_NAME: yaml.safe_dump(
                {"exceptions": exceptions, "frozen_routes": routes}
            )
        },
    )


def test_new_core_value_decision_fails(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A tool that decides on a Core value by hand drifts when Core changes."""
    base = _base(repo, {TOOL: "def f(entry):\n    return 1\n"})
    _write(repo, {TOOL: f"def f(entry):\n    return entry['state'] == {RETRY!r}\n"})

    report = _check(repo, base, capsys)

    assert "ConfigEntryState" in report and TOOL in report


def test_word_that_is_not_a_core_value_of_that_key_passes(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """HA-MCP's own words must not count as Core values."""
    base = _base(repo, {TOOL: "def f(entry):\n    return 1\n"})
    _write(
        repo,
        {
            TOOL: f"def f(entry):\n    return entry['state'] == 'ha_mcp_word' or entry['kind'] == {RETRY!r}\n"
        },
    )

    assert _check(repo, base, capsys) == ""


@pytest.mark.parametrize(
    "source",
    [
        "def f(entry):\n    return entry.disabled_by is None\n",
        "FIELDS = ('name_by_user', 'manufacturer')\n",
        "def f():\n    return {'error': 'No enabled Z-Wave JS config entry found'}\n",
        "def f(result):\n    result['warnings'].append(f'{result} is not loaded')\n",
        "def f():\n    raise create_validation_error('unit is not convertible')\n",
        "def f():\n    raise ToolError(create_error_response(ErrorCode.VALIDATION_FAILED, 'x'))\n",
    ],
    ids=[
        "is-none",
        "string-list",
        "prose-dict",
        "prose-append",
        "refusal",
        "refusal-code",
    ],
)
def test_each_kind_of_copy_is_found(
    repo: Path, capsys: pytest.CaptureFixture[str], source: str
) -> None:
    base = _base(repo, {TOOL: "X = 1\n"})
    _write(repo, {TOOL: source})

    assert "new" in _check(repo, base, capsys)


@pytest.mark.parametrize(
    "source",
    [
        f"def f(kind: Literal[{RETRY!r}, 'not_loaded']) -> None:\n    pass\n",
        "__all__ = ('name_by_user', 'manufacturer')\n",
    ],
    ids=["literal-annotation", "dunder-all"],
)
def test_what_decides_nothing_at_run_time_is_not_a_finding(
    repo: Path, capsys: pytest.CaptureFixture[str], source: str
) -> None:
    """A parameter's Literal type and a module's __all__ hold no rule."""
    base = _base(repo, {TOOL: "X = 1\n"})
    _write(repo, {TOOL: source})

    assert _check(repo, base, capsys) == ""


def test_result_rules_skip_code_outside_the_tools(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The settings page's own messages are not tool results."""
    base = _base(repo, {OUTSIDE: "X = 1\n"})
    _write(repo, {OUTSIDE: "def f():\n    return {'error': 'Bad password'}\n"})

    assert _check(repo, base, capsys) == ""


def test_no_component_route_is_not_scanned(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The routes for installations without the component are frozen."""
    base = _base(repo, {TOOL: "X = 1\n"})
    _write(
        repo,
        {
            TOOL: "@no_component_only\ndef f(entry):\n"
            f"    def inner():\n        return entry['state'] == {RETRY!r}\n"
            "    return {'error': 'none'}\n"
        },
    )

    assert _check(repo, base, capsys) == ""


def test_grandfathered_copy_cannot_be_edited(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Only removal shrinks the list; an edit is a new copy."""
    base = _base(repo, {TOOL: "def f():\n    return {'error': 'Old text'}\n"})
    _write(repo, {TOOL: "def f():\n    return {'error': 'New text'}\n"})

    assert "new result-prose `{'error': 'New text'}`" in _check(repo, base, capsys)


GRANDFATHERED = [
    f"def f(entry):\n    return entry['state'] == {RETRY!r}\n",
    "FIELDS = ('name_by_user', 'manufacturer')\n",
    "def f():\n    raise create_validation_error('unit is not convertible')\n",
    "def f():\n    return {'error': 'No enabled Z-Wave JS config entry found'}\n",
]
KINDS = ["core-value", "string-list", "refusal", "result-prose"]


@pytest.mark.parametrize("source", GRANDFATHERED, ids=KINDS)
def test_changed_file_converts_every_copy_listed_for_it(
    repo: Path, capsys: pytest.CaptureFixture[str], source: str
) -> None:
    """A rework that touches the file cannot leave a copy behind (#3428)."""
    base = _base(repo, {TOOL: source})
    _write(repo, {TOOL: source + "\n\nY = 2\n"})

    assert "must go" in _check(repo, base, capsys)


@pytest.mark.parametrize("source", GRANDFATHERED, ids=KINDS)
def test_unchanged_file_keeps_its_listed_copies(
    repo: Path, capsys: pytest.CaptureFixture[str], source: str
) -> None:
    """The list is worked off file by file; CI does not wait for all of it."""
    base = _base(repo, {TOOL: source, OUTSIDE: "X = 1\n"})
    _write(repo, {OUTSIDE: "X = 2\n"})

    assert _check(repo, base, capsys) == ""


def test_removed_copy_cannot_come_back_before_the_sync(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The base can list a copy a merged pull request removed; until the sync
    drops it, the entry must not let the copy back in."""
    base = _base(repo, {TOOL: "def f():\n    return {'error': 'Old text'}\n"})
    _write(repo, {TOOL: "X = 1\n"})
    commit(repo)
    removed = (
        subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, check=True, capture_output=True
        )
        .stdout.decode()
        .strip()
    )
    _write(repo, {TOOL: "def f():\n    return {'error': 'Old text'}\n"})

    assert base != removed
    report = _check(repo, removed, capsys)
    assert "new result-prose `{'error': 'Old text'}`" in report


def test_hand_added_baseline_entry_fails(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base = _base(repo, {TOOL: "X = 1\n"})
    _grandfather(repo, {TOOL: "def f():\n    return {'error': 'Mine'}\n"})

    assert "gained" in _check(repo, base, capsys)


def test_exception_keeps_one_exact_expression(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base = _base(repo, {TOOL: "X = 1\n"})
    _write(
        repo,
        {TOOL: "def f():\n    raise create_validation_error('limit is at least 1')\n"},
    )
    _exceptions(
        repo,
        [
            {
                "path": TOOL,
                "rule": "refusal",
                "symbol": "f",
                "expr": "create_validation_error('limit is at least 1')",
                "reason": "HA-MCP query bound",
            }
        ],
        [],
    )
    assert _check(repo, base, capsys) == ""

    _write(
        repo,
        {TOOL: "def f():\n    raise create_validation_error('limit is at least 2')\n"},
    )
    report = _check(repo, base, capsys)

    assert "new refusal" in report and "any more" in report


def test_frozen_route_names_a_function_and_must_match(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    base = _base(repo, {TOOL: "X = 1\n"})
    _write(repo, {TOOL: "def legacy():\n    return {'error': 'x'}\n"})
    _exceptions(
        repo, [], [{"path": TOOL, "symbol": "legacy", "reason": "no component"}]
    )
    assert _check(repo, base, capsys) == ""

    _exceptions(
        repo, [], [{"path": TOOL, "symbol": "<module>", "reason": "whole file"}]
    )
    assert "never a whole file" in _check(repo, base, capsys)

    _write(repo, {TOOL: "def legacy():\n    return 1\n"})
    _exceptions(
        repo, [], [{"path": TOOL, "symbol": "legacy", "reason": "no component"}]
    )
    assert "no finding any more" in _check(repo, base, capsys)


def test_sync_drops_gone_entries_and_adds_none(repo: Path) -> None:
    _base(repo, {TOOL: "def f():\n    return {'error': 'Old'}\n"})
    _write(repo, {TOOL: "def f():\n    return {'error': 'New'}\n"})

    assert ratchet.main([], repo=repo) == 1
    assert json.loads((repo / ratchet.BASELINE_NAME).read_text("utf-8")) == {}
