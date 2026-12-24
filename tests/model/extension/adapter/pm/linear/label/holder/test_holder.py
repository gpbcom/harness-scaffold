from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.label.holder.exception import (
    SEInvalidLinearLabelHolderException,
    SELinearLabelHolderInvalidLabels,
)
from hscaffold.model.extension.adapter.pm.linear.label.holder.holder import LinearLabelHolder


class TestLinearLabelHolder:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "labels": {
            "nodes": [{"id": "label-1", "name": "bug"}],
            "pageInfo": {"hasNextPage": True, "endCursor": "cursor-1"},
        }
    }

    @pytest.mark.parametrize("field", ["labels"])
    def test_defaults(self, field: str) -> None:
        data = {key: value for key, value in self.VALID.items() if key != field}

        with pytest.raises(ValidationError):
            LinearLabelHolder.model_validate(data)

    def test_full_valid_construction(self) -> None:
        holder = LinearLabelHolder.model_validate(self.VALID)

        assert [label.name for label in holder.labels.nodes] == ["bug"]
        assert holder.labels.page_info.has_next_page is True
        assert holder.labels.page_info.end_cursor == "cursor-1"

    def test_a_field_name_builds_an_equal_model(self) -> None:
        assert LinearLabelHolder.model_validate(
            {
                "labels": {
                    "nodes": [{"id": "label-1", "name": "bug"}],
                    "pageInfo": {"hasNextPage": True, "endCursor": "cursor-1"},
                }
            }
        ) == LinearLabelHolder.model_validate(self.VALID)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("labels", SELinearLabelHolderInvalidLabels),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            LinearLabelHolder.model_validate({**self.VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("labels", [], SELinearLabelHolderInvalidLabels),
            ("labels", "nodes", SELinearLabelHolderInvalidLabels),
            ("labels", 5, SELinearLabelHolderInvalidLabels),
            ("labels", True, SELinearLabelHolderInvalidLabels),
            ("labels", None, SELinearLabelHolderInvalidLabels),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as caught:
            LinearLabelHolder.model_validate({**self.VALID, field: value})

        assert isinstance(caught.value, SEInvalidLinearLabelHolderException)
        assert isinstance(caught.value, SEInvalidModelException)

    def test_a_page_instance_is_accepted(self) -> None:
        page = LinearLabelHolder.model_validate(self.VALID).labels

        assert LinearLabelHolder.model_validate({"labels": page}).labels == page

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearLabelHolderException, ValidationError)):
            LinearLabelHolder.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        holder = LinearLabelHolder.model_validate(self.VALID)

        with pytest.raises(ValidationError):
            holder.labels = holder.labels

    def test_round_trip(self) -> None:
        holder = LinearLabelHolder.model_validate(self.VALID)

        assert set(holder.model_dump()) == {"labels"}
        assert LinearLabelHolder.model_validate(holder.model_dump()) == holder
        assert LinearLabelHolder.model_validate_json(holder.model_dump_json()) == holder
