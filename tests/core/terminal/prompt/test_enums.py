from __future__ import annotations

from hscaffold.core.terminal.prompt.enums import ConfirmAnswer


class TestEnums:
    def test_confirm_answer_members_and_values_are_pinned(self) -> None:
        assert {member.name: member.value for member in ConfirmAnswer} == {
            "NO": "no",
            "UNATTENDED": "unattended",
            "YES": "yes",
        }

    def test_confirm_answer_values_are_kebab_case(self) -> None:
        assert all("_" not in member.value for member in ConfirmAnswer)

    def test_confirm_answer_members_are_unique(self) -> None:
        values = [member.value for member in ConfirmAnswer]
        assert len(values) == len(set(values))
        assert ConfirmAnswer.__members__ == {member.name: member for member in ConfirmAnswer}
