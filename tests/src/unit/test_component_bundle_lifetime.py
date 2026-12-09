"""The embedded component unpacks once per process and releases its temporary files."""

import os
import subprocess
import sys
from pathlib import Path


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
