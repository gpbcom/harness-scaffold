from __future__ import annotations

# Standard library imports
import re
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.gap.exception import (
    SEGapChangeInvalidFixPaths,
    SEGapChangeInvalidRuleIds,
    SEGapChangeInvalidTestPaths,
    SEGapChangeInvalidTestsPassingWithoutFix,
)


class GapChange(BaseModel):
    """A change that claims to close a harness gap: its fix, its tests and the rules it concerns.

    Attributes:
        fix_paths (List[str]): The paths of the files that fix the gap.
        test_paths (List[str]): The paths of the new tests.
        rule_ids (List[str]): The ids of the rules the change concerns.
        tests_passing_without_fix (List[str]): The new tests that passed with the fix removed.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    fix_paths: List[str] = Field(default_factory=list, description="The paths of the files that fix the gap.")
    test_paths: List[str] = Field(default_factory=list, description="The paths of the new tests.")
    rule_ids: List[str] = Field(default_factory=list, description="The ids of the rules the change concerns.")
    tests_passing_without_fix: List[str] = Field(
        default_factory=list, description="The new tests that passed with the fix removed."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("fix_paths", mode="before")
    def validate_fix_paths(cls, value: JsonValue) -> List[str]:
        """Check that ``fix_paths`` is a list of non-empty paths, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The paths, stripped and with forward slashes.

        Raises:
            SEGapChangeInvalidFixPaths: If the value is no list or a path is no string or is empty.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEGapChangeInvalidFixPaths(f"Invalid fix_paths: {value!r}.", "Must be a list of paths.")
        paths: List[str] = []
        for item in value:
            text = item.strip().replace("\\", "/") if isinstance(item, str) else ""
            if not text:
                raise SEGapChangeInvalidFixPaths(f"Invalid fix path: {item!r}.", "Must be a non-empty path.")
            paths.append(text)
        return paths

    @field_validator("test_paths", mode="before")
    def validate_test_paths(cls, value: JsonValue) -> List[str]:
        """Check that ``test_paths`` is a list of non-empty paths, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The paths, stripped and with forward slashes.

        Raises:
            SEGapChangeInvalidTestPaths: If the value is no list or a path is no string or is empty.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEGapChangeInvalidTestPaths(f"Invalid test_paths: {value!r}.", "Must be a list of paths.")
        paths: List[str] = []
        for item in value:
            text = item.strip().replace("\\", "/") if isinstance(item, str) else ""
            if not text:
                raise SEGapChangeInvalidTestPaths(f"Invalid test path: {item!r}.", "Must be a non-empty path.")
            paths.append(text)
        return paths

    @field_validator("rule_ids", mode="before")
    def validate_rule_ids(cls, value: JsonValue) -> List[str]:
        """Check that ``rule_ids`` is a list of rule ids, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The ids, stripped.

        Raises:
            SEGapChangeInvalidRuleIds: If the value is no list or an id does not match the id pattern.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEGapChangeInvalidRuleIds(f"Invalid rule_ids: {value!r}.", "Must be a list of rule ids.")
        rule_ids: List[str] = []
        for item in value:
            text = item.strip() if isinstance(item, str) else ""
            if not re.fullmatch(RuleEntry.ID_PATTERN, text):
                raise SEGapChangeInvalidRuleIds(f"Invalid rule id: {item!r}.", f"Must match {RuleEntry.ID_PATTERN}.")
            rule_ids.append(text)
        return rule_ids

    @field_validator("tests_passing_without_fix", mode="before")
    def validate_tests_passing_without_fix(cls, value: JsonValue) -> List[str]:
        """Check that ``tests_passing_without_fix`` is a list of non-empty paths, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The paths, stripped and with forward slashes.

        Raises:
            SEGapChangeInvalidTestsPassingWithoutFix: If the value is no list or a path is no string or is empty.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEGapChangeInvalidTestsPassingWithoutFix(
                f"Invalid tests_passing_without_fix: {value!r}.", "Must be a list of paths."
            )
        paths: List[str] = []
        for item in value:
            text = item.strip().replace("\\", "/") if isinstance(item, str) else ""
            if not text:
                raise SEGapChangeInvalidTestsPassingWithoutFix(
                    f"Invalid test path: {item!r}.", "Must be a non-empty path."
                )
            paths.append(text)
        return paths
