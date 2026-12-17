from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.ticket.exception import (
    SETicketAgentAnswerInvalid,
    SETicketCheckFailed,
    SETicketItemUnknown,
    SETicketUnknown,
    SETicketUnspecified,
)
from hscaffold.module.ticket.opening.opening import TicketOpening
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.ticket.opening.helpers import SampleProject


class TestRefusal:
    def test_an_unknown_item_is_named_and_nothing_is_written(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path)
        project.build(items=[SampleProject.UNKNOWN_ITEM])
        before = project.snapshot()
        marker = tmp_path / "marker.txt"
        adapter = StandInAiToolAdapter(script=project.script(marker=marker))

        with pytest.raises(SETicketItemUnknown, match=SampleProject.UNKNOWN_ITEM):
            project.run(adapter)

        assert project.snapshot() == before
        assert not marker.exists()

    def test_a_row_with_no_item_and_no_section_is_unspecified(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path)
        project.build(items=[])

        with pytest.raises(SETicketUnspecified):
            project.run(StandInAiToolAdapter(script=project.script()))

    def test_a_draft_with_a_broken_link_is_rejected(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path)
        project.build()
        adapter = StandInAiToolAdapter(script=project.script(sections="- [Missing](../../specs/nowhere.md)"))

        with pytest.raises(SETicketCheckFailed):
            project.run(adapter)

        assert (project.folder() / TicketOpening.REJECTED_NAME).is_file()
        assert not (project.folder() / TicketOpening.FILE_NAME).exists()

    def test_an_answer_without_criteria_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path)
        project.build()
        before = project.snapshot()
        adapter = StandInAiToolAdapter(script=project.script(without="criteria"))

        with pytest.raises(SETicketAgentAnswerInvalid):
            project.run(adapter)

        assert project.snapshot() == before

    def test_an_existing_ticket_that_fails_the_check_is_kept_as_rejected(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path)
        project.build()
        project.folder().mkdir(parents=True)
        old = "# T1.01: Old\n\n[Broken](../../specs/nowhere.md)\n"
        (project.folder() / TicketOpening.FILE_NAME).write_text(old, encoding="utf-8")

        project.run(StandInAiToolAdapter(script=project.script()))

        assert (project.folder() / TicketOpening.REJECTED_NAME).read_text(encoding="utf-8") == old
        assert (project.folder() / TicketOpening.FILE_NAME).read_text(encoding="utf-8") != old

    def test_an_unknown_ticket_is_refused(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path)
        project.build()

        with pytest.raises(SETicketUnknown):
            project.run(StandInAiToolAdapter(script=project.script()), ticket_id="T9.99")
