"""Fail a test in which a tool hides what Home Assistant said.

A tool returns Home Assistant's own answer and its own words for a refusal, with
the tool's fields and hints beside them (docs/agents/native-core-contracts.md).
``scripts/discarded_reply.py`` finds an answer that is thrown away in the source;
whether a kept one reaches the result shows only when the tool runs. In every
unit test a tool talks to real Core, so for each tool call:

- Home Assistant's answer to a write is in the result. No command is listed
  here: Core says which one wrote, by saving a store or calling a service before
  it answered. A REST or Supervisor request is a write unless it is a GET.
- Where Home Assistant refused a read or a write, its message is in the tool's
  error or result. ``expected_error_codes`` names the refusals a call is made to
  get, which are an answer to the tool's own question.
"""

from __future__ import annotations

import functools
import inspect
import json
from collections.abc import Callable, Generator, Iterator
from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import Any

import pytest


@dataclass
class _Call:
    """What Home Assistant told one tool call, each with the command."""

    answers: list[tuple[str, Any]] = field(default_factory=list)
    # The command, Core's message, and whether it says the thing does not exist.
    refusals: list[tuple[str, str, bool]] = field(default_factory=list)


_CALL: ContextVar[_Call | None] = ContextVar("call", default=None)
_EXPECTED: ContextVar[frozenset[str]] = ContextVar("expected", default=frozenset())
# The id and type of the command Core is handling, and the id of the last answer.
_HANDLED: ContextVar[tuple[int, str] | None] = ContextVar("handled", default=None)
_REPLIED: ContextVar[int] = ContextVar("replied", default=0)
# In a route for installs without the component, which is frozen as it is.
_FROZEN: ContextVar[bool] = ContextVar("frozen", default=False)
# How Core says something does not exist, or that it does not have the command,
# over WebSocket and REST. To a call that goes on and succeeds that is an answer.
_ABSENT = ("not_found", "unknown_command", 404)
# The server asks these to learn whether the component is there at all.
_HANDSHAKE = (
    ("ha_mcp_tools/info", {}),
    ("config_entries/get", {"domain": "ha_mcp_tools"}),
)
_hidden: list[str] = []
_wrote: set[tuple[int, str] | None] = set()


def _values(result: Any) -> Iterator[Any]:
    """``result`` and everything in it."""
    yield result
    if isinstance(result, dict):
        result = result.values()
    elif not isinstance(result, (list, tuple)):
        return
    for value in result:
        yield from _values(value)


def _same_kind(answer: dict[str, Any], row: Any) -> bool:
    """Whether ``row`` has every field of ``answer``: the same thing, as a later
    write or a readback left it."""
    return isinstance(row, dict) and all(
        key in row and (not isinstance(value, dict) or _same_kind(value, row[key]))
        for key, value in answer.items()
    )


def _missing(answer: Any, held: list[Any]) -> list[str]:
    """The parts of ``answer`` that are nowhere in ``held``, by their keys. A
    value that says nothing (null, an empty list) is not looked for."""
    if answer in (None, "", [], {}) or any(answer == value for value in held):
        return []
    if isinstance(answer, dict) and any(_same_kind(answer, row) for row in held):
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


def _said(outcome: Any) -> list[Any]:
    """Everything in a tool's result, or in the error it raised."""
    if isinstance(outcome, BaseException):
        try:
            return list(_values(json.loads(str(outcome))))
        except ValueError:
            return [str(outcome)]
    return list(_values(getattr(outcome, "structured_content", None) or outcome))


def _check(tool: str, call: _Call, outcome: Any) -> None:
    held = _said(outcome)
    failed = isinstance(outcome, BaseException)
    if not failed:
        _hidden.extend(
            f"{tool}: answer to {command}: {', '.join(missing)}"
            for command, answer in call.answers
            if (missing := _missing(answer, held))
        )
    texts = [value for value in held if isinstance(value, str)]
    silent = [
        (command, message, absent)
        for command, message, absent in call.refusals
        if not any(message in text for text in texts)
    ]
    # An absence explains a failure only where no other refusal does.
    unexplained = failed and len(silent) == len(call.refusals)
    _hidden.extend(
        f"{tool}: refusal of {command} ({'failed' if failed else 'succeeded'}): "
        f"{message}"
        for command, message, absent in silent
        if unexplained or not absent
    )


