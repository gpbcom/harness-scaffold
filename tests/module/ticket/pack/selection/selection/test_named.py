from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackError
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.module.ticket.pack.exception import SETicketPackRefused
from tests.module.ticket.assignee.helpers import console, printed
from tests.module.ticket.pack.selection.selection.helpers import (
    FAULTS,
    SMALL,
    a_selection,
    break_pack,
    typed_characters_read,
    write_project,
)


class TestNamedPack:
    @pytest.mark.parametrize("named", ["thorough", "  thorough  "], ids=["bare", "padded"])
    def test_a_named_pack_is_used_and_nothing_is_asked_for_a_small_ticket(self, tmp_path: Path, named: str) -> None:
        screen = console(["quick"])

        pack = a_selection(write_project(tmp_path), screen).select(SMALL, None, named=named)

        assert pack.name == "thorough"
        assert typed_characters_read(screen) == 0
        assert printed(screen) == ""

    def test_a_named_pack_wins_over_the_pinned_one(self, tmp_path: Path) -> None:
        config = OrchestratorConfig(workflow="thorough")

        pack = a_selection(write_project(tmp_path), console([])).select(SMALL, config, named="default")

        assert pack.name == "default"

    def test_a_named_pack_needs_no_roadmap(self, tmp_path: Path) -> None:
        root = write_project(tmp_path)
        next(root.rglob("ticket-graph.json")).unlink()

        assert a_selection(root, console([])).select(SMALL, None, named="quick").name == "quick"

    @pytest.mark.parametrize("fault", FAULTS)
    def test_a_named_pack_that_cannot_be_used_is_refused_by_name(self, tmp_path: Path, fault: str) -> None:
        root = write_project(tmp_path)
        break_pack(root, "broken", fault)

        with pytest.raises(SETicketPackRefused) as raised:
            a_selection(root, console([])).select(SMALL, None, named="broken")

        assert "broken" in raised.value.cause
        cause = raised.value.__cause__
        assert isinstance(cause, SEWorkflowPackError)
        assert raised.value.action == cause.action
