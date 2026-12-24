from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.milestone.enums import MilestoneState
from hscaffold.model.extension.adapter.pm.github.milestone.exception import (
    SEInvalidMilestoneResourceException,
    SEMilestoneResourceInvalidNodeId,
    SEMilestoneResourceInvalidNumber,
    SEMilestoneResourceInvalidState,
    SEMilestoneResourceInvalidTitle,
)
from hscaffold.model.extension.adapter.pm.github.milestone.milestone import MilestoneResource
from tests.model.extension.adapter.pm.github.helpers import a_milestone_resource


class TestMilestoneResource:
    @pytest.mark.parametrize("missing", ["number", "title", "state", "node_id"])
    def test_defaults(self, missing: str) -> None:
        data: Dict[str, JsonValue] = a_milestone_resource()
        del data[missing]
        with pytest.raises(ValidationError):
            MilestoneResource.model_validate(data)

    def test_full_valid_construction(self) -> None:
        milestone = MilestoneResource.model_validate(
            {"number": 7, "title": " M7 ", "state": "closed", "node_id": " milestone-7 "}
        )
        assert milestone.number == 7
        assert milestone.title == "M7"
        assert milestone.state is MilestoneState.CLOSED
        assert milestone.node_id == "milestone-7"
        assert milestone == MilestoneResource(number=7, title="M7", state=MilestoneState.CLOSED, node_id="milestone-7")

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("number", SEMilestoneResourceInvalidNumber),
            ("title", SEMilestoneResourceInvalidTitle),
            ("state", SEMilestoneResourceInvalidState),
            ("node_id", SEMilestoneResourceInvalidNodeId),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            MilestoneResource.model_validate({**a_milestone_resource(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("number", 0, SEMilestoneResourceInvalidNumber),
            ("number", -1, SEMilestoneResourceInvalidNumber),
            ("number", True, SEMilestoneResourceInvalidNumber),
            ("number", "1", SEMilestoneResourceInvalidNumber),
            ("number", 1.5, SEMilestoneResourceInvalidNumber),
            ("title", "", SEMilestoneResourceInvalidTitle),
            ("title", "   ", SEMilestoneResourceInvalidTitle),
            ("title", 3, SEMilestoneResourceInvalidTitle),
            ("title", ["M1"], SEMilestoneResourceInvalidTitle),
            ("state", "", SEMilestoneResourceInvalidState),
            ("state", "merged", SEMilestoneResourceInvalidState),
            ("state", 3, SEMilestoneResourceInvalidState),
            ("state", True, SEMilestoneResourceInvalidState),
            ("node_id", "", SEMilestoneResourceInvalidNodeId),
            ("node_id", "   ", SEMilestoneResourceInvalidNodeId),
            ("node_id", 3, SEMilestoneResourceInvalidNodeId),
            ("node_id", ["milestone-1"], SEMilestoneResourceInvalidNodeId),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as raised:
            MilestoneResource.model_validate({**a_milestone_resource(), field: value})
        assert isinstance(raised.value, SEInvalidMilestoneResourceException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            MilestoneResource.model_validate({**a_milestone_resource(), "colour": "red"})

    def test_round_trip(self) -> None:
        milestone = MilestoneResource.model_validate(a_milestone_resource())
        assert milestone.model_dump() == {"number": 1, "title": "M1", "state": "open", "node-id": "milestone-1"}
        assert MilestoneResource.model_validate(milestone.model_dump()) == milestone
        assert MilestoneResource.model_validate_json(milestone.model_dump_json()) == milestone

    def test_a_rest_answer_with_more_keys_is_read_with_extra_ignore(self) -> None:
        answer: Dict[str, JsonValue] = {
            **a_milestone_resource(),
            "url": "https://api.github.com/repos/octo-org/roadmap/milestones/1",
            "html_url": "https://github.com/octo-org/roadmap/milestone/1",
            "labels_url": "https://api.github.com/repos/octo-org/roadmap/milestones/1/labels",
            "id": 1002604,
            "description": "The first milestone",
            "creator": {"login": "octocat", "id": 1},
            "open_issues": 4,
            "closed_issues": 8,
            "created_at": "2011-04-10T20:09:31Z",
            "updated_at": "2014-03-03T18:58:10Z",
            "closed_at": None,
            "due_on": None,
        }
        with pytest.raises(ValidationError):
            MilestoneResource.model_validate(answer)
        milestone = MilestoneResource.model_validate(answer, extra="ignore")
        assert milestone == MilestoneResource.model_validate(a_milestone_resource())
