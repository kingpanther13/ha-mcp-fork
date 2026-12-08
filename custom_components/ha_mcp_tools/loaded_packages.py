"""Keep the server install on the packages Home Assistant has loaded (#3335).

Home Assistant imports packages it shares with ha-mcp before the server is
installed (Core's ``mcp`` integrations load uvicorn; a previous server build
leaves its own dependencies loaded). An install that writes another version of
such a package over the copy it was loaded from leaves the cached modules
beside newer files, and everything imported later mixes the two releases.

The install is therefore constrained to the loaded versions. When the server
needs a newer one, it installs without them, and :meth:`LoadedPackages.replaced`
names what changed under the running process so the start waits for a restart.

Blocking (metadata and file reads): run it in an executor job.
"""

from __future__ import annotations

import os
import sys
import tempfile
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from packaging.utils import canonicalize_name


def _read(path: str) -> str:
    try:
        with open(path, encoding="utf-8") as file:
            return file.read()
    except OSError:
        return ""


def _top_level_names(info: str) -> set[str]:
    if listed := _read(os.path.join(info, "top_level.txt")):
        return {line.strip() for line in listed.splitlines() if line.strip()}
    names: set[str] = set()
    for line in _read(os.path.join(info, "RECORD")).splitlines():
        parts = line.split(",", 1)[0].split("/")
        if parts[0] in {"", "..", "__pycache__"} or parts[0].endswith(
            (".dist-info", ".data")
        ):
            continue
        names.add(parts[0] if len(parts) > 1 else parts[0].split(".")[0])
    return names


def _providers(entry: str) -> dict[str, tuple[str, str]]:
    """``{top-level module: (distribution, version)}`` installed in ``entry``.

    Read from each ``<name>-<version>.dist-info`` directory's name: parsing
    every METADATA file takes seconds in Home Assistant's environment.
    """
    found: dict[str, tuple[str, str]] = {}
    try:
        infos = [e for e in os.scandir(entry or ".") if e.name.endswith(".dist-info")]
    except OSError:
        return found
    for info in infos:
        name, _, version = info.name.removesuffix(".dist-info").partition("-")
        if not version:
            continue
        for module in _top_level_names(info.path):
            found.setdefault(module, (canonicalize_name(name), version))
    return found


def _loaded_from() -> dict[str, list[str]]:
    """``{sys.path entry: [top-level modules this process imported from it]}``."""
    entries: dict[str, list[str]] = {}
    for name, module in list(sys.modules.items()):
        spec = getattr(module, "__spec__", None)
        if "." in name or spec is None:
            continue
        if spec.submodule_search_locations:
            location = next(iter(spec.submodule_search_locations), None)
        elif spec.has_location:
            location = spec.origin
        else:
            continue
        if location:
            entries.setdefault(os.path.dirname(location), []).append(name)
    return entries


def _importable(
    modules: Iterable[str], read: dict[str, dict[str, tuple[str, str]]]
) -> dict[str, tuple[str, str]]:
    """``{module: (distribution, version)}`` a fresh import would find first."""
    wanted = set(modules)
    found: dict[str, tuple[str, str]] = {}
    for entry in sys.path:
        if not wanted:
            break
        if (entry or ".") not in read:
            read[entry or "."] = _providers(entry or ".")
        providers = read[entry or "."]
        for module in wanted & providers.keys():
            found[module] = providers[module]
        wanted -= providers.keys()
    return found


@dataclass(frozen=True)
class LoadedPackages:
    """The distributions this process has imported, at the versions it imported."""

    versions: dict[str, str]
    modules: dict[str, str]
    importable: dict[str, tuple[str, str]]

    @classmethod
    def snapshot(cls, exclude: Iterable[str]) -> LoadedPackages:
        """Read what is loaded now; ``exclude`` names distributions left free."""
        skip = {canonicalize_name(name) for name in exclude}
        read: dict[str, dict[str, tuple[str, str]]] = {}
        versions: dict[str, str] = {}
        modules: dict[str, str] = {}
        for entry, names in _loaded_from().items():
            providers = read.setdefault(entry, _providers(entry))
            for module in names:
                if module in providers and providers[module][0] not in skip:
                    dist, version = providers[module]
                    versions[dist] = version
                    modules[module] = dist
        return cls(versions, modules, _importable(modules, read))

    @contextmanager
    def constraints(self) -> Iterator[str]:
        """A constraints file holding each loaded distribution at its version."""
        with tempfile.NamedTemporaryFile(
            "w", suffix=".txt", prefix="ha-mcp-loaded-", delete=False, encoding="utf-8"
        ) as file:
            file.writelines(f"{d}=={v}\n" for d, v in sorted(self.versions.items()))
        try:
            yield file.name
        finally:
            os.unlink(file.name)

    def replaced(self) -> dict[str, tuple[str, str]]:
        """``{distribution: (loaded, now installed)}`` an install changed under us.

        Only what the install changed counts: a loaded copy that already sat
        behind another version (Home Assistant imports some packages before its
        deps directory is on the path) is how every start looks.
        """
        changed: dict[str, tuple[str, str]] = {}
        for module, now in _importable(self.modules, {}).items():
            dist = self.modules[module]
            if now != self.importable.get(module) and now[1] != self.versions[dist]:
                changed[dist] = (self.versions[dist], now[1])
        return changed
