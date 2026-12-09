"""The embedded component unpacks once per process and releases its temporary files."""

import os
import subprocess
import sys
from pathlib import Path

import pytest


def test_each_process_extracts_and_cleans_up_its_bundle(tmp_path):
    probe = """
from pathlib import Path
from custom_components.ha_mcp_tools import _bundled
from custom_components.ha_mcp_tools.bundled_server import prepare_component

prepare_component()
root = Path(_bundled.__path__[-1])
assert (root / "voluptuous_openapi" / "__init__.py").is_file()
prepare_component()
assert _bundled.__path__.count(str(root)) == 1
assert Path(_bundled.__path__[-1]) == root
print(root)
"""
    roots = []
    for _ in range(2):
        path = Path(
            subprocess.check_output(
                [sys.executable, "-c", probe],
                cwd=Path(__file__).resolve().parents[3],
                env={**os.environ, "TMPDIR": str(tmp_path)},
                text=True,
            ).strip()
        )
        assert path.parent == tmp_path
        assert not path.exists()
        roots.append(path)
    assert roots[0] != roots[1]


@pytest.mark.skipif(sys.platform != "linux", reason="Official Core images run Linux")
def test_native_wheels_survive_peer_start_and_are_reaped_after_a_crash(tmp_path):
    repo = Path(__file__).resolve().parents[3]
    bundle = Path("custom_components/ha_mcp_tools/bundle")
    installed = tmp_path / "config" / bundle
    installed.parent.mkdir(parents=True)
    installed.symlink_to(repo / bundle, target_is_directory=True)
    temporary = tmp_path / "tmp"
    temporary.mkdir()
    probe = """
import os, sys
from pathlib import Path
from unittest.mock import patch
from custom_components.ha_mcp_tools import bundled_server as loader
loader.BUNDLE = Path(sys.argv[1])
with patch.object(loader.sysconfig, "get_config_var", return_value="cpython-314-x86_64-linux-musl"), \\
     patch.object(loader.platform, "machine", return_value="x86_64"):
    loader.prepare_server()
native = Path(str(loader.private_distribution("pydantic-monty").locate_file("")))
pure = Path(str(loader.private_distribution("ha-mcp").locate_file("")))
print(native, pure, sep="\\n", flush=True)
if input() == "crash":
    os._exit(0)
"""

    def start():
        return subprocess.Popen(
            [sys.executable, "-c", probe, str(installed)],
            cwd=repo,
            env={**os.environ, "TMPDIR": str(temporary)},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )

    def paths(proc):
        native = Path(proc.stdout.readline().strip())
        pure = Path(proc.stdout.readline().strip())
        assert native.parent == tmp_path / "config/.cache/ha_mcp_tools"
        assert native.stat().st_mode & 0o777 == 0o700
        assert pure.parent == temporary
        assert (native / "pydantic_monty").is_dir()
        assert (pure / "ha_mcp").is_dir()
        return native

    with start() as first:
        try:
            original = paths(first)
            with start() as second:
                try:
                    peer = paths(second)
                    assert peer != original and original.is_dir()
                finally:
                    second.communicate("exit\n", timeout=30)
            assert not peer.exists()
        finally:
            first.communicate("crash\n", timeout=30)
    assert original.is_dir()
    with start() as third:
        try:
            fresh = paths(third)
            assert fresh != original and not original.exists()
        finally:
            third.communicate("exit\n", timeout=30)
    assert not fresh.exists()
