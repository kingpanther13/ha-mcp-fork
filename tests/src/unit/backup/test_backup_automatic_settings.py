"""``ha_manage_backup`` reads and changes Home Assistant's automatic-backup
settings and default backup location, as the Backups settings page does.

Core's backup integration answers (``_backup_snapshot_core``): the settings
with ``backup/config/info`` and ``backup/config/update``, the locations with
``backup/agents/info``. The default location is Supervisor's, which Core's
``hassio`` integration asks.
"""

from __future__ import annotations

from typing import Any

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant.test_util.aiohttp import AiohttpClientMocker

from ha_mcp._vendor.fastmcp import Client
from ha_mcp._vendor.fastmcp.exceptions import ToolError
from ha_mcp.client.rest_client import HomeAssistantClient
from ha_mcp.config import Settings
from ha_mcp.redaction import REDACTED_SET
from ha_mcp.tools.helpers import core_error_message
from ha_mcp.tools.tools_service import ServiceTools

from .._backup_core import backup_settings as backup_settings
from .._backup_core import manage_backup
from .._backup_snapshot_core import PASSWORD, REMOTE, BackupInstall
from .._backup_snapshot_core import backup_install as backup_install
from .._client_spies import sent_messages
from .._command_faults import dropped_on, pooled_socket, registry_lookup_failing
from .._real_server import build_server
from .._redaction_registry import clean_registry as clean_registry
from .._tool_errors import error_body, error_of

INFO = "backup/config/info"
UPDATE = "backup/config/update"
KEY = "AB12-CD34-EF56-GH78-IJ90-KL12-MN34"
# No schedule: Core would leave the timer of the next backup running.
CHANGE = {"create_backup": {"include_database": False}}

pytestmark = pytest.mark.usefixtures("backup_settings")


async def configure(client: HomeAssistantClient, **settings: Any) -> Any:
    return await manage_backup(client, scope="snapshot", action="configure", **settings)


async def stored(install: BackupInstall) -> dict[str, Any]:
    """The settings Core holds now."""
    config: dict[str, Any] = (await install.command(INFO))["config"]
    return config


async def test_configure_stores_the_settings_and_returns_cores_readback(
    core_client: HomeAssistantClient, backup_install: BackupInstall
) -> None:
    """The answer is what Home Assistant holds afterwards, not an echo of the
    request."""
    await backup_install.core()

    result = await configure(core_client, backup_settings=CHANGE)

    config = await stored(backup_install)
    assert config["create_backup"]["include_database"] is False
    assert result["backup_settings"] == config


async def test_core_refusal_comes_back_with_its_text_and_stores_nothing(
    core_client: HomeAssistantClient, backup_install: BackupInstall
) -> None:
    await backup_install.core()
    before = await stored(backup_install)
    settings = {"schedule": {"recurrence": "hourly"}}

    with pytest.raises(ToolError) as exc_info:
        await configure(core_client, backup_settings=settings)

    reply = await core_client.send_websocket_message({"type": UPDATE, **settings})
    assert core_error_message(reply["error"]) in error_of(exc_info)["message"]
    assert error_body(exc_info)["ha_error_code"] == reply["error_code"]
    assert await stored(backup_install) == before


async def test_a_change_that_got_no_answer_may_have_been_applied(
    hass: HomeAssistant,
    core_client: HomeAssistantClient,
    backup_install: BackupInstall,
) -> None:
    await backup_install.core()

    with (
        dropped_on(hass, UPDATE, await pooled_socket(core_client)),
        pytest.raises(ToolError) as exc_info,
    ):
        await configure(core_client, backup_settings=CHANGE)

    assert "may have been applied" in error_of(exc_info)["message"]


async def test_a_stored_change_whose_readback_fails_is_still_a_success(
    hass: HomeAssistant,
    core_client: HomeAssistantClient,
    backup_install: BackupInstall,
) -> None:
    await backup_install.core()

    with registry_lookup_failing(hass, INFO):
        result = await configure(core_client, backup_settings=CHANGE)

    config = await stored(backup_install)
    assert config["create_backup"]["include_database"] is False
    assert result["success"] is True
    assert any(INFO in warning for warning in result["warnings"])


