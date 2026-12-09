"""Reconstruction of the two AST passes described in ha-mcp issue 3308.

Run from the checkout to scan, passing the path to the Core checkout.
Each physical literal location is reported once, even inside a comparison
of a tuple. A record may match several native vocabularies.
"""
import argparse
import ast
import json
from collections import defaultdict
from pathlib import Path

CLASSES = {
    "data_entry_flow.py": ["FlowResultType"],
    "config_entries.py": ["ConfigEntryState"],
    "helpers/entity_registry.py": ["RegistryEntryDisabler", "RegistryEntryHider"],
    "const.py": ["EntityCategory"],
}
KEYS = {"type", "state", "source", "disabled_by", "hidden_by", "entity_category"}
SEQUENCES = (ast.Set, ast.List, ast.Tuple)


def string(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def vocabularies(core):
    groups = defaultdict(set)
    for name, classes in CLASSES.items():
        # Restrict parsing to native declarations; no HA integrations are loaded.
        tree = ast.parse((core / name).read_text())
        for node in tree.body:
            if isinstance(node, ast.ClassDef) and node.name in classes:
                for item in node.body:
                    if not isinstance(item, ast.Assign):
                        continue
                    value = item.value
                    if isinstance(value, ast.Tuple):
                        value = value.elts[0]
                    if (val := string(value)) is not None:
                        groups[node.name].add(val)
            if name == "config_entries.py" and isinstance(node, ast.Assign):
                if any(isinstance(t, ast.Name) and t.id.startswith("SOURCE_") for t in node.targets):
                    groups["ConfigEntrySource"].add(string(node.value))
    selector = ast.parse((core / "helpers/selector.py").read_text())
    for node in ast.walk(selector):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "SELECTORS.register":
            groups["Selector"].add(string(node.args[0]))
    for key in [name for names in CLASSES.values() for name in names] + ["Selector", "ConfigEntrySource"]:
        assert groups[key] and None not in groups[key], key
    return groups


def registry_key(node):
    if isinstance(node, ast.Attribute):
        return node.attr in KEYS
    if isinstance(node, ast.Name):
        return node.id in KEYS
    if isinstance(node, ast.Subscript):
        return string(node.slice) in KEYS
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        return node.func.attr == "get" and node.args and string(node.args[0]) in KEYS
    return False


def scan_file(path, groups):
    hits = {}
    tree = ast.parse(path.read_text(), filename=str(path))

    def record(node, kind, narrow):
        val = string(node)
        matched = sorted(k for k, values in groups.items() if val in values)
        if not matched:
            return
        key = (node.lineno, node.col_offset)
        item = hits.setdefault(key, dict(file=str(path), line=node.lineno, col=node.col_offset,
                                         value=val, groups=matched, kinds=[], narrow=False))
        if kind not in item["kinds"]:
            item["kinds"].append(kind)
        item["narrow"] |= bool(narrow)

    for node in ast.walk(tree):
        if isinstance(node, SEQUENCES):
            values = {string(e) for e in node.elts}
            pure = any(values <= group for group in groups.values())
            for e in node.elts:
                record(e, "collection", pure)
        if isinstance(node, ast.Compare):
            left = node.left
            for op, right in zip(node.ops, node.comparators):
                if isinstance(op, (ast.Eq, ast.NotEq, ast.In, ast.NotIn)):
                    for arg, other in ((left, right), (right, left)):
                        for lit in arg.elts if isinstance(arg, SEQUENCES) else [arg]:
                            record(lit, "comparison", registry_key(other))
                left = right
    return [hits[k] for k in sorted(hits)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("core", type=Path)
    args = parser.parse_args()
    groups = vocabularies(args.core / "homeassistant")
    for root in ("src/ha_mcp", "custom_components/ha_mcp_tools"):
        for path in sorted(Path(root).rglob("*.py")):
            for hit in scan_file(path, groups):
                print(json.dumps(hit, sort_keys=True))
