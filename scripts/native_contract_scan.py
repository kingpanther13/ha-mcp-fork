"""Find handwritten copies of Home Assistant's own rules in the server and component.

#2632 moves every tool onto what Home Assistant serves: Core's registries,
schemas, flows and errors, through the component, with Core's API as the
fallback. A copy kept by hand drifts the day Core changes. This module finds
four kinds of copy; ``scripts/native_contract_ratchet.py`` decides which of
them fail.

- ``core-value``: a value from one of Core's vocabularies (flow result types,
  config entry states and sources, registry disablers and hiders, entity
  categories, selector names), read from the installed Core, compared with the
  key Core keeps it under (``entry.state == "loaded"``, ``"hassio" in
  components``); a Core key tested against None (``disabled_by is None``); or
  a set, list or tuple made up only of values from one Core vocabulary, the
  fields of a registry entry or a storage collection included.
- ``string-list``: a module or class constant holding a collection of strings,
  in the tool, client and component code.
- ``refusal``: a validation error the server raises itself
  (``create_validation_error``, an ``ErrorCode.VALIDATION_*`` code), before or
  instead of Core's answer.
- ``result-prose``: text written into a result under ``error``, ``warning(s)``,
  ``hint(s)``, ``message`` or ``note(s)``, where Core's own answer belongs.

Code inside a function marked ``no_component_only`` is not scanned: the
routes for installations without the component are frozen (see
docs/agents/native-core-contracts.md) and keep what they have.

Each finding is keyed by its file, the definition around it and its source
expression as ``ast.unparse`` writes it, so formatting does not change the
key but any edit to the expression does.
"""

from __future__ import annotations

import ast
import dataclasses
import importlib
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from typing import Any

from stand_in_syntax import literal_text  # type: ignore[import-not-found]

_string: Callable[[ast.AST], str | None] = literal_text

CORE_VALUE = "core-value"
STRING_LIST = "string-list"
REFUSAL = "refusal"
RESULT_PROSE = "result-prose"
RULES = (CORE_VALUE, STRING_LIST, REFUSAL, RESULT_PROSE)

# Overlap is scanned across both production trees; the other rules cover the
# code that builds tool results: the tools, the clients and the component.
OVERLAP_TREES = ("src/ha_mcp/", "custom_components/ha_mcp_tools/")
RESULT_TREES = (
    "src/ha_mcp/tools/",
    "src/ha_mcp/client/",
    "custom_components/ha_mcp_tools/",
)
# Where the error helpers themselves are defined.
ERROR_HELPERS = frozenset({"src/ha_mcp/errors.py"})

PROSE_KEYS = frozenset(
    {"error", "warning", "warnings", "hint", "hints", "message", "note", "notes"}
)
NO_COMPONENT_DECORATOR = "no_component_only"
# Lists Python itself reads, never data.
PYTHON_NAMES = frozenset({"__all__", "__slots__"})

# The key Core keeps each enum vocabulary under. A literal from the vocabulary
# compared with a read of one of these keys is a decision Core owns.
ENUM_KEYS: dict[str, frozenset[str]] = {
    "FlowResultType": frozenset({"type"}),
    "ConfigEntryState": frozenset({"state"}),
    "ConfigEntrySource": frozenset({"source", "platform", "components", "domain"}),
    "RegistryEntryDisabler": frozenset({"disabled_by"}),
    "DeviceEntryDisabler": frozenset({"disabled_by"}),
    "ConfigEntryDisabler": frozenset({"disabled_by"}),
    "RegistryEntryHider": frozenset({"hidden_by"}),
    "EntityCategory": frozenset({"entity_category"}),
    "Selector": frozenset({"type", "selector"}),
}
# Keys whose None means something Core decides (enabled, visible, primary).
NONE_KEYS = frozenset({"disabled_by", "hidden_by", "entity_category"})
STORAGE_COLLECTIONS = (
    "counter",
    "input_boolean",
    "input_button",
    "input_datetime",
    "input_number",
    "input_select",
    "input_text",
    "person",
    "schedule",
    "tag",
    "timer",
    "zone",
)
SEQUENCES = (ast.Set, ast.List, ast.Tuple)


