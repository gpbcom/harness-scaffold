from __future__ import annotations

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.issue.milestone.exception import (
    SEInvalidMilestoneNodeException,
    SEMilestoneNodeInvalidId,
    SEMilestoneNodeInvalidNumber,
    SEMilestoneNodeInvalidTitle,
)
from hscaffold.model.extension.adapter.pm.github.node.issue.milestone.milestone import MilestoneNode

VALID = {"id": "milestone-1", "title": "M1", "number": 1}


class TestMilestoneNode:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                MilestoneNode.model_validate(data)

    def test_full_valid_construction(self) -> None:
        milestone = MilestoneNode.model_validate({"id": " milestone-1 ", "title": " M1 ", "number": 1})
        assert milestone.id == "milestone-1"
        assert milestone.title == "M1"
        assert milestone.number == 1
        assert milestone == MilestoneNode(id="milestone-1", title="M1", number=1)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SEMilestoneNodeInvalidId),
            ("title", SEMilestoneNodeInvalidTitle),
            ("number", SEMilestoneNodeInvalidNumber),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            MilestoneNode.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEMilestoneNodeInvalidId),
            ("id", "   ", SEMilestoneNodeInvalidId),
            ("id", 3, SEMilestoneNodeInvalidId),
            ("title", "", SEMilestoneNodeInvalidTitle),
            ("title", "   ", SEMilestoneNodeInvalidTitle),
            ("title", 3, SEMilestoneNodeInvalidTitle),
            ("number", 0, SEMilestoneNodeInvalidNumber),
            ("number", -1, SEMilestoneNodeInvalidNumber),
            ("number", True, SEMilestoneNodeInvalidNumber),
            ("number", "1", SEMilestoneNodeInvalidNumber),
            ("number", 1.5, SEMilestoneNodeInvalidNumber),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            MilestoneNode.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidMilestoneNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            MilestoneNode.model_validate({**VALID, "dueOn": "2026-01-01"})

    def test_round_trip(self) -> None:
        milestone = MilestoneNode.model_validate(VALID)
        assert milestone.model_dump() == VALID
        assert MilestoneNode.model_validate(milestone.model_dump()) == milestone
        assert MilestoneNode.model_validate_json(milestone.model_dump_json()) == milestone
