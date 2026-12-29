from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.mcp.catalog.catalog import McpCatalog
from hscaffold.model.module.mcp.catalog.entry.entry import McpToolEntry
from hscaffold.model.module.mcp.catalog.entry.exception import (
    SEMcpToolEntryInvalidName,
    SEMcpToolEntryInvalidOperation,
)
from hscaffold.model.module.mcp.catalog.exception import (
    SEInvalidMcpCatalogException,
    SEMcpCatalogDuplicateTool,
    SEMcpCatalogInvalidTools,
)


def a_tool(name: str, **changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "name": name,
        "description": "Read one thing.",
        "operation": "doctor",
        "input-schema": {"type": "object"},
        "output-model": "DoctorReport",
    }
    data.update(changes)
    return data


class TestMcpCatalog:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError, match="tools"):
            McpCatalog.model_validate({})

    def test_full_valid_construction(self) -> None:
        entry = McpToolEntry.model_validate(a_tool("ticket-status", operation="ticket-status"))
        catalog = McpCatalog.model_validate({"tools": [a_tool("doctor"), entry]})
        assert [tool.name for tool in catalog.tools] == ["doctor", "ticket-status"]
        assert catalog.tools[1] == entry

    def test_none_becomes_the_default(self) -> None:
        catalog = McpCatalog.model_validate({"tools": [a_tool("doctor", untrusted=None)]})
        assert catalog.tools[0].untrusted == []

    @pytest.mark.parametrize(
        "bad",
        [None, [], "doctor", 5, True, {}, a_tool("doctor"), [5], ["doctor"], [None]],
    )
    def test_rejects_bad_values(self, bad: JsonValue) -> None:
        with pytest.raises(SEMcpCatalogInvalidTools):
            McpCatalog.model_validate({"tools": bad})

    @pytest.mark.parametrize(
        ("tool", "exception"),
        [
            (a_tool("Doctor"), SEMcpToolEntryInvalidName),
            (a_tool("push", operation="push"), SEMcpToolEntryInvalidOperation),
        ],
    )
    def test_a_bad_tool_raises_the_exception_of_its_field(
        self, tool: Dict[str, JsonValue], exception: Type[SEInvalidModelException]
    ) -> None:
        with pytest.raises(exception):
            McpCatalog.model_validate({"tools": [tool]})

    def test_two_tools_with_one_name_are_refused_and_the_name_is_given(self) -> None:
        tools = [a_tool("doctor"), a_tool("board-show", operation="board-show"), a_tool("board-show")]
        with pytest.raises(SEMcpCatalogDuplicateTool, match="board-show"):
            McpCatalog.model_validate({"tools": tools})

    def test_two_names_that_differ_only_by_spaces_are_duplicates(self) -> None:
        with pytest.raises(SEMcpCatalogDuplicateTool, match="doctor"):
            McpCatalog.model_validate({"tools": [a_tool("doctor"), a_tool(" doctor ")]})

    def test_two_tools_may_share_an_operation(self) -> None:
        catalog = McpCatalog.model_validate({"tools": [a_tool("doctor"), a_tool("health")]})
        assert len(catalog.tools) == 2

    def test_the_entry_of_a_name_is_found(self) -> None:
        catalog = McpCatalog.model_validate({"tools": [a_tool("doctor"), a_tool("health")]})
        assert catalog.entry("health") == catalog.tools[1]

    def test_an_unknown_name_has_no_entry(self) -> None:
        catalog = McpCatalog.model_validate({"tools": [a_tool("doctor")]})
        assert catalog.entry("push") is None

    @pytest.mark.parametrize("exception", [SEMcpCatalogDuplicateTool, SEMcpCatalogInvalidTools])
    def test_every_exception_is_a_catalog_exception(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidMcpCatalogException)
        assert issubclass(SEInvalidMcpCatalogException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="extra"):
            McpCatalog.model_validate({"tools": [a_tool("doctor")], "server": "hscaffold"})

    def test_the_model_is_frozen(self) -> None:
        catalog = McpCatalog.model_validate({"tools": [a_tool("doctor")]})
        with pytest.raises(ValidationError):
            catalog.tools = []

    def test_round_trip(self) -> None:
        catalog = McpCatalog.model_validate({"tools": [a_tool("doctor", untrusted=["checks.*.message"])]})
        assert McpCatalog.model_validate(catalog.model_dump()) == catalog
        dumped = catalog.model_dump(by_alias=True, mode="json")
        assert dumped["tools"][0]["input-schema"] == {"type": "object"}
        assert dumped["tools"][0]["output-model"] == "DoctorReport"
        assert McpCatalog.model_validate(dumped) == catalog
