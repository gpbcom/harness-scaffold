from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.enums import (
    ContractName,
    FindingKind,
    Impact,
    PersonaVerdict,
    ReleaseStatus,
    Severity,
    Surface,
)

PINNED: Dict[Type[StrEnum], List[str]] = {
    ContractName: [
        "bug-report",
        "persona",
        "release-event",
        "release-manifest",
        "release-verdict",
        "scenario",
        "verdict",
    ],
    FindingKind: ["bug", "usability-issue", "ambiguity", "test-defect", "not-yet-delivered"],
    Impact: ["low", "medium", "high"],
    PersonaVerdict: ["usable", "usable-with-workarounds", "not-usable", "not-applicable"],
    ReleaseStatus: ["pass", "pass-with-findings", "blocked", "aborted"],
    Severity: ["S1", "S2", "S3", "S4"],
    Surface: ["gui", "api", "cli"],
}


class TestEnums:
    @pytest.mark.parametrize("kind", list(PINNED))
    def test_each_enum_has_its_pinned_values_in_order(self, kind: Type[StrEnum]) -> None:
        assert [member.value for member in kind] == PINNED[kind]

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_a_member_is_built_from_its_value(self, kind: Type[StrEnum]) -> None:
        for value in PINNED[kind]:
            assert kind(value) == value

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_an_unknown_value_is_refused(self, kind: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="no-such-value"):
            kind("no-such-value")

    def test_the_member_names_of_the_severity_are_its_values(self) -> None:
        assert [member.name for member in Severity] == ["S1", "S2", "S3", "S4"]

    def test_the_names_of_the_contracts_are_kebab_case(self) -> None:
        assert ContractName.RELEASE_MANIFEST.value == "release-manifest"
        assert PersonaVerdict.USABLE_WITH_WORKAROUNDS.value == "usable-with-workarounds"
