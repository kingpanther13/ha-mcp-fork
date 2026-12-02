"""Fork-only live checks for the December manage-app candidate."""

import asyncio
import html
import json
import re
import uuid
from urllib.parse import urlencode

import pytest
from haos_runtime import is_haos_inaddon_mode

from ..utilities.assertions import parse_mcp_result, safe_call_tool
from .test_addon_lifecycle import _get_addon_detail, _resolve_slug

pytestmark = [pytest.mark.haos_only, pytest.mark.timeout(1100)]


@pytest.fixture(autouse=True)
async def verify_december(ha_client):
    version = (await ha_client.get_config())["version"]
    assert version.startswith("2026.12."), version


async def call(client, tool="ha_manage_app", **args):
    result = parse_mcp_result(await client.call_tool(tool, args, timeout=590))
    if not result.get("success"):
        pytest.fail(f"{tool} on {args.get('slug')} failed: HTTP {result.get('status_code')}, operation {args.get('action', args.get('path'))}")
    return result


async def install(client, slug, start=False):
    installed = (await call(client, "ha_get_app"))["addons"]
    if not any(item["slug"] == slug for item in installed):
        await call(client, slug=slug, action="install")
    detail = await _get_addon_detail(client, slug)
    if start and detail.get("state") != "started":
        await call(client, slug=slug, action="start")
    return detail


async def test_inventory(mcp_client):
    apps = (await call(mcp_client, "ha_get_app"))["addons"]
    for app in apps:
        detail = await _get_addon_detail(mcp_client, app["slug"])
        assert detail.get("version") and detail["name"] == app["name"]
        assert isinstance(detail.get("options"), dict), app["name"]
    assert {"Node-RED", "ESPHome Device Builder", "AppDaemon", "MQTT IO", "Mosquitto broker", "Matter Server"} <= {a["name"] for a in apps}


async def test_node_red_flows(mcp_client):
    slug = await _resolve_slug(mcp_client, "Node-RED")
    routes = [{"port": 1880}] if is_haos_inaddon_mode() else [{}, {"port": 1880}]
    for route in routes:
        data = await call(mcp_client, slug=slug, path="/flows", **route)
        assert data["status_code"] == 200 and isinstance(data["response"], list)


