from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.module.board.release.change.change import ReleaseChange
from hscaffold.model.module.board.release.enums import ChangeKind, ReleaseOutcome
from hscaffold.model.module.board.release.record.record import ReleaseRecord
from hscaffold.model.module.board.release.suite.suite import SuiteResult
from hscaffold.module.board.release.document.document import ReleaseDocuments
from hscaffold.module.board.release.exception import SEReleaseReportMissing, SEReleaseSuiteFailed


class TestReleaseDocuments:
    def _record(self, version: str = "1.2.0", verdict: ReleaseOutcome = ReleaseOutcome.PASSED) -> ReleaseRecord:
        failed = 0 if verdict == ReleaseOutcome.PASSED else 2
        return ReleaseRecord(
            version=version,
            tag=f"v{version}",
            branch=f"release/{version}",
            from_commit="a1b2c3d",
            last_tag="v1.1.0",
            started_by="ana",
            suites=[
                SuiteResult(name="python", passed=412, failed=failed, skipped=3, time_s=91.0),
                SuiteResult(name="typescript", passed=20, time_s=4.5),
            ],
            verdict=verdict,
            changes=[
                ReleaseChange(number=12, title="Fix the login", kind=ChangeKind.BUGFIX),
                ReleaseChange(number=11, title="Add the board", kind=ChangeKind.FEATURE),
                ReleaseChange(title="Tidy the docs"),
                ReleaseChange(number=13, title="Add the cache", kind=ChangeKind.FEATURE),
            ],
            notes_path=f"docs/releases/v{version}/RELEASE_NOTES.md",
            report_path=f"docs/releases/v{version}/TEST_REPORT.md",
            raw_reports_dir=f"docs/releases/v{version}/tests/",
            pull_requests=[230],
        )

    def _reports(self, folder: Path, *suites: str) -> Path:
        folder.mkdir(exist_ok=True)
        for suite in suites:
            text = f'<testsuite name="{suite}" tests="3" failures="0" errors="0" skipped="0" time="1"/>'
            (folder / f"{suite}.xml").write_text(text, encoding="utf-8")
        return folder

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {str(path.relative_to(root)): path.read_bytes() for path in root.rglob("*") if path.is_file()}

    def _root(self, tmp_path: Path) -> Path:
        root = tmp_path / "root"
        root.mkdir()
        return root

    def test_the_paths_are_relative_posix_paths_of_the_version(self, tmp_path: Path) -> None:
        assert ReleaseDocuments(tmp_path).paths("1.2.0") == (
            "docs/releases/v1.2.0/RELEASE_NOTES.md",
            "docs/releases/v1.2.0/TEST_REPORT.md",
            "docs/releases/v1.2.0/tests/",
        )

    def test_the_changelog_section_groups_the_changes_by_kind_in_enum_order(self, tmp_path: Path) -> None:
        section = ReleaseDocuments(tmp_path).changelog_section(self._record())
        lines = [line for line in section.splitlines() if line.strip()]
        assert lines == [
            "## v1.2.0",
            "### bugfix",
            "- Fix the login (#12)",
            "### feature",
            "- Add the board (#11)",
            "- Add the cache (#13)",
            "### other",
            "- Tidy the docs",
        ]

    def test_write_creates_the_changelog_the_notes_the_report_and_the_raw_reports(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        reports = self._reports(tmp_path / "reports", "python", "typescript")
        written = ReleaseDocuments(root).write(self._record(), reports)
        base = "docs/releases/v1.2.0"
        assert written == sorted(
            [
                "CHANGELOG.md",
                f"{base}/RELEASE_NOTES.md",
                f"{base}/TEST_REPORT.md",
                f"{base}/tests/python.xml",
                f"{base}/tests/typescript.xml",
            ]
        )
        changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
        assert changelog.startswith("# Changelog")
        assert "## v1.2.0" in changelog
        notes = (root / base / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        assert "1.2.0" in notes
        assert "v1.1.0" in notes
        assert "Fix the login" in notes
        report = (root / base / "TEST_REPORT.md").read_text(encoding="utf-8")
        assert "python" in report
        assert "typescript" in report
        assert "412" in report
        assert "passed" in report
        assert (root / base / "tests" / "python.xml").read_bytes() == (reports / "python.xml").read_bytes()

    def test_a_second_write_gives_the_same_bytes_and_never_doubles_the_section(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        reports = self._reports(tmp_path / "reports", "python", "typescript")
        documents = ReleaseDocuments(root)
        first = documents.write(self._record(), reports)
        before = self._snapshot(root)
        second = documents.write(self._record(), reports)
        assert second == first
        assert self._snapshot(root) == before
        assert (root / "CHANGELOG.md").read_text(encoding="utf-8").count("## v1.2.0") == 1

    def test_an_older_section_is_kept_below_the_new_one(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        reports = self._reports(tmp_path / "reports", "python", "typescript")
        documents = ReleaseDocuments(root)
        documents.write(self._record("1.1.0"), reports)
        documents.write(self._record("1.2.0"), reports)
        changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
        assert changelog.count("# Changelog") == 1
        assert changelog.index("## v1.2.0") < changelog.index("## v1.1.0")

    def test_a_missing_report_leaves_the_tree_unchanged(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        (root / "CHANGELOG.md").write_text("# Changelog\n\n## v1.1.0\n", encoding="utf-8")
        reports = self._reports(tmp_path / "reports", "python")
        before = self._snapshot(root)
        with pytest.raises(SEReleaseReportMissing, match="typescript"):
            ReleaseDocuments(root).write(self._record(), reports)
        assert self._snapshot(root) == before

    def test_a_failed_verdict_leaves_the_tree_unchanged(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        (root / "CHANGELOG.md").write_text("# Changelog\n\n## v1.1.0\n", encoding="utf-8")
        reports = self._reports(tmp_path / "reports", "python", "typescript")
        before = self._snapshot(root)
        with pytest.raises(SEReleaseSuiteFailed):
            ReleaseDocuments(root).write(self._record(verdict=ReleaseOutcome.FAILED), reports)
        assert self._snapshot(root) == before

    def test_no_written_file_holds_a_carriage_return(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        reports = self._reports(tmp_path / "reports", "python", "typescript")
        written: List[str] = ReleaseDocuments(root).write(self._record(), reports)
        for relative in written:
            if relative.endswith(".md"):
                assert b"\r" not in (root / relative).read_bytes()
