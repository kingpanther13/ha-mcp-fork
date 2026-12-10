"""Pre-boot HAOS image refresh and failure handling at the guestfish boundary."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from homeassistant.config_entries import (
    STORAGE_KEY,
    STORAGE_VERSION,
    STORAGE_VERSION_MINOR,
)
from homeassistant.helpers.json import json_bytes
from pytest_homeassistant.common import MockConfigEntry

from tests.src.e2e import _conftest_haos
from tests.src.e2e._conftest_haos import _prepare_haos_image


@pytest.fixture
def guest_disk(tmp_path, monkeypatch):
    """Serve guestfish's filesystem operations on an unpacked guest data partition."""
    guest = tmp_path / "guest"
    home = guest / "supervisor/homeassistant"
    storage = home / ".storage"
    storage.mkdir(parents=True)
    entry = MockConfigEntry(
        domain="ha_mcp_tools",
        entry_id=_conftest_haos.HA_MCP_SERVER_ENTRY_ID,
        data={"entry_type": "server"},
    )
    (storage / STORAGE_KEY).write_bytes(
        json_bytes(
            {
                "key": STORAGE_KEY,
                "version": STORAGE_VERSION,
                "minor_version": STORAGE_VERSION_MINOR,
                "data": {"entries": [entry.as_storage_fragment]},
            }
        )
    )
    component = home / "custom_components/ha_mcp_tools"
    component.mkdir(parents=True)
    (component / "stale-wheel.whl").write_bytes(b"removed from this checkout")
    image = tmp_path / "worker.qcow2"
    image.touch()
    seed = tmp_path / "home-assistant_v2.db"
    seed.touch()
    monkeypatch.setattr(_conftest_haos, "session_recorder_seed", lambda: seed)
    monkeypatch.setenv("PYTEST_XDIST_WORKER", "master")
    for port in ("HA", "SSH", "ADDON", "SSH_DEBUG"):
        monkeypatch.setenv(f"HAOS_TEST_{port}_PORT", "0")
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("E2E_NO_TOOLS_ENTRY", raising=False)
    failures: set[str] = set()

    def guestfish(command, **kwargs):
        assert command[0] == "guestfish"
        assert str(image) in command
        for index, op in enumerate(command):
            if op == "rm-rf":
                shutil.rmtree(guest / command[index + 1].lstrip("/"))
            elif op in ("copy-in", "copy-out"):
                source, destination = map(Path, command[index + 1 : index + 3])
                if (
                    op == "copy-in"
                    and source.name == "ha_mcp_tools"
                    and "disk-full" in failures
                ):
                    raise subprocess.CalledProcessError(
                        1, command, stderr="copy-in: No space left on device"
                    )
                if source.name == "core.config_entries" and op in failures:
                    raise subprocess.TimeoutExpired(command, kwargs["timeout"])
                if op == "copy-in":
                    destination = guest / destination.relative_to("/")
                else:
                    source = guest / source.relative_to("/")
                if source.is_dir():
                    shutil.copytree(source, destination / source.name)
                else:
                    shutil.copy2(source, destination)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(subprocess, "run", guestfish)
    return image, component, failures


def assert_component_refreshed(installed: Path) -> None:
    assert not (installed / "stale-wheel.whl").exists()
    checkout = Path(__file__).resolve().parents[3] / "custom_components/ha_mcp_tools"
    inventory = json.loads((checkout / "bundle/wheels.json").read_bytes())
    for file in ["wheels.json", "server.whl", "private-imports.zip", *inventory]:
        assert (installed / "bundle" / file).read_bytes() == (
            checkout / "bundle" / file
        ).read_bytes()


def test_reused_worker_image_replaces_stale_component(guest_disk):
    image, installed, _ = guest_disk
    _prepare_haos_image(image, inaddon=False, haos_embedded=False, haos_stdio=False)
    assert_component_refreshed(installed)


def test_external_boot_reports_credential_read_failure_to_smoke(guest_disk):
    image, installed, failures = guest_disk
    failures.add("copy-out")

    prepared, error = _prepare_haos_image(
        image, inaddon=False, haos_embedded=False, haos_stdio=False
    )

    assert prepared == image
    assert error and "timed out" in error
    assert_component_refreshed(installed)


def test_component_write_failure_names_image_and_guestfish_error(guest_disk):
    image, _, failures = guest_disk
    failures.add("disk-full")
    with pytest.raises(RuntimeError, match="No space left on device") as exc:
        _prepare_haos_image(image, inaddon=False, haos_embedded=False, haos_stdio=False)
    assert str(image) in str(exc.value)


@pytest.mark.parametrize(
    ("operation", "embedded"), [("copy-out", True), ("copy-in", False)]
)
def test_required_credential_or_uncertain_write_aborts_boot(
    guest_disk, operation, embedded
):
    image, _, failures = guest_disk
    failures.add(operation)

    with pytest.raises(subprocess.TimeoutExpired):
        _prepare_haos_image(
            image, inaddon=False, haos_embedded=embedded, haos_stdio=False
        )
