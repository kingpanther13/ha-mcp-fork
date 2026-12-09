"""Check the loaded HTTP client against the aliases installed by this Core."""

import sys
from importlib.metadata import distribution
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
