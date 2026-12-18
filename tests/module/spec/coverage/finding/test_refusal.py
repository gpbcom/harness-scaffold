from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.spec.coverage.finding.finding import SpecRetroFindings
from hscaffold.module.spec.exception import SESpecDateInvalid, SESpecFolderInvalid, SESpecJournalMissing
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestRefusal:
    DATE = "2026-12-18"
    PAGE = "docs/harness/retro-specs/runs/2026-12-18.md"
    REPORT = {"owner": "billing", "role": "writer", "probable-bugs": [{"source": "src/a.py", "text": "A bug."}]}

    def _good(self, project: CheckProject, name: str = "good.json") -> str:
        (project.root / name).write_text(json.dumps({"reports": [self.REPORT]}), encoding="utf-8")
        return name

    def _run(
        self, project: CheckProject, journals: List[str], date: Optional[str] = None, out: Optional[str] = None
    ) -> Tuple[ExitCode, str]:
        probe = TtyProbe(interactive=False)
        flow = SpecRetroFindings(project.roots(), console=TerminalConsole(probe=probe))
        code = flow.findings(journals, date=date if date is not None else self.DATE, out=out)
        return code, probe.output.getvalue()

    def _bad(self, project: CheckProject, kind: str) -> str:
        name = f"{kind}.json"
        match kind:
            case "missing":
                return name
            case "text":
                (project.root / name).write_text("not json {", encoding="utf-8")
            case "other-run":
                (project.root / name).write_text(json.dumps({"tickets": []}), encoding="utf-8")
            case "empty-reports":
                (project.root / name).write_text(json.dumps({"reports": []}), encoding="utf-8")
            case _:
                raise AssertionError(kind)
        return name

    @pytest.mark.parametrize("kind", ["missing", "text", "other-run", "empty-reports"])
    def test_a_journal_that_cannot_be_used_is_named_and_skipped(self, tmp_path: Path, kind: str) -> None:
        project = CheckProject(tmp_path)
        bad = self._bad(project, kind)
        good = self._good(project)

        code, output = self._run(project, [bad, good])

        assert code == ExitCode.SUCCESS
        assert f"Skipped {bad}: " in output
        assert "A bug." in (project.root / self.PAGE).read_text(encoding="utf-8")

    @pytest.mark.parametrize("kind", ["missing", "text", "other-run", "empty-reports"])
    def test_no_journal_left_raises_and_writes_no_page(self, tmp_path: Path, kind: str) -> None:
        project = CheckProject(tmp_path)
        bad = self._bad(project, kind)
        before = project.snapshot()

        with pytest.raises(SESpecJournalMissing) as caught:
            self._run(project, [bad])

        assert caught.value.EXIT_CODE == ExitCode.USAGE
        assert project.snapshot() == before

    def test_no_journal_at_all_raises(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)

        with pytest.raises(SESpecJournalMissing):
            self._run(project, [])

    @pytest.mark.parametrize("date", ["", "2026-13-01", "2026-02-30", "18-12-2026", "2026/12/18", "yesterday"])
    def test_a_bad_date_raises_and_writes_no_page(self, tmp_path: Path, date: str) -> None:
        project = CheckProject(tmp_path)
        good = self._good(project)
        before = project.snapshot()

        with pytest.raises(SESpecDateInvalid) as caught:
            self._run(project, [good], date=date)

        assert caught.value.EXIT_CODE == ExitCode.USAGE
        assert project.snapshot() == before

    @pytest.mark.parametrize("out", ["../outside.md", "/tmp/outside.md", ""])
    def test_a_page_outside_the_project_raises(self, tmp_path: Path, out: str) -> None:
        project = CheckProject(tmp_path)
        good = self._good(project)

        with pytest.raises(SESpecFolderInvalid) as caught:
            self._run(project, [good], out=out)

        assert caught.value.EXIT_CODE == ExitCode.USAGE
        assert not (tmp_path / "outside.md").exists()

    def test_a_page_that_cannot_be_written_prints_the_reason_and_the_findings_and_fails(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        good = self._good(project)
        (project.root / self.PAGE).mkdir(parents=True)

        code, output = self._run(project, [good])

        assert code == ExitCode.FAILURE
        assert self.PAGE in output
        assert "# Findings of the retro-spec run of 2026-12-18" in output
        assert "- A bug. (source: src/a.py, journal: good.json)" in output
        assert (project.root / self.PAGE).is_dir()

    def test_the_journals_are_left_untouched(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        good = self._good(project)
        bad = self._bad(project, "text")
        before = {name: (project.root / name).read_bytes() for name in (good, bad)}

        self._run(project, [good, bad])

        assert {name: (project.root / name).read_bytes() for name in (good, bad)} == before
