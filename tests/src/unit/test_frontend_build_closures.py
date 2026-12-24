"""The frontend reader runs a function lifted from the installed build with
the names of its module that the call reaches bound, and only those."""

from __future__ import annotations

import hass_frontend
import pytest

from custom_components.ha_mcp_tools.frontend_build import FrontendBuild


@pytest.fixture(scope="module")
def build() -> FrontendBuild:
    return FrontendBuild(hass_frontend.where())


@pytest.mark.parametrize(
    ("agents", "preferred"),
    [
        (["remote.share"], "remote.share"),
        (["remote.share", "backup.local"], "backup.local"),
        (["hassio.nas", "hassio.local"], "hassio.local"),
        (["cloud.cloud", "hassio.nas"], "hassio.nas"),
    ],
)
def test_a_name_only_a_called_local_reads_is_bound_when_the_call_misses_it(
    build: FrontendBuild, agents: list[str], preferred: str
) -> None:
    """The frontend's pick of the backup location to download from calls two
    module locals, and one of those reads two more module locals only when it
    runs: bound from the function's own text, the call ended in a
    ReferenceError."""
    module = build.module_at("src/data/backup.ts")
    assert module is not None
    pick = build.export_where(module, lambda code: code.count(".find(") == 2)
    assert pick is not None

    definition = build.export_definitions(module)[pick]

    assert build.run_expression(module, definition, agents) == preferred


def test_names_a_function_destructures_are_its_own(build: FrontendBuild) -> None:
    """The frontend's test for a network backup location declares
    ``const[domain,name]=…``. Taken for module locals, unrelated code of the
    module was bound under those names and failed before the call."""
    module = build.module_at("src/data/backup.ts")
    assert module is not None
    is_network = build.export_where(
        module, lambda code: '"hassio"===' in code and '"local"!==' in code
    )
    assert is_network is not None
    definition = build.export_definitions(module)[is_network]

    answers = [
        build.run_expression(module, definition, agent)
        for agent in ("hassio.nas", "hassio.local", "cloud.cloud")
    ]

    assert answers == [True, False, False]
