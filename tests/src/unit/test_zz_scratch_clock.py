"""Throwaway reproduction for the Codex/CodeRabbit clock finding on #3260."""

from __future__ import annotations

import time
from datetime import UTC, datetime
from typing import Any

import httpx2
import pytest
from joserfc import jwt
from joserfc.jwk import RSAKey

from ha_mcp.cloudflare_access import guard_middleware

_NOW = datetime(2026, 1, 1, tzinfo=UTC)
_ISSUER = "https://myteam.cloudflareaccess.com"
_AUD = "aud"
_KEY = RSAKey.generate_key(2048, parameters={"kid": "k1"})


def _client() -> httpx2.AsyncClient:
    def handler(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, json={"keys": [_KEY.as_dict(private=False)]})

    return httpx2.AsyncClient(transport=httpx2.MockTransport(handler))


async def _status(token: str) -> int:
    [(cls, args, kwargs)] = guard_middleware("myteam", _AUD, _client())
    sent: list[dict[str, Any]] = []

    async def app(scope: Any, receive: Any, send: Any) -> None:
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b""})

    async def send(message: dict[str, Any]) -> None:
        sent.append(message)

    async def receive() -> dict[str, Any]:
        return {"type": "http.request"}

    scope = {"type": "http", "path": "/p", "client": ("172.30.33.4", 1),
             "headers": [(b"cf-ray", b"1"), (b"cf-access-jwt-assertion", token.encode())]}
    await cls(app, *args, **kwargs)(scope, receive, send)
    return int(sent[0]["status"])


def _token_expiring_in(seconds: int, now: float) -> str:
    body = {"iss": _ISSUER, "aud": [_AUD], "exp": int(now) + seconds}
    return jwt.encode({"alg": "RS256", "kid": "k1"}, body, _KEY)


async def test_scratch_wall_clock_pause_expires_a_token() -> None:
    """Old helper shape: exp from the wall clock; a pause past exp turns 200 into 403."""
    token = _token_expiring_in(2, time.time())
    time.sleep(2.5)
    assert await _status(token) == 403  # pause expired a wall-clock token


@pytest.mark.freeze_time(_NOW, tick=True)
async def test_scratch_ticking_frozen_clock_pause() -> None:
    token = _token_expiring_in(2, _NOW.timestamp())
    time.sleep(2.5)
    assert await _status(token) == 403  # tick=True still lets the pause expire it


@pytest.mark.freeze_time(_NOW)
async def test_scratch_fully_frozen_clock_pause() -> None:
    token = _token_expiring_in(2, _NOW.timestamp())
    time.sleep(2.5)
    assert await _status(token) == 200  # a fully frozen clock ignores the pause
