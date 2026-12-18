from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.panel.enums import FacilitationTechnique, PanelRole
from hscaffold.model.module.setup.interview.panel.proposal.exception import (
    SEInvalidPanelProposalException,
    SEPanelProposalInvalidOptions,
    SEPanelProposalInvalidQuestion,
    SEPanelProposalInvalidReason,
    SEPanelProposalInvalidRole,
    SEPanelProposalInvalidTechnique,
    SEPanelProposalInvalidTopicId,
    SEPanelProposalNoAuthor,
    SEPanelProposalOptionOrder,
)
from hscaffold.model.module.setup.interview.panel.proposal.proposal import PanelProposal
from hscaffold.model.module.setup.interview.question.option.option import QuestionOption


def an_option(option_id: str, recommended: bool = False) -> Dict[str, JsonValue]:
    return {"id": option_id, "label": option_id.upper(), "recommended": recommended}


def a_proposal() -> Dict[str, JsonValue]:
    return {
        "role": "analyst",
        "topic-id": "TT-02",
        "question": "Which Git host?",
        "reason": "The scan found no remote.",
        "options": [an_option("a", True), an_option("b")],
    }


class TestPanelProposal:
    def test_defaults(self) -> None:
        proposal = PanelProposal.model_validate(a_proposal())

        assert proposal.role == PanelRole.ANALYST
        assert proposal.technique is None
        assert proposal.topic_id == "TT-02"
        assert proposal.question == "Which Git host?"
        assert proposal.reason == "The scan found no remote."
        assert [option.id for option in proposal.options] == ["a", "b"]
        assert PanelProposal.OPTIONS_MIN == 2
        assert PanelProposal.OPTIONS_MAX == 4

    def test_full_valid_construction(self) -> None:
        proposal = PanelProposal.model_validate(
            {
                "technique": " probe ",
                "topic-id": " TT-02 ",
                "question": " Which Git host? ",
                "reason": " Edge cases. ",
                "options": [an_option("a", True), QuestionOption.model_validate(an_option("b")), an_option("c")],
            }
        )

        assert proposal.role is None
        assert proposal.technique == FacilitationTechnique.PROBE
        assert proposal.topic_id == "TT-02"
        assert proposal.question == "Which Git host?"
        assert proposal.reason == "Edge cases."
        assert [option.id for option in proposal.options] == ["a", "b", "c"]

    def test_the_field_names_are_read_as_well_as_the_aliases(self) -> None:
        proposal = PanelProposal(
            role=PanelRole.ARCHITECT,
            topic_id="TT-02",
            question="Which Git host?",
            reason="Why not.",
            options=[QuestionOption.model_validate(an_option("a")), QuestionOption.model_validate(an_option("b"))],
        )

        assert proposal.role == PanelRole.ARCHITECT

    @pytest.mark.parametrize("field", ["role", "technique"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = a_proposal()
        if field == "role":
            data["technique"] = "probe"
        data[field] = None

        proposal = PanelProposal.model_validate(data)

        assert getattr(proposal, field) is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("role", "wizard", SEPanelProposalInvalidRole),
            ("role", "", SEPanelProposalInvalidRole),
            ("role", 5, SEPanelProposalInvalidRole),
            ("role", True, SEPanelProposalInvalidRole),
            ("technique", "wizard", SEPanelProposalInvalidTechnique),
            ("technique", 5, SEPanelProposalInvalidTechnique),
            ("topic-id", "", SEPanelProposalInvalidTopicId),
            ("topic-id", "TT 02", SEPanelProposalInvalidTopicId),
            ("topic-id", 5, SEPanelProposalInvalidTopicId),
            ("topic-id", None, SEPanelProposalInvalidTopicId),
            ("question", "", SEPanelProposalInvalidQuestion),
            ("question", "   ", SEPanelProposalInvalidQuestion),
            ("question", 5, SEPanelProposalInvalidQuestion),
            ("question", None, SEPanelProposalInvalidQuestion),
            ("reason", "", SEPanelProposalInvalidReason),
            ("reason", "  ", SEPanelProposalInvalidReason),
            ("reason", True, SEPanelProposalInvalidReason),
            ("reason", None, SEPanelProposalInvalidReason),
            ("options", "a", SEPanelProposalInvalidOptions),
            ("options", None, SEPanelProposalInvalidOptions),
            ("options", [5, 6], SEPanelProposalInvalidOptions),
            ("options", [{"id": "a"}, {"id": "b"}], SEPanelProposalInvalidOptions),
            ("options", [an_option("a", True), an_option("a")], SEPanelProposalInvalidOptions),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_proposal()
        data[field] = value

        with pytest.raises(exception):
            PanelProposal.model_validate(data)

    @pytest.mark.parametrize("count", [0, 1, 5])
    def test_fewer_than_two_or_more_than_four_options_are_refused(self, count: int) -> None:
        data = a_proposal()
        data["options"] = [an_option(f"o{index}", index == 0) for index in range(count)]

        with pytest.raises(SEPanelProposalInvalidOptions):
            PanelProposal.model_validate(data)

    @pytest.mark.parametrize("count", [2, 3, 4])
    def test_two_to_four_options_are_accepted(self, count: int) -> None:
        data = a_proposal()
        data["options"] = [an_option(f"o{index}", index == 0) for index in range(count)]

        assert len(PanelProposal.model_validate(data).options) == count

    def test_a_recommended_option_that_is_not_first_is_refused(self) -> None:
        data = a_proposal()
        data["options"] = [an_option("a"), an_option("b", True)]

        with pytest.raises(SEPanelProposalOptionOrder):
            PanelProposal.model_validate(data)

    def test_two_recommended_options_are_refused(self) -> None:
        data = a_proposal()
        data["options"] = [an_option("a", True), an_option("b", True)]

        with pytest.raises(SEPanelProposalOptionOrder):
            PanelProposal.model_validate(data)

    def test_no_recommended_option_is_accepted(self) -> None:
        data = a_proposal()
        data["options"] = [an_option("a"), an_option("b")]

        assert PanelProposal.model_validate(data).options[0].recommended is False

    def test_neither_a_role_nor_a_technique_is_refused(self) -> None:
        data = a_proposal()
        del data["role"]

        with pytest.raises(SEPanelProposalNoAuthor):
            PanelProposal.model_validate(data)

    def test_both_a_role_and_a_technique_are_refused(self) -> None:
        data = a_proposal()
        data["technique"] = "probe"

        with pytest.raises(SEPanelProposalNoAuthor):
            PanelProposal.model_validate(data)

    def test_made_by_gives_the_role_value(self) -> None:
        assert PanelProposal.model_validate(a_proposal()).made_by == "analyst"

    def test_made_by_gives_the_technique_value(self) -> None:
        data = a_proposal()
        del data["role"]
        data["technique"] = "advanced-elicitation"

        assert PanelProposal.model_validate(data).made_by == "advanced-elicitation"

    @pytest.mark.parametrize(
        "exception",
        [
            SEPanelProposalInvalidOptions,
            SEPanelProposalInvalidQuestion,
            SEPanelProposalInvalidReason,
            SEPanelProposalInvalidRole,
            SEPanelProposalInvalidTechnique,
            SEPanelProposalInvalidTopicId,
            SEPanelProposalNoAuthor,
            SEPanelProposalOptionOrder,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPanelProposalException)
        assert issubclass(SEInvalidPanelProposalException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_proposal()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PanelProposal.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        proposal = PanelProposal.model_validate(a_proposal())

        with pytest.raises(ValidationError):
            proposal.reason = "other"

    def test_round_trip(self) -> None:
        proposal = PanelProposal.model_validate(a_proposal())

        dumped = proposal.model_dump(mode="json")

        assert "topic-id" in dumped
        assert PanelProposal.model_validate(dumped) == proposal
        assert isinstance(dumped["options"], List)
