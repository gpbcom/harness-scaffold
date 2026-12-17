from __future__ import annotations

# Standard library imports
import json
from datetime import UTC, datetime, timedelta, timezone
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.refusal.enums import GitAction
from hscaffold.model.engine.orchestrator.worktree.refusal.exception import (
    SEGitRefusalInvalidAction,
    SEGitRefusalInvalidAt,
    SEGitRefusalInvalidTask,
    SEInvalidGitRefusalException,
)
from hscaffold.model.engine.orchestrator.worktree.refusal.refusal import GitRefusal

AT = datetime(2026, 3, 4, 5, 6, 7, tzinfo=UTC)


def valid_fields() -> Dict[str, Union[str, int, bool, GitAction, datetime, None]]:
    return {"task": "K01", "action": GitAction.COMMIT, "at": AT}


class TestGitRefusal:
    def test_defaults(self) -> None:
        refusal = GitRefusal.model_validate(valid_fields())

        assert refusal.task == "K01"
        assert refusal.action is GitAction.COMMIT
        assert refusal.at == AT

    def test_full_valid_construction(self) -> None:
        refusal = GitRefusal.model_validate({"task": "T5.03-K02", "action": "stash", "at": "2026-03-04T05:06:07Z"})

        assert refusal.task == "T5.03-K02"
        assert refusal.action is GitAction.STASH
        assert refusal.at == AT

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("task", SEGitRefusalInvalidTask),
            ("action", SEGitRefusalInvalidAction),
            ("at", SEGitRefusalInvalidAt),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidGitRefusalException]) -> None:
        fields = valid_fields()
        fields[field] = None

        with pytest.raises(exception):
            GitRefusal.model_validate(fields)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task", "has space", SEGitRefusalInvalidTask),
            ("task", "a/b", SEGitRefusalInvalidTask),
            ("task", "", SEGitRefusalInvalidTask),
            ("task", "   ", SEGitRefusalInvalidTask),
            ("task", True, SEGitRefusalInvalidTask),
            ("task", 3, SEGitRefusalInvalidTask),
            ("action", "checkout", SEGitRefusalInvalidAction),
            ("action", 1, SEGitRefusalInvalidAction),
            ("action", True, SEGitRefusalInvalidAction),
            ("at", datetime(2026, 3, 4, 5, 6, 7), SEGitRefusalInvalidAt),
            ("at", "2026-03-04T05:06:07", SEGitRefusalInvalidAt),
            ("at", "yesterday", SEGitRefusalInvalidAt),
            ("at", 12345, SEGitRefusalInvalidAt),
            ("at", True, SEGitRefusalInvalidAt),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[str, int, bool, datetime], exception: Type[SEInvalidGitRefusalException]
    ) -> None:
        fields = valid_fields()
        fields[field] = value

        with pytest.raises(exception):
            GitRefusal.model_validate(fields)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitRefusal.model_validate({**valid_fields(), "command": "git commit -m x"})

    def test_round_trip(self) -> None:
        refusal = GitRefusal.model_validate(valid_fields())

        assert GitRefusal.model_validate(refusal.model_dump(by_alias=True)) == refusal
        assert GitRefusal.model_validate_json(refusal.model_dump_json()) == refusal
        assert json.loads(refusal.model_dump_json())["action"] == "commit"

    def test_a_naive_datetime_is_refused(self) -> None:
        with pytest.raises(SEGitRefusalInvalidAt):
            GitRefusal(task="K01", action=GitAction.PUSH, at=datetime(2026, 1, 1))

    def test_an_iso_string_with_an_offset_is_stored_in_utc(self) -> None:
        refusal = GitRefusal.model_validate(
            {"task": "K01", "action": GitAction.PUSH, "at": "2026-03-04T07:06:07+02:00"}
        )

        assert refusal.at == AT
        assert refusal.at.utcoffset() == timedelta(0)

    def test_an_aware_datetime_is_converted_to_utc(self) -> None:
        local = datetime(2026, 3, 4, 0, 6, 7, tzinfo=timezone(timedelta(hours=-5)))

        refusal = GitRefusal(task="K01", action=GitAction.PUSH, at=local)

        assert refusal.at == AT
        assert refusal.at.utcoffset() == timedelta(0)

    @pytest.mark.parametrize("action", list(GitAction))
    def test_the_action_accepts_a_member_or_its_value(self, action: GitAction) -> None:
        from_member = GitRefusal(task="K01", action=action, at=AT)
        from_value = GitRefusal.model_validate({"task": "K01", "action": action.value, "at": AT})

        assert from_member == from_value
        assert from_value.action is action

    def test_a_refusal_is_frozen(self) -> None:
        refusal = GitRefusal.model_validate(valid_fields())

        with pytest.raises(ValidationError):
            refusal.task = "K02"