def _checked(log_tool_usage: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """``log_tool_usage``, which every tool carries, with the check around it."""

    def decorate(func: Any) -> Any:
        tool = log_tool_usage(func)

        @functools.wraps(tool)
        async def checked(*args: Any, **kwargs: Any) -> Any:
            call = _Call()
            token = _CALL.set(call)
            try:
                result = await tool(*args, **kwargs)
            except Exception as error:
                _check(func.__name__, call, error)
                raise
            finally:
                _CALL.reset(token)
            _check(func.__name__, call, result)
            return result

        return checked

    return decorate


def _answered(command: str, answer: Any) -> None:
    if command.startswith("ha_mcp_tools/") and isinstance(answer, dict):
        # The component's own flags stand beside what Core answered it.
        answer = {k: v for k, v in answer.items() if isinstance(v, (dict, list))}
    if (call := _CALL.get()) is not None and not _FROZEN.get():
        call.answers.append((command, answer))


def _refused(command: str, code: str | int | None, message: str) -> None:
    call = _CALL.get()
    if call is None or _FROZEN.get() or code in _EXPECTED.get():
        return
    call.refusals.append((command, message, code in _ABSENT))


def _frozen(no_component_only: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """``no_component_only``, which every such route carries."""

    def decorate(func: Any) -> Any:
        route = no_component_only(func)
        if not inspect.iscoroutinefunction(route):
            return route

        @functools.wraps(route)
        async def frozen(*args: Any, **kwargs: Any) -> Any:
            token = _FROZEN.set(True)
            try:
                return await route(*args, **kwargs)
            finally:
                _FROZEN.reset(token)

        return frozen

    return decorate


# Around Core: which command writes.


def _noted(write: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(write)
    def noted(*args: Any, **kwargs: Any) -> Any:
        _wrote.add(_HANDLED.get())
        return write(*args, **kwargs)

    return noted


def _handled(async_handle: Callable[..., None]) -> Callable[..., None]:
    @functools.wraps(async_handle)
    def handled(connection: Any, msg: Any) -> None:
        token = _HANDLED.set((msg.get("id"), msg.get("type")))
        try:
            async_handle(connection, msg)
        finally:
            _HANDLED.reset(token)

    return handled


# Around the server's client: what was answered.


def _replied(command_reply: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(command_reply)
    def replied(response: dict[str, Any]) -> Any:
        _REPLIED.set(response.get("id", 0))
        return command_reply(response)

    return replied


def _sent(send_command: Callable[..., Any]) -> Callable[..., Any]:
    from ha_mcp.client.exceptions import HomeAssistantCommandError

    @functools.wraps(send_command)
    async def sent(client: Any, command: str, /, **kwargs: Any) -> Any:
        try:
            reply = await send_command(client, command, **kwargs)
        except HomeAssistantCommandError as refusal:
            if (command, kwargs) not in _HANDSHAKE:
                _refused(command, refusal.code, str(refusal))
            raise
        # A Supervisor request is recorded by its HTTP method instead. A service
        # that returns a response is a read: its call has nothing else to say.
        if (
            (_REPLIED.get(), command) in _wrote
            and command != "supervisor/api"
            and not kwargs.get("return_response")
        ):
            _answered(command, reply.get("result"))
        return reply

    return sent


def _expecting(run_ws_command: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(run_ws_command)
    async def expecting(client: Any, message: dict[str, Any], **kwargs: Any) -> Any:
        token = _EXPECTED.set(kwargs.get("expected_error_codes", frozenset()))
        try:
            return await run_ws_command(client, message, **kwargs)
        finally:
            _EXPECTED.reset(token)

    return expecting


def _requested(request: Callable[..., Any]) -> Callable[..., Any]:
    """Core's REST API and Supervisor's: both take the method and the endpoint."""
    from ha_mcp.client.exceptions import HomeAssistantAPIError

    @functools.wraps(request)
    async def requested(client: Any, *args: Any, **kwargs: Any) -> Any:
        # ``_request`` names the method first, the Supervisor call the endpoint.
        method, endpoint = sorted(args[:2], key=lambda part: part.startswith("/"))
        try:
            reply = await request(client, *args, **kwargs)
        except HomeAssistantAPIError as refusal:
            said = (refusal.response_data or {}).get("message")
            if isinstance(said, str) and said:
                _refused(f"{method} {endpoint}", refusal.status_code, said)
            raise
        if method.upper() != "GET":
            _answered(f"{method} {endpoint}", reply)
        return reply

    return requested


def pytest_configure(config: pytest.Config) -> None:
    """Before any tool module is imported: each takes ``log_tool_usage`` then."""
    from homeassistant.components.websocket_api import ActiveConnection
    from homeassistant.core import ServiceRegistry
    from homeassistant.helpers.storage import Store

    from ha_mcp.client import websocket_client
    from ha_mcp.client.rest_client import HomeAssistantClient
    from ha_mcp.client.websocket_client import HomeAssistantWebSocketClient
    from ha_mcp.tools import app_supervisor_calls, helpers, no_component

    for owner, name, wrap in (
        (Store, "async_save", _noted),
        (Store, "async_delay_save", _noted),
        (ServiceRegistry, "async_call", _noted),
        (ActiveConnection, "async_handle", _handled),
        (websocket_client, "command_reply", _replied),
        (HomeAssistantWebSocketClient, "send_command", _sent),
        (HomeAssistantClient, "run_ws_command", _expecting),
        (HomeAssistantClient, "_request", _requested),
        (app_supervisor_calls, "_supervisor_api_call_once", _requested),
        (helpers, "log_tool_usage", _checked),
        (no_component, "no_component_only", _frozen),
    ):
        setattr(owner, name, wrap(getattr(owner, name)))


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item: pytest.Item) -> Generator[None]:
    _hidden.clear()
    _wrote.clear()
    result = yield
    if _hidden:
        pytest.fail(
            "A tool hid what Home Assistant said. Return the answer, or its own "
            "words for a refusal, as they came, with the tool's own fields and "
            "hints beside them (docs/agents/native-core-contracts.md):\n"
            + "\n".join(f"HIDDEN {line}" for line in dict.fromkeys(_hidden)),
            pytrace=False,
        )
    return result
