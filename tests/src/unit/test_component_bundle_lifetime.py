"""The embedded component unpacks once per process and releases its temporary files."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

import pytest

from custom_components.ha_mcp_tools import bundled_server, const
from custom_components.ha_mcp_tools.native_bundle import native_directory

from ._embedded_server_core import cold_bundle


def test_marketplace_download_before_restart_cannot_publish_a_different_build(
    tmp_path,
    monkeypatch,
):
    monkeypatch.setattr(const, "BUNDLED_SERVER_VERSION", "0.0.1.dev123")
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    loader = cold_bundle(bundled_server.BUNDLE, monkeypatch)
    with pytest.raises(
        loader.LoadedVersionMismatch, match=r"0\.0\.1\.dev123.*Restart Home Assistant"
    ):
        loader.prepare_server()
    assert not list(tmp_path.iterdir())


@pytest.mark.skipif(sys.platform != "linux", reason="Official Core images run Linux")
def test_native_parent_lock_reports_a_busy_cache(tmp_path):
    import fcntl

    peer = os.open(tmp_path, os.O_DIRECTORY)
    fcntl.flock(peer, fcntl.LOCK_EX)
    # Release even a blocking implementation so a regression cannot hang pytest.
    release = threading.Timer(14, fcntl.flock, args=(peer, fcntl.LOCK_UN))
    release.start()
    try:
        with (
            pytest.raises(ImportError, match="native cache is busy"),
            native_directory(tmp_path),
        ):
            pytest.fail("A busy cache must stop startup before the peer releases it")
    finally:
        release.cancel()
        release.join()
        os.close(peer)


@pytest.mark.skipif(sys.platform != "linux", reason="Official Core images run Linux")
def test_unremovable_stale_directory_allows_fresh_extraction(
    tmp_path, caplog, monkeypatch
):
    stale = tmp_path / "native-stale"
    stale.mkdir()
    remove = shutil.rmtree

    def remove_except_stale(path, **kwargs):
        if path == stale:
            raise PermissionError("stale directory")
        return remove(path, **kwargs)

    monkeypatch.setattr(shutil, "rmtree", remove_except_stale)
    with native_directory(tmp_path) as fresh:
        assert Path(fresh).is_dir() and Path(fresh) != stale
    assert not Path(fresh).exists()
    assert str(stale) in caplog.text


@pytest.mark.skipif(sys.platform != "linux", reason="Official Core images run Linux")
def test_unreadable_stale_native_directory_is_preserved(tmp_path, monkeypatch, caplog):
    stale = tmp_path / "native-stale"
    stale.mkdir()
    open_directory = os.open

    def open_except_stale(path, *args, **kwargs):
        if path == stale:
            raise PermissionError("previous Core user owns this directory")
        return open_directory(path, *args, **kwargs)

    monkeypatch.setattr(os, "open", open_except_stale)
    with native_directory(tmp_path) as fresh:
        assert Path(fresh).is_dir() and Path(fresh) != stale
    assert stale.is_dir() and str(stale) in caplog.text


def test_native_inventory_cannot_omit_an_installed_wheel(tmp_path, monkeypatch):
    bundle = tmp_path / "config/custom_components/ha_mcp_tools/bundle"
    bundle.mkdir(parents=True)
    for path in bundled_server.BUNDLE.iterdir():
        if path.name != "wheels.json":
            (bundle / path.name).symlink_to(path, target_is_directory=path.is_dir())
    inventory = json.loads((bundled_server.BUNDLE / "wheels.json").read_text())
    missing = next(
        name for name in inventory if name.startswith("cp314-musl-x86_64/watchfiles-")
    )
    inventory.remove(missing)
    (bundle / "wheels.json").write_text(json.dumps(inventory))
    loader = cold_bundle(bundle, monkeypatch)
    monkeypatch.setattr(loader.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(
        loader.sysconfig, "get_config_var", lambda key: "cpython-314-x86_64-linux-musl"
    )

    with pytest.raises(ImportError, match=r"wheels\.json.*watchfiles"):
        loader.prepare_server()


@pytest.mark.parametrize("damage", ["null", "missing_wheel_and_row"])
def test_damaged_inventory_is_a_bundle_error(tmp_path, monkeypatch, damage):
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    index = json.loads((bundled_server.BUNDLE / "wheels.json").read_text())
    missing = next(
        name for name in index if name.startswith("cp314-musl-x86_64/watchfiles-")
    )
    for path in bundled_server.BUNDLE.iterdir():
        if path.name == "wheels.json":
            continue
        if path.name == "cp314-musl-x86_64":
            (bundle / path.name).mkdir()
            for wheel in path.glob("*.whl"):
                if wheel.name != Path(missing).name:
                    (bundle / path.name / wheel.name).symlink_to(wheel)
        else:
            (bundle / path.name).symlink_to(path, target_is_directory=path.is_dir())
    index.remove(missing)
    if damage == "null":
        index.append(None)
    (bundle / "wheels.json").write_text(json.dumps(index))
    loader = cold_bundle(bundle, monkeypatch)
    with pytest.raises(ImportError, match=r"wheels\.json"):
        loader.prepare_server()


def test_private_logging_uses_core_without_importing_the_public_server():
    probe = """
import logging
import os
import sys
from custom_components.ha_mcp_tools.bundled_server import server_module

os.environ["FASTMCP_LOG_ENABLED"] = "true"
os.environ["HA_MCP_EMBEDDED"] = "1"
fastmcp = server_module("_vendor.fastmcp")
assert "ha_mcp" not in sys.modules
assert not fastmcp.settings.log_enabled
assert os.environ["FASTMCP_LOG_ENABLED"] == "true"
filters = server_module("log_filters")
filters.install_sdk_log_filters()
http = server_module("_vendor.mcp.server.streamable_http").logger
manager = server_module("_vendor.mcp.server.streamable_http_manager").logger
record = http.makeRecord(http.name, logging.INFO, "", 0, "Terminating session: None", (), None)
assert not http.filter(record)
error = filters.anyio.BrokenResourceError()
record = manager.makeRecord(manager.name, logging.ERROR, "", 0, "Session crashed", (),
                            (type(error), error, None))
assert manager.filter(record) and record.levelno == logging.WARNING
assert record.exc_info is None
"""
    subprocess.run([sys.executable, "-c", probe], check=True, timeout=90)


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
