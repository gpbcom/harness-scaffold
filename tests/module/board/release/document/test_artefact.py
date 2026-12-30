from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Sequence, Type

import pytest

from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.model.module.board.release.change.change import ReleaseChange
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseStepKind
from hscaffold.model.module.board.release.enums import ChangeKind, ReleaseOutcome
from hscaffold.model.module.board.release.record.record import ReleaseRecord
from hscaffold.model.module.board.release.suite.suite import SuiteResult
from hscaffold.module.board.release.document.document import ReleaseDocuments
from hscaffold.module.board.release.document.note.note import ReleaseNote
from hscaffold.module.board.release.exception import SEReleaseReportMissing, SEReleaseSuiteFailed


class TestArtefactDocuments:
    BASE = "docs/releases/v1.2.0"

    def _artefacts(self) -> List[ReleaseArtefactRecord]:
        return [
            ReleaseArtefactRecord(
                name="wheel", kind=ArtefactKind.PACKAGE, file="dist/demo.whl", sha256="b" * 64, publish_to="pypi"
            ),
            ReleaseArtefactRecord(name="binaries", kind=ArtefactKind.BINARY, file="dist/demo", sha256="a" * 64),
        ]

    def _record(
        self,
        artefacts: Optional[Sequence[ReleaseArtefactRecord]] = None,
        verdict: ReleaseOutcome = ReleaseOutcome.PASSED,
    ) -> ReleaseRecord:
        failed = 0 if verdict == ReleaseOutcome.PASSED else 2
        return ReleaseRecord(
            version="1.2.0",
            tag="v1.2.0",
            branch="release/1.2.0",
            from_commit="a1b2c3d",
            last_tag="v1.1.0",
            suites=[
                SuiteResult(name="python", passed=412, failed=failed, skipped=3, time_s=91.0),
                SuiteResult(name="typescript", passed=20, time_s=4.5),
            ],
            verdict=verdict,
            changes=[
                ReleaseChange(number=12, title="Fix the login", kind=ChangeKind.BUGFIX),
                ReleaseChange(number=11, title="Add the board", kind=ChangeKind.FEATURE),
            ],
            notes_path=f"{self.BASE}/RELEASE_NOTES.md",
            report_path=f"{self.BASE}/TEST_REPORT.md",
            raw_reports_dir=f"{self.BASE}/tests/",
            artefacts=list(artefacts or []),
        )

    def _definition(self, artefacts: Sequence[str] = ()) -> ReleaseDefinition:
        return ReleaseDefinition(
            version="1.2.0",
            name="Board",
            step_kind=ReleaseStepKind.TICKETS,
            step=["T1.01", "T1.02"],
            artefacts=list(artefacts),
            line=5,
        )

    def _tickets(self) -> List[BoardRecord]:
        return [
            BoardRecord(roadmap_id="T1.01", kind=BoardItemKind.TICKET, title="Write the board"),
            BoardRecord(roadmap_id="T1.02", kind=BoardItemKind.TICKET, title="Cache the board"),
        ]

    def _reports(self, folder: Path, *suites: str) -> Path:
        folder.mkdir(exist_ok=True)
        for suite in suites:
            text = f'<testsuite name="{suite}" tests="3" failures="0" errors="0" skipped="0" time="1"/>'
            (folder / f"{suite}.xml").write_text(text, encoding="utf-8")
        return folder

    def _project(self, tmp_path: Path, name: str = "project") -> Path:
        root = tmp_path / name
        root.mkdir()
        (root / "CHANGELOG.md").write_text("# Changelog\n\n## v1.1.0\n", encoding="utf-8")
        return root

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()}

    def _text(self, root: Path, name: str) -> str:
        return (root / self.BASE / name).read_text(encoding="utf-8")

    def test_the_path_of_the_artefact_list_is_beside_the_release_notes(self, tmp_path: Path) -> None:
        assert ReleaseDocuments.ARTEFACTS_FILE == "ARTEFACTS.md"
        assert ReleaseDocuments(tmp_path).artefacts_path("1.2.0") == f"{self.BASE}/ARTEFACTS.md"

    def test_the_release_notes_of_a_definition_hold_its_heading_tickets_changes_summary_and_artefacts(
        self, tmp_path: Path
    ) -> None:
        root = self._project(tmp_path)
        reports = self._reports(tmp_path / "reports", "python", "typescript")
        artefacts = self._artefacts()

        ReleaseDocuments(root).write(self._record(artefacts), reports, self._definition(), self._tickets())

        notes = self._text(root, "RELEASE_NOTES.md")
        assert "1.2.0" in notes
        assert "v1.1.0" in notes
        assert "Board, reached when T1.01, T1.02 is done." in notes
        assert "- T1.01 Write the board\n- T1.02 Cache the board" in notes
        assert "- Fix the login (#12)" in notes
        assert "- Add the board (#11)" in notes
        assert "2 suites: 432 passed, 0 failed, 3 skipped. Verdict: passed." in notes
        assert ReleaseNote().artefacts(artefacts) in notes
        assert "a" * 64 in notes
        assert "b" * 64 in notes
        assert "{{" not in notes

    def test_the_artefact_list_is_written_and_listed_in_the_result(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        reports = self._reports(tmp_path / "reports", "python", "typescript")
        artefacts = self._artefacts()

        written = ReleaseDocuments(root).write(self._record(artefacts), reports, self._definition(), self._tickets())

        assert written == sorted(
            [
                "CHANGELOG.md",
                f"{self.BASE}/ARTEFACTS.md",
                f"{self.BASE}/RELEASE_NOTES.md",
                f"{self.BASE}/TEST_REPORT.md",
                f"{self.BASE}/tests/python.xml",
                f"{self.BASE}/tests/typescript.xml",
            ]
        )
        expected = ReleaseNote().artefact_list("1.2.0", artefacts).encode("utf-8")
        assert (root / self.BASE / "ARTEFACTS.md").read_bytes() == expected

    def test_artefacts_with_no_definition_are_written_in_the_notes_and_the_list(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        reports = self._reports(tmp_path / "reports", "python", "typescript")
        artefacts = self._artefacts()

        written = ReleaseDocuments(root).write(self._record(artefacts), reports)

        assert f"{self.BASE}/ARTEFACTS.md" in written
        assert ReleaseNote().artefacts(artefacts) in self._text(root, "RELEASE_NOTES.md")
        assert self._text(root, "ARTEFACTS.md") == ReleaseNote().artefact_list("1.2.0", artefacts)

    def test_a_definition_that_says_none_says_that_no_artefact_was_built(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        reports = self._reports(tmp_path / "reports", "python", "typescript")

        written = ReleaseDocuments(root).write(
            self._record([]), reports, self._definition([ReleaseDefinition.NONE]), self._tickets()
        )

        assert f"{self.BASE}/ARTEFACTS.md" in written
        assert ReleaseNote.NO_ARTEFACT in self._text(root, "RELEASE_NOTES.md")
        assert self._text(root, "ARTEFACTS.md") == ReleaseNote().artefact_list("1.2.0", [])

    def test_a_release_with_no_definition_and_no_artefact_writes_the_files_and_bytes_of_today(
        self, tmp_path: Path
    ) -> None:
        reports = self._reports(tmp_path / "reports", "python", "typescript")
        today = self._project(tmp_path, "today")
        extended = self._project(tmp_path, "extended")

        first = ReleaseDocuments(today).write(self._record(), reports)
        second = ReleaseDocuments(extended).write(self._record(), reports, None, self._tickets())

        assert second == first
        assert self._snapshot(extended) == self._snapshot(today)
        assert f"{self.BASE}/ARTEFACTS.md" not in self._snapshot(extended)

    def test_no_file_written_for_a_definition_holds_a_carriage_return(self, tmp_path: Path) -> None:
        root = self._project(tmp_path)
        reports = self._reports(tmp_path / "reports", "python", "typescript")

        written = ReleaseDocuments(root).write(
            self._record(self._artefacts()), reports, self._definition(), self._tickets()
        )

        for relative in written:
            if relative.endswith(".md"):
                assert b"\r" not in (root / relative).read_bytes()

    @pytest.mark.parametrize(
        ("verdict", "suites", "refusal"),
        [
            (ReleaseOutcome.FAILED, ["python", "typescript"], SEReleaseSuiteFailed),
            (ReleaseOutcome.PASSED, ["python"], SEReleaseReportMissing),
        ],
    )
    def test_a_refused_release_of_a_definition_writes_nothing(
        self, tmp_path: Path, verdict: ReleaseOutcome, suites: List[str], refusal: Type[Exception]
    ) -> None:
        root = self._project(tmp_path)
        reports = self._reports(tmp_path / "reports", *suites)
        before = self._snapshot(root)

        with pytest.raises(refusal):
            ReleaseDocuments(root).write(
                self._record(self._artefacts(), verdict), reports, self._definition(), self._tickets()
            )

        assert self._snapshot(root) == before
