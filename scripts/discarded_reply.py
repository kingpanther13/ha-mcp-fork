"""The native-contract check's ``discarded-reply`` rule.

A tool returns what Home Assistant answered and adds its own hints beside it
(docs/agents/native-core-contracts.md). An awaited call that stands as a
statement of its own throws the answer away, whether it sends the command
itself or awaits a helper that returns the answer. No helper is listed here:
``answering_helpers`` reads them from the code, so a new one is covered without
anyone adding it.

The rule goes by names. It does not follow an answer that is kept and then left
out of the result.
"""

from __future__ import annotations

import ast
from collections.abc import Iterable

# The methods that send a command, whatever the object is called (``ws``, ``self``).
SENDS = frozenset({"call_service", "run_ws_command", "send_command"})
# The client's calls that close or release its own connection or subscription.
NO_ANSWER = frozenset(
    {"aclose", "close", "disconnect", "release_subscription", "unsubscribe_events"}
)


def _awaited(node: ast.AST | None) -> str | None:
    """The name of the function ``node`` awaits a call of."""
    call = node.value if isinstance(node, ast.Await) else None
    if not isinstance(call, ast.Call):
        return None
    if isinstance(call.func, ast.Name):
        return call.func.id
    return call.func.attr if isinstance(call.func, ast.Attribute) else None


def _names(node: ast.AST) -> set[str]:
    """Every name ``node`` reads or binds, a ``match`` capture included."""
    parts = list(ast.walk(node))
    return {part.id for part in parts if isinstance(part, ast.Name)} | {
        part.name for part in parts if isinstance(part, ast.MatchAs) and part.name
    }


def _returns_an_answer(function: ast.AsyncFunctionDef, answering: set[str]) -> bool:
    """Whether a ``return`` of ``function`` holds the answer of an ``answering``
    call: the call itself, or a name it was assigned to or unpacked into."""

    def holds(node: ast.AST) -> bool:
        return bool(_names(node) & kept) or any(
            _awaited(part) in answering for part in ast.walk(node)
        )

    nodes = list(ast.walk(function))
    given = [
        (node.value, targets)
        for node in nodes
        if isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None
        for targets in [node.targets if isinstance(node, ast.Assign) else [node.target]]
    ] + [
        (node.subject, [case.pattern for case in node.cases])
        for node in nodes
        if isinstance(node, ast.Match)
    ]
    kept: set[str] = set()
    while (
        found := {
            name
            for value, targets in given
            if holds(value)
            for target in targets
            if not isinstance(target, (ast.Attribute, ast.Subscript))
            for name in _names(target)
        }
        - kept
    ):
        kept |= found
    return any(
        holds(node.value)
        for node in nodes
        if isinstance(node, ast.Return) and node.value is not None
    )


def answering_helpers(trees: Iterable[ast.Module]) -> frozenset[str]:
    """The names of ``SENDS`` and of every function that returns their answer,
    also through another such function."""
    functions = [
        node
        for tree in trees
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef)
    ]
    answering = set(SENDS)
    while found := {
        function.name
        for function in functions
        if function.name not in answering and _returns_an_answer(function, answering)
    }:
        answering |= found
    return frozenset(answering)


def discarded_reply(statement: ast.Expr, answering: frozenset[str] = SENDS) -> bool:
    """Whether ``statement`` awaits one of ``answering``, or a public method of an
    object named ``*client*``, and keeps no answer."""
    method = _awaited(statement.value)
    if method is None or method in NO_ANSWER:
        return False
    if method in answering:
        return True
    call = statement.value.value if isinstance(statement.value, ast.Await) else None
    owner = (
        call.func.value
        if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
        else None
    )
    if not isinstance(owner, (ast.Name, ast.Attribute)) or method.startswith("_"):
        return False
    name = owner.attr if isinstance(owner, ast.Attribute) else owner.id
    return "client" in name.lower()
