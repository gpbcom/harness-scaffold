from __future__ import annotations

from asyncio import run
from pathlib import Path

import pytest

from hscaffold.module.spec.check.structure.reference.id import SpecIdCheck
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.ticket.exception import SETicketUnknown, SETicketUnspecified
from hscaffold.module.ticket.opening.check.check import TicketCheck
from hscaffold.module.ticket.opening.opening import TicketOpening
from tests.e2e.parity.plan.conftest import ConsoleFactory, Planner, ToolFactory


class TestOpeningParity:
    SOUND = (
        "# T1.01: Sample ticket\n\n## Roadmap\n\n- A row.\n\n## What it delivers\n\n- A sample.\n\n"
        "## Specifications\n\n- [UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-sample.md)\n\n"
        "## Acceptance criteria\n\n1. The sample works.\n\n## Out of scope\n\n- Nothing else.\n"
    )

    def test_a_ticket_gets_one_folder_named_by_its_roadmap_id(self, project: Path, plan_ticket: Planner) -> None:
        """Proves the parity row of ``TKT-1``."""
        plan_ticket()
        tickets = project / "docs" / "tickets"
        assert [path.name for path in tickets.iterdir()] == ["T1.01"]
        for name in ("TICKET.md", "PLAN.md", "PROGRESS.md"):
            assert (tickets / "T1.01" / name).is_file()

    def test_an_id_the_roadmap_does_not_hold_gets_no_folder(
        self, project: Path, console_of: ConsoleFactory, tool_of: ToolFactory
    ) -> None:
        """Proves the parity row of ``TKT-1``."""
        opening = TicketOpening(project, console_of()[0], tool_of())
        with pytest.raises(SETicketUnknown):
            run(opening.open_ticket("T1.09"))
        assert not (project / "docs" / "tickets" / "T1.09").exists()

    def test_the_page_states_its_sections_in_order_and_links_the_specification(
        self, project: Path, console_of: ConsoleFactory, tool_of: ToolFactory
    ) -> None:
        """Proves the parity row of ``TKT-2``."""
        run(TicketOpening(project, console_of()[0], tool_of()).open_ticket("T1.01"))
        folder = project / "docs" / "tickets" / "T1.01"
        text = (folder / "TICKET.md").read_text(encoding="utf-8")
        headings = [line for line in text.splitlines() if line.startswith("## ")]
        positions = [
            next(index for index, line in enumerate(headings) if line.endswith(section.removeprefix("## ")))
            for section in TicketCheck.SECTIONS
        ]
        assert positions == sorted(positions)
        assert "[UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-sample.md)" in text
        assert "The sample works." in text
        assert TicketCheck(project / "docs" / "specs").problems(text, folder) == []

    def test_a_ticket_that_nothing_in_the_specifications_settles_is_not_written(
        self, project: Path, console_of: ConsoleFactory, tool_of: ToolFactory
    ) -> None:
        """Proves the parity row of ``TKT-2``."""
        opening = TicketOpening(project, console_of()[0], tool_of())
        with pytest.raises(SETicketUnspecified):
            run(opening.open_ticket("T1.00"))
        assert not (project / "docs" / "tickets" / "T1.00" / "TICKET.md").exists()

    @pytest.mark.parametrize(
        ("written", "replaced", "problem"),
        [
            ("## Out of scope", "## Elsewhere", "## Out of scope"),
            ("uc-f5-01-sample.md", "uc-f5-01-gone.md", "uc-f5-01-gone.md"),
            ("1. The sample works.", "1. As BR-F5-99 says.", "BR-F5-99"),
        ],
    )
    def test_the_ticket_check_names_each_problem_of_a_page(
        self, project: Path, written: str, replaced: str, problem: str
    ) -> None:
        """Proves the parity row of ``.claude/skills/ticket/scripts/check_ticket.py``."""
        folder = project / "docs" / "tickets" / "T1.01"
        folder.mkdir(parents=True)
        check = TicketCheck(project / "docs" / "specs")
        assert check.problems(self.SOUND, folder) == []
        problems = check.problems(self.SOUND.replace(written, replaced), folder)
        assert any(problem in found for found in problems)

    @pytest.mark.xfail(strict=True, reason="The engine lacks a check of the order of a ticket's sections.")
    def test_the_ticket_check_refuses_sections_out_of_order(self, project: Path) -> None:
        """Proves the parity row of ``.claude/skills/ticket/scripts/check_ticket.py``."""
        folder = project / "docs" / "tickets" / "T1.01"
        folder.mkdir(parents=True)
        swapped = self.SOUND.replace("## Roadmap", "## Swap").replace("## Out of scope", "## Roadmap")
        swapped = swapped.replace("## Swap", "## Out of scope")
        assert TicketCheck(project / "docs" / "specs").problems(swapped, folder)

    @pytest.mark.parametrize(
        ("item", "page"),
        [
            ("UC-F5-01", "02-functional/f05-tickets/use-cases/uc-f5-01-sample.md"),
            ("BR-F5-02", "02-functional/f05-tickets/business-rules/br-f5-02-sample.md"),
            ("REQ-T06-19", "03-technical/t06-orchestrator/requirements/req-t06-19-sample.md"),
            ("D34", "06-decisions/technical/d34-sample.md"),
        ],
    )
    def test_each_specification_id_resolves_to_its_page(self, project: Path, item: str, page: str) -> None:
        """Proves the parity row of ``.claude/skills/ticket/scripts/spec_ids.py``."""
        specs = project / "docs" / "specs"
        (specs / page).parent.mkdir(parents=True, exist_ok=True)
        (specs / page).write_text(f"# {item} Sample\n", encoding="utf-8")
        check = TicketCheck(specs)
        assert check.page(item) == specs / page
        assert check.missing([item, "UC-F9-99"]) == ["UC-F9-99"]

    def test_the_specification_check_reports_a_page_whose_title_lacks_its_id(self, project: Path) -> None:
        """Proves the parity row of ``.claude/skills/ticket/scripts/spec_ids.py``."""
        specs = project / "docs" / "specs"
        page = specs / "02-functional" / "f05-tickets" / "use-cases" / "uc-f5-02-untitled.md"
        page.write_text("# Untitled\n", encoding="utf-8")
        tree = SpecTree(specs)
        for path in tree.paths():
            tree.add(path)
        messages = [finding.message for finding in SpecIdCheck().check(tree)]
        assert any("UC-F5-02" in message for message in messages)

    @pytest.mark.xfail(strict=True, reason="The engine lacks a sync of a ticket's specification links.")
    def test_the_plan_and_the_progress_refer_to_the_specifications_of_the_ticket(
        self, project: Path, plan_ticket: Planner
    ) -> None:
        """Proves the parity row of ``.claude/scripts/tickets/ticket_refs.py``."""
        plan_ticket()
        folder = project / "docs" / "tickets" / "T1.01"
        for name in ("PLAN.md", "PROGRESS.md"):
            assert "uc-f5-01-sample.md" in (folder / name).read_text(encoding="utf-8")
