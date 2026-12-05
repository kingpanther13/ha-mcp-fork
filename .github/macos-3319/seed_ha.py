"""Stage a native HA config whose only config entry is the embedded server on 0.0.0.0.

Usage: python seed_ha.py <target checkout> <config dir> <wheel path>
"""

import json
import shutil
import sys
from pathlib import Path

target, cfg, wheel = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
shutil.copytree(target / "tests/initial_test_state/.storage", cfg / ".storage")
shutil.copytree(
    target / "custom_components/ha_mcp_tools", cfg / "custom_components/ha_mcp_tools"
)
(cfg / "configuration.yaml").write_text("logger:\n  default: info\n")

ns: dict = {}
exec((target / "tests/test_constants.py").read_text(), ns)

entries_file = cfg / ".storage/core.config_entries"
data = json.loads(entries_file.read_text())
data["data"]["entries"] = [
    {
        "created_at": "2025-09-07T23:56:28.040744+00:00",
        "data": {
            "entry_type": "server",
            "webhook_id": "mcp_macos_3319",
            "secret_path": "/private_macos_3319",
            "admin_token": ns["TEST_TOKEN"],
        },
        "disabled_by": None,
        "discovery_keys": {},
        "domain": "ha_mcp_tools",
        "entry_id": "macos_3319_server_entry",
        "minor_version": 2,
        "modified_at": "2025-09-07T23:56:28.040747+00:00",
        "options": {
            "pip_spec": f"ha-mcp @ {wheel.resolve().as_uri()}",
            "server_port": 9584,
            "bind_host": "0.0.0.0",
            "webhook_auth": "none",
        },
        "pref_disable_new_entities": False,
        "pref_disable_polling": False,
        "source": "import",
        "subentries": [],
        "title": "HA-MCP Server",
        "unique_id": "ha_mcp_tools-server",
        "version": 1,
    }
]
entries_file.write_text(json.dumps(data, indent=2))
print("seeded", cfg)
