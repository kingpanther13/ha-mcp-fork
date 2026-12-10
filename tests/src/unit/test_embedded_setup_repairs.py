"""The repair issues the server entry's bring-up files on failure (#2427).

Runs on a real ``hass`` with a real server config entry and the real issue
registry; only the in-process server's start and stop and the webhook / LLM API
registration (this component's own collaborators) are replaced.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from unittest.mock import AsyncMock
from zipfile import ZipFile

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir

from custom_components.ha_mcp_tools import bundled_server
from custom_components.ha_mcp_tools import embedded_setup as esetup
from custom_components.ha_mcp_tools.const import (
    DATA_MANAGER,
    DOMAIN,
    ISSUE_PACKAGE_FAILED,
    ISSUE_START_FAILED,
)

from ._embedded_server_core import new_manager
from ._server_entry import add_server_entry


class _Collaborators:
    """The replaced collaborators a bring-up test asserts on."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.start = AsyncMock()
        self.stop = AsyncMock()
        self.register_webhook = AsyncMock(return_value=False)
        self.register_llm_api = AsyncMock()
        monkeypatch.setattr(esetup.EmbeddedServerManager, "async_start", self.start)
        monkeypatch.setattr(esetup.EmbeddedServerManager, "async_stop", self.stop)
        monkeypatch.setattr(esetup, "async_register_webhook", self.register_webhook)
        monkeypatch.setattr(esetup, "async_register_llm_api", self.register_llm_api)


@pytest.fixture
def collaborators(monkeypatch: pytest.MonkeyPatch) -> _Collaborators:
    return _Collaborators(monkeypatch)


