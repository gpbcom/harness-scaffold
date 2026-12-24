from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.adapter.pm.github.comment.comment import CommentResource
from hscaffold.model.extension.adapter.pm.github.comment.exception import (
    SECommentResourceInvalidBody,
    SEInvalidCommentResourceException,
)


class TestCommentResource:
    def test_defaults(self) -> None:
        assert CommentResource().body == ""

    def test_full_valid_construction(self) -> None:
        body = "  <!-- marker -->\n\n- `src/a.py`\n"

        assert CommentResource(body=body).body == body

    def test_none_becomes_the_default(self) -> None:
        assert CommentResource.model_validate({"body": None}).body == ""

    @pytest.mark.parametrize("value", [3, True, 1.5, ["a"], {"a": "b"}])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SECommentResourceInvalidBody) as raised:
            CommentResource.model_validate({"body": value})

        assert isinstance(raised.value, SEInvalidCommentResourceException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CommentResource.model_validate({"body": "a", "id": 1})

    def test_round_trip(self) -> None:
        comment = CommentResource(body="A note.")

        assert CommentResource.model_validate(comment.model_dump(mode="json")) == comment
