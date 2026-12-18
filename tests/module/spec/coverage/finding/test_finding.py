from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.spec.coverage.finding.finding import SpecRetroFindings
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestSpecRetroFindings:
    DATE = "2026-12-18"
    PAGE = "docs/harness/retro-specs/runs/2026-12-18.md"
    KINDS = ("probable-bugs", "unsourced-facts", "open-questions", "remaining", "harness-problems")

    @staticmethod
    def _report(owner: str, role: str = "writer", **lists: Optional[List[Tuple[str, str]]]) -> Dict[str, JsonValue]:
        report: Dict[str, JsonValue] = {"owner": owner, "role": role}
        for key, notes in lists.items():
            if notes is not None:
                report[key.replace("_", "-")] = [{"source": source, "text": text} for source, text in notes]
        return report

    def _journal(self, project: CheckProject, name: str, reports: List[Dict[str, JsonValue]]) -> str:
        path = project.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"run": "retro-spec", "reports": reports}), encoding="utf-8")
        return name

    def _run(
        self, project: CheckProject, journals: List[str], date: Optional[str] = None, out: Optional[str] = None
    ) -> Tuple[ExitCode, str]:
        probe = TtyProbe(interactive=False)
        flow = SpecRetroFindings(project.roots(), console=TerminalConsole(probe=probe))
        code = flow.findings(journals, date=date if date is not None else self.DATE, out=out)
        return code, probe.output.getvalue()

    def _page(self, project: CheckProject, relative: Optional[str] = None) -> str:
        return (project.root / (relative or self.PAGE)).read_bytes().decode("utf-8")

    def _writer(self) -> Dict[str, JsonValue]:
        return self._report(
            "billing",
            probable_bugs=[("src/a.py", "Totals round twice."), ("src/b.py", "Tax is skipped.")],
            open_questions=[("UC-F1-01", "Which currency applies?")],
        )

    def test_a_writer_report_gives_its_three_lines_under_the_owner_each_with_its_source(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        journal = self._journal(project, "runs/one.json", [self._writer()])

        code, _ = self._run(project, [journal])

        page = self._page(project)
        assert code == ExitCode.SUCCESS
        assert page.startswith(f"# Findings of the retro-spec run of {self.DATE}\n\n## billing\n\n### Probable bugs\n")
        assert "- Totals round twice. (source: src/a.py, journal: one.json)\n" in page
        assert "- Tax is skipped. (source: src/b.py, journal: one.json)\n" in page
        assert "- Which currency applies? (source: UC-F1-01, journal: one.json)\n" in page

    def test_the_sections_come_in_their_order_and_a_blank_line_separates_the_blocks(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        journal = self._journal(project, "one.json", [self._writer()])

        self._run(project, [journal])

        page = self._page(project)
        headings = [line for line in page.splitlines() if line.startswith("### ")]
        assert headings == [
            "### Probable bugs",
            "### Unsourced facts",
            "### Open questions",
            "### Remaining",
            "### Harness problems",
        ]
        assert "\n\n### Unsourced facts\n" in page
        assert "\n\n## " not in page.split("## billing")[1]

    def test_the_owners_are_sorted(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        journal = self._journal(project, "one.json", [self._report("zeta"), self._report("alpha"), self._report("mid")])

        self._run(project, [journal])

        owners = [line for line in self._page(project).splitlines() if line.startswith("## ")]
        assert owners == ["## alpha", "## mid", "## zeta"]

    def test_two_journals_of_the_day_make_one_page_and_a_repeated_line_appears_once(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        first = self._journal(project, "one.json", [self._writer()])
        second = self._journal(
            project,
            "two.json",
            [
                self._report("billing", "reviewer", probable_bugs=[("src/a.py", "Totals round twice.")]),
                self._report("stock", remaining=[("src/s.py", "Stock is not counted.")]),
            ],
        )

        code, _ = self._run(project, [first, second])

        page = self._page(project)
        assert code == ExitCode.SUCCESS
        assert page.count("Totals round twice.") == 1
        assert "(source: src/a.py, journal: one.json)" in page
        assert "- Stock is not counted. (source: src/s.py, journal: two.json)" in page
        assert page.count("## stock") == 1

    def test_the_same_text_with_another_source_is_another_line(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        report = self._report("billing", probable_bugs=[("src/a.py", "Same."), ("src/b.py", "Same.")])
        journal = self._journal(project, "one.json", [report])

        self._run(project, [journal])

        assert self._page(project).count("- Same. (source:") == 2

    def test_a_second_run_merges_into_the_page_keeping_its_lines_and_adding_the_new_ones_after_them(
        self, tmp_path: Path
    ) -> None:
        project = CheckProject(tmp_path)
        first = self._journal(project, "one.json", [self._writer()])
        self._run(project, [first])
        second = self._journal(
            project, "two.json", [self._report("billing", probable_bugs=[("src/c.py", "Fresh bug.")])]
        )

        self._run(project, [second])

        page = self._page(project)
        old = page.index("- Tax is skipped.")
        assert (
            page.index("- Totals round twice.") < old < page.index("- Fresh bug. (source: src/c.py, journal: two.json)")
        )

    def test_a_second_run_with_nothing_new_changes_nothing(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        journal = self._journal(project, "one.json", [self._writer()])
        self._run(project, [journal])
        before = project.snapshot()

        code, _ = self._run(project, [journal])

        assert code == ExitCode.SUCCESS
        assert project.snapshot() == before

    def test_an_absent_list_reads_not_reported_and_an_empty_one_reads_none(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        report = self._report("billing", probable_bugs=[("src/a.py", "A bug.")], remaining=[])
        journal = self._journal(project, "one.json", [report])

        self._run(project, [journal])

        page = self._page(project)
        assert "### Remaining\n\nNone.\n" in page
        assert "### Unsourced facts\n\nnot reported\n" in page
        assert "### Probable bugs\n\n- A bug." in page

    def test_out_names_the_page_relative_to_the_project_root(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        journal = self._journal(project, "one.json", [self._writer()])

        code, output = self._run(project, [journal], out="notes/mine.md")

        assert code == ExitCode.SUCCESS
        assert "## billing" in self._page(project, "notes/mine.md")
        assert not (project.root / self.PAGE).exists()
        assert output.splitlines()[0] == "notes/mine.md"

    def test_the_path_and_the_counts_of_each_owner_are_printed(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        journal = self._journal(project, "one.json", [self._writer(), self._report("stock", remaining=[("x", "y")])])

        _, output = self._run(project, [journal])

        assert output.splitlines() == [
            self.PAGE,
            "billing\t2 probable bugs\t0 unsourced facts\t1 open questions\t0 remaining\t0 harness problems",
            "stock\t0 probable bugs\t0 unsourced facts\t0 open questions\t1 remaining\t0 harness problems",
        ]

    def test_an_absolute_journal_path_is_read(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        self._journal(project, "one.json", [self._writer()])

        code, _ = self._run(project, [str(project.root / "one.json")])

        assert code == ExitCode.SUCCESS
        assert "journal: one.json" in self._page(project)

    def test_spec_check_still_passes_with_the_page_written(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        journal = self._journal(project, "one.json", [self._writer()])
        self._run(project, [journal])

        code, output = project.run()

        assert code == ExitCode.SUCCESS
        assert output == ""

    def test_the_page_holds_only_unix_line_breaks(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        journal = self._journal(project, "one.json", [self._writer()])
        self._run(project, [journal])
        self._run(project, [journal])

        raw = (project.root / self.PAGE).read_bytes()

        assert b"\r" not in raw
        assert raw.endswith(b"\n")
