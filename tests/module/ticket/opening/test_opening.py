from __future__ import annotations

from pathlib import Path

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.opening.check.check import TicketCheck
from hscaffold.module.ticket.opening.opening import TicketOpening
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.ticket.opening.helpers import SampleProject


class TestOpening:
    def _opened(self, tmp_path: Path) -> SampleProject:
        project = SampleProject(tmp_path)
        project.build()
        assert project.run(StandInAiToolAdapter(script=project.script())) == ExitCode.SUCCESS
        return project

    def test_a_row_that_names_three_items_links_them_by_their_ids(self, tmp_path: Path) -> None:
        project = self._opened(tmp_path)
        text = (project.folder() / TicketOpening.FILE_NAME).read_text(encoding="utf-8")

        for item in SampleProject.ITEMS:
            assert f"[{item}]({project.link(item)})" in text
        assert "\\" not in text
        assert TicketCheck(project.specs()).problems(text, project.folder()) == []

    def test_progress_holds_only_its_header_without_an_assumption(self, tmp_path: Path) -> None:
        project = self._opened(tmp_path)
        lines = [
            line for line in (project.folder() / "PROGRESS.md").read_text(encoding="utf-8").splitlines() if line.strip()
        ]

        assert lines
        assert lines[0].startswith("# ")
        assert not [line for line in lines if line.startswith("- ")]

    def test_an_assumption_of_the_agent_is_in_progress(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path)
        project.build()
        adapter = StandInAiToolAdapter(script=project.script(assumptions=["The sample is small."]))

        project.run(adapter)

        assert "The sample is small." in (project.folder() / "PROGRESS.md").read_text(encoding="utf-8")

    def test_a_second_run_changes_no_file_and_starts_no_agent(self, tmp_path: Path) -> None:
        project = self._opened(tmp_path)
        before = project.snapshot()
        marker = tmp_path / "marker.txt"

        project.run(project.failing_adapter(marker))

        assert project.snapshot() == before
        assert not marker.exists()

    def test_the_output_is_the_path_and_the_next_command(self, tmp_path: Path) -> None:
        project = self._opened(tmp_path)

        assert project.output() == ["docs/tickets/T1.01/TICKET.md", "hscaffold ticket plan T1.01"]

    def test_a_row_with_no_item_is_opened_when_the_agent_links_a_section(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path)
        project.build(items=[])
        link = project.link("UC-F1-01")
        sections = f'- [Sample use case]({link}): "A sample page."'
        adapter = StandInAiToolAdapter(script=project.script(sections=sections))

        assert project.run(adapter) == ExitCode.SUCCESS
        text = (project.folder() / "TICKET.md").read_text(encoding="utf-8")
        assert link in text
        assert TicketCheck(project.specs()).problems(text, project.folder()) == []

    def test_with_the_specs_module_off_the_ticket_links_the_roadmap_only(self, tmp_path: Path) -> None:
        project = SampleProject(tmp_path)
        project.build(items=[], specs_module=False)
        adapter = StandInAiToolAdapter(script=project.script())

        assert project.run(adapter) == ExitCode.SUCCESS
        text = (project.folder() / "TICKET.md").read_text(encoding="utf-8")
        assert "01-p1-sample.md" in text
        assert "02-functional" not in text
        assert TicketCheck(project.specs()).problems(text, project.folder(), specs=False) == []
        assert TicketOpening.NO_SPECS in (project.folder() / "PROGRESS.md").read_text(encoding="utf-8")
