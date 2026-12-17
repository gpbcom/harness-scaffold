from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.gap.change import GapChange
from hscaffold.model.module.rule.gap.exception import (
    SEGapChangeInvalidFixPaths,
    SEGapChangeInvalidRuleIds,
    SEGapChangeInvalidTestPaths,
    SEGapChangeInvalidTestsPassingWithoutFix,
    SEInvalidGapChangeException,
)


class TestGapChange:
    def test_defaults(self) -> None:
        change = GapChange()

        assert change.fix_paths == []
        assert change.test_paths == []
        assert change.rule_ids == []
        assert change.tests_passing_without_fix == []

    def test_full_valid_construction(self) -> None:
        change = GapChange(
            fix_paths=[" src/a.py "],
            test_paths=["tests/test_a.py", "tests/test_b.py"],
            rule_ids=["RULE-3", "TKT-12"],
            tests_passing_without_fix=["tests/test_b.py"],
        )

        assert change.fix_paths == ["src/a.py"]
        assert change.test_paths == ["tests/test_a.py", "tests/test_b.py"]
        assert change.rule_ids == ["RULE-3", "TKT-12"]
        assert change.tests_passing_without_fix == ["tests/test_b.py"]

    def test_none_becomes_the_default(self) -> None:
        change = GapChange.model_validate(
            {"fix_paths": None, "test_paths": None, "rule_ids": None, "tests_passing_without_fix": None}
        )

        assert change == GapChange()

    @pytest.mark.parametrize("field", ["fix_paths", "test_paths", "tests_passing_without_fix"])
    def test_paths_with_backslashes_are_stored_with_slashes(self, field: str) -> None:
        data: Dict[str, JsonValue] = {field: ["tests\\sub\\test_a.py"]}

        assert getattr(GapChange.model_validate(data), field) == ["tests/sub/test_a.py"]

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("fix_paths", "src/a.py", SEGapChangeInvalidFixPaths),
            ("fix_paths", 5, SEGapChangeInvalidFixPaths),
            ("fix_paths", [5], SEGapChangeInvalidFixPaths),
            ("fix_paths", [True], SEGapChangeInvalidFixPaths),
            ("fix_paths", [""], SEGapChangeInvalidFixPaths),
            ("fix_paths", ["  "], SEGapChangeInvalidFixPaths),
            ("test_paths", "tests/a.py", SEGapChangeInvalidTestPaths),
            ("test_paths", True, SEGapChangeInvalidTestPaths),
            ("test_paths", [5], SEGapChangeInvalidTestPaths),
            ("test_paths", [""], SEGapChangeInvalidTestPaths),
            ("test_paths", ["  "], SEGapChangeInvalidTestPaths),
            ("rule_ids", "RULE-1", SEGapChangeInvalidRuleIds),
            ("rule_ids", 5, SEGapChangeInvalidRuleIds),
            ("rule_ids", [5], SEGapChangeInvalidRuleIds),
            ("rule_ids", [""], SEGapChangeInvalidRuleIds),
            ("rule_ids", ["rule-1"], SEGapChangeInvalidRuleIds),
            ("rule_ids", ["RULE-0"], SEGapChangeInvalidRuleIds),
            ("rule_ids", ["RULE1"], SEGapChangeInvalidRuleIds),
            ("tests_passing_without_fix", "tests/a.py", SEGapChangeInvalidTestsPassingWithoutFix),
            ("tests_passing_without_fix", 5, SEGapChangeInvalidTestsPassingWithoutFix),
            ("tests_passing_without_fix", [None], SEGapChangeInvalidTestsPassingWithoutFix),
            ("tests_passing_without_fix", [""], SEGapChangeInvalidTestsPassingWithoutFix),
            ("tests_passing_without_fix", ["  "], SEGapChangeInvalidTestsPassingWithoutFix),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {field: value}

        with pytest.raises(exception):
            GapChange.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SEGapChangeInvalidFixPaths,
            SEGapChangeInvalidRuleIds,
            SEGapChangeInvalidTestPaths,
            SEGapChangeInvalidTestsPassingWithoutFix,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidGapChangeException)
        assert issubclass(SEInvalidGapChangeException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GapChange.model_validate({"fix_paths": [], "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        change = GapChange()

        with pytest.raises(ValidationError):
            change.fix_paths = ["a.py"]

    def test_round_trip(self) -> None:
        change = GapChange(
            fix_paths=["src/a.py"],
            test_paths=["tests/test_a.py"],
            rule_ids=["RULE-2"],
            tests_passing_without_fix=["tests/test_a.py"],
        )

        assert GapChange.model_validate(change.model_dump()) == change
        assert GapChange.model_validate_json(change.model_dump_json()) == change
