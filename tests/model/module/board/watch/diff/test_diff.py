from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.watch.diff.diff import FixDiff
from hscaffold.model.module.board.watch.diff.exception import (
    SEFixDiffInvalidFiles,
    SEFixDiffInvalidLines,
    SEInvalidFixDiffException,
)


class TestFixDiff:
    def test_defaults(self) -> None:
        diff = FixDiff()
        assert diff.files == []
        assert diff.lines == FixDiff.LINES_MIN == 0
        assert diff.file_count == 0

    def test_full_valid_construction(self) -> None:
        diff = FixDiff.model_validate(
            {"files": [" src/b.py ", "src/a.py", "src/b.py", "README.md", "src/a.py "], "lines": 42}
        )
        assert diff.files == ["src/b.py", "src/a.py", "README.md"]
        assert diff.file_count == 3
        assert diff.lines == 42
        with pytest.raises(ValidationError):
            diff.lines = 1

    @pytest.mark.parametrize(("field", "default"), [("files", []), ("lines", 0)])
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        diff = FixDiff.model_validate({field: None})
        assert getattr(diff, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("files", [""], SEFixDiffInvalidFiles),
            ("files", ["src/a.py", "  "], SEFixDiffInvalidFiles),
            ("files", [None], SEFixDiffInvalidFiles),
            ("files", [3], SEFixDiffInvalidFiles),
            ("files", "src/a.py", SEFixDiffInvalidFiles),
            ("files", 3, SEFixDiffInvalidFiles),
            ("lines", -1, SEFixDiffInvalidLines),
            ("lines", True, SEFixDiffInvalidLines),
            ("lines", False, SEFixDiffInvalidLines),
            ("lines", 1.5, SEFixDiffInvalidLines),
            ("lines", "3", SEFixDiffInvalidLines),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            FixDiff.model_validate({field: value})
        assert isinstance(raised.value, SEInvalidFixDiffException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FixDiff.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        diff = FixDiff(files=["src/a.py", "src/b.py"], lines=7)
        assert FixDiff.model_validate(diff.model_dump()) == diff
        assert FixDiff.model_validate_json(diff.model_dump_json()) == diff
