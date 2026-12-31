from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.generation.review.exception import (
    SEGenerationReviewInvalidAccepted,
    SEGenerationReviewInvalidUnsourced,
    SEInvalidGenerationReviewException,
)
from hscaffold.model.module.spec.generation.review.review import GenerationReview


class TestGenerationReview:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            GenerationReview.model_validate({})
        assert GenerationReview.model_validate({"accepted": True}).unsourced == []

    def test_full_valid_construction(self) -> None:
        review = GenerationReview(accepted=False, unsourced=["Ships in May."])
        assert (review.accepted, review.unsourced) == (False, ["Ships in May."])

    def test_none_becomes_the_default(self) -> None:
        assert GenerationReview.model_validate({"accepted": False, "unsourced": None}).unsourced == []

    def test_the_statements_are_stripped(self) -> None:
        review = GenerationReview.model_validate({"accepted": False, "unsourced": ["  Ships in May.  "]})
        assert review.unsourced == ["Ships in May."]

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("accepted", None, SEGenerationReviewInvalidAccepted),
            ("accepted", "true", SEGenerationReviewInvalidAccepted),
            ("accepted", "yes", SEGenerationReviewInvalidAccepted),
            ("accepted", 1, SEGenerationReviewInvalidAccepted),
            ("accepted", 0, SEGenerationReviewInvalidAccepted),
            ("unsourced", "one", SEGenerationReviewInvalidUnsourced),
            ("unsourced", True, SEGenerationReviewInvalidUnsourced),
            ("unsourced", 3, SEGenerationReviewInvalidUnsourced),
            ("unsourced", {}, SEGenerationReviewInvalidUnsourced),
            ("unsourced", [""], SEGenerationReviewInvalidUnsourced),
            ("unsourced", ["   "], SEGenerationReviewInvalidUnsourced),
            ("unsourced", ["One.", 3], SEGenerationReviewInvalidUnsourced),
            ("unsourced", [True], SEGenerationReviewInvalidUnsourced),
            ("unsourced", [None], SEGenerationReviewInvalidUnsourced),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {"accepted": False}
        data[field] = bad
        with pytest.raises(exception):
            GenerationReview.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GenerationReview.model_validate({"accepted": True, "path": "docs/specs/d3.md"})

    def test_the_model_is_frozen(self) -> None:
        review = GenerationReview(accepted=True)
        with pytest.raises(ValidationError):
            review.accepted = False

    @pytest.mark.parametrize("exception", [SEGenerationReviewInvalidAccepted, SEGenerationReviewInvalidUnsourced])
    def test_each_field_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidGenerationReviewException)
        assert issubclass(SEInvalidGenerationReviewException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        review = GenerationReview(accepted=False, unsourced=["Ships in May."])
        assert GenerationReview.model_validate(review.model_dump(by_alias=True)) == review
        assert GenerationReview.model_validate_json(review.model_dump_json(by_alias=True)) == review
