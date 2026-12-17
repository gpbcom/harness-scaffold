from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.enforcer.pattern.enums import PatternPresence, PatternTarget


class TestEnums:
    def test_the_pattern_presences_have_their_values(self) -> None:
        assert {member.name: member.value for member in PatternPresence} == {
            "FORBIDDEN": "forbidden",
            "REQUIRED": "required",
        }

    def test_the_pattern_targets_have_their_values(self) -> None:
        assert {member.name: member.value for member in PatternTarget} == {"PATH": "path", "TEXT": "text"}

    def test_an_unknown_pattern_presence_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid PatternPresence"):
            PatternPresence("allowed")

    def test_an_unknown_pattern_target_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid PatternTarget"):
            PatternTarget("name")
