"""Exercise the session store alone and alongside another integration's type checks."""

import subprocess
import sys
from pathlib import Path

import pytest


def test_session_store_loads_with_only_the_bundled_beartype():
    probe = """
import sys
from custom_components.ha_mcp_tools.bundled_server import prepare_server

prepare_server()
sys.modules["beartype"] = None
from custom_components.ha_mcp_tools._bundled.key_value.aio.adapters.pydantic import PydanticAdapter
"""
    subprocess.run(
        [sys.executable, "-c", probe],
        cwd=Path(__file__).resolve().parents[3],
        check=True,
    )


@pytest.mark.parametrize("order", ["other-first", "embedded-first"])
def test_integrations_keep_their_runtime_type_checks(tmp_path, order):
    other = tmp_path / "other_integration"
    other.mkdir()
    (other / "__init__.py").write_text(
        "from beartype.claw import beartype_this_package\nbeartype_this_package()\n"
    )
    (other / "tools.py").write_text("def echo(value: int) -> int:\n    return value\n")
    probe = """
import sys
from importlib import import_module

import pytest
from custom_components.ha_mcp_tools.bundled_server import prepare_server

prepare_server()
sys.path.insert(0, sys.argv[1])
packages = ["other_integration", "custom_components.ha_mcp_tools._bundled.key_value.aio"]
for package in packages if sys.argv[2] == "other-first" else reversed(packages):
    import_module(package)

# Delay both imports until both integrations have enabled their respective hooks.
from other_integration.tools import echo
from beartype.roar import BeartypeCallHintParamViolation
from custom_components.ha_mcp_tools._bundled.key_value.aio._utils.compound import compound_string
from custom_components.ha_mcp_tools._bundled.key_value.aio.adapters.pydantic import PydanticAdapter

with pytest.raises(BeartypeCallHintParamViolation):
    echo("invalid")
with pytest.warns(UserWarning, match="first"):
    assert compound_string(10, "ok") == "10::ok"
"""
    subprocess.run(
        [sys.executable, "-c", probe, str(tmp_path), order],
        cwd=Path(__file__).resolve().parents[3],
        check=True,
    )
