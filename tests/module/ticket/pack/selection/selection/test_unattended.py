from __future__ import annotations

from pathlib import Path
from typing import Optional

import pytest

from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.module.ticket.pack.exception import SETicketPackRefused
from tests.module.ticket.assignee.helpers import console
from tests.module.ticket.pack.selection.selection.helpers import (
    FAULTS,
    MEDIUM,
    SMALL,
    a_selection,
    break_pack,
    typed_characters_read,
    warnings,
    write_project,
)


class TestUnattendedSelection:
    @pytest.mark.timeout(10)
    @pytest.mark.parametrize(
        ("interactive", "ask"), [(False, True), (True, False)], ids=["no-terminal", "not-to-be-asked"]
    )
    @pytest.mark.parametrize(
        ("pinned", "expected"), [(None, "default"), ("thorough", "thorough")], ids=["unpinned", "pinned"]
    )
    def test_a_small_ticket_nobody_can_confirm_keeps_the_current_pack_and_warns(
        self, tmp_path: Path, interactive: bool, ask: bool, pinned: Optional[str], expected: str
    ) -> None:
        screen = console(["quick"], interactive)
        config = OrchestratorConfig(workflow=pinned)

        pack = a_selection(write_project(tmp_path), screen).select(SMALL, config, ask=ask)

        assert pack.name == expected
        assert typed_characters_read(screen) == 0
        assert len(warnings(screen)) == 1
        assert "quick" in warnings(screen)[0]
        assert SMALL in warnings(screen)[0]

    @pytest.mark.parametrize("fault", FAULTS)
    def test_a_proposed_pack_that_fails_its_check_is_not_asked_and_warns(self, tmp_path: Path, fault: str) -> None:
        root = write_project(tmp_path)
        break_pack(root, "quick", fault)
        screen = console(["quick"])

        pack = a_selection(root, screen).select(SMALL, None)

        assert pack.name == "default"
        assert typed_characters_read(screen) == 0
        assert len(warnings(screen)) == 1
        assert "quick" in warnings(screen)[0]

    def test_a_current_pack_that_cannot_be_used_is_refused_by_name(self, tmp_path: Path) -> None:
        root = write_project(tmp_path)
        break_pack(root, "house", "missing")
        config = OrchestratorConfig(workflow="house")

        with pytest.raises(SETicketPackRefused) as raised:
            a_selection(root, console([], interactive=False)).select(MEDIUM, config)

        assert "house" in raised.value.cause
