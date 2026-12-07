import json
import shutil
import sys
from pathlib import Path

# The seed contributes only HA's local account and onboarding records. Marketplace
# discovers integrations from scratch. No component, entry, or wheel is staged.
config = Path(sys.argv[1])
storage = config / ".storage"
storage.mkdir(parents=True)
source = Path("tests/initial_test_state/.storage")
for name in ("auth", "auth_provider.homeassistant", "onboarding", "http"):
    shutil.copyfile(source / name, storage / name)
for path in source.glob("frontend.user_data_*"):
    profile = json.loads(path.read_text())
    profile["data"].setdefault("language", {})["language"] = "en"
    (storage / path.name).write_text(json.dumps(profile))
(config / "configuration.yaml").write_text("default_config:\nlogger:\n  logs:\n    custom_components.ha_mcp_tools: debug\n")
