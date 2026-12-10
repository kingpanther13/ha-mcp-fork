import json
import logging
import sys
import threading
import time


def observe():
    http = logging.getLogger("mcp.server.streamable_http")
    manager = logging.getLogger("mcp.server.streamable_http_manager")
    fast = logging.getLogger("fastmcp")
    for _ in range(1800):
        if (any(type(f).__name__ == "StatelessSessionLogFilter" for f in http.filters) and
                any(type(f).__name__ == "SessionDisconnectLogFilter" for f in manager.filters)):
            break
        time.sleep(.05)
    else:
        return
    import anyio
    def session(value):
        r = http.makeRecord(http.name, logging.INFO, "", 0, "Terminating session: %s", (value,), None)
        return bool(http.filter(r))

    def crash(exc):
        r = manager.makeRecord(manager.name, logging.ERROR, "", 0, "Session crashed", (), (type(exc), exc, None))
        return [bool(manager.filter(r)), r.levelname, r.getMessage(), r.exc_info is not None]

    result = dict(handlers=[type(h).__name__ for h in fast.handlers],
                  rich=any(getattr(h, "rich_tracebacks", False) for h in fast.handlers),
                  propagate=fast.propagate,
                  levels=[log.getEffectiveLevel() for log in (logging.getLogger(), fast, http, manager)],
                  stateless=session(None), identified=session("real-session"),
                  disconnect=crash(anyio.ClosedResourceError()), error=crash(ValueError()))
    print("LOGGING_RESULT "+json.dumps(result), file=sys.stderr, flush=True)


threading.Thread(target=observe, daemon=True).start()
