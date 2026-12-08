"""The server install keeps the packages Home Assistant has already loaded (#3335).

Home Assistant imports packages it shares with ha-mcp (uvicorn through Core's
``mcp`` integrations, a previous server build's own dependencies) before the
server is installed. An install that replaces such a package where it was
loaded from leaves the cached modules beside newer files: with uvicorn 0.55
loaded and 0.56 written over it, every connection to the server was closed
without a response until Home Assistant restarted.

The probe package is a real distribution in a temporary directory, imported
like any other; ``PackageIndex`` stands in for ``uv``.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.requirements import pip_kwargs

from ._embedded_server_core import (
    INDEX_VERSION,
    STABLE,
    Install,
    PackageIndex,
    flag_values,
    new_manager,
    package_failure,
    package_step,
    pin,
)
from ._embedded_server_core import embedded_server_env as embedded_server_env
from ._embedded_server_core import package_index as package_index

pytestmark = pytest.mark.usefixtures("embedded_server_env")

PROBE = "hamcp_loaded_probe"
PROBE_DIST = "hamcp-loaded-probe"


def write_probe(site: Path, version: str) -> None:
    """Install ``PROBE`` at ``version`` into ``site``, replacing any other version."""
    for old in site.glob(f"{PROBE}-*.dist-info"):
        for file in old.iterdir():
            file.unlink()
        old.rmdir()
    package = site / PROBE
    package.mkdir(parents=True, exist_ok=True)
    (package / "__init__.py").write_text(f"VERSION = {version!r}\n")
    info = site / f"{PROBE}-{version}.dist-info"
    info.mkdir()
    (info / "METADATA").write_text(
        f"Metadata-Version: 2.1\nName: {PROBE_DIST}\nVersion: {version}\n"
    )
    (info / "RECORD").write_text(
        f"{PROBE}/__init__.py,,\n{info.name}/METADATA,,\n{info.name}/RECORD,,\n"
    )


@pytest.fixture
def loaded_probe(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """``PROBE`` 1.0, imported by "Home Assistant"; returns where it was loaded from."""
    site = tmp_path / "loaded"
    write_probe(site, "1.0")
    monkeypatch.syspath_prepend(str(site))
    monkeypatch.setitem(sys.modules, PROBE, importlib.import_module(PROBE))
    return site


def pins_of(install: Install) -> list[str]:
    """The requirement lines of every constraints file but Home Assistant's own."""
    core = pip_kwargs()["constraints"]
    return [
        line.strip()
        for path in flag_values(install.args, "--constraint")
        if path != core
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


async def start_with_pin(hass: HomeAssistant) -> None:
    pin(hass, f"{STABLE}=={INDEX_VERSION}")
    mgr, _ = await new_manager(hass)
    await package_step(mgr)


async def test_the_install_keeps_a_loaded_package_at_the_version_it_was_loaded_at(
    hass: HomeAssistant,
    package_index: PackageIndex,
    loaded_probe: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Even with a newer copy in front of it, the loaded copy's version is the pin.

    The newer copy is what a fresh import would take, and what an earlier
    install left in Home Assistant's deps directory.
    """
    newer = tmp_path / "deps"
    write_probe(newer, "2.0")
    monkeypatch.syspath_prepend(str(newer))
    seen: list[list[str]] = []
    package_index.install_outcome = lambda install: seen.append(pins_of(install))

    await start_with_pin(hass)

    [pins] = seen
    assert f"{PROBE_DIST}==1.0" in pins
    assert not any(line.startswith(("ha-mcp==", "ha-mcp-dev==")) for line in pins), (
        "the server's own distribution must stay free to move"
    )


async def test_a_server_that_needs_a_newer_loaded_package_is_still_installed(
    hass: HomeAssistant, package_index: PackageIndex, loaded_probe: Path
) -> None:
    """When the loaded versions cannot satisfy the server, it installs without them."""
    seen: list[list[str]] = []

    def no_solution_with_pins(install: Install) -> str | None:
        seen.append(pins_of(install))
        return "error: no solution with the loaded versions" if seen[-1] else None

    package_index.install_outcome = no_solution_with_pins

    await start_with_pin(hass)

    assert len(seen) == 2
    assert f"{PROBE_DIST}==1.0" in seen[0]
    assert seen[1] == []
    second = package_index.installs[1]
    assert pip_kwargs()["constraints"] in flag_values(second.args, "--constraint")


async def test_an_install_that_replaces_a_loaded_package_asks_for_a_restart(
    hass: HomeAssistant, package_index: PackageIndex, loaded_probe: Path
) -> None:
    """The #3335 state: cached modules beside newer files. Starting would serve
    a port that closes every connection; a restart loads one version."""

    def replace_in_place(install: Install) -> str | None:
        if pins_of(install):
            return "error: no solution with the loaded versions"
        write_probe(loaded_probe, "2.0")
        return None

    package_index.install_outcome = replace_in_place
    pin(hass, f"{STABLE}=={INDEX_VERSION}")
    mgr, _ = await new_manager(hass)

    err = await package_failure(mgr)

    assert PROBE_DIST in str(err)
    assert "1.0" in str(err)
    assert "2.0" in str(err)
    assert "restart" in str(err).lower()


async def test_a_newer_copy_the_install_did_not_write_does_not_stop_the_start(
    hass: HomeAssistant,
    package_index: PackageIndex,
    loaded_probe: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Home Assistant imports some packages before its deps directory is on the
    path, so a loaded copy can sit behind another version at every start."""
    newer = tmp_path / "deps"
    write_probe(newer, "2.0")
    monkeypatch.syspath_prepend(str(newer))

    await start_with_pin(hass)
