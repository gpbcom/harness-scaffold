from __future__ import annotations

# Standard library imports
from copy import deepcopy
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.mcp.catalog.catalog import McpCatalog
from tests.contract.mcp.catalog.contract import McpCatalogContract


class TestMcpCatalogContract:
    contract = McpCatalogContract()

    def _section(self) -> Dict[str, JsonValue]:
        section = deepcopy(AppConfigFile().section("mcp"))
        assert isinstance(section, dict)
        return section

    def _tools(self, section: Dict[str, JsonValue]) -> List[JsonValue]:
        tools = section["tools"]
        assert isinstance(tools, list)
        return tools

    def _entry(self, section: Dict[str, JsonValue], name: str) -> Dict[str, JsonValue]:
        return next(entry for entry in self._tools(section) if isinstance(entry, dict) and entry["name"] == name)

    def _added(self, name: str, operation: str) -> List[str]:
        section = self._section()
        entry = deepcopy(self._entry(section, "ticket-status"))
        entry.update({"name": name, "operation": operation})
        self._tools(section).append(entry)
        return self.contract.failures(section)

    def test_the_shipped_catalogue_gives_no_failure(self) -> None:
        assert self.contract.failures(self._section()) == []

    def test_the_shipped_catalogue_holds_exactly_the_five_reading_tools(self) -> None:
        catalog = McpCatalog.model_validate(self._section())

        assert sorted(tool.name for tool in catalog.tools) == [
            "board-show",
            "doctor",
            "progress-report",
            "pull-request-watch",
            "ticket-status",
        ]

    def test_each_tool_has_a_description_an_input_schema_and_an_output_model(self) -> None:
        catalog = McpCatalog.model_validate(self._section())

        for tool in catalog.tools:
            assert tool.description.strip()
            assert tool.input_schema["type"] == "object"
            assert tool.input_schema["additionalProperties"] is False
        assert {tool.name: tool.output_model for tool in catalog.tools} == {
            "board-show": "BoardScreen",
            "ticket-status": "BoardTicketLine",
            "progress-report": "TicketProgress",
            "doctor": "Diagnostic",
            "pull-request-watch": "WatchTable",
        }

    def test_each_catalogue_name_equals_its_operation(self) -> None:
        catalog = McpCatalog.model_validate(self._section())

        assert [tool.name for tool in catalog.tools] == [tool.operation.value for tool in catalog.tools]

    def test_no_tool_takes_a_writing_or_a_person_only_action(self) -> None:
        catalog = McpCatalog.model_validate(self._section())

        for tool in catalog.tools:
            assert not set(tool.name.split("-")) & McpCatalogContract.FORBIDDEN_WORDS

    @pytest.mark.parametrize("name", ["ticket-approve", "branch-push", "board-move", "credentials-set", "comment-post"])
    def test_an_added_writing_tool_fails_the_contract_and_is_named(self, name: str) -> None:
        failures = self._added(name, "ticket-status")

        assert len(failures) == 1
        assert repr(name) in failures[0]

    def test_an_added_entry_with_a_writing_operation_fails_the_contract_and_is_named(self) -> None:
        failures = self._added("ticket-peek", "ticket-run")

        assert len(failures) == 1
        assert repr("ticket-peek") in failures[0]
        assert "ticket-run" in failures[0]

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("output-model", "BoardWriter"),
            ("untrusted", ["phases.*.nothing"]),
            ("untrusted", ["phases.title"]),
        ],
    )
    def test_an_entry_with_an_unknown_model_or_path_fails_and_is_named(self, key: str, value: JsonValue) -> None:
        section = self._section()
        self._entry(section, "board-show")[key] = value

        failures = self.contract.failures(section)

        assert len(failures) == 1
        assert repr("board-show") in failures[0]

    def test_a_tool_listed_twice_fails_and_is_named(self) -> None:
        section = self._section()
        self._tools(section).append(deepcopy(self._entry(section, "doctor")))

        failures = self.contract.failures(section)

        assert len(failures) == 1
        assert repr("doctor") in failures[0]
