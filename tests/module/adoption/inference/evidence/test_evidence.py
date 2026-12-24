from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.model.module.adoption.inference.convention.convention import InferredConvention
from hscaffold.module.adoption.inference.evidence.evidence import EvidenceCheck


class TestEvidenceCheck:
    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        root = tmp_path / "project"
        (root / "src").mkdir(parents=True)
        (root / "src" / "a.py").write_text("one\ntwo\nthree\n", encoding="utf-8")
        return root

    @staticmethod
    def _convention(statement: str, *citations: Tuple[str, int]) -> InferredConvention:
        evidence = [{"path": path, "line": line} for path, line in citations]
        return InferredConvention.model_validate({"statement": statement, "evidence": evidence})

    @staticmethod
    def _warnings(caplog: pytest.LogCaptureFixture) -> List[str]:
        return [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]

    def _assert_only_dropped(self, root: Path, citation: Tuple[str, int], caplog: pytest.LogCaptureFixture) -> None:
        convention = self._convention("Dropped.", citation)

        with caplog.at_level(logging.DEBUG):
            kept = EvidenceCheck(root).keep([convention])

        assert kept == []
        warnings = self._warnings(caplog)
        assert len(warnings) == 1
        assert citation[0] in warnings[0]

    @pytest.mark.parametrize("line", [1, 2, 3])
    def test_a_convention_citing_a_line_of_an_existing_file_is_kept(self, root: Path, line: int) -> None:
        convention = self._convention("Kept.", ("src/a.py", line))

        assert EvidenceCheck(root).keep([convention]) == [convention]

    def test_a_convention_whose_every_evidence_exists_is_kept(self, root: Path) -> None:
        (root / "b.py").write_text("no final newline", encoding="utf-8")
        convention = self._convention("Kept.", ("src/a.py", 3), ("b.py", 1))

        assert EvidenceCheck(root).keep([convention]) == [convention]

    def test_a_file_that_is_not_utf_8_can_still_be_cited(self, root: Path) -> None:
        (root / "latin.txt").write_bytes(b"caf\xe9\nsecond\n")
        convention = self._convention("Kept.", ("latin.txt", 2))

        assert EvidenceCheck(root).keep([convention]) == [convention]

    def test_a_root_reached_through_a_symlink_keeps_its_files(self, root: Path, tmp_path: Path) -> None:
        (tmp_path / "alias").symlink_to(root, target_is_directory=True)
        convention = self._convention("Kept.", ("src/a.py", 1))

        assert EvidenceCheck(tmp_path / "alias").keep([convention]) == [convention]

    @pytest.mark.parametrize("path", ["src/missing.py", "src"])
    def test_a_convention_citing_no_regular_file_is_dropped_and_logged(
        self, root: Path, path: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        self._assert_only_dropped(root, (path, 1), caplog)

    @pytest.mark.parametrize(("content", "line"), [("one\ntwo\n", 3), ("one\ntwo", 3), ("", 1)])
    def test_a_convention_citing_a_line_past_the_end_of_the_file_is_dropped_and_logged(
        self, root: Path, content: str, line: int, caplog: pytest.LogCaptureFixture
    ) -> None:
        (root / "short.py").write_text(content, encoding="utf-8")

        self._assert_only_dropped(root, ("short.py", line), caplog)

    def test_a_convention_leaving_the_root_through_a_symlinked_file_is_dropped_and_logged(
        self, root: Path, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        (tmp_path / "outside.py").write_text("outside\n", encoding="utf-8")
        (root / "link.py").symlink_to(tmp_path / "outside.py")

        self._assert_only_dropped(root, ("link.py", 1), caplog)

    def test_a_convention_leaving_the_root_through_a_symlinked_folder_is_dropped_and_logged(
        self, root: Path, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        (tmp_path / "other").mkdir()
        (tmp_path / "other" / "outside.py").write_text("outside\n", encoding="utf-8")
        (root / "linked").symlink_to(tmp_path / "other", target_is_directory=True)

        self._assert_only_dropped(root, ("linked/outside.py", 1), caplog)

    @pytest.mark.parametrize("path", [".env", "config/.env.local", "keys/server.pem", "deploy/id.key"])
    def test_a_convention_citing_a_secret_file_is_dropped_and_logged(
        self, root: Path, path: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text("SENTINEL=value\n", encoding="utf-8")

        self._assert_only_dropped(root, (path, 1), caplog)

        assert "SENTINEL" not in caplog.text

    def test_a_convention_with_no_evidence_is_dropped_and_logged(
        self, root: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            kept = EvidenceCheck(root).keep([self._convention("Unsupported.")])

        assert kept == []
        assert len(self._warnings(caplog)) == 1

    def test_one_bad_evidence_drops_the_whole_convention(self, root: Path, caplog: pytest.LogCaptureFixture) -> None:
        convention = self._convention("Half.", ("src/a.py", 1), ("src/missing.py", 1))

        with caplog.at_level(logging.DEBUG):
            kept = EvidenceCheck(root).keep([convention])

        assert kept == []
        assert "src/missing.py" in self._warnings(caplog)[0]

    def test_the_kept_conventions_stay_in_order_and_their_count_is_logged(
        self, root: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        conventions = [
            self._convention("First.", ("src/a.py", 1)),
            self._convention("Dropped.", ("src/missing.py", 1)),
            self._convention("Second.", ("src/a.py", 2)),
        ]

        with caplog.at_level(logging.DEBUG):
            kept = EvidenceCheck(root).keep(conventions)

        assert kept == [conventions[0], conventions[2]]
        warnings = self._warnings(caplog)
        assert len(warnings) == 1
        assert "1" in warnings[0]
        assert any("2" in record.getMessage() for record in caplog.records if record.levelno == logging.INFO)
