"""Check the loaded HTTP client against the aliases installed by this Core."""

import subprocess
import sys
from importlib.metadata import distribution
from pathlib import Path
from types import ModuleType

import pytest

from custom_components.ha_mcp_tools.bundled_server import verify_shared_distribution


def test_core_http_client_alias_passes_but_a_reloaded_original_fails(monkeypatch):
    dist = distribution("httpx")
    verify_shared_distribution(dist)
    original = ModuleType("httpx")
    original.__file__ = str(dist.locate_file("httpx/__init__.py"))
    monkeypatch.setitem(sys.modules, "httpx", original)
    with pytest.raises(ImportError, match="httpx"):
        verify_shared_distribution(dist)


def test_an_unavailable_core_alias_probe_can_be_retried(tmp_path):
    """Start cold so an earlier audit's successful subprocess cannot mask a timeout."""
    probe = """
import asyncio, subprocess, sys
from importlib.metadata import distribution
from unittest.mock import patch
from pytest_homeassistant.common import MockConfigEntry, async_test_home_assistant
from custom_components.ha_mcp_tools.bundled_server import prepare_server, verify_shared_distribution
from custom_components.ha_mcp_tools.embedded_server import EmbeddedServerManager, EmbeddedServerError

async def check():
    async with async_test_home_assistant(config_dir=sys.argv[1]) as hass:
        prepare_server()
        manager = EmbeddedServerManager(hass, MockConfigEntry(domain="ha_mcp_tools"))
        with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("python", 30)) as run:
            try:
                await manager.async_check_dependency_conflicts()
            except EmbeddedServerError as err:
                assert err.kind == "start" and "aliases" in str(err), (err.kind, str(err))
            else:
                raise AssertionError("the audit completed without identifying Core's aliases")
            run.assert_called_once()
        await manager.async_check_dependency_conflicts()
        verify_shared_distribution(distribution("httpx"))

asyncio.run(check())
"""
    subprocess.run(
        [sys.executable, "-c", probe, str(tmp_path)],
        cwd=Path(__file__).resolve().parents[3],
        check=True,
        timeout=300,
    )
