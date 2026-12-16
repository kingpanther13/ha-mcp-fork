"""Run only on the disposable embedded HA dev runner, with no tunnels."""
import asyncio
import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse

import httpx2
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamable_http_client
from test_constants import TEST_TOKEN

url = json.loads(Path(os.environ["DEVENV_TARGETS"]).read_text())
assert urlparse(url["ha"]).hostname in ("localhost", "127.0.0.1")
assert url["mcp"] == url["ha"]
entry = "ha_mcp_tools-e2e_embedded_ha_mcp_server_entry"


def report(*parts):
    print("3380", *parts, flush=True)


@asynccontextmanager
async def connect(path, *, core=False):
    headers = {"Authorization": f"Bearer {TEST_TOKEN}"} if core else {}
    async with (
        httpx2.AsyncClient(headers=headers, timeout=90, trust_env=False, verify=False) as http,
        streamable_http_client(url["ha"] + path, http_client=http) as (read, write),
        ClientSession(read, write) as session,
    ):
        init = await session.initialize()
        report("connection", "Core" if core else "embedded", init.protocol_version)
        yield session


def state_result(data):
    assert "sun.sun" in json.dumps(data), "sun entity missing"
    assert "state" in json.dumps(data), "no state"
    assert not data.get("isError"), "unexpected inner error"
    assert "structuredContent" in data, list(data)
    assert "is_error" not in data and "structured_content" not in data
    report("sun.sun state read, LLM result keys", sorted(data))


def inner(response, *, error=False):
    if response.is_error != error:
        report("unexpected error flag", response.is_error, "expected", error,
               "preview", response.content[0].text.replace(TEST_TOKEN, "[redacted]")[:220])
        raise AssertionError("unexpected error flag")
    return json.loads(response.content[0].text)


async def main():
    async with connect(url["mcp_path"]) as embedded:
        tools = (await embedded.list_tools()).tools
        bad = [tool.name for tool in tools if tool.input_schema.get("type") != "object"]
        report("embedded catalog", len(tools), "non-object schemas", bad)
        assert len(tools) > 60 and not bad
        assert not (await embedded.call_tool("ha_get_state", {"entity_id": "sun.sun"})).is_error
        setup = await embedded.call_tool("ha_set_integration", {"domain": "mcp_server", "config": {}})
        info = setup.structured_content or {}
        report("Core MCP Server config flow", "error" if setup.is_error else "returned",
               info.get("success"), info.get("entry_state"), list(info))
        if setup.is_error:
            report("config flow diagnostic", setup.content[0].text.replace(TEST_TOKEN, "[redacted]")[:240])
        expected = {t.name for t in tools if (t.meta or {}).get("ha_mcp",{}).get("llm_api_exposed")}
        report("exposed via stamps", len(expected))
    await asyncio.sleep(3)
    async with connect("/api/mcp/" + entry, core=True) as full:
        catalog = (await full.list_tools()).tools
        names = {t.name for t in catalog}
        report("full catalog", len(names), "missing", sorted(expected - names),
               "unexpected", sorted(names - expected))
        assert "ha_get_state" in names and "ha_restart" not in names
        assert not {t.name for t in catalog if t.input_schema.get("type") != "object"}
        state_result(inner(await full.call_tool("ha_get_state", {"entity_id": "sun.sun"})))
    async with connect("/api/mcp/" + entry + "-toolsearch", core=True) as search:
        listed = (await search.list_tools()).tools
        names = {t.name for t in listed}
        report("search catalog", len(names), "dispatchers", sorted(names & {"ha_search_tools","ha_call_tool"}))
        assert {"ha_search_tools", "ha_call_tool"} <= names and "ha_restart" not in names
        detail = inner(await search.call_tool("ha_search_tools", {"tools": ["ha_get_state"]}))
        assert any(t["name"] == "ha_get_state" and t["input_schema"]["type"] == "object"
                   for t in detail["results"])
        state_result(inner(await search.call_tool("ha_call_tool", {"name": "ha_get_state", "arguments": {"entity_id": "sun.sun"}})))
        # Look up a hidden name without ever invoking a mutating tool.
        hidden = await search.call_tool("ha_search_tools", {"tools": ["ha_restart"]})
        report("hidden name lookup is an error", hidden.is_error)
        assert hidden.is_error
        unknown = inner(await search.call_tool("ha_call_tool", {"name": "ha_no_such_3380", "arguments": {}}), error=True)
        assert "Unknown tool" in unknown.get("error", "")
        report("unknown call correctly rejected")
    report("live checks complete")


try:
    asyncio.run(main())
except BaseException as exc:
    def explain(e):
        if isinstance(e, BaseExceptionGroup):
            for child in e.exceptions:
                explain(child)
        else:
            report("failure", type(e).__name__, str(e).replace(TEST_TOKEN, "[redacted]").replace(url["mcp_path"], "[local]")[:260])
    explain(exc)
    raise