async def test_esphome_protocol(mcp_client):
    slug = await _resolve_slug(mcp_client, "ESPHome Device Builder")
    if is_haos_inaddon_mode():
        # The bake leaves this app's direct interface closed.
        detail = await _get_addon_detail(mcp_client, slug)
        assert detail["state"] == "started"
        await call(mcp_client, slug=slug, configuration={"auto_update": detail["auto_update"]})
        return
    headers = {"Accept": "application/json, text/event-stream"}

    async def rpc(message):
        r = await call(mcp_client, slug=slug, path="/api/mcp", method="POST", debug=True,
                       request_headers=headers, body={"jsonrpc": "2.0", **message})
        session = r["_debug"]["response_headers"].get("mcp-session-id")
        if session:
            headers["Mcp-Session-Id"] = session
        body = r["response"]
        if isinstance(body, str):
            for line in body.splitlines():
                if line.startswith("data:"):
                    return json.loads(line[5:])
        return body

    greeting = await rpc({"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "dev-verification", "version": "1"}}})
    assert greeting["result"]["serverInfo"]["name"]
    headers["MCP-Protocol-Version"] = greeting["result"]["protocolVersion"]
    await rpc({"method": "notifications/initialized"})
    tools = (await rpc({"id": 2, "method": "tools/list", "params": {}}))["result"]["tools"]
    assert tools and all(t["name"] for t in tools)
    assert "list_devices" in {t["name"] for t in tools}
    devices = await rpc({"id": 3, "method": "tools/call", "params": {"name": "list_devices", "arguments": {}}})
    assert devices.get("error") is None
    assert devices["result"].get("isError") is not True
    assert "content" in devices["result"]



async def test_dao_form(mcp_client):
    slug = "94e386ba_day_ahead_opt"
    await call(mcp_client, action="add_repository", repository="https://github.com/corneel27/day-ahead")
    await install(mcp_client, slug, start=True)
    routes = [{"port": 5000}] if is_haos_inaddon_mode() else [{}, {"port": 5000}]

    async def read(route):
        for _ in range(50):
            r = await safe_call_tool(mcp_client, "ha_manage_app", {"slug": slug, "path": "/v2/config", **route})
            body = r.get("response")
            match = re.search(r'<textarea\b[^>]*name="config"[^>]*>(.*?)</textarea>', body, re.S) if isinstance(body, str) else None
            if match:
                return json.loads(html.unescape(match[1]))
            await asyncio.sleep(2)
        pytest.fail("DAO config form did not become readable")

    async def save(obj, route):
        r = await call(mcp_client, slug=slug, path="/v2/config", method="POST",
                       body=urlencode({"config": json.dumps(obj)}),
                       request_headers={"Content-Type": "application/x-www-form-urlencoded"}, **route)
        assert r["status_code"] == 200

    config = await read(routes[0])
    original = config["graphics"]["style"]
    try:
        for i, route in enumerate(routes):
            style = "classic" if config["graphics"]["style"] != "classic" else "default"
            config["graphics"]["style"] = style
            await save(config, route)
            assert (await read(routes[(i + 1) % len(routes)]))["graphics"]["style"] == style
    finally:
        config["graphics"]["style"] = original
        await save(config, routes[0])
        assert (await read(routes[-1]))["graphics"]["style"] == original


async def test_file_editor_form(mcp_client):
    if is_haos_inaddon_mode():
        pytest.skip("File editor exposes authenticated ingress in this installation")
    slug = "core_configurator"
    await install(mcp_client, slug, start=True)
    filename = "/homeassistant/ha-mcp-live-" + uuid.uuid4().hex + ".txt"
    content = "December form round trip\n"
    for _ in range(45):
        result = await safe_call_tool(mcp_client, "ha_manage_app", {"slug": slug, "path": "/"})
        if result.get("status_code") == 200:
            break
        await asyncio.sleep(2)
    saved = await call(mcp_client, slug=slug, path="/api/save", method="POST",
                       request_headers={"Content-Type": "application/x-www-form-urlencoded"},
                       body=urlencode({"filename": filename, "text": content}))
    receipt = json.loads(saved["response"]) if isinstance(saved["response"], str) else saved["response"]
    assert receipt["error"] is False and receipt["file"] == filename
    read = await call(mcp_client, slug=slug, path="/api/file?" + urlencode({"filename": filename}))
    assert read["response"] == content


@pytest.mark.parametrize(("repo", "name"), [
    ("https://github.com/blakeblackshear/frigate-hass-addons", "Frigate"),
    ("https://github.com/zigbee2mqtt/hassio-zigbee2mqtt", "Zigbee2MQTT"),
])
async def test_historical_installed_apps(mcp_client, repo, name):
    if is_haos_inaddon_mode():
        pytest.skip("Historical install-only cases exercise the same Supervisor store")
    await call(mcp_client, action="add_repository", repository=repo)
    apps = (await call(mcp_client, "ha_get_app", source="available", query=name))["addons"]
    slug = next(a["slug"] for a in apps if a["name"] == name)
    detail = await install(mcp_client, slug)
    assert detail["version"] and isinstance(detail["options"], dict)


async def test_native_session_with_ordinary_install_credentials(mcp_client):
    slug = "core_ssh"
    await install(mcp_client, slug, start=True)
    if is_haos_inaddon_mode():
        # This fork-only build always takes the supported Core ingress route.
        result = await safe_call_tool(mcp_client, "ha_manage_app", {"slug": slug, "path": "/"})
        error = result.get("error") or {}
        assert "unauthorized" in json.dumps(error).lower(), (error.get("code"), result.get("status_code"))
        print("December app-install native ingress session refused: unauthorized")
        return
    for _ in range(45):
        result = await safe_call_tool(mcp_client, "ha_manage_app", {"slug": slug, "path": "/"})
        if result.get("status_code") == 200 and isinstance(result.get("response"), str) and "<html" in result["response"].lower():
            print("December signed-in native ingress: Terminal & SSH web UI returned HTML and HTTP 200")
            return
        await asyncio.sleep(2)
    pytest.fail("The native ingress web terminal did not return its HTML page")


async def test_december_agent_query_values(mcp_client):
    slug = await _resolve_slug(mcp_client, "Node-RED")
    access = {"port": 1880} if is_haos_inaddon_mode() else {}
    label = "ha-mcp-3283-" + uuid.uuid4().hex
    nodes = [
        {"id": "a" + label, "type": "http in", "url": "/" + label, "method": "get", "wires": [["b" + label]]},
        {"id": "b" + label, "type": "change", "rules": [{"t": "set", "p": "payload", "pt": "msg", "to": "req.query", "tot": "msg"}], "wires": [["c" + label]]},
        {"id": "c" + label, "type": "http response", "wires": []},
    ]
    reply = await call(mcp_client, slug=slug, path="/flow", method="POST", body={"label": label, "nodes": nodes}, **access)
    flow = reply["response"]["id"]
    try:
        path = "/endpoint/" + label + "?label=CI+%26+QA&plus=A%2BB&tag=%23value"
        for _ in range(20):
            result = await safe_call_tool(mcp_client, "ha_manage_app", {"slug": slug, "path": path, **access})
            if result.get("status_code") == 200:
                break
            await asyncio.sleep(1)
        assert result.get("response") == {"label": "CI & QA", "plus": "A+B", "tag": "#value"}, result.get("status_code")
    finally:
        removed = await call(mcp_client, slug=slug, path="/flow/" + flow, method="DELETE", **access)
        assert removed["status_code"] == 204
