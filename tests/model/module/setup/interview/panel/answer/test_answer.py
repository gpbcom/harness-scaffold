from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.panel.answer.answer import PanelAnswer
from hscaffold.model.module.setup.interview.panel.answer.exception import (
    SEInvalidPanelAnswerException,
    SEPanelAnswerInvalidProposals,
)
from hscaffold.model.module.setup.interview.panel.question.question import PanelQuestion


def a_question(text: str = "Which Git host?") -> Dict[str, JsonValue]:
    return {
        "question": text,
        "reason": "The scan found no remote.",
        "options": [{"id": "a", "label": "A", "recommended": True}, {"id": "b", "label": "B"}],
    }


class TestPanelAnswer:
    def test_defaults(self) -> None:
        assert PanelAnswer.model_fields["proposals"].is_required()
        with pytest.raises(ValidationError):
            PanelAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = PanelAnswer.model_validate(
            {"proposals": [a_question(), PanelQuestion.model_validate(a_question("Which CI?"))]}
        )

        assert [proposal.question for proposal in answer.proposals] == ["Which Git host?", "Which CI?"]
        assert all(isinstance(proposal, PanelQuestion) for proposal in answer.proposals)

    def test_an_answer_with_no_proposal_is_accepted(self) -> None:
        assert PanelAnswer.model_validate({"proposals": []}).proposals == []

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEPanelAnswerInvalidProposals):
            PanelAnswer.model_validate({"proposals": None})

    @pytest.mark.parametrize(
        ("value", "exception"),
        [
            ("a", SEPanelAnswerInvalidProposals),
            (5, SEPanelAnswerInvalidProposals),
            (True, SEPanelAnswerInvalidProposals),
            (a_question(), SEPanelAnswerInvalidProposals),
            ([a_question("")], SEInvalidModelException),
            ([{**a_question(), "options": "a"}], SEInvalidModelException),
            ([{**a_question(), "options": [{"id": "two words", "label": "A"}]}], SEInvalidModelException),
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            PanelAnswer.model_validate({"proposals": value})

    @pytest.mark.parametrize("key", ["role", "technique", "topic-id", "colour"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(ValidationError):
            PanelAnswer.model_validate({"proposals": [], key: "analyst"})

    def test_the_invalid_proposals_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEPanelAnswerInvalidProposals, SEInvalidPanelAnswerException)
        assert issubclass(SEInvalidPanelAnswerException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        answer = PanelAnswer.model_validate({"proposals": []})

        with pytest.raises(ValidationError):
            answer.proposals = []

    def test_round_trip(self) -> None:
        answer = PanelAnswer.model_validate({"proposals": [a_question()]})

        assert PanelAnswer.model_validate(answer.model_dump(mode="json")) == answer
