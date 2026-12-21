from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.review.decision.decision import ReviewDecision
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.module.adoption.review.exception import SEReviewFileError
from hscaffold.module.adoption.review.file.file import ReviewFile

VALID = (
    "decisions:\n"
    "  - id: AR-01\n"
    "    statement: First rule.\n"
    "    status: confirmed\n"
    "  - id: AR-02\n"
    "    statement: Second rule.\n"
    "    status: rejected\n"
)


def _write_raw(root: Path, content: bytes) -> Path:
    path = root / ".hscaffold" / "adoption" / "review.yaml"
    path.parent.mkdir(parents=True)
    path.write_bytes(content)
    return path


def _decisions() -> List[ReviewDecision]:
    return [
        ReviewDecision(id="AR-02", statement="Second rule.", status=DecisionStatus.REJECTED),
        ReviewDecision(
            id="AR-01",
            statement="First rule.",
            status=DecisionStatus.EDITED,
            edited_statement="First rule, reworded.",
            decided_by="ada",
        ),
    ]


class TestReviewFile:
    def test_the_path_is_under_the_adoption_folder(self, tmp_path: Path) -> None:
        assert ReviewFile(tmp_path).path == tmp_path / ".hscaffold" / "adoption" / "review.yaml"

    def test_a_missing_file_does_not_exist_and_reads_as_empty(self, tmp_path: Path) -> None:
        review = ReviewFile(tmp_path)
        assert review.exists() is False
        assert review.read() == []

    def test_a_valid_file_is_read(self, tmp_path: Path) -> None:
        _write_raw(tmp_path, VALID.encode("utf-8"))
        decisions = ReviewFile(tmp_path).read()
        assert [d.id for d in decisions] == ["AR-01", "AR-02"]
        assert decisions[1].status == DecisionStatus.REJECTED

    def test_write_creates_the_folder(self, tmp_path: Path) -> None:
        review = ReviewFile(tmp_path)
        review.write(_decisions())
        assert review.exists()
        assert (tmp_path / ".hscaffold" / "adoption").is_dir()

    def test_write_then_read_gives_the_decisions_back_sorted_by_id(self, tmp_path: Path) -> None:
        review = ReviewFile(tmp_path)
        review.write(_decisions())
        assert review.read() == sorted(_decisions(), key=lambda decision: decision.id)

    def test_write_uses_kebab_case_keys_and_leaves_none_out(self, tmp_path: Path) -> None:
        review = ReviewFile(tmp_path)
        review.write(_decisions())
        text = review.path.read_text(encoding="utf-8")
        assert "edited-statement:" in text
        assert "decided-by:" in text
        assert "edited_statement" not in text
        assert "decided_by" not in text
        assert text.count("decided-by:") == 1
        assert "null" not in text

    def test_write_uses_unix_line_endings(self, tmp_path: Path) -> None:
        review = ReviewFile(tmp_path)
        review.write(_decisions())
        content = review.path.read_bytes()
        assert b"\r" not in content
        assert content.endswith(b"\n")

    def test_write_keeps_non_ascii_text_as_utf8(self, tmp_path: Path) -> None:
        review = ReviewFile(tmp_path)
        decision = ReviewDecision(
            id="AR-01", statement="Les tests sont écrits d'abord.", status=DecisionStatus.CONFIRMED
        )
        review.write([decision])
        assert review.read() == [decision]

    def test_write_replaces_an_existing_file_and_leaves_no_temporary_file(self, tmp_path: Path) -> None:
        review = ReviewFile(tmp_path)
        review.write(_decisions())
        review.write(_decisions()[:1])
        assert len(review.read()) == 1
        assert [p.name for p in review.path.parent.iterdir()] == ["review.yaml"]

    @pytest.mark.parametrize(
        ("content", "line", "field", "action"),
        [
            pytest.param(
                VALID.replace("status: rejected", 'status: "maybe"').encode(),
                7,
                "status",
                "Allowed: confirmed, edited, rejected.",
                id="unknown-status",
            ),
            pytest.param(
                VALID.replace("    status: rejected\n", "    status: rejected\n    colour: red\n").encode(),
                8,
                "colour",
                None,
                id="unknown-key",
            ),
            pytest.param(
                VALID.replace("    status: rejected\n", "").encode(),
                5,
                "status",
                None,
                id="missing-status",
            ),
            pytest.param(
                b"decisions:\n  - id: [AR-01\n    statement: x\n",
                None,
                None,
                None,
                id="yaml-syntax-error",
            ),
            pytest.param(b"- id: AR-01\n", None, None, None, id="top-level-not-a-mapping"),
            pytest.param(
                VALID.replace("AR-02", "AR-01").encode(),
                5,
                "id",
                None,
                id="duplicate-id",
            ),
            pytest.param(b"decisions:\n  - id: AR-01\n    statement: \xff\xfe\n", None, None, None, id="not-utf-8"),
        ],
    )
    def test_an_invalid_file_is_refused_and_left_unchanged(
        self, tmp_path: Path, content: bytes, line: Optional[int], field: Optional[str], action: Optional[str]
    ) -> None:
        path = _write_raw(tmp_path, content)
        with pytest.raises(SEReviewFileError) as caught:
            ReviewFile(tmp_path).read()
        assert "review.yaml" in caught.value.cause
        if line is not None:
            assert caught.value.cause.startswith(f"review.yaml line {line}:")
        if field is not None:
            assert field in caught.value.cause
        if action is not None:
            assert caught.value.action == action
        assert path.read_bytes() == content

    def test_the_screen_message_for_an_unknown_status_is_exact(self, tmp_path: Path) -> None:
        _write_raw(tmp_path, VALID.replace("status: rejected", 'status: "maybe"').encode())
        with pytest.raises(SEReviewFileError) as caught:
            ReviewFile(tmp_path).read()
        assert caught.value.cause == 'review.yaml line 7: unknown status "maybe".'
        assert caught.value.action == "Allowed: confirmed, edited, rejected."
