"""Run hourly-tick.yml's own steps with ``gh`` and the clock replaced.

The workflow runs only from ``master``, so a pull request cannot run it.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Any

import pytest
import yaml

_WORKFLOW_DIR = Path(__file__).resolve().parents[4] / ".github" / "workflows"

# ``gh workflow run`` records its arguments, and fails for the workflow named
# in FAILS. ``gh api`` answers from reply.json as GitHub would: only the runs
# created since the requested moment.
_STUB = r"""
gh() {
  if [ "$1" = workflow ]; then
    echo "${*:3}" >> started
    [ "$3" != "$FAILS" ]
    return
  fi
  local since="" query=""
  while [ $# -gt 0 ]; do
    case "$1" in
      created=*) since=${1#created=>=} ;;
      --jq) query=$2 ;;
    esac
    shift
  done
  jq --arg since "$since" \
    'if .workflow_runs then .workflow_runs |= map(select(.created_at >= $since)) else . end' \
    reply.json | jq -r "$query"
}
date() {
  if [ "$*" = "-u +%FT%TZ" ]; then echo "$NOW"; else command date "$@"; fi
}
"""


def _workflow(name: str) -> dict[Any, Any]:
    loaded: dict[Any, Any] = yaml.safe_load(
        (_WORKFLOW_DIR / name).read_text(encoding="utf-8")
    )
    return loaded


def _step(step_id: str) -> dict[str, Any]:
    steps = _workflow("hourly-tick.yml")["jobs"]["tick"]["steps"]
    (step,) = (step for step in steps if step.get("id") == step_id)
    return step


def _run(
    tmp_path: Path, step_id: str, reply: dict[str, Any], **env: str
) -> tuple[int, list[str], str]:
    """Run a step; return its exit code, the workflows it started, its outputs."""
    (tmp_path / "reply.json").write_text(json.dumps(reply), encoding="utf-8")
    for name in ("started", "output"):
        (tmp_path / name).touch()
    result = subprocess.run(
        ["bash", "-e", "-c", _STUB + _step(step_id)["run"]],
        cwd=tmp_path,
        env={
            **os.environ,
            "GH_REPO": "owner/repo",
            "GITHUB_OUTPUT": "output",
            "FAILS": "",
            **env,
        },
        check=False,
    )
    started = (tmp_path / "started").read_text(encoding="utf-8").splitlines()
    return result.returncode, started, (tmp_path / "output").read_text(encoding="utf-8")


def _release_run(created: str, event: str, conclusion: str | None) -> dict[str, Any]:
    return {"created_at": created, "event": event, "conclusion": conclusion}


@pytest.mark.parametrize(
    ("now", "runs", "due"),
    [
        # The last release answers the 15th; the 1st is not due before 10:00.
        ("2027-02-01T09:59:59Z", [("2027-01-15T10:20:00Z", "success")], False),
        ("2027-02-01T10:00:00Z", [("2027-01-15T10:20:00Z", "success")], True),
        ("2027-02-14T23:00:00Z", [("2027-02-01T10:20:00Z", "success")], False),
        ("2027-02-15T10:30:00Z", [("2027-02-01T10:20:00Z", "success")], True),
        # A chain that was down on the 15th catches up in the next year.
        ("2027-01-01T03:00:00Z", [("2026-12-01T10:20:00Z", "success")], True),
        ("2027-02-01T11:30:00Z", [("2027-02-01T10:20:00Z", None)], False),
        ("2027-02-01T11:30:00Z", [("2027-02-01T10:20:00Z", "failure")], True),
        ("2027-02-01T11:30:00Z", [("2027-02-01T10:20:00Z", "cancelled")], False),
    ],
)
def test_each_release_date_gets_one_stable_release(
    tmp_path: Path, now: str, runs: list[tuple[str, str | None]], due: bool
) -> None:
    """A release date must be neither missed nor released twice."""
    reply = {
        "workflow_runs": [
            _release_run(created, "repository_dispatch", conclusion)
            for created, conclusion in runs
        ]
    }

    code, _, output = _run(tmp_path, "stable", reply, NOW=now)

    assert code == 0
    assert output.split() == (["due=true"] if due else [])


def test_a_core_patch_does_not_stand_in_for_the_stable_release(tmp_path: Path) -> None:
    """Every pushed Core pin completes a release run with success, also one
    that released nothing."""
    reply = {"workflow_runs": [_release_run("2027-02-01T10:20:00Z", "push", "success")]}

    _, _, output = _run(tmp_path, "stable", reply, NOW="2027-02-01T11:30:00Z")

    assert output.split() == ["due=true"]


@pytest.mark.parametrize(
    ("rules", "continues"),
    [
        ([{"type": "branch_policy"}, {"type": "wait_timer", "wait_timer": 60}], True),
        # What GitHub creates when the environment is missing.
        ([], False),
    ],
)
def test_a_tick_without_a_wait_timer_does_not_start_the_next_one(
    tmp_path: Path, rules: list[dict[str, Any]], continues: bool
) -> None:
    """Without the timer, the chain would start itself every few seconds."""
    code, started, _ = _run(tmp_path, "next", {"protection_rules": rules})

    assert (code == 0) is continues
    assert started == ["hourly-tick.yml"] * continues


def test_a_workflow_that_cannot_start_does_not_hold_back_the_others(
    tmp_path: Path,
) -> None:
    """One disabled workflow must not stop the rest, nor pass unseen."""
    _, all_started, _ = _run(tmp_path, "hourly", {})
    (tmp_path / "started").unlink()

    code, started, _ = _run(
        tmp_path, "hourly", {}, FAILS=all_started[0].split(maxsplit=1)[0]
    )

    assert code != 0
    assert started == all_started


def test_every_workflow_the_tick_starts_accepts_it(tmp_path: Path) -> None:
    """GitHub refuses a dispatch the workflow does not declare, input included."""
    _, started, _ = _run(tmp_path, "hourly", {})

    assert started
    for command in started:
        name, *arguments = command.split()
        trigger = _workflow(name)[True]["workflow_dispatch"] or {}
        for key, value in re.findall(r"(\w+)=(\w+)", " ".join(arguments)):
            assert value in trigger["inputs"][key]["options"]


def test_the_release_event_reaches_the_release_workflow() -> None:
    """GitHub answers a dispatch nothing listens for with success."""
    (event_type,) = re.findall(r"event_type=(\S+)", _step("release")["run"])
    triggers = _workflow("semver-release.yml")[True]

    assert event_type in triggers["repository_dispatch"]["types"]
    # A cron run hours after the tick's release would release a second time.
    assert "schedule" not in triggers


def test_the_release_is_not_started_with_the_workflow_token() -> None:
    """A run started with it starts nothing when it completes, so the version
    would be tagged but never reach PyPI, Docker or the Marketplace."""
    assert _step("release")["env"]["GH_TOKEN"] == (
        f"${{{{ steps.{_step('app-token')['id']}.outputs.token }}}}"
    )
