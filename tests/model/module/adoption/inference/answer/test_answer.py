from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.adoption.inference.answer.answer import InferenceAnswer
from hscaffold.model.module.adoption.inference.answer.exception import (
    SEInferenceAnswerInvalidConventions,
    SEInvalidInferenceAnswerException,
)


class TestInferenceAnswer:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            InferenceAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        conventions: List[JsonValue] = [
            {"statement": "Use uv.", "evidence": [{"path": "pyproject.toml", "line-start": 1}]},
            {"statement": "Name tests as sentences."},
        ]
        assert InferenceAnswer(conventions=conventions).conventions == conventions

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEInferenceAnswerInvalidConventions) as caught:
            InferenceAnswer.model_validate({"conventions": None})
        assert isinstance(caught.value, SEInvalidInferenceAnswerException)

    @pytest.mark.parametrize("bad", [True, False, "Use uv.", {"statement": "Use uv."}, 3])
    def test_rejects_bad_values(self, bad: JsonValue) -> None:
        with pytest.raises(SEInferenceAnswerInvalidConventions) as caught:
            InferenceAnswer.model_validate({"conventions": bad})
        assert isinstance(caught.value, SEInvalidInferenceAnswerException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            InferenceAnswer.model_validate({"conventions": [], "rules": []})

    def test_round_trip(self) -> None:
        answer = InferenceAnswer.model_validate({"conventions": [{"statement": "Use uv."}]})
        assert InferenceAnswer.model_validate(answer.model_dump(mode="json")) == answer

    @pytest.mark.parametrize(
        "items",
        [
            [{"statement": "Use uv."}, "not a mapping", 3, None, True, ["nested"]],
            [{"unknown": "kept for the reader to drop"}, {"statement": ""}],
        ],
    )
    def test_every_item_of_a_list_is_kept_untouched(self, items: List[JsonValue]) -> None:
        assert InferenceAnswer.model_validate({"conventions": items}).conventions == items

    def test_an_empty_list_is_accepted(self) -> None:
        assert InferenceAnswer.model_validate({"conventions": []}).conventions == []

    def test_a_tuple_becomes_a_list(self) -> None:
        answer = InferenceAnswer.model_validate({"conventions": ({"statement": "Use uv."}, "other")})
        assert answer.conventions == [{"statement": "Use uv."}, "other"]

    def test_an_answer_cannot_be_changed(self) -> None:
        answer = InferenceAnswer.model_validate({"conventions": []})
        with pytest.raises(ValidationError):
            answer.conventions = ["Use uv."]
