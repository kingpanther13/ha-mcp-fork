"""Fail when a change adds or edits a handwritten copy of a Home Assistant rule.

``scripts/native_contract_scan.py`` finds the copies (#2632, "CI enforcement").
Copies that were already there are grandfathered in
``tests/src/unit/native_contract_baseline.json``, grouped by file: that list is
what is left to remove. HA-MCP's own policies that the scan also matches are
in ``tests/src/unit/native_contract_exceptions.yml``, each with a reason.

- A finding on neither list fails. Each is keyed by its file, the definition
  around it and its exact expression, so a grandfathered copy cannot be
  edited, moved or renamed either: it can only be removed.
- A grandfathered finding in a file the pull request changes fails: whoever
  edits the file converts every copy listed in it, so a rework cannot leave one
  behind. A file the pull request does not change keeps its entries.
- An exception that matches nothing fails, and an exception names one
  expression, never a whole file. Its ``frozen_routes`` name functions that
  serve only installations without the component and carry no
  ``no_component_only``: those routes are frozen, so nothing in them is
  reported, and a route that holds no finding fails too.
- The baseline only shrinks. A pull request does not edit it: after the merge,
  ``.github/workflows/sync-ratchet-baselines.yml`` runs this script without
  options, which drops the entries whose copy is gone and never adds one.
  ``--base`` checks the findings against the baseline that sync would write
  from the base commit, so a removed copy cannot come back before the sync.

``--staged --check`` (the commit hook) reads the staged content and reports
without writing.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]

sys.path.insert(0, str(Path(__file__).resolve().parent))

import module_size_ratchet  # type: ignore[import-not-found]
import native_contract_scan as scan  # type: ignore[import-not-found]

REPO_ROOT = Path(__file__).resolve().parents[1]
BASELINE_NAME = "tests/src/unit/native_contract_baseline.json"
EXCEPTIONS_NAME = "tests/src/unit/native_contract_exceptions.yml"
EXCEPTION_FIELDS = ("path", "rule", "symbol", "expr", "reason")
ROUTE_FIELDS = ("path", "symbol", "reason")

type Key = tuple[str, str, str, str]

# Every fix goes through the component first, as #2632 asks; the
# no-component routes are frozen and never the target.
FIX = {
    scan.CORE_VALUE: (
        "read the value or the decision from Core through a component bridge "
        "to the Core object that owns it"
    ),
    scan.STRING_LIST: (
        "read the list through the component from the Core schema, registry "
        "or collection it copies"
    ),
    scan.REFUSAL: (
        "let Core (through the component) refuse and pass its own error on; "
        "suggestions may be added beside it"
    ),
    scan.RESULT_PROSE: (
        "return what Core answers through the component; hints and pointers "
        "beside Core's own warning or error are fine, but never in its place "
        "or claiming Home Assistant behaviour that was not read from it"
    ),
}


def load_baseline(text: str) -> Counter[Key]:
    """The grandfathered findings, counted by key."""
    entries: dict[str, list[dict[str, Any]]] = json.loads(text)
    return Counter(
        (path, entry["rule"], entry["symbol"], entry["expr"])
        for path, listed in entries.items()
        for entry in listed
    )


def baseline_text(findings: list[scan.Finding]) -> str:
    """The baseline file for ``findings``, grouped by file in line order."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for finding in sorted(findings, key=lambda f: (f.path, f.line, f.rule, f.expr)):
        entry: dict[str, Any] = {
            "line": finding.line,
            "rule": finding.rule,
            "symbol": finding.symbol,
            "expr": finding.expr,
        }
        if finding.detail:
            entry["why"] = finding.detail
        grouped.setdefault(finding.path, []).append(entry)
    return json.dumps(grouped, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


class Reviewed:
    """The exceptions file: kept expressions and frozen routes."""

    def __init__(self, text: str, problems: list[str]) -> None:
        data = yaml.safe_load(text) or {}
        if not isinstance(data, dict) or set(data) - {"exceptions", "frozen_routes"}:
            problems.append(
                f"{EXCEPTIONS_NAME}: holds only `exceptions` and `frozen_routes`"
            )
            data = {}
        self.keys: set[Key] = set()
        self.routes: set[tuple[str, str]] = set()
        for number, entry in enumerate(data.get("exceptions") or [], 1):
            fields = _entry(entry, EXCEPTION_FIELDS, f"exception {number}", problems)
            if fields is None:
                continue
            if fields["rule"] not in scan.RULES:
                problems.append(
                    f"{EXCEPTIONS_NAME} exception {number}: unknown rule {fields['rule']!r}"
                )
            key = (fields["path"], fields["rule"], fields["symbol"], fields["expr"])
            if key in self.keys:
                problems.append(f"{EXCEPTIONS_NAME} exception {number}: repeated")
            self.keys.add(key)
        for number, entry in enumerate(data.get("frozen_routes") or [], 1):
            fields = _entry(entry, ROUTE_FIELDS, f"frozen route {number}", problems)
            if fields is None:
                continue
            if fields["symbol"] == "<module>":
                problems.append(
                    f"{EXCEPTIONS_NAME} frozen route {number}: names a function, "
                    "never a whole file"
                )
                continue
            self.routes.add((fields["path"], fields["symbol"]))

    def route_of(self, finding: scan.Finding) -> tuple[str, str] | None:
        """The frozen route ``finding`` sits in, if any."""
        for path, symbol in self.routes:
            if finding.path == path and (
                finding.symbol == symbol or finding.symbol.startswith(f"{symbol}.")
            ):
                return path, symbol
        return None


def _entry(
    entry: object, names: tuple[str, ...], where: str, problems: list[str]
) -> dict[str, str] | None:
    """An entry's fields, each a one-line non-empty string, or None."""
    if not isinstance(entry, dict) or set(entry) != set(names):
        problems.append(f"{EXCEPTIONS_NAME} {where}: needs exactly {', '.join(names)}")
        return None
    if not all(isinstance(entry[name], str) and entry[name].strip() for name in names):
        problems.append(f"{EXCEPTIONS_NAME} {where}: every field is a non-empty string")
        return None
    if "\n" in entry["reason"].strip():
        problems.append(f"{EXCEPTIONS_NAME} {where}: the reason is one line")
    return {name: str(entry[name]) for name in names}


def lowered(baseline: Counter[Key], findings: list[scan.Finding]) -> list[scan.Finding]:
    """The findings the baseline still covers: what the sync writes."""
    remaining = Counter(baseline)
    kept: list[scan.Finding] = []
    for finding in findings:
        if remaining[finding.key] > 0:
            remaining[finding.key] -= 1
            kept.append(finding)
    return kept


def violations(
    findings: list[scan.Finding],
    allowed: Counter[Key],
    reviewed: Reviewed,
    changed: set[str],
) -> list[str]:
    """One message per finding the lists do not allow, and per stale entry."""
    problems: list[str] = []
    found = {finding.key for finding in findings}
    problems.extend(
        f"{EXCEPTIONS_NAME}: no {rule} finding in {path} ({symbol}) is "
        f"`{expr}` any more; remove the exception"
        for path, rule, symbol, expr in sorted(reviewed.keys - found)
    )
    routes_used = set()
    remaining = Counter(allowed)
    for finding in findings:
        if finding.key in reviewed.keys:
            continue
        route = reviewed.route_of(finding)
        if route is not None:
            routes_used.add(route)
            continue
        where = f"{finding.path}:{finding.line} ({finding.symbol})"
        detail = f" [{finding.detail}]" if finding.detail else ""
        if remaining[finding.key] <= 0:
            problems.append(
                f"{where}: new {finding.rule} `{finding.expr}`{detail}. "
                f"Instead, {FIX[finding.rule]}. A grandfathered copy cannot be "
                "edited, only removed."
            )
            continue
        remaining[finding.key] -= 1
        if finding.path in changed:
            problems.append(
                f"{where}: this pull request changes {finding.path}, so its "
                f"grandfathered {finding.rule} `{finding.expr}`{detail} must go: "
                f"{FIX[finding.rule]}."
            )
    problems.extend(
        f"{EXCEPTIONS_NAME}: the frozen route {symbol} in {path} has no finding "
        "any more; remove it"
        for path, symbol in sorted(reviewed.routes - routes_used)
    )
    return problems


def _sources(
    repo: Path, staged: bool = False, ref: str | None = None
) -> dict[str, bytes]:
    sources: dict[str, bytes] = module_size_ratchet.read_sources(repo, staged, ref)
    return {path: text for path, text in sources.items() if scan.in_scope(path)}


def _read(repo: Path, name: str, staged: bool = False, ref: str | None = None) -> str:
    """A file's text, or an empty string when the commit or index lacks it."""
    if ref is not None or staged:
        listed = (
            ("ls-tree", "--name-only", ref, "--", name)
            if ref
            else ("ls-files", "--", name)
        )
        # Empty output means the file is not there; a failure must not.
        if not module_size_ratchet._git(repo, *listed):
            return ""
    elif not (repo / name).is_file():
        return ""
    text: str = module_size_ratchet.read_text(repo, name, staged, ref)
    return text


def _changed(repo: Path, *args: str) -> set[str]:
    out: bytes = module_size_ratchet._git(repo, "diff", "--name-only", *args)
    return set(out.decode("utf-8").splitlines()) - {""}


def check_base(repo: Path, ref: str) -> list[str]:
    """Compare the checkout with the base commit ``ref``."""
    module_size_ratchet._git(
        repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"
    )
    vocabularies = scan.core_vocabularies()
    problems: list[str] = []
    head_baseline = load_baseline(_read(repo, BASELINE_NAME) or "{}")
    base_text = _read(repo, BASELINE_NAME, ref=ref)
    if not base_text:
        # The pull request that adds the check writes the first baseline.
        allowed = head_baseline
    else:
        base_baseline = load_baseline(base_text)
        problems.extend(
            f"{BASELINE_NAME}: {path} gained `{expr}` ({rule}). Only the "
            "post-merge sync edits the baseline, and it never adds an entry."
            for (path, rule, _symbol, expr) in sorted(
                (head_baseline - base_baseline).keys()
            )
        )
        base_findings = scan.scan(_sources(repo, ref=ref), vocabularies)
        allowed = Counter(f.key for f in lowered(base_baseline, base_findings))
    reviewed = Reviewed(_read(repo, EXCEPTIONS_NAME), problems)
    findings = scan.scan(_sources(repo), vocabularies)
    problems.extend(violations(findings, allowed, reviewed, _changed(repo, ref)))
    return problems


def lower(repo: Path, staged: bool, check: bool) -> list[str]:
    """Drop the baseline entries whose copy is gone (only report with
    ``check``), and return what the lowered lists do not allow."""
    problems: list[str] = []
    baseline = load_baseline(_read(repo, BASELINE_NAME, staged) or "{}")
    reviewed = Reviewed(_read(repo, EXCEPTIONS_NAME, staged), problems)
    findings = scan.scan(_sources(repo, staged=staged))
    kept = lowered(baseline, findings)
    if not check:
        (repo / BASELINE_NAME).write_text(baseline_text(kept), "utf-8")
        print(
            f"{sum(baseline.values()) - len(kept)} entries dropped, {len(kept)} remain"
        )
    changed = _changed(repo, "--cached", "HEAD") if staged else set()
    problems.extend(
        violations(findings, Counter(f.key for f in kept), reviewed, changed)
    )
    return problems


def main(argv: list[str] | None = None, repo: Path = REPO_ROOT) -> int:
    """With ``--base``, check against that commit. Otherwise lower the
    baseline (only report with ``--check``)."""
    args = module_size_ratchet.parse_args(argv, (__doc__ or "").splitlines()[0])
    if args.base:
        problems = check_base(repo, args.base)
    else:
        problems = lower(repo, args.staged, args.check)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        print(
            "\nHome Assistant's rules come from Home Assistant (#2632, "
            "docs/agents/native-core-contracts.md). A match that is HA-MCP's own "
            f"policy goes in {EXCEPTIONS_NAME} with a one-line reason.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
