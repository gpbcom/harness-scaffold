from __future__ import annotations

import pytest

from tests.e2e.replay.result.decision import ReleaseDecision


class TestReleaseDecision:
    def test_the_line_names_the_change_and_the_decision(self) -> None:
        line = ReleaseDecision().line("planner to sonnet", "ship it")
        assert line == "Replay decision: planner to sonnet: ship it"
        assert line.startswith(ReleaseDecision.PREFIX)

    @pytest.mark.parametrize(("change", "decision"), [("", "ship it"), ("  ", "ship it"), ("lens", ""), ("lens", " ")])
    def test_an_empty_change_or_decision_is_refused(self, change: str, decision: str) -> None:
        with pytest.raises(ValueError, match=r"\S"):
            ReleaseDecision().line(change, decision)

    @pytest.mark.parametrize("dash", ["", "- "])
    def test_a_recorded_decision_is_found_in_the_release_notes(self, dash: str) -> None:
        notes = f"# Release 1.2.0\n\n{dash}Replay decision: planner to sonnet: ship it\n- Another change.\n"
        assert ReleaseDecision().recorded("planner to sonnet", notes) is True

    @pytest.mark.parametrize(
        "notes",
        [
            "",
            "- Replay decision: another change: ship it",
            "- Replay decision: planner to sonnet and more: ship it",
            "- Replay decision: planner to sonnet: ",
            "- Replay decision: planner to sonnet:    ",
            "- Replay decision: planner to sonnet:\nship it",
            "The planner to sonnet change was decided.",
        ],
    )
    def test_no_decision_is_found_for_another_change_or_an_empty_decision(self, notes: str) -> None:
        assert ReleaseDecision().recorded("planner to sonnet", notes) is False

    @pytest.mark.parametrize(
        ("flagged", "notes", "ships"),
        [
            (False, "", True),
            (True, "- Replay decision: lens: ship it", True),
            (True, "", False),
            (True, "- Replay decision: max-agents: ship it", False),
        ],
    )
    def test_a_flagged_change_ships_only_with_its_recorded_decision(
        self, flagged: bool, notes: str, ships: bool
    ) -> None:
        assert ReleaseDecision().ships("lens", flagged, notes) is ships
