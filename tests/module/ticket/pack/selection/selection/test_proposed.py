from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.module.ticket.pack.exception import SETicketPackRefused
from tests.module.ticket.assignee.helpers import console, printed
from tests.module.ticket.pack.selection.selection.helpers import (
    LARGE,
    MEDIUM,
    SMALL,
    a_selection,
    break_pack,
    typed_characters_read,
    write_project,
)


class TestProposedPack:
    def test_a_small_ticket_is_asked_with_quick_recommended_first(self, tmp_path: Path) -> None:
        screen = console([""])

        a_selection(write_project(tmp_path), screen).select(SMALL, None)

        asked = printed(screen)
        assert SMALL in asked
        assert "(quick/default)" in asked
        assert "[quick]" in asked

    @pytest.mark.parametrize(
        ("answer", "expected"), [("", "quick"), ("quick", "quick"), ("default", "default")], ids=["enter", "yes", "no"]
    )
    def test_the_answer_of_the_person_chooses_the_pack(self, tmp_path: Path, answer: str, expected: str) -> None:
        screen = console([answer])

        assert a_selection(write_project(tmp_path), screen).select(SMALL, None).name == expected

    def test_a_large_ticket_is_asked_with_thorough_recommended_first(self, tmp_path: Path) -> None:
        screen = console([""])

        pack = a_selection(write_project(tmp_path), screen).select(LARGE, None)

        assert pack.name == "thorough"
        assert "(thorough/default)" in printed(screen)
        assert "[thorough]" in printed(screen)

    def test_a_medium_ticket_is_asked_nothing_and_gets_the_default(self, tmp_path: Path) -> None:
        screen = console(["quick"])

        pack = a_selection(write_project(tmp_path), screen).select(MEDIUM, None)

        assert pack.name == "default"
        assert typed_characters_read(screen) == 0
        assert printed(screen) == ""

    def test_a_pinned_pack_is_offered_beside_the_proposed_one(self, tmp_path: Path) -> None:
        screen = console(["thorough"])
        config = OrchestratorConfig(workflow="thorough")

        pack = a_selection(write_project(tmp_path), screen).select(SMALL, config)

        assert pack.name == "thorough"
        assert "(quick/thorough)" in printed(screen)

    def test_a_proposal_equal_to_the_pinned_pack_asks_nothing(self, tmp_path: Path) -> None:
        screen = console(["default"])
        config = OrchestratorConfig(workflow="quick")

        pack = a_selection(write_project(tmp_path), screen).select(SMALL, config)

        assert pack.name == "quick"
        assert typed_characters_read(screen) == 0
        assert printed(screen) == ""

    def test_an_answered_pack_that_cannot_be_used_is_refused_by_name(self, tmp_path: Path) -> None:
        root = write_project(tmp_path)
        break_pack(root, "thorough", "engine-excluded")
        config = OrchestratorConfig(workflow="thorough")

        with pytest.raises(SETicketPackRefused) as raised:
            a_selection(root, console(["thorough"])).select(SMALL, config)

        assert "thorough" in raised.value.cause