@dataclass(frozen=True, order=True)
class Finding:
    """One handwritten copy: where it is and the expression that holds it."""

    path: str
    rule: str
    symbol: str
    expr: str
    line: int = dataclasses.field(compare=False)
    detail: str = dataclasses.field(default="", compare=False)

    @property
    def key(self) -> tuple[str, str, str, str]:
        return (self.path, self.rule, self.symbol, self.expr)


def _enum_values(enum: type[Enum]) -> frozenset[str]:
    return frozenset(m.value for m in enum if isinstance(m.value, str))


def _schema_keys(schema: Any) -> frozenset[str]:
    """The mapping keys a Core schema declares, through its combinators."""
    keys: set[str] = set()
    mapping = getattr(schema, "schema", schema)
    if isinstance(mapping, dict):
        keys.update(str(key) for key in mapping)
    for validator in getattr(schema, "validators", ()) or ():
        keys |= _schema_keys(validator)
    return frozenset(keys)


def _entry_fields(entry_type: type) -> frozenset[str]:
    attrs = importlib.import_module("attrs")
    if attrs.has(entry_type):
        return frozenset(field.name for field in attrs.fields(entry_type))
    return frozenset(field.name for field in dataclasses.fields(entry_type))


def core_vocabularies() -> tuple[dict[str, frozenset[str]], dict[str, frozenset[str]]]:
    """Read Core's vocabularies from the installed Core.

    Returns the enum vocabularies, which also count in comparisons, and the
    field vocabularies, which count only as a whole collection.
    """
    config_entries = importlib.import_module("homeassistant.config_entries")
    const = importlib.import_module("homeassistant.const")
    flow = importlib.import_module("homeassistant.data_entry_flow")
    selector = importlib.import_module("homeassistant.helpers.selector")
    registries = {
        name: importlib.import_module(f"homeassistant.helpers.{name}")
        for name in (
            "entity_registry",
            "device_registry",
            "area_registry",
            "floor_registry",
            "label_registry",
        )
    }
    enums = {
        "FlowResultType": _enum_values(flow.FlowResultType),
        "ConfigEntryState": _enum_values(config_entries.ConfigEntryState),
        "ConfigEntrySource": frozenset(
            value
            for name, value in vars(config_entries).items()
            if name.startswith("SOURCE_") and isinstance(value, str)
        ),
        "RegistryEntryDisabler": _enum_values(
            registries["entity_registry"].RegistryEntryDisabler
        ),
        "RegistryEntryHider": _enum_values(
            registries["entity_registry"].RegistryEntryHider
        ),
        "DeviceEntryDisabler": _enum_values(
            registries["device_registry"].DeviceEntryDisabler
        ),
        "ConfigEntryDisabler": _enum_values(config_entries.ConfigEntryDisabler),
        "EntityCategory": _enum_values(const.EntityCategory),
        "Selector": frozenset(str(name) for name in selector.SELECTORS),
    }
    fields = {
        "RegistryEntry": _entry_fields(registries["entity_registry"].RegistryEntry),
        "DeviceEntry": _entry_fields(registries["device_registry"].DeviceEntry),
        "AreaEntry": _entry_fields(registries["area_registry"].AreaEntry),
        "FloorEntry": _entry_fields(registries["floor_registry"].FloorEntry),
        "LabelEntry": _entry_fields(registries["label_registry"].LabelEntry),
        "automation config": _schema_keys(
            importlib.import_module(
                "homeassistant.components.automation.config"
            ).PLATFORM_SCHEMA
        ),
        "script config": _schema_keys(
            importlib.import_module(
                "homeassistant.components.script.config"
            ).SCRIPT_ENTITY_SCHEMA
        ),
    }
    for domain in STORAGE_COLLECTIONS:
        module = importlib.import_module(f"homeassistant.components.{domain}")
        found: set[str] = set()
        for name in ("STORAGE_FIELDS", "CREATE_FIELDS", "UPDATE_FIELDS"):
            schema = getattr(module, name, None)
            if schema is not None:
                found |= _schema_keys(schema)
        if found:
            fields[f"{domain} storage collection"] = frozenset(found)
    for name, values in {**enums, **fields}.items():
        if not values:
            raise RuntimeError(f"Core gave no values for the {name} vocabulary")
    return enums, fields


def _is_text(node: ast.AST) -> bool:
    return _string(node) is not None or isinstance(node, ast.JoinedStr)


