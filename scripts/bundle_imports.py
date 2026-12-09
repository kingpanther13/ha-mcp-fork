"""Generate the Python source changes needed to run wheels in a private package."""

from __future__ import annotations

import importlib.util
import re
import sys
from collections.abc import Iterable
from pathlib import Path
from types import ModuleType
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

PREFIX = "custom_components.ha_mcp_tools._bundled"


def load_script(name: str) -> ModuleType:
    """Load a sibling generator when isolated Python omits the scripts directory."""
    spec = importlib.util.spec_from_file_location(
        name, Path(__file__).with_name(f"{name}.py")
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def package_names(wheels: Iterable[Path]) -> frozenset[str]:
    """Include single-module wheels and namespace packages such as ruamel."""
    names = set()
    for wheel in wheels:
        with ZipFile(wheel) as archive:
            for member in archive.namelist():
                top = member.partition("/")[0].removesuffix(".py")
                if top.isidentifier() and member.endswith(".py"):
                    names.add(top)
    return frozenset(names)


def write_relocations(wheels: list[Path], output: Path) -> None:
    """Keep locked wheel bytes intact and ship only the changed source beside them."""
    generator = load_script("vendor_fastmcp")
    names = package_names(wheels)
    for_import = re.compile(r"\b(?:" + "|".join(sorted(names)) + r")\b")
    written: dict[str, str] = {}
    for wheel in wheels:
        with ZipFile(wheel) as archive:
            for member in archive.namelist():
                if not member.endswith(".py"):
                    continue
                source = archive.read(member).decode("utf-8")
                if not for_import.search(source):
                    continue
                new = generator.rewrite_imports(source, top_level=names, prefix=PREFIX)
                new = relocate_lookups(member, relocate_providers(member, new))
                if new == source:
                    continue
                if written.setdefault(member, new) != new:
                    raise ValueError(
                        f"Platform-specific Python source differs in {member}"
                    )
    with ZipFile(output, "w") as archive:
        for member, source in sorted(written.items()):
            entry = ZipInfo(member)
            entry.compress_type = ZIP_DEFLATED
            archive.writestr(entry, source.encode())


def relocate_providers(member: str, source: str) -> str:
    """Resolve protocol classes and distribution entry points in the private runtime."""
    if member in {
        "pygments/lexers/_mapping.py",
        "pygments/formatters/_mapping.py",
        "pygments/styles/_mapping.py",
        "pygments/styles/__init__.py",
    }:
        # Only relocate builtin targets. Third-party Pygments entry points
        # resolve through their owning distributions.
        source = re.sub(
            r"""(['"])pygments\.(lexers|formatters|styles)\.""",
            rf"\1{PREFIX}.pygments.\2.",
            source,
        )
    if member == "dns/rdata.py":
        source = source.replace('"dns.rdtypes"', f'"{PREFIX}.dns.rdtypes"')
    if member == "opentelemetry/util/_importlib_metadata.py":
        source = source.replace(
            "from importlib.metadata import entry_points as original_entry_points",
            "from custom_components.ha_mcp_tools.bundled_server "
            "import private_entry_points as original_entry_points",
        )
    if member == "keyring/backend.py":
        source = source.replace(
            "from .compat.py312 import metadata",
            "from custom_components.ha_mcp_tools.bundled_server import private_entry_points",
        ).replace("metadata.entry_points(", "private_entry_points().select(")
    if member == "uvicorn/config.py":
        # Config.load resolves its protocols, lifespan and logging formatters
        # by string. Leave the public logger names used by operators intact.
        source = re.sub(
            r'"uvicorn\.(protocols|loops|lifespan|logging)\.',
            rf'"{PREFIX}.uvicorn.\1.',
            source,
        )
    return source


def relocate_lookups(member: str, source: str) -> str:
    """Adapt dynamic imports and process-wide hooks for the private namespace."""
    if member == "beartype/claw/_importlib/clawimpmain.py":
        return (
            "from custom_components.ha_mcp_tools.bundled_beartype import (\n"
            "    add_beartype_pathhook, remove_beartype_pathhook,\n)\n"
        )
    if member == "beartype/claw/_importlib/_clawimpload.py":
        # Upstream changes importlib's bytecode naming function process-wide.
        # The private loader redirects only its own bytecode reads and writes.
        start = source.index("        # Temporarily monkey-patch")
        end = source.index("                cache_from_source_original)", start)
        source = (
            source[:start]
            + "        return super().get_code(fullname)"
            + source[end + len("                cache_from_source_original)") :]
        )
        source = source.replace(
            "from importlib.machinery import SourceFileLoader",
            "from custom_components.ha_mcp_tools.bundled_beartype "
            "import BundledSourceLoader as SourceFileLoader",
        )
    if member == "beartype/claw/_ast/_kind/clawastmodule.py":
        # The session store uses beartype's import hook. Its AST transformer
        # creates this import after the generator has rewritten Python source.
        source = source.replace(
            "module_name='beartype.claw.", f"module_name='{PREFIX}.beartype.claw."
        )
    if member == "ha_mcp/_vendor/fastmcp/utilities/logging.py":
        source = source.replace('"ha_mcp._vendor.', f'"{PREFIX}.ha_mcp._vendor.')
    if member == "ha_mcp/tools/registry.py":
        source = source.replace('"ha_mcp.tools"', f'"{PREFIX}.ha_mcp.tools"')
    if member == "ha_mcp/_version.py":
        start = source.index("def get_version() -> str:")
        end = source.index("def _owns_ha_mcp", start)
        source = (
            source[:start] + "def get_version() -> str:\n"
            "    from custom_components.ha_mcp_tools.const import BUNDLED_SERVER_VERSION\n"
            "    return BUNDLED_SERVER_VERSION\n\n\n" + source[end:]
        )
    if member == "rich_rst/__init__.py":
        source = source.replace(
            "importlib.metadata.version(__package__ or __name__)",
            'private_distribution("rich-rst").version',
        )
        source = source.replace(
            "import importlib.metadata",
            "from custom_components.ha_mcp_tools.bundled_server import private_distribution",
        )
    if member == "caio/__init__.py":
        source = source.replace(
            'Distribution.from_name("caio")', 'private_distribution("caio")'
        )
        source = source.replace(
            "from importlib.metadata import Distribution",
            "from custom_components.ha_mcp_tools.bundled_server import private_distribution",
        )
    if member == "aiofile/version.py":
        source = source.replace(
            'importlib.metadata.metadata("aiofile")',
            'private_distribution("aiofile").metadata',
        )
        source = source.replace(
            "import importlib.metadata",
            "from custom_components.ha_mcp_tools.bundled_server import private_distribution",
        )
    return source
