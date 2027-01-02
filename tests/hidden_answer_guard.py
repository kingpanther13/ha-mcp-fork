"""Fail a test in which a tool hides what Home Assistant answered to a write.

A tool returns Home Assistant's own answer, with its own fields beside it
(docs/agents/native-core-contracts.md). ``scripts/discarded_reply.py`` finds an
answer that is thrown away in the source; whether a kept one reaches the result
shows only when the tool runs. In every unit test a tool talks to real Core, so
each answer to a write must be in the result of the tool call that sent it.

No command is listed here. Core says which one wrote: it saved a store or called
a service before it answered. A REST or Supervisor request is a write unless it
is a GET. A refused write, and a call that fails, are not checked.
"""

from __future__ import annotations

import functools
from collections.abc import Callable, Generator, Iterator
from contextvars import ContextVar
from typing import Any

import pytest

# What the running tool call was answered: the command and its answer.
_ANSWERS: ContextVar[list[tuple[str, Any]] | None] = ContextVar("answers", default=None)
_hidden: list[str] = []
_writes = 0


def _values(result: Any) -> Iterator[Any]:
    """``result`` and everything in it."""
    yield result
    if isinstance(result, dict):
        result = result.values()
    elif not isinstance(result, (list, tuple)):
        return
    for value in result:
        yield from _values(value)


def _missing(answer: Any, held: list[Any]) -> list[str]:
    """The parts of ``answer`` that are nowhere in ``held``, by their keys. A
    value that says nothing (null, an empty list) is not looked for."""
    if answer in (None, "", [], {}) or any(answer == value for value in held):
        return []
    if isinstance(answer, dict):
        return [
            f"{key}{'.' if part else ''}{part}"
            for key, value in answer.items()
            for part in _missing_field(key, value, held)
        ]
    if isinstance(answer, list):
        return [part for item in answer for part in _missing(item, held)]
    return [""]


def _missing_field(key: str, value: Any, held: list[Any]) -> list[str]:
    """As ``_missing``, but a number or a flag counts only under its own key."""
    if isinstance(value, (dict, list, str)) or value is None:
        return _missing(value, held)
    return (
        []
        if any(isinstance(row, dict) and row.get(key) == value for row in held)
        else [""]
    )


def _record(command: str, answer: Any) -> None:
    if (answers := _ANSWERS.get()) is not None:
        answers.append((command, answer))


def _checked(log_tool_usage: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """``log_tool_usage``, which every tool carries, with the check around it."""

    def decorate(func: Any) -> Any:
        tool = log_tool_usage(func)

        @functools.wraps(tool)
        async def checked(*args: Any, **kwargs: Any) -> Any:
            answers: list[tuple[str, Any]] = []
            token = _ANSWERS.set(answers)
            try:
                result = await tool(*args, **kwargs)
            finally:
                _ANSWERS.reset(token)
            held = list(_values(getattr(result, "structured_content", None) or result))
            _hidden.extend(
                f"{func.__name__} leaves out of Home Assistant's answer to "
                f"{command}: {', '.join(missing)}"
                for command, answer in answers
                if (missing := _missing(answer, held))
            )
            return result

        return checked

    return decorate


def _counting(write: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(write)
    def counted(*args: Any, **kwargs: Any) -> Any:
        global _writes
        _writes += 1
        return write(*args, **kwargs)

    return counted


def pytest_configure(config: pytest.Config) -> None:
    """Wrap Core's two ways to write and the server's ways to ask. Before any
    tool module is imported: each takes ``log_tool_usage`` then."""
    from homeassistant.core import ServiceRegistry
    from homeassistant.helpers.storage import Store

    from ha_mcp.client.rest_client import HomeAssistantClient
    from ha_mcp.client.websocket_client import HomeAssistantWebSocketClient
    from ha_mcp.tools import app_supervisor_calls, helpers

    for owner, name in (
        (Store, "async_save"),
        (Store, "async_delay_save"),
        (ServiceRegistry, "async_call"),
    ):
        setattr(owner, name, _counting(getattr(owner, name)))

    send = HomeAssistantWebSocketClient.send_command

    @functools.wraps(send)
    async def send_command(self: Any, command_type: str, /, **kwargs: Any) -> Any:
        before = _writes
        reply = await send(self, command_type, **kwargs)
        # Supervisor's own writes are recorded below, by their HTTP method.
        if _writes > before and command_type != "supervisor/api":
            _record(command_type, reply.get("result"))
        return reply

    request = HomeAssistantClient._request

    @functools.wraps(request)
    async def _request(self: Any, method: str, endpoint: str, **kwargs: Any) -> Any:
        reply = await request(self, method, endpoint, **kwargs)
        if method != "GET":
            _record(f"{method} {endpoint}", reply)
        return reply

    once = app_supervisor_calls._supervisor_api_call_once

    @functools.wraps(once)
    async def supervisor(client: Any, endpoint: str, method: str, *rest: Any) -> Any:
        reply = await once(client, endpoint, method, *rest)
        if method.upper() != "GET":
            _record(f"{method} {endpoint}", reply)
        return reply

    setattr(HomeAssistantWebSocketClient, "send_command", send_command)
    setattr(HomeAssistantClient, "_request", _request)
    setattr(app_supervisor_calls, "_supervisor_api_call_once", supervisor)
    setattr(helpers, "log_tool_usage", _checked(helpers.log_tool_usage))


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item: pytest.Item) -> Generator[None]:
    _hidden.clear()
    result = yield
    if _hidden:
        pytest.fail(
            "A tool hid what Home Assistant answered to a write. Return the "
            "answer as it came, with the tool's own fields beside it "
            "(docs/agents/native-core-contracts.md):\n" + "\n".join(_hidden),
            pytrace=False,
        )
    return result
