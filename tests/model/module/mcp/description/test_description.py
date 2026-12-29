from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.mcp.description.description import McpToolDescription
from hscaffold.model.module.mcp.description.exception import (
    SEInvalidMcpToolDescriptionException,
    SEMcpToolDescriptionInvalidDescription,
    SEMcpToolDescriptionInvalidInputSchema,
    SEMcpToolDescriptionInvalidName,
    SEMcpToolDescriptionInvalidOutputModel,
    SEMcpToolDescriptionInvalidOutputSchema,
)

VALID = {
    "name": "ticket-progress",
    "description": "Read the progress of one ticket.",
    "input-schema": {"type": "object", "properties": {"ticket": {"type": "string"}}},
    "output-model": "TicketProgress",
    "output-schema": {"type": "object"},
}
ALIASES = {"input_schema": "input-schema", "output_model": "output-model", "output_schema": "output-schema"}


class TestMcpToolDescription:
    @pytest.mark.parametrize("field", list(VALID))
    def test_defaults(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}

        with pytest.raises(ValidationError):
            McpToolDescription.model_validate(values)

    def test_full_valid_construction(self) -> None:
        description = McpToolDescription.model_validate(
            {**VALID, "name": " ticket-progress ", "description": " Read it. ", "output-model": " TicketProgress "}
        )

        assert description.name == "ticket-progress"
        assert description.description == "Read it."
        assert description.input_schema == VALID["input-schema"]
        assert description.output_model == "TicketProgress"
        assert description.output_schema == VALID["output-schema"]

    def test_the_fields_load_by_their_names(self) -> None:
        values = {name: VALID[alias] for name, alias in ALIASES.items()}
        values.update({"name": VALID["name"], "description": VALID["description"]})

        assert McpToolDescription.model_validate(values) == McpToolDescription.model_validate(VALID)

    def test_the_fields_dump_by_their_aliases(self) -> None:
        dumped = McpToolDescription.model_validate(VALID).model_dump(by_alias=True)

        assert dumped == VALID

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("name", SEMcpToolDescriptionInvalidName),
            ("description", SEMcpToolDescriptionInvalidDescription),
            ("input-schema", SEMcpToolDescriptionInvalidInputSchema),
            ("output-model", SEMcpToolDescriptionInvalidOutputModel),
            ("output-schema", SEMcpToolDescriptionInvalidOutputSchema),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidMcpToolDescriptionException]) -> None:
        with pytest.raises(exception):
            McpToolDescription.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEMcpToolDescriptionInvalidName),
            ("name", "Ticket-Progress", SEMcpToolDescriptionInvalidName),
            ("name", "ticket_progress", SEMcpToolDescriptionInvalidName),
            ("name", "ticket progress", SEMcpToolDescriptionInvalidName),
            ("name", True, SEMcpToolDescriptionInvalidName),
            ("description", "", SEMcpToolDescriptionInvalidDescription),
            ("description", "   ", SEMcpToolDescriptionInvalidDescription),
            ("description", 3, SEMcpToolDescriptionInvalidDescription),
            ("description", True, SEMcpToolDescriptionInvalidDescription),
            ("input-schema", "object", SEMcpToolDescriptionInvalidInputSchema),
            ("input-schema", ["object"], SEMcpToolDescriptionInvalidInputSchema),
            ("input-schema", True, SEMcpToolDescriptionInvalidInputSchema),
            ("output-model", "", SEMcpToolDescriptionInvalidOutputModel),
            ("output-model", "   ", SEMcpToolDescriptionInvalidOutputModel),
            ("output-model", 3, SEMcpToolDescriptionInvalidOutputModel),
            ("output-model", True, SEMcpToolDescriptionInvalidOutputModel),
            ("output-schema", "object", SEMcpToolDescriptionInvalidOutputSchema),
            ("output-schema", ["object"], SEMcpToolDescriptionInvalidOutputSchema),
            ("output-schema", True, SEMcpToolDescriptionInvalidOutputSchema),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: JsonValue, exception: Type[SEInvalidMcpToolDescriptionException]
    ) -> None:
        with pytest.raises(exception):
            McpToolDescription.model_validate({**VALID, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            McpToolDescription.model_validate({**VALID, "writes": True})

    def test_round_trip(self) -> None:
        description = McpToolDescription.model_validate(VALID)

        assert McpToolDescription.model_validate(description.model_dump()) == description
        assert McpToolDescription.model_validate(description.model_dump(by_alias=True)) == description
        assert McpToolDescription.model_validate_json(description.model_dump_json(by_alias=True)) == description

    def test_the_model_is_frozen(self) -> None:
        description = McpToolDescription.model_validate(VALID)

        with pytest.raises(ValidationError):
            description.name = "other"

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidMcpToolDescriptionException, SEInvalidModelException)