class TestBringUpRepairs:
    """Each failure kind files the repair issue whose fix flow addresses it."""

    @pytest.mark.parametrize("fault", ["missing-wheel", "no-temp", "encrypted"])
    def test_incomplete_marketplace_download_can_report_its_own_import_error(
        self, tmp_path: Path, fault: str
    ) -> None:
        components = tmp_path / "custom_components"
        components.mkdir()
        (components / "__init__.py").touch()
        shutil.copytree(
            bundled_server.BUNDLE.parent,
            components / DOMAIN,
            ignore=shutil.ignore_patterns("bundle", "__pycache__"),
        )
        bundle = components / DOMAIN / "bundle"
        if fault == "no-temp":
            bundle.symlink_to(bundled_server.BUNDLE, target_is_directory=True)
        if fault == "encrypted":
            common = bundle / "common"
            common.mkdir(parents=True)
            for name in ("voluptuous_openapi", "packaging"):
                wheel = next((bundled_server.BUNDLE / "common").glob(f"{name}-*.whl"))
                (common / wheel.name).symlink_to(wheel)
            (bundle / "private-imports.zip").symlink_to(
                bundled_server.BUNDLE / "private-imports.zip"
            )
            wheel = common / "ruamel_yaml-test.whl"
            with ZipFile(wheel, "w") as archive:
                archive.writestr("METADATA", "example")
            data = bytearray(wheel.read_bytes())
            # Set the encryption flag in the local header and central directory.
            data[6] |= 1
            data[data.index(b"PK\x01\x02") + 8] |= 1
            wheel.write_bytes(data)
        # A reload retains previously imported YAML types and masks a broken download.
        probe = """
import asyncio
import json
import sys
import tempfile
from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir
from pytest_homeassistant.common import MockConfigEntry

if sys.argv[1] == "no-temp":
    tempfile.tempdir = str(Path.cwd() / "unavailable-temp-dir")

from custom_components.ha_mcp_tools import async_setup_entry
from custom_components.ha_mcp_tools.const import CONF_ENTRY_TYPE, DOMAIN, ISSUE_PACKAGE_FAILED

async def check():
    hass = HomeAssistant(str(Path.cwd()))
    await ir.async_load(hass, load_empty=True)
    for kind in ("tools", "server"):
        entry = MockConfigEntry(domain=DOMAIN, data={CONF_ENTRY_TYPE: kind})
        assert not await async_setup_entry(hass, entry)
        issue = ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_PACKAGE_FAILED)
        assert issue and not issue.is_fixable and issue.translation_placeholders
        detail = issue.translation_placeholders["detail"]
        expected = {"no-temp": "unavailable-temp-dir", "missing-wheel": "ruamel_yaml", "encrypted": "encrypted"}
        assert expected[sys.argv[1]] in detail
        catalog = json.loads(Path("custom_components/ha_mcp_tools/strings.json").read_text())
        if kind == "tools":
            assert "server" not in catalog["issues"][issue.translation_key]["title"].lower()
        ir.async_delete_issue(hass, DOMAIN, ISSUE_PACKAGE_FAILED)

asyncio.run(check())
"""
        subprocess.run(
            [sys.executable, "-c", probe, fault],
            cwd=tmp_path,
            check=True,
        )

    async def test_shadowed_private_dependency_prevents_start_and_explains_why(
        self, hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        name = "custom_components.ha_mcp_tools._bundled.uncalled_for"
        monkeypatch.setitem(sys.modules, name, ModuleType("foreign_dependency"))
        _, entry = await new_manager(hass, token=True)

        await esetup.async_bring_up_server(hass, entry)

        issue = ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_PACKAGE_FAILED)
        assert issue is not None and not issue.is_fixable
        assert issue.translation_placeholders
        assert name in issue.translation_placeholders["detail"]
        assert "foreign_dependency" in issue.translation_placeholders["detail"]
        assert DATA_MANAGER not in hass.data.get(DOMAIN, {})

    async def test_shared_pydantic_replaced_after_core_import_files_a_repair(
        self, hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        import pydantic

        monkeypatch.setattr(pydantic, "__version__", "0.0.1")
        _, entry = await new_manager(hass, token=True)
        await esetup.async_bring_up_server(hass, entry)

        issue = ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_PACKAGE_FAILED)
        assert issue is not None and issue.translation_placeholders
        assert "Core loaded pydantic 0.0.1" in issue.translation_placeholders["detail"]
        assert DATA_MANAGER not in hass.data.get(DOMAIN, {})

    async def test_package_failure_files_package_issue_and_skips_webhook(
        self, hass: HomeAssistant, collaborators: _Collaborators
    ) -> None:
        entry = add_server_entry(hass)
        collaborators.start.side_effect = esetup.EmbeddedServerError(
            "No module named 'jsonref'", kind="package"
        )

        await esetup.async_bring_up_server(hass, entry)

        collaborators.stop.assert_awaited_once()  # teardown ran
        assert DATA_MANAGER not in hass.data.get(DOMAIN, {})
        collaborators.register_webhook.assert_not_awaited()
        collaborators.register_llm_api.assert_not_awaited()
        issue = ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_PACKAGE_FAILED)
        assert issue is not None
        assert issue.is_fixable is False
        assert issue.translation_placeholders == {"detail": "No module named 'jsonref'"}

    async def test_start_failure_files_start_issue(
        self, hass: HomeAssistant, collaborators: _Collaborators
    ) -> None:
        entry = add_server_entry(hass)
        collaborators.start.side_effect = esetup.EmbeddedServerError(
            "bind failed", kind="start"
        )

        await esetup.async_bring_up_server(hass, entry)

        assert ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_START_FAILED)

    async def test_a_missing_credential_asks_for_a_token_in_repairs(
        self, hass: HomeAssistant, collaborators: _Collaborators
    ) -> None:
        entry = add_server_entry(hass)
        collaborators.start.side_effect = esetup.EmbeddedServerError(
            "invalid_token", kind="token"
        )

        await esetup.async_bring_up_server(hass, entry)

        issue = ir.async_get(hass).async_get_issue(DOMAIN, esetup.ISSUE_TOKEN_NEEDED)
        assert issue is not None
        # The repair's form replaces the token on this entry, and says why the
        # stored one stopped working.
        assert issue.is_fixable is True
        assert issue.data == {"entry_id": entry.entry_id, "reason": "invalid_token"}

    async def test_unexpected_error_files_start_issue(
        self, hass: HomeAssistant, collaborators: _Collaborators
    ) -> None:
        entry = add_server_entry(hass)
        # Server started, but webhook registration raised a non-EmbeddedServerError.
        collaborators.register_webhook.side_effect = RuntimeError("register boom")

        await esetup.async_bring_up_server(hass, entry)

        collaborators.stop.assert_awaited_once()
        assert ir.async_get(hass).async_get_issue(DOMAIN, ISSUE_START_FAILED)
