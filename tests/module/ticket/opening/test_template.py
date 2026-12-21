from __future__ import annotations

from pathlib import Path
from typing import List

from hscaffold.model.module.ticket.draft.draft import TicketDraft
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.opening.opening import TicketOpening

LINK = "../../specs/02-functional/f01-sample/use-cases/uc-f1-01-sample-case.md"
SECTIONS = [
    "# 🎫 T1.01: Sample ticket",
    "## 🛣️ Roadmap",
    "## 🔭 What it delivers",
    "## 📚 Specifications",
    "## ☑️ Acceptance criteria",
    "## 🚫 Out of scope",
]


class TestTemplate:
    def _render(self, prerequisites: List[str], out_of_scope: str = "Nothing else.") -> str:
        row = RoadmapTicketRow(
            id="T1.01",
            title="Sample ticket",
            phase_title="P1: Sample",
            phase_page="01-p1-sample.md",
            sprint="S01",
            epic="E1.1 Sample epic",
            delivers="A sample.",
            where="src/sample/",
            done_when="The roadmap criterion.",
            prerequisites=prerequisites,
        )
        draft = TicketDraft(
            delivers="A sample.",
            criteria="- The draft criterion.",
            sections="- [Extra](../../specs/extra.md)",
            out_of_scope=out_of_scope,
        )
        return TicketOpening(Path.cwd()).render(
            row, "../../specs/00-vision/roadmap/phases/01-p1-sample.md#s01", {"UC-F1-01": LINK}, draft
        )

    def test_the_sections_come_in_order(self) -> None:
        text = self._render(["T0.01"])
        positions = [text.index(heading) for heading in SECTIONS]

        assert positions == sorted(positions)

    def test_the_items_are_linked_then_the_draft_sections(self) -> None:
        text = self._render(["T0.01"])

        assert f"- [UC-F1-01]({LINK})" in text
        assert text.index(f"- [UC-F1-01]({LINK})") < text.index("- [Extra](../../specs/extra.md)")

    def test_the_criteria_are_the_done_when_then_the_draft(self) -> None:
        text = self._render(["T0.01"])

        assert text.index("The roadmap criterion.") < text.index("The draft criterion.")

    def test_the_prerequisites_are_listed(self) -> None:
        text = self._render(["T0.01", "T0.02"])

        assert "T0.01" in text
        assert "T0.02" in text

    def test_no_prerequisite_reads_none(self) -> None:
        text = self._render([])
        roadmap = text[text.index("## 🛣️ Roadmap") : text.index("## 🔭 What it delivers")]

        assert "none" in roadmap

    def test_an_empty_out_of_scope_reads_none(self) -> None:
        text = self._render([], out_of_scope="")

        assert text[text.index("## 🚫 Out of scope") :].strip().endswith("none")

    def test_the_prompt_is_the_ticket_writer_agent(self) -> None:
        path = TicketOpening(Path.cwd()).prompt_path()

        assert path.as_posix().endswith(f"/{TicketOpening.PROMPT_FILE}")
        assert path.read_text(encoding="utf-8").splitlines()[0] == "Agent: ticket-writer"
