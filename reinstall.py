import sys, time
from homeassistant.requirements import pip_kwargs
from homeassistant.util.package import install_package, is_installed
spec = sys.argv[1]
for attempt in ("first install", "repeat (every boot)", "repeat again"):
    print(f"is_installed before {attempt}: {is_installed(spec)}")
    t = time.monotonic(); ok = install_package(spec, **pip_kwargs())
    print(f"{attempt}: ok={ok} took {time.monotonic() - t:.1f}s", flush=True)
