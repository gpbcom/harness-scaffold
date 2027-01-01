from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.mcp.catalog.entry.entry import McpToolEntry
from hscaffold.model.module.mcp.catalog.entry.enums import McpOperation
from hscaffold.model.module.mcp.catalog.entry.exception import (
    SEInvalidMcpToolEntryException,
    SEMcpToolEntryInvalidDescription,
    SEMcpToolEntryInvalidInputSchema,
    SEMcpToolEntryInvalidName,
    SEMcpToolEntryInvalidOperation,
    SEMcpToolEntryInvalidOutputModel,
    SEMcpToolEntryInvalidUntrusted,
)
from hscaffold.model.module.mcp.schema.schema import McpJsonSchema


def an_entry(**changes: JsonValue) -> McpToolEntry:
    data: Dict[str, JsonValue] = {
        "name": "ticket-status",
        "description": "Read the status of one ticket.",
        "operation": "ticket-status",
        "input-schema": {"type": "object"},
        "output-model": "TicketStatusReport",
    }
    data.update({key.replace("_", "-"): value for key, value in changes.items()})
    return McpToolEntry.model_validate(data)


class TestMcpToolEntry:
    def test_defaults(self) -> None:
        entry = an_entry()
        assert entry.name == "ticket-status"
        assert entry.description == "Read the status of one ticket."
        assert entry.operation is McpOperation.TICKET_STATUS
        assert entry.input_schema == McpJsonSchema(type="object")
        assert entry.output_model == "TicketStatusReport"
        assert entry.untrusted == []

    def test_full_valid_construction(self) -> None:
        schema: Dict[str, JsonValue] = {
            "type": "object",
            "properties": {"ticket": {"type": "string"}},
            "required": ["ticket"],
        }
        entry = McpToolEntry.model_validate(
            {
                "name": " board-show ",
                "description": " Show the board. ",
                "operation": McpOperation.BOARD_SHOW,
                "input-schema": schema,
                "output-model": "BoardView2",
                "untrusted": ["title", "cards.*.title", "*", "cards.*.pull_request.body-text"],
            }
        )
        assert entry.name == "board-show"
        assert entry.description == "Show the board."
        assert entry.operation is McpOperation.BOARD_SHOW
        assert entry.input_schema == McpJsonSchema.model_validate(schema)
        assert entry.model_dump(by_alias=True)["input-schema"] == schema
        assert entry.output_model == "BoardView2"
        assert entry.untrusted == ["title", "cards.*.title", "*", "cards.*.pull_request.body-text"]

    def test_none_becomes_the_default(self) -> None:
        assert an_entry(untrusted=None).untrusted == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("name", None, SEMcpToolEntryInvalidName),
            ("name", "", SEMcpToolEntryInvalidName),
            ("name", "   ", SEMcpToolEntryInvalidName),
            ("name", 5, SEMcpToolEntryInvalidName),
            ("name", True, SEMcpToolEntryInvalidName),
            ("name", "Ticket-Status", SEMcpToolEntryInvalidName),
            ("name", "ticket_status", SEMcpToolEntryInvalidName),
            ("name", "ticket status", SEMcpToolEntryInvalidName),
            ("name", "-ticket", SEMcpToolEntryInvalidName),
            ("name", "ticket-", SEMcpToolEntryInvalidName),
            ("name", "ticket--status", SEMcpToolEntryInvalidName),
            ("name", "1-ticket", SEMcpToolEntryInvalidName),
            ("description", None, SEMcpToolEntryInvalidDescription),
            ("description", "", SEMcpToolEntryInvalidDescription),
            ("description", "   ", SEMcpToolEntryInvalidDescription),
            ("description", 5, SEMcpToolEntryInvalidDescription),
            ("description", True, SEMcpToolEntryInvalidDescription),
            ("operation", None, SEMcpToolEntryInvalidOperation),
            ("operation", "", SEMcpToolEntryInvalidOperation),
            ("operation", 5, SEMcpToolEntryInvalidOperation),
            ("operation", True, SEMcpToolEntryInvalidOperation),
            ("operation", ["doctor"], SEMcpToolEntryInvalidOperation),
            ("operation", "ticket_status", SEMcpToolEntryInvalidOperation),
            ("input_schema", None, SEMcpToolEntryInvalidInputSchema),
            ("input_schema", "object", SEMcpToolEntryInvalidInputSchema),
            ("input_schema", [], SEMcpToolEntryInvalidInputSchema),
            ("input_schema", {}, SEMcpToolEntryInvalidInputSchema),
            ("input_schema", {"properties": {}}, SEMcpToolEntryInvalidInputSchema),
            ("input_schema", {"type": "array"}, SEMcpToolEntryInvalidInputSchema),
            ("input_schema", {"type": "string"}, SEMcpToolEntryInvalidInputSchema),
            ("input_schema", {"type": ["object"]}, SEMcpToolEntryInvalidInputSchema),
            ("output_model", None, SEMcpToolEntryInvalidOutputModel),
            ("output_model", "", SEMcpToolEntryInvalidOutputModel),
            ("output_model", 5, SEMcpToolEntryInvalidOutputModel),
            ("output_model", "ticketStatusReport", SEMcpToolEntryInvalidOutputModel),
            ("output_model", "Ticket_Status", SEMcpToolEntryInvalidOutputModel),
            ("output_model", "Ticket-Status", SEMcpToolEntryInvalidOutputModel),
            ("output_model", "1Report", SEMcpToolEntryInvalidOutputModel),
            ("untrusted", "title", SEMcpToolEntryInvalidUntrusted),
            ("untrusted", 5, SEMcpToolEntryInvalidUntrusted),
            ("untrusted", [5], SEMcpToolEntryInvalidUntrusted),
            ("untrusted", [None], SEMcpToolEntryInvalidUntrusted),
            ("untrusted", [""], SEMcpToolEntryInvalidUntrusted),
            ("untrusted", ["title", "a..b"], SEMcpToolEntryInvalidUntrusted),
            ("untrusted", [".title"], SEMcpToolEntryInvalidUntrusted),
            ("untrusted", ["title."], SEMcpToolEntryInvalidUntrusted),
            ("untrusted", ["Title"], SEMcpToolEntryInvalidUntrusted),
            ("untrusted", ["card title"], SEMcpToolEntryInvalidUntrusted),
            ("untrusted", ["cards.**"], SEMcpToolEntryInvalidUntrusted),
            ("untrusted", ["cards[0]"], SEMcpToolEntryInvalidUntrusted),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_entry(**{field: bad})

    def test_an_input_schema_is_taken_as_an_instance(self) -> None:
        schema = McpJsonSchema(type="object")

        entry = McpToolEntry.model_validate({**an_entry().model_dump(by_alias=True), "input-schema": schema})

        assert entry.input_schema == schema

    @pytest.mark.parametrize("schema", [McpJsonSchema(), McpJsonSchema(type="array")])
    def test_an_input_schema_instance_that_is_no_object_is_refused(self, schema: McpJsonSchema) -> None:
        data = {**an_entry().model_dump(by_alias=True), "input-schema": schema}

        with pytest.raises(SEMcpToolEntryInvalidInputSchema):
            McpToolEntry.model_validate(data)

    @pytest.mark.parametrize("operation", ["ticket-approve", "push", "board-move"])
    def test_an_operation_that_writes_is_refused(self, operation: str) -> None:
        with pytest.raises(SEMcpToolEntryInvalidOperation):
            an_entry(operation=operation)

    @pytest.mark.parametrize("operation", list(McpOperation))
    def test_each_read_operation_is_accepted_by_its_value(self, operation: McpOperation) -> None:
        assert an_entry(operation=operation.value).operation is operation

    @pytest.mark.parametrize("field", ["name", "description", "operation", "input-schema", "output-model"])
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        data = an_entry().model_dump(by_alias=True, mode="json")
        del data[field]
        with pytest.raises(ValidationError, match=field):
            McpToolEntry.model_validate(data)

    def test_the_patterns_are_the_pinned_ones(self) -> None:
        assert McpToolEntry.NAME_PATTERN == r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$"
        assert McpToolEntry.OUTPUT_MODEL_PATTERN == r"^[A-Z][A-Za-z0-9]*$"
        assert McpToolEntry.UNTRUSTED_PATTERN == r"^(\*|[a-z0-9_-]+)(\.(\*|[a-z0-9_-]+))*$"

    def test_the_kebab_case_aliases_and_the_field_names_are_both_accepted(self) -> None:
        by_name = McpToolEntry.model_validate(
            {
                "name": "ticket-status",
                "description": "Read the status of one ticket.",
                "operation": "ticket-status",
                "input_schema": {"type": "object"},
                "output_model": "TicketStatusReport",
            }
        )
        assert by_name == an_entry()

    def test_a_dump_by_alias_uses_the_kebab_case_keys(self) -> None:
        dumped = an_entry().model_dump(by_alias=True, mode="json")
        assert dumped["input-schema"] == {"type": "object"}
        assert dumped["output-model"] == "TicketStatusReport"
        assert dumped["operation"] == "ticket-status"
        assert "input_schema" not in dumped
        assert "output_model" not in dumped

    @pytest.mark.parametrize(
        "exception",
        [
            SEMcpToolEntryInvalidDescription,
            SEMcpToolEntryInvalidInputSchema,
            SEMcpToolEntryInvalidName,
            SEMcpToolEntryInvalidOperation,
            SEMcpToolEntryInvalidOutputModel,
            SEMcpToolEntryInvalidUntrusted,
        ],
    )
    def test_every_exception_is_a_tool_entry_exception(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidMcpToolEntryException)
        assert issubclass(SEInvalidMcpToolEntryException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="extra"):
            an_entry(command="git push")

    def test_the_model_is_frozen(self) -> None:
        entry = an_entry()
        with pytest.raises(ValidationError):
            entry.name = "doctor"

    def test_round_trip(self) -> None:
        entry = an_entry(untrusted=["title"])
        assert McpToolEntry.model_validate(entry.model_dump()) == entry
        assert McpToolEntry.model_validate(entry.model_dump(by_alias=True)) == entry
        assert McpToolEntry.model_validate_json(entry.model_dump_json(by_alias=True)) == entry
