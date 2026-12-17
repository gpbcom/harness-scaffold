from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.fact.fact import PlannerFacts


class TestPlannerFacts:
    def _row(self, where: str, prerequisites: List[str]) -> RoadmapTicketRow:
        return RoadmapTicketRow(
            id="T1.01",
            title="The ticket",
            phase_title="Phase one",
            phase_page="docs/specs/phase.md",
            sprint="S1",
            delivers="Something.",
            where=where,
            done_when="It works.",
            prerequisites=prerequisites,
        )

    def _plan(self, tickets: Path, ticket_id: str, files: List[str], interface: str = "") -> None:
        folder = tickets / ticket_id
        folder.mkdir(parents=True, exist_ok=True)
        task = PlanTask(
            id="K01",
            title="Task K01",
            agent="doc-writer",
            depends_on=[],
            files=files,
            brief="Do the work of K01.",
            done_when="The work of K01 is done.",
            interface=interface,
        )
        TicketPlanFile(folder).write(f"Plan of {ticket_id}", [task])

    def _section(self, text: str, name: str) -> str:
        parts = text.split(f"## {name}\n", 1)
        assert len(parts) == 2, f"No section {name}."
        return parts[1].split("\n## ", 1)[0]

    def _facts(self, tmp_path: Path, row: RoadmapTicketRow) -> str:
        path = PlannerFacts(tmp_path, tmp_path / "tickets").write(row)
        return path.read_text(encoding="utf-8")

    def test_the_file_is_in_the_evidences_of_the_ticket(self, tmp_path: Path) -> None:
        path = PlannerFacts(tmp_path, tmp_path / "tickets").write(self._row("`src/a.py`", []))
        assert path == tmp_path / "tickets" / "T1.01" / "tests-evidences" / "planner-facts.md"
        assert path.is_file()

    def test_the_file_name_is_pinned(self) -> None:
        assert PlannerFacts.FILE_NAME == "tests-evidences/planner-facts.md"

    def test_the_four_sections_are_written_in_order(self, tmp_path: Path) -> None:
        text = self._facts(tmp_path, self._row("`src/a.py`", []))
        heads = ["## Open tickets", "## Shared files", "## Folders", "## Prerequisites"]
        positions = [text.index(head) for head in heads]
        assert positions == sorted(positions)

    def test_an_empty_section_says_none(self, tmp_path: Path) -> None:
        text = self._facts(tmp_path, self._row("`src/a.py`", []))
        assert "None." in self._section(text, "Open tickets")
        assert "None." in self._section(text, "Shared files")
        assert "None." in self._section(text, "Prerequisites")

    def test_each_open_ticket_is_listed_with_its_files(self, tmp_path: Path) -> None:
        self._plan(tmp_path / "tickets", "T1.02", ["src/b.py", "src/a.py"])
        self._plan(tmp_path / "tickets", "T1.03", ["docs/c.md"])
        section = self._section(self._facts(tmp_path, self._row("`src/x.py`", [])), "Open tickets")
        for expected in ("T1.02", "src/a.py", "src/b.py", "T1.03", "docs/c.md"):
            assert expected in section
        assert "None." not in section

    def test_the_files_several_open_tickets_hold_are_listed_as_shared(self, tmp_path: Path) -> None:
        self._plan(tmp_path / "tickets", "T1.02", ["src/shared.py", "src/b.py"])
        self._plan(tmp_path / "tickets", "T1.03", ["src/shared.py"])
        section = self._section(self._facts(tmp_path, self._row("`src/x.py`", [])), "Shared files")
        assert "src/shared.py" in section
        assert "src/b.py" not in section
        assert "None." not in section

    def test_a_folder_of_where_is_given_with_its_number_of_files(self, tmp_path: Path) -> None:
        folder = tmp_path / "src" / "pkg"
        folder.mkdir(parents=True)
        for name in ("a.py", "b.py", "c.py"):
            (folder / name).write_text("", encoding="utf-8")
        section = self._section(self._facts(tmp_path, self._row("`src/pkg/`", [])), "Folders")
        line = next(line for line in section.splitlines() if "src/pkg" in line)
        assert "3" in line
        assert "new" not in line

    def test_a_folder_that_does_not_exist_yet_is_said_to_be_new(self, tmp_path: Path) -> None:
        section = self._section(self._facts(tmp_path, self._row("`src/fresh/`", [])), "Folders")
        line = next(line for line in section.splitlines() if "src/fresh" in line)
        assert "new" in line

    def test_a_prerequisite_is_given_with_the_interfaces_its_plan_pins(self, tmp_path: Path) -> None:
        self._plan(tmp_path / "tickets", "T0.09", ["src/a.py"], interface="class Pinned:\n    def go(self) -> None")
        section = self._section(self._facts(tmp_path, self._row("`src/x.py`", ["T0.09"])), "Prerequisites")
        assert "T0.09" in section
        assert "class Pinned:" in section
        assert "not known" not in section

    def test_a_prerequisite_with_no_plan_is_not_known(self, tmp_path: Path) -> None:
        section = self._section(self._facts(tmp_path, self._row("`src/x.py`", ["T0.08"])), "Prerequisites")
        line = next(line for line in section.splitlines() if "T0.08" in line)
        assert "not known" in line

    def test_paths_are_written_with_slashes(self, tmp_path: Path) -> None:
        self._plan(tmp_path / "tickets", "T1.02", ["src/pkg/a.py"])
        text = self._facts(tmp_path, self._row("`src/pkg/`", []))
        assert "\\" not in text
        assert "src/pkg/a.py" in text

    def test_a_second_write_gives_the_same_bytes(self, tmp_path: Path) -> None:
        self._plan(tmp_path / "tickets", "T1.02", ["src/a.py"])
        facts = PlannerFacts(tmp_path, tmp_path / "tickets")
        row = self._row("`src/a/`, `src/b.py`", ["T1.02"])
        path = facts.write(row)
        first = path.read_bytes()
        facts.write(row)
        assert path.read_bytes() == first
