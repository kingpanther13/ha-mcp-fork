import json
import secrets
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "tests")
from test_constants import TEST_TOKEN

config = Path(sys.argv[1])
shutil.copytree("tests/initial_test_state", config, dirs_exist_ok=True)
shutil.copytree("custom_components/ha_mcp_tools", config / "custom_components/ha_mcp_tools")
storage = config / ".storage"
path = storage / "core.config_entries"
entries = json.loads(path.read_text())
rows = entries["data"]["entries"]
rows[:] = [row for row in rows if row["domain"] != "ha_mcp_tools"]
secret_path = "/private_" + secrets.token_urlsafe(28)
rows.append({
    "entry_id": "3335_synology_server_entry", "domain": "ha_mcp_tools", "version": 1,
    "minor_version": 2, "title": "HA-MCP Server", "source": "user",
    "unique_id": "ha_mcp_tools-server", "disabled_by": None, "subentries": [],
    "discovery_keys": {}, "pref_disable_new_entities": False, "pref_disable_polling": False,
    "created_at": "2026-12-07T00:00:00+00:00", "modified_at": "2026-12-07T00:00:00+00:00",
    "data": {"entry_type": "server", "webhook_id": "mcp_" + secrets.token_urlsafe(32),
             "secret_path": secret_path, "admin_token": TEST_TOKEN},
    "options": {"bind_host": "0.0.0.0", "server_port": 9584, "enable_webhook": False,
                "webhook_auth": "ha_auth", "pip_spec": "ha-mcp==9.4.0"}
})
path.write_text(json.dumps(entries))
for path in storage.glob("frontend.user_data_*"):
    profile = json.loads(path.read_text())
    profile["data"].setdefault("language", {})["language"] = "en"
    path.write_text(json.dumps(profile))
Path("mcp-path").write_text(secret_path)