def _key_read(node: ast.AST) -> str | None:
    """The key an expression reads: ``x.key``, ``x["key"]``, ``x.get("key")``
    or a variable of that name."""
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Subscript):
        return _string(node.slice)
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "get"
        and node.args
    ):
        return _string(node.args[0])
    return None


def _string_collection(node: ast.AST) -> list[str] | None:
    """The strings of a literal set, list, tuple or frozenset/set/tuple call
    made of string constants only."""
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in {"frozenset", "set", "tuple", "list"}
        and len(node.args) == 1
        and not node.keywords
    ):
        node = node.args[0]
    if not isinstance(node, SEQUENCES) or not node.elts:
        return None
    values = [_string(element) for element in node.elts]
    if any(value is None for value in values):
        return None
    return [value for value in values if value is not None]


def _decorator_name(node: ast.expr) -> str:
    if isinstance(node, ast.Call):
        node = node.func
    if isinstance(node, ast.Attribute):
        return node.attr
    return node.id if isinstance(node, ast.Name) else ""


class _Scanner(ast.NodeVisitor):
    """Walk one file, tracking the definition each node sits in."""

    def __init__(
        self,
        path: str,
        enums: dict[str, frozenset[str]],
        fields: dict[str, frozenset[str]],
    ) -> None:
        self.path = path
        self.enums = enums
        self.fields = fields
        self.stack: list[str] = []
        self.frozen = 0
        self.findings: list[Finding] = []
        self.overlap = path.startswith(OVERLAP_TREES)
        self.results = path.startswith(RESULT_TREES)
        # Collections already reported as part of a comparison.
        self.seen: set[int] = set()

    def _add(self, rule: str, node: ast.AST, detail: str = "") -> None:
        if self.frozen:
            return
        self.findings.append(
            Finding(
                path=self.path,
                rule=rule,
                symbol=".".join(self.stack) or "<module>",
                expr=ast.unparse(node),
                line=getattr(node, "lineno", 0),
                detail=detail,
            )
        )

    def _visit_definition(
        self, node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef
    ) -> None:
        frozen = not isinstance(node, ast.ClassDef) and any(
            _decorator_name(d) == NO_COMPONENT_DECORATOR for d in node.decorator_list
        )
        self.stack.append(node.name)
        self.frozen += frozen
        if self.results and isinstance(node, ast.ClassDef):
            self._constants(node.body)
        self.generic_visit(node)
        self.frozen -= frozen
        self.stack.pop()

    visit_FunctionDef = _visit_definition
    visit_AsyncFunctionDef = _visit_definition
    visit_ClassDef = _visit_definition

    def visit_Module(self, node: ast.Module) -> None:
        if self.results:
            self._constants(node.body)
        self.generic_visit(node)

    def _constants(self, body: list[ast.stmt]) -> None:
        for statement in body:
            value = (
                statement.value
                if isinstance(statement, (ast.Assign, ast.AnnAssign))
                else None
            )
            targets = (
                statement.targets
                if isinstance(statement, ast.Assign)
                else [statement.target]
                if isinstance(statement, ast.AnnAssign)
                else []
            )
            if any(_key_read(target) in PYTHON_NAMES for target in targets):
                continue
            if value is not None and _string_collection(value) is not None:
                self._add(STRING_LIST, statement)

    # core-value

    def _vocabularies_of(self, value: str) -> list[str]:
        return [name for name, values in self.enums.items() if value in values]

    def visit_Compare(self, node: ast.Compare) -> None:
        if self.overlap:
            self._compare(node)
        self.generic_visit(node)

    def _compare(self, node: ast.Compare) -> None:
        left = node.left
        matched: set[str] = set()
        for operator, right in zip(node.ops, node.comparators, strict=True):
            if isinstance(operator, (ast.Eq, ast.NotEq, ast.In, ast.NotIn)):
                for side, other in ((left, right), (right, left)):
                    key = _key_read(other)
                    literals = side.elts if isinstance(side, SEQUENCES) else [side]
                    for literal in literals:
                        value = _string(literal)
                        if value is None or key is None:
                            continue
                        matched.update(
                            f"{name} value compared with {key!r}"
                            for name in self._vocabularies_of(value)
                            if key in ENUM_KEYS[name]
                        )
                    if isinstance(side, SEQUENCES):
                        self.seen.add(id(side))
            elif (
                isinstance(operator, (ast.Is, ast.IsNot))
                and isinstance(right, ast.Constant)
                and right.value is None
                and _key_read(left) in NONE_KEYS
            ):
                matched.add(f"{_key_read(left)!r} tested against None")
            left = right
        if matched:
            self._add(CORE_VALUE, node, "; ".join(sorted(matched)))

    def _pure_collection(self, node: ast.AST) -> None:
        if id(node) in self.seen:
            return
        values = _string_collection(node)
        if values is None or len(set(values)) < 2:
            return
        for name, vocabulary in {**self.enums, **self.fields}.items():
            if set(values) <= vocabulary:
                self._add(CORE_VALUE, node, f"every value is a {name} value")
                return

    def visit_Set(self, node: ast.Set) -> None:
        if self.overlap:
            self._pure_collection(node)
        self.generic_visit(node)

    visit_List = visit_Set  # type: ignore[assignment]
    visit_Tuple = visit_Set  # type: ignore[assignment]

    def visit_Subscript(self, node: ast.Subscript) -> None:
        # ``Literal[...]`` names a parameter's accepted values for the type
        # checker; it decides nothing at run time.
        if _decorator_name(node.value) != "Literal":
            self.generic_visit(node)

    # refusal and result-prose

    def visit_Call(self, node: ast.Call) -> None:
        if self.results and self.path not in ERROR_HELPERS:
            self._refusal(node)
            self._prose_call(node)
        if (
            self.overlap
            and isinstance(node.func, ast.Name)
            and node.func.id in {"frozenset", "set", "tuple", "list"}
        ):
            self._pure_collection(node)
            if node.args:
                self.seen.add(id(node.args[0]))
        self.generic_visit(node)

    def _refusal(self, node: ast.Call) -> None:
        if _decorator_name(node.func) == "create_validation_error":
            self._add(REFUSAL, node)
            return
        for argument in [*node.args, *(k.value for k in node.keywords)]:
            if (
                isinstance(argument, ast.Attribute)
                and isinstance(argument.value, ast.Name)
                and argument.value.id == "ErrorCode"
                and argument.attr.startswith("VALIDATION_")
            ):
                self._add(REFUSAL, node)
                return

    def _prose_call(self, node: ast.Call) -> None:
        func = node.func
        if (
            isinstance(func, ast.Attribute)
            and func.attr in {"append", "extend", "insert"}
            and _key_read(func.value) in PROSE_KEYS
            and any(_is_text(a) or _has_text(a) for a in node.args)
        ):
            self._add(RESULT_PROSE, node)

    def visit_Dict(self, node: ast.Dict) -> None:
        if self.results:
            for key, value in zip(node.keys, node.values, strict=True):
                if key is not None and _string(key) in PROSE_KEYS and _has_text(value):
                    pair = ast.Dict(keys=[key], values=[value])
                    self._add(RESULT_PROSE, ast.copy_location(pair, key))
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        if any(_key_read(target) in PYTHON_NAMES for target in node.targets):
            return
        if (
            self.results
            and any(
                isinstance(t, ast.Subscript) and _key_read(t) in PROSE_KEYS
                for t in node.targets
            )
            and _has_text(node.value)
        ):
            self._add(RESULT_PROSE, node)
        self.generic_visit(node)


def _has_text(node: ast.AST) -> bool:
    """A text literal, or a list or tuple holding one."""
    if _is_text(node):
        return True
    return isinstance(node, (ast.List, ast.Tuple)) and any(
        _is_text(element) for element in node.elts
    )


def in_scope(path: str) -> bool:
    return path.endswith(".py") and path.startswith(OVERLAP_TREES)


def scan(
    sources: dict[str, bytes],
    vocabularies: tuple[dict[str, frozenset[str]], dict[str, frozenset[str]]]
    | None = None,
) -> list[Finding]:
    """Every finding in ``sources`` (path to content), sorted."""
    enums, fields = vocabularies or core_vocabularies()
    findings: list[Finding] = []
    for path, content in sorted(sources.items()):
        if not in_scope(path):
            continue
        scanner = _Scanner(path, enums, fields)
        scanner.visit(ast.parse(content, path))
        findings.extend(scanner.findings)
    return sorted(findings, key=lambda f: (f.path, f.line, f.rule, f.expr))
