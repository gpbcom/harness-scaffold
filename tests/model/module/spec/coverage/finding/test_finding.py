from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.module.spec.coverage.enums import SpecCoverageState
from hscaffold.model.module.spec.coverage.finding.exception import (
    SEInvalidSpecCoverageFindingException,
    SESpecCoverageFindingInvalidFile,
    SESpecCoverageFindingInvalidItem,
    SESpecCoverageFindingInvalidKind,
    SESpecCoverageFindingInvalidLine,
    SESpecCoverageFindingInvalidReason,
    SESpecCoverageFindingInvalidState,
)
from hscaffold.model.module.spec.coverage.finding.finding import SpecCoverageFinding

VALID: Dict[str, JsonValue] = {
    "file": "docs/specs/coverage.md",
    "line": 4,
    "state": "missing",
    "kind": "class",
    "item": "Customer",
    "reason": "No page covers this item.",
}


def a_finding(**changes: JsonValue) -> SpecCoverageFinding:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return SpecCoverageFinding.model_validate(data)


class TestSpecCoverageFinding:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key != "line"}
        assert SpecCoverageFinding.model_validate(values).line == 1
        assert SpecCoverageFinding.LINE_MIN == 1

    @pytest.mark.parametrize("field", ["file", "state", "kind", "item", "reason"])
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            SpecCoverageFinding.model_validate(values)

    def test_full_valid_construction(self) -> None:
        finding = SpecCoverageFinding(
            file="a.md",
            line=7,
            state=SpecCoverageState.STALE,
            kind=CodeItemKind.ROUTE,
            item="GET /x",
            reason="The line moved.",
        )
        assert (finding.file, finding.line, finding.item, finding.reason) == ("a.md", 7, "GET /x", "The line moved.")
        assert finding.state is SpecCoverageState.STALE
        assert finding.kind is CodeItemKind.ROUTE

    def test_none_becomes_the_default(self) -> None:
        assert a_finding(line=None).line == 1

    @pytest.mark.parametrize("field", ["file", "state", "kind", "item", "reason"])
    def test_none_is_refused_for_a_required_field(self, field: str) -> None:
        with pytest.raises(SEInvalidSpecCoverageFindingException):
            a_finding(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("file", "", SESpecCoverageFindingInvalidFile),
            ("file", "   ", SESpecCoverageFindingInvalidFile),
            ("file", 3, SESpecCoverageFindingInvalidFile),
            ("file", "a\\b.md", SESpecCoverageFindingInvalidFile),
            ("file", "/a/b.md", SESpecCoverageFindingInvalidFile),
            ("line", 0, SESpecCoverageFindingInvalidLine),
            ("line", -1, SESpecCoverageFindingInvalidLine),
            ("line", True, SESpecCoverageFindingInvalidLine),
            ("line", "3", SESpecCoverageFindingInvalidLine),
            ("state", "unknown", SESpecCoverageFindingInvalidState),
            ("state", "", SESpecCoverageFindingInvalidState),
            ("state", 3, SESpecCoverageFindingInvalidState),
            ("kind", "unknown", SESpecCoverageFindingInvalidKind),
            ("kind", 3, SESpecCoverageFindingInvalidKind),
            ("item", "", SESpecCoverageFindingInvalidItem),
            ("item", "   ", SESpecCoverageFindingInvalidItem),
            ("item", 3, SESpecCoverageFindingInvalidItem),
            ("reason", "", SESpecCoverageFindingInvalidReason),
            ("reason", "   ", SESpecCoverageFindingInvalidReason),
            ("reason", 3, SESpecCoverageFindingInvalidReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_finding(**{field: bad})

    @pytest.mark.parametrize("state", ["covered", "empty", "invalid", "missing", "stale"])
    def test_a_state_is_accepted_as_its_value(self, state: str) -> None:
        assert a_finding(state=state).state == SpecCoverageState(state)

    def test_texts_are_stripped(self) -> None:
        finding = a_finding(item=" Customer ", reason="  Gone.  ")
        assert (finding.item, finding.reason) == ("Customer", "Gone.")

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_finding(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_finding().line = 4

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SESpecCoverageFindingInvalidFile,
            SESpecCoverageFindingInvalidItem,
            SESpecCoverageFindingInvalidKind,
            SESpecCoverageFindingInvalidLine,
            SESpecCoverageFindingInvalidReason,
            SESpecCoverageFindingInvalidState,
        ):
            assert issubclass(exception, SEInvalidSpecCoverageFindingException)
        assert issubclass(SEInvalidSpecCoverageFindingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        finding = a_finding()
        assert SpecCoverageFinding.model_validate(finding.model_dump(by_alias=True)) == finding
        assert SpecCoverageFinding.model_validate_json(finding.model_dump_json(by_alias=True)) == finding
