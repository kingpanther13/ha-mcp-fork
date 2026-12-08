"""Run uv for the in-process server's install (blocking)."""

from __future__ import annotations

import logging
import subprocess
from urllib.parse import urlparse

# The installer's output stays under the logger the install error names.
_LOGGER = logging.getLogger(f"{__package__}.embedded_server")

# Upper bound for ONE uv install attempt. Generous (a cold ARM wheel build
# is slow but finite) and bounded, so a wedged uv cannot hold the
# process-wide tracked-install slot — and with it the next bring-up —
# forever. The extra-index fallback can spend this twice.
_UV_INSTALL_TIMEOUT_SECONDS = 1800


def install_with_index_fallback(
    spec: str, args: list[str], env: dict[str, str]
) -> str | None:
    """Run the install; None on success, else uv's stderr."""
    stderr = _run_uv_install(args, env)
    if stderr is None:
        return None

    # install_package's extra-index fallback, mirrored: uv treats a failing
    # extra index as FATAL where pip merely skips it, so a wheels-index
    # outage would otherwise fail a bring-up that PyPI could satisfy on its
    # own. When the error names an extra-index host, retry with that host
    # dropped. Matched on host because wheel files may live outside the
    # index path. The warning names the failing HOSTS rather than the
    # configured URLs (which can carry credentials); uv's own stderr is
    # included as-is, exactly as install_package logs it.
    extra_urls = env.get("UV_EXTRA_INDEX_URL", "").split()
    failing = {
        url: host for url in extra_urls if (host := _url_host(url)) and host in stderr
    }
    if not failing:
        return stderr
    _LOGGER.warning(
        "Could not install %r using extra index host %s: %s; retrying without it",
        spec,
        ", ".join(failing.values()),
        stderr,
    )
    retry_env = env.copy()
    if remaining := [url for url in extra_urls if url not in failing]:
        retry_env["UV_EXTRA_INDEX_URL"] = " ".join(remaining)
    else:
        del retry_env["UV_EXTRA_INDEX_URL"]
    return _run_uv_install(args, retry_env)


def _url_host(url: str) -> str | None:
    """Host of ``url``, or None when it cannot be parsed.

    ``urlparse().hostname`` RAISES on a malformed URL (``ValueError:
    Invalid IPv6 URL`` for an unclosed bracket), and the one caller runs on
    the INSTALL-FAILURE path — where an operator's typo'd
    ``UV_EXTRA_INDEX_URL`` entry would replace uv's real stderr with a
    traceback from the error handler.
    """
    try:
        return urlparse(url).hostname
    except ValueError:
        return None


def _run_uv_install(args: list[str], env: dict[str, str]) -> str | None:
    """Run one uv install attempt; return None on success, else its stderr.

    Bounded by ``_UV_INSTALL_TIMEOUT_SECONDS``: this runs inside the
    process-wide tracked-install slot, and the extra-index fallback can run
    it twice, so a wedged uv would otherwise pin an executor thread (and
    block the next bring-up) with no upper bound. The budget is deliberately
    generous — a cold ARM wheel build is slow but finite.
    """
    try:
        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            check=False,
            env=env,
            timeout=_UV_INSTALL_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.SubprocessError) as err:
        return f"{type(err).__name__}: {err}"
    if result.returncode != 0:
        return (result.stderr or "").strip() or f"exit code {result.returncode}"
    return None
