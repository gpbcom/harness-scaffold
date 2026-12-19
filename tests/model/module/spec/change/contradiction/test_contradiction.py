from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.change.contradiction.contradiction import SpecChangeContradiction
from hscaffold.model.module.spec.change.contradiction.exception import (
    SEInvalidSpecChangeContradictionException,
    SESpecChangeContradictionInvalidFinding,
    SESpecChangeContradictionInvalidLine,
    SESpecChangeContradictionInvalidOptions,
    SESpecChangeContradictionInvalidOtherLine,
    SESpecChangeContradictionInvalidOtherPage,
    SESpecChangeContradictionInvalidPage,
)

VALID: Dict[str, JsonValue] = {
    "page": "docs/a.md",
    "line": 4,
    "other_page": "docs/b.md",
    "other_line": 9,
    "finding": "The two pages disagree on the limit.",
    "options": ["Keep the limit of a.md", "Keep the limit of b.md"],
}


def a_contradiction(**changes: JsonValue) -> SpecChangeContradiction:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return SpecChangeContradiction.model_validate(data)


class TestSpecChangeContradiction:
    def test_defaults(self) -> None:
        assert (SpecChangeContradiction.LINE_MIN, SpecChangeContradiction.OTHER_LINE_MIN) == (1, 1)
        assert SpecChangeContradiction.OPTIONS_MIN == 2
        for field in VALID:
            data = {key: value for key, value in VALID.items() if key != field}
            with pytest.raises(ValidationError):
                SpecChangeContradiction.model_validate(data)

    def test_full_valid_construction(self) -> None:
        found = a_contradiction()
        assert found.page == "docs/a.md"
        assert found.line == 4
        assert found.other_page == "docs/b.md"
        assert found.other_line == 9
        assert found.finding == "The two pages disagree on the limit."
        assert found.options == ["Keep the limit of a.md", "Keep the limit of b.md"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("page", SESpecChangeContradictionInvalidPage),
            ("line", SESpecChangeContradictionInvalidLine),
            ("other_page", SESpecChangeContradictionInvalidOtherPage),
            ("other_line", SESpecChangeContradictionInvalidOtherLine),
            ("finding", SESpecChangeContradictionInvalidFinding),
            ("options", SESpecChangeContradictionInvalidOptions),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_contradiction(**{field: None})

    @pytest.mark.parametrize(
        ("changes", "exception"),
        [
            ({"page": ""}, SESpecChangeContradictionInvalidPage),
            ({"page": 3}, SESpecChangeContradictionInvalidPage),
            ({"line": 0}, SESpecChangeContradictionInvalidLine),
            ({"line": -2}, SESpecChangeContradictionInvalidLine),
            ({"line": True}, SESpecChangeContradictionInvalidLine),
            ({"line": "4"}, SESpecChangeContradictionInvalidLine),
            ({"other_page": "  "}, SESpecChangeContradictionInvalidOtherPage),
            ({"other_page": 3}, SESpecChangeContradictionInvalidOtherPage),
            ({"other_line": 0}, SESpecChangeContradictionInvalidOtherLine),
            ({"other_line": False}, SESpecChangeContradictionInvalidOtherLine),
            ({"other_line": 1.5}, SESpecChangeContradictionInvalidOtherLine),
            ({"finding": ""}, SESpecChangeContradictionInvalidFinding),
            ({"finding": "First line.\nSecond line."}, SESpecChangeContradictionInvalidFinding),
            ({"finding": 7}, SESpecChangeContradictionInvalidFinding),
            ({"options": []}, SESpecChangeContradictionInvalidOptions),
            ({"options": ["Only one"]}, SESpecChangeContradictionInvalidOptions),
            ({"options": ["One", ""]}, SESpecChangeContradictionInvalidOptions),
            ({"options": ["One", 2]}, SESpecChangeContradictionInvalidOptions),
            ({"options": "One, two"}, SESpecChangeContradictionInvalidOptions),
        ],
    )
    def test_rejects_bad_values(self, changes: Dict[str, JsonValue], exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_contradiction(**changes)

    def test_a_line_of_one_is_accepted(self) -> None:
        found = a_contradiction(line=1, other_line=1)
        assert (found.line, found.other_line) == (1, 1)

    def test_the_first_option_is_kept_first(self) -> None:
        assert a_contradiction(options=["B", "A", "C"]).options[0] == "B"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_contradiction(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_contradiction().line = 5

    @pytest.mark.parametrize(
        "exception",
        [
            SESpecChangeContradictionInvalidFinding,
            SESpecChangeContradictionInvalidLine,
            SESpecChangeContradictionInvalidOptions,
            SESpecChangeContradictionInvalidOtherLine,
            SESpecChangeContradictionInvalidOtherPage,
            SESpecChangeContradictionInvalidPage,
        ],
    )
    def test_each_contradiction_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidSpecChangeContradictionException)
        assert issubclass(SEInvalidSpecChangeContradictionException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        found = a_contradiction()
        assert SpecChangeContradiction.model_validate(found.model_dump()) == found
        assert SpecChangeContradiction.model_validate_json(found.model_dump_json()) == found