async def test_list_returns_the_settings_and_locations_core_has(
    core_client: HomeAssistantClient, backup_install: BackupInstall
) -> None:
    """The keys ``configure`` takes and the ids ``locations`` takes."""
    await backup_install.core(remote=True)

    result = await manage_backup(core_client, scope="snapshot", action="list")

    assert result["backup_settings"] == await stored(backup_install)
    agents = (await backup_install.command("backup/agents/info"))["agents"]
    assert result["locations"] == agents
    assert REMOTE in [agent["agent_id"] for agent in result["locations"]]
    assert "default_backup_mount" not in result
    assert "available_folders" not in result


async def test_a_side_read_that_fails_keeps_the_list_and_says_so(
    hass: HomeAssistant,
    core_client: HomeAssistantClient,
    backup_install: BackupInstall,
) -> None:
    await backup_install.core()

    with registry_lookup_failing(hass, INFO):
        result = await manage_backup(core_client, scope="snapshot", action="list")

    assert result["success"] is True
    assert "backup_settings" not in result
    assert any(INFO in warning for warning in result["warnings"])


async def test_every_folder_the_list_names_can_be_backed_up(
    component_core_client: HomeAssistantClient, backup_install: BackupInstall
) -> None:
    """The names are those the running Core accepts, so none is refused."""
    await backup_install.supervisor()
    await backup_install.configure(password=PASSWORD)
    listing = await manage_backup(
        component_core_client, scope="snapshot", action="list"
    )

    result = await manage_backup(
        component_core_client,
        scope="snapshot",
        action="create",
        include_folders=listing["available_folders"],
    )

    assert listing["available_folders"]
    assert set(result["folders"]) == set(listing["available_folders"])


async def test_without_the_component_the_list_says_the_folder_names_need_it(
    core_client: HomeAssistantClient, backup_install: BackupInstall
) -> None:
    await backup_install.supervisor()

    result = await manage_backup(core_client, scope="snapshot", action="list")

    assert "available_folders" not in result
    [warning] = result["warnings"]
    assert "available_folders" in warning
    assert "component" in warning


@pytest.mark.parametrize(
    ("given", "sent"),
    [pytest.param("nas", "nas", id="mount"), pytest.param("", None, id="local")],
)
async def test_the_default_location_is_set_at_the_supervisor(
    core_client: HomeAssistantClient,
    backup_install: BackupInstall,
    aioclient_mock: AiohttpClientMocker,
    given: str,
    sent: str | None,
) -> None:
    supervisor = await backup_install.supervisor(mounts=("nas",), default_mount="nas")
    supervisor.default("post", "/mounts/options")

    result = await configure(core_client, default_backup_mount=given)

    posted = [
        data
        for method, url, data, _ in aioclient_mock.mock_calls
        if method.lower() == "post" and url.path == "/mounts/options"
    ]
    assert posted == [{"default_backup_mount": sent}]
    # What Supervisor answers afterwards, which this stand-in leaves at "nas".
    assert result["default_backup_mount"] == "nas"


async def test_the_list_names_the_supervisors_default_location(
    core_client: HomeAssistantClient, backup_install: BackupInstall
) -> None:
    await backup_install.supervisor(mounts=("nas",), default_mount="nas")

    result = await manage_backup(core_client, scope="snapshot", action="list")

    assert result["default_backup_mount"] == "nas"


async def test_a_refusal_names_the_settings_already_applied(
    core_client: HomeAssistantClient, backup_install: BackupInstall
) -> None:
    """Reported as a plain failure, the stored change would go unnoticed."""
    supervisor = await backup_install.supervisor()
    refusal = "Default backup mount nowhere does not exist"
    supervisor.default_refusal("post", "/mounts/options", refusal)

    with pytest.raises(ToolError) as exc_info:
        await configure(
            core_client, backup_settings=CHANGE, default_backup_mount="nowhere"
        )

    assert refusal in error_of(exc_info)["message"]
    assert error_body(exc_info)["applied"] == ["backup_settings"]
    config = await stored(backup_install)
    assert config["create_backup"]["include_database"] is False


RETENTION = [
    pytest.param({"retention": {"copies": 1, "days": None}}, id="all-locations"),
    pytest.param(
        {"agents": {"backup.local": {"retention": {"copies": 1, "days": None}}}},
        id="one-location",
    ),
]


@pytest.mark.parametrize("settings", RETENTION)
async def test_retention_is_refused_while_snapshots_may_not_be_deleted(
    core_client: HomeAssistantClient,
    backup_install: BackupInstall,
    settings: dict[str, Any],
) -> None:
    """Lowering it makes Home Assistant delete the snapshots an agent may not."""
    await backup_install.core()

    with sent_messages(core_client) as sent, pytest.raises(ToolError) as exc_info:
        await configure(core_client, backup_settings={**CHANGE, **settings})

    assert error_of(exc_info)["code"] == "VALIDATION_INVALID_PARAMETER"
    assert "enable_snapshot_delete" in error_of(exc_info)["message"]
    sent.assert_not_awaited()


