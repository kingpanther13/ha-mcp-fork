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
from collections.abc import Collection, Iterable

# The methods that send a command, whatever the object is called (``ws``, ``self``).
SENDS = frozenset({"call_service", "run_ws_command", "send_command"})
# The client's calls, and the command, that close or release its own connection or
# subscription.
NO_ANSWER = frozenset(
    {"aclose", "close", "disconnect", "release_subscription", "unsubscribe_events"}
)


def _sends(node: ast.AST, answering: Collection[str]) -> bool:
    """Whether ``node`` awaits one of ``answering``, or a public method of an
    object named ``*client``."""
    match node:
        case ast.Await(value=ast.Call(args=[ast.Constant(value=sent), *_])) if (
            sent in NO_ANSWER
        ):
            return False
        case ast.Await(value=ast.Call(func=ast.Name(id=name))):
            return name in answering
        case ast.Await(value=ast.Call(func=ast.Attribute(value=owner, attr=method))):
            if method in NO_ANSWER or method in answering:
                return method not in NO_ANSWER
            match owner:
                case ast.Name(id=name) | ast.Attribute(attr=name):
                    return name.endswith("client") and not method.startswith("_")
    return False


def _holders(node: ast.AST) -> list[ast.AST]:
    """The parts of ``node`` whose value it is or holds as it is: of ``x["k"]``
    and ``x.get("k")`` x, of ``{**x, "k": y}``, a tuple or ``a if c else b``
    each. What a function makes of a value (``bool(x)``) is another value."""
    match node:
        case ast.Subscript(value=value):
            return _holders(value)
        case ast.Call(func=ast.Attribute(attr="get", value=value)):
            return _holders(value)
        case ast.Dict(values=parts) | ast.Tuple(elts=parts) | ast.BoolOp(values=parts):
            return [part for value in parts for part in _holders(value)]
        case ast.IfExp(body=body, orelse=orelse):
            return _holders(body) + _holders(orelse)
        case ast.Await(
            value=ast.Call(func=ast.Attribute(attr="wait_for"), args=[call, *_])
        ):
            return [ast.Await(value=call)]
    return [node]


def _returns_an_answer(function: ast.AsyncFunctionDef, answering: set[str]) -> bool:
    """Whether ``function`` returns the answer of an ``answering`` call, or of a
    call it was handed as a parameter: the call itself, or a name it was assigned
    to or a ``match`` took from it."""
    parameters = [*function.args.args, *function.args.kwonlyargs]
    calls = answering | {
        parameter.arg
        for parameter in parameters
        if parameter.annotation and "Awaitable[" in ast.unparse(parameter.annotation)
    }

    def holds(value: ast.AST) -> bool:
        return any(
            _sends(part, calls) or (isinstance(part, ast.Name) and part.id in kept)
            for part in _holders(value)
        )

    nodes = list(ast.walk(function))
    kept: set[str] = set()
    while True:
        found = {
            name
            for node in nodes
            if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign))
            and node.value is not None
            and holds(node.value)
            for target in (
                node.targets if isinstance(node, ast.Assign) else [node.target]
            )
            if isinstance(target, ast.Name)
            for name in [target.id]
        } | {
            part.name
            for node in nodes
            if isinstance(node, ast.Match) and holds(node.subject)
            for case in node.cases
            for part in ast.walk(case.pattern)
            if isinstance(part, ast.MatchAs) and part.name
        }
        if found <= kept:
            break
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


def _only_logged(nodes: list[ast.AST], answering: frozenset[str]) -> set[int]:
    """The answers one function's ``nodes`` keep under a name that nothing but a
    log line reads."""
    logged = {
        id(part)
        for node in nodes
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id in {"logger", "_LOGGER"}
        for part in ast.walk(node)
    }
    read = {
        node.id
        for node in nodes
        if isinstance(node, ast.Name)
        and isinstance(node.ctx, ast.Load)
        and id(node) not in logged
    }
    return {
        id(node.value)
        for node in nodes
        if isinstance(node, (ast.Assign, ast.AnnAssign))
        and node.value is not None
        and _sends(node.value, answering)
        for target in (node.targets if isinstance(node, ast.Assign) else [node.target])
        if isinstance(target, ast.Name) and target.id not in read
    }


def discarded_replies(tree: ast.Module, answering: frozenset[str]) -> set[int]:
    """The calls in ``tree``, by ``id``, whose answer nobody gets: the call is a
    statement of its own, or only a log line has the answer."""
    found = {
        id(node.value)
        for node in ast.walk(tree)
        if isinstance(node, ast.Expr) and _sends(node.value, answering)
    }
    for function in ast.walk(tree):
        if isinstance(function, ast.AsyncFunctionDef):
            found |= _only_logged(list(ast.walk(function)), answering)
    return found
