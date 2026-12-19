from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

from hscaffold.core.exception.enums import ExitCode
from tests.module.spec.check.helpers import CheckProject

SCREEN = "02-functional/f04-specifications/screens/s-f4-01-report.md"
GUI_INTERFACE = "gui:\n  interfaces:\n  - name: backoffice\n    kind: web\n"
GUI_SCREEN = [
    "Purpose",
    "Personas",
    "Entry points",
    "Wireframe",
    "Fields and columns",
    "Actions",
    "States",
    "Responsive behaviour",
    "Accessibility",
    "Components",
    "Shown in",
    "Open questions",
]
GUI_LIST = [
    "Purpose",
    "Personas",
    "Entry points",
    "Wireframe",
    "Columns",
    "Filters",
    "Sorting",
    "Bulk actions",
    "Actions",
    "States",
    "Responsive behaviour",
    "Accessibility",
    "Components",
    "Shown in",
    "Open questions",
]
TERMINAL = [
    "Personas",
    "Purpose",
    "Entry points",
    "Mock-up",
    "Prompts and fields",
    "Actions",
    "States",
    "Non-interactive mode",
    "Narrow terminals and plain output",
    "Accessibility",
    "Shown in",
    "Open questions",
]


def _project(tmp_path: Path, interface: bool) -> CheckProject:
    project = CheckProject(tmp_path)
    if interface:
        config = project.root / "harness.yaml"
        config.write_text(config.read_text(encoding="utf-8") + GUI_INTERFACE, encoding="utf-8")
    return project


def _page(headings: List[str]) -> str:
    body = "\n".join(f"## {heading}\n\nFilled in.\n" for heading in headings)
    return f"# S-F4-01 Report\n\n**Status:** ✅ specified\n\n{body}"


def _sections(project: CheckProject, headings: List[str]) -> Tuple[ExitCode, List[Tuple[str, int, str, str]]]:
    project.write(SCREEN, _page(headings))
    code, output = project.run()
    found = [finding for finding in project.findings(output) if finding[0] == SCREEN and finding[2] == "sections"]
    return code, found


class TestScreenCheck:
    def test_a_filled_gui_screen_page_passes_the_sections_check(self, tmp_path: Path) -> None:
        _, found = _sections(_project(tmp_path, True), GUI_SCREEN)

        assert found == []

    def test_a_filled_list_view_page_passes_the_sections_check(self, tmp_path: Path) -> None:
        _, found = _sections(_project(tmp_path, True), GUI_LIST)

        assert found == []

    def test_a_gui_screen_page_without_states_is_reported_as_missing_that_section(self, tmp_path: Path) -> None:
        headings = [heading for heading in GUI_SCREEN if heading != "States"]

        code, found = _sections(_project(tmp_path, True), headings)

        assert code == ExitCode.FAILURE
        assert [finding[3] for finding in found] == ['"## States" is missing. Add it in the order of the template.']

    def test_a_page_that_keeps_the_sections_of_the_terminal_template_still_passes(self, tmp_path: Path) -> None:
        _, found = _sections(_project(tmp_path, True), TERMINAL)

        assert found == []

    def test_without_an_interface_a_gui_page_is_judged_by_the_terminal_template_and_reported(
        self, tmp_path: Path
    ) -> None:
        code, found = _sections(_project(tmp_path, False), GUI_SCREEN)

        assert code == ExitCode.FAILURE
        assert found != []
        assert any("is not in the template" in finding[3] for finding in found)

    def test_without_an_interface_a_terminal_page_passes(self, tmp_path: Path) -> None:
        _, found = _sections(_project(tmp_path, False), TERMINAL)

        assert found == []