@pytest.mark.parametrize("settings", RETENTION)
async def test_retention_is_stored_once_a_person_allows_snapshot_deletion(
    core_client: HomeAssistantClient,
    backup_install: BackupInstall,
    backup_settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
    settings: dict[str, Any],
) -> None:
    await backup_install.core()
    monkeypatch.setattr(backup_settings, "enable_snapshot_delete", True)

    await configure(core_client, backup_settings=settings)

    config = await stored(backup_install)
    held = config if "retention" in settings else config["agents"]["backup.local"]
    assert held["retention"]["copies"] == 1


@pytest.mark.parametrize("settings", RETENTION)
async def test_a_raw_command_cannot_change_retention_either(
    core_client: HomeAssistantClient,
    backup_install: BackupInstall,
    settings: dict[str, Any],
) -> None:
    await backup_install.core()

    with pytest.raises(ToolError, match="enable_snapshot_delete"):
        await ServiceTools(core_client, None).ha_call_service(
            ws_command=UPDATE, data=settings
        )

    assert (await stored(backup_install))["retention"]["copies"] is None


@pytest.mark.parametrize(
    ("command", "data"),
    [
        pytest.param(UPDATE, CHANGE, id="settings"),
        pytest.param(
            "supervisor/api",
            {
                "endpoint": "/mounts/options",
                "method": "post",
                "data": {"default_backup_mount": None},
            },
            id="default-location",
        ),
    ],
)
async def test_backup_read_only_covers_the_raw_settings_commands(
    core_client: HomeAssistantClient,
    backup_settings: Settings,
    monkeypatch: pytest.MonkeyPatch,
    command: str,
    data: dict[str, Any],
) -> None:
    """``configure`` is refused then; the command behind it did the same."""
    monkeypatch.setattr(backup_settings, "backup_read_only", True)

    with (
        sent_messages(core_client) as sent,
        pytest.raises(ToolError, match="backup_read_only"),
    ):
        await ServiceTools(core_client, None).ha_call_service(
            ws_command=command, data=data
        )

    sent.assert_not_awaited()


async def test_a_redaction_placeholder_is_not_written_over_the_key(
    core_client: HomeAssistantClient, backup_install: BackupInstall
) -> None:
    """Sending the list's settings back to change one would replace the key,
    after which no backup made earlier could be decrypted with it."""
    await backup_install.core()
    await backup_install.configure(password=KEY)

    with pytest.raises(ToolError) as exc_info:
        await configure(
            core_client,
            backup_settings={
                "create_backup": {"include_database": False, "password": REDACTED_SET}
            },
        )

    assert "create_backup.password" in error_of(exc_info)["message"]
    create = (await stored(backup_install))["create_backup"]
    assert (create["password"], create["include_database"]) == (KEY, True)


@pytest.mark.usefixtures("clean_registry")
@pytest.mark.parametrize("redact", [True, False], ids=["redacted", "flag-off"])
@pytest.mark.parametrize(
    "call",
    [
        pytest.param({"action": "list"}, id="list"),
        pytest.param(
            {
                "action": "configure",
                "backup_settings": {"create_backup": {"password": KEY}},
            },
            id="configure",
        ),
    ],
)
async def test_the_backup_key_is_shown_only_with_redaction_off(
    core_client: HomeAssistantClient,
    backup_install: BackupInstall,
    monkeypatch: pytest.MonkeyPatch,
    call: dict[str, Any],
    redact: bool,
) -> None:
    """The key decrypts every backup; the reply is what the MCP client reads."""
    await backup_install.core()
    await backup_install.configure(password=KEY)
    monkeypatch.setenv("REDACT_SECRETS", "true" if redact else "false")
    monkeypatch.setenv("ENABLE_TOOL_SEARCH", "false")
    server = build_server(monkeypatch, core_client)

    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "ha_manage_backup", {"scope": "snapshot", **call}
        )

    [block] = result.content
    shown = result.structured_content["backup_settings"]["create_backup"]["password"]
    assert shown == (REDACTED_SET if redact else KEY)
    assert (KEY in block.text) is not redact
