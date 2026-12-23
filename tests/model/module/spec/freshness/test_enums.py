from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import Dict, List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.freshness.enums import (
    FreshnessCheck,
    FreshnessProblem,
    FreshnessReportFormat,
    FreshnessStatus,
)

PINNED: Dict[Type[StrEnum], List[Tuple[str, str]]] = {
    FreshnessCheck: [
        ("MANIFEST", "manifest"),
        ("MOCKUP", "mock-up"),
        ("PAGE", "page"),
        ("SCREENSHOT", "screenshot"),
    ],
    FreshnessProblem: [
        ("INVALID", "invalid"),
        ("MISSING", "missing"),
        ("NOT_CAPTURED", "not-captured"),
        ("ORPHANED", "orphaned"),
        ("STALE", "stale"),
        ("UNREADABLE", "unreadable"),
        ("WRONG_SIZE", "wrong-size"),
    ],
    FreshnessReportFormat: [("JSON", "json"), ("TEXT", "text")],
    FreshnessStatus: [("FAIL", "fail"), ("NOTE", "note")],
}


class TestEnums:
    @pytest.mark.parametrize("kind", list(PINNED))
    def test_each_enum_has_its_pinned_members_in_order(self, kind: Type[StrEnum]) -> None:
        assert [(member.name, member.value) for member in kind] == PINNED[kind]

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_a_member_is_built_from_its_value(self, kind: Type[StrEnum]) -> None:
        for name, value in PINNED[kind]:
            assert kind(value) is kind[name]

    @pytest.mark.parametrize("kind", list(PINNED))
    def test_an_unknown_value_is_refused(self, kind: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="no-such-value"):
            kind("no-such-value")
