from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.worktree.integration.forward.exception import (
    SEForwardedChangeInvalidDiff,
    SEForwardedChangeInvalidFile,
    SEForwardedChangeInvalidOwner,
    SEForwardedChangeInvalidTask,
    SEForwardedChangeOwnTask,
    SEInvalidForwardedChangeException,
)
from hscaffold.model.engine.orchestrator.worktree.integration.forward.forward import ForwardedChange


def valid_fields() -> Dict[str, JsonValue]:
    return {
        "task": "K02",
        "owner": "K01",
        "file": "src/a.py",
        "diff": "diff --git a/src/a.py b/src/a.py\n--- a/src/a.py\n+++ b/src/a.py\n@@ -1 +1 @@\n-a\n+b",
    }


class TestForwardedChange:
    def test_defaults(self) -> None:
        assert all(field.is_required() for field in ForwardedChange.model_fields.values())
        assert set(ForwardedChange.model_fields) == {"task", "owner", "file", "diff"}

    def test_full_valid_construction(self) -> None:
        fields = valid_fields()

        change = ForwardedChange(task=" K02 ", owner=" K01 ", file=" src/a.py ", diff=f"\n{fields['diff']}\n")

        assert change.task == "K02"
        assert change.owner == "K01"
        assert change.file == "src/a.py"
        assert change.diff == fields["diff"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("task", SEForwardedChangeInvalidTask),
            ("owner", SEForwardedChangeInvalidOwner),
            ("file", SEForwardedChangeInvalidFile),
            ("diff", SEForwardedChangeInvalidDiff),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidForwardedChangeException]) -> None:
        with pytest.raises(exception):
            ForwardedChange.model_validate({**valid_fields(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task", "", SEForwardedChangeInvalidTask),
            ("task", "a b", SEForwardedChangeInvalidTask),
            ("task", True, SEForwardedChangeInvalidTask),
            ("owner", "-K", SEForwardedChangeInvalidOwner),
            ("owner", 1, SEForwardedChangeInvalidOwner),
            ("owner", True, SEForwardedChangeInvalidOwner),
            ("file", "", SEForwardedChangeInvalidFile),
            ("file", "/abs.py", SEForwardedChangeInvalidFile),
            ("file", "../a.py", SEForwardedChangeInvalidFile),
            ("file", "a\\b.py", SEForwardedChangeInvalidFile),
            ("file", True, SEForwardedChangeInvalidFile),
            ("diff", "", SEForwardedChangeInvalidDiff),
            ("diff", "  \n ", SEForwardedChangeInvalidDiff),
            ("diff", 5, SEForwardedChangeInvalidDiff),
            ("diff", True, SEForwardedChangeInvalidDiff),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidForwardedChangeException]
    ) -> None:
        with pytest.raises(exception):
            ForwardedChange.model_validate({**valid_fields(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            ForwardedChange.model_validate({**valid_fields(), "colour": "red"})

    def test_round_trip(self) -> None:
        change = ForwardedChange.model_validate(valid_fields())

        assert json.loads(change.model_dump_json()) == valid_fields()
        assert ForwardedChange.model_validate(change.model_dump()) == change
        assert ForwardedChange.model_validate_json(change.model_dump_json()) == change

    @pytest.mark.parametrize("owner", ["K02", "  K02  "])
    def test_a_change_owned_by_the_handing_task_is_refused(self, owner: str) -> None:
        with pytest.raises(SEForwardedChangeOwnTask):
            ForwardedChange.model_validate({**valid_fields(), "owner": owner})

    def test_a_change_is_frozen(self) -> None:
        change = ForwardedChange.model_validate(valid_fields())

        with pytest.raises(ValidationError):
            change.owner = "K03"

    def test_every_forwarded_change_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidForwardedChangeException, SEInvalidModelException)
        for exception in (
            SEForwardedChangeInvalidDiff,
            SEForwardedChangeInvalidFile,
            SEForwardedChangeInvalidOwner,
            SEForwardedChangeInvalidTask,
            SEForwardedChangeOwnTask,
        ):
            assert issubclass(exception, SEInvalidForwardedChangeException)
