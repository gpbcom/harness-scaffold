from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.spec.exception import SESpecPageRequestInvalid
from hscaffold.module.spec.page.creation import SpecPageCreation


class TestBatch:
    @staticmethod
    def written(folder: Path, text: str) -> Path:
        path = folder / "batch.json"
        path.write_text(text, encoding="utf-8")
        return path

    def _creation(self, root: Path) -> SpecPageCreation:
        return SpecPageCreation(ScopeRoots(project=root, home=root))

    def test_three_objects_give_three_requests_in_order(self, tmp_path: Path) -> None:
        path = self.written(
            tmp_path,
            '[{"kind": "uc", "owner": "F4", "title": "One"},'
            ' {"kind": "br", "owner": "F4", "title": "Two"},'
            ' {"kind": "d", "title": "Three"}]',
        )

        requests = self._creation(tmp_path).read_batch(path)

        assert [(r.kind, r.owner, r.title) for r in requests] == [
            ("uc", "F4", "One"),
            ("br", "F4", "Two"),
            ("d", None, "Three"),
        ]

    @pytest.mark.parametrize(
        "text",
        [
            "not json",
            "{}",
            '{"kind": "uc", "title": "x"}',
            "[]",
            '"text"',
            '[{"kind": "uc", "title": "x", "extra": 1}]',
            '[{"kind": "uc", "title": ""}]',
            '[{"kind": "uc", "title": "x"}, "nope"]',
        ],
        ids=[
            "not-json",
            "empty-object",
            "object",
            "empty-list",
            "string",
            "unknown-key",
            "empty-title",
            "not-an-object",
        ],
    )
    def test_a_bad_batch_is_refused(self, tmp_path: Path, text: str) -> None:
        with pytest.raises(SESpecPageRequestInvalid):
            self._creation(tmp_path).read_batch(self.written(tmp_path, text))

    def test_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SESpecPageRequestInvalid):
            self._creation(tmp_path).read_batch(tmp_path / "absent.json")

    def test_a_file_that_is_not_utf8_is_refused(self, tmp_path: Path) -> None:
        path = tmp_path / "batch.json"
        path.write_bytes(b"[\xff\xfe]")

        with pytest.raises(SESpecPageRequestInvalid):
            self._creation(tmp_path).read_batch(path)

    def test_the_cause_names_the_index_of_a_refused_object(self, tmp_path: Path) -> None:
        path = self.written(tmp_path, '[{"kind": "uc", "title": "x"}, {"kind": "uc", "title": ""}]')

        with pytest.raises(SESpecPageRequestInvalid) as raised:
            self._creation(tmp_path).read_batch(path)

        assert "1" in raised.value.cause
