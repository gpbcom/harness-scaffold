from __future__ import annotations

import re
from pathlib import Path
from typing import List, Tuple

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.spec.coverage.drawing.drawing import SpecPageDrawing
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestSpecCheckIcons:
    HEADING = re.compile(r"^(#{1,6}) (.*)$", flags=re.MULTILINE)
    LEADING_ICONS = re.compile(r"^(?:[^\w\s]+ )+")

    def _plain(self, project: CheckProject) -> None:
        for path in project.docs.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            path.write_text(
                self.HEADING.sub(lambda m: f"{m[1]} {self.LEADING_ICONS.sub('', m[2])}", text), encoding="utf-8"
            )

    def _iconed(self, project: CheckProject) -> None:
        for path in project.docs.rglob("*.md"):
            text = path.read_text(encoding="utf-8")
            path.write_text(self.HEADING.sub(lambda m: f"{m[1]} 🔹 {m[2]}", text), encoding="utf-8")

    def _both(self, tmp_path: Path, defect: bool) -> Tuple[CheckProject, CheckProject]:
        plain = CheckProject(tmp_path / "plain")
        iconed = CheckProject(tmp_path / "iconed")
        for project in (plain, iconed):
            if defect:
                project.replace(project.RULE_TWO, "## Why\n\nFilled in.\n", "## Why\n\n")
                project.remove(project.RULE_ONE)
        self._plain(plain)
        self._iconed(iconed)
        return plain, iconed

    def _judged(self, project: CheckProject) -> Tuple[ExitCode, List[Tuple[int, str]]]:
        code, output = project.run()
        return code, [(line, check) for _, line, check, _ in project.findings(output)]

    def test_a_tree_passes_the_same_with_icons_on_its_headings_and_without(self, tmp_path: Path) -> None:
        (tmp_path / "plain").mkdir()
        (tmp_path / "iconed").mkdir()
        plain, iconed = self._both(tmp_path, defect=False)

        assert self._judged(plain) == self._judged(iconed)
        assert self._judged(plain)[0] == ExitCode.SUCCESS

    def test_a_tree_with_findings_gives_the_same_exit_code_and_findings_by_rule_and_line(self, tmp_path: Path) -> None:
        (tmp_path / "plain").mkdir()
        (tmp_path / "iconed").mkdir()
        plain, iconed = self._both(tmp_path, defect=True)

        code, found = self._judged(plain)
        assert code == ExitCode.FAILURE
        assert found
        assert self._judged(iconed) == (code, found)

    def test_a_page_created_from_the_shipped_templates_passes_the_section_and_flowchart_checks(
        self, tmp_path: Path
    ) -> None:
        project = CheckProject(tmp_path)
        probe = TtyProbe(interactive=False)

        SpecPageDrawing(project.roots(), console=TerminalConsole(probe=probe)).new("br", "F4", "Copies are masked")

        _, output = project.run()
        found = [item for item in project.findings(output) if "copies-are-masked" in item[0]]
        assert [item for item in found if item[2] in ("sections", "flowcharts")] == []
