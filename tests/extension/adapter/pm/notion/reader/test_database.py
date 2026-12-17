from __future__ import annotations

# Standard library imports
import logging
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.notion.reader.database.database import NotionDatabase
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import LinkKind, TicketState


class TestNotionDatabase:
    STATUSES = ["Backlog", "Ready", "Planned", "Running", "In review", "Done"]

    def _options(self, names: List[str]) -> List[JsonValue]:
        options: List[JsonValue] = [{"name": name, "color": "default"} for name in names]
        return options

    def _full(self) -> Dict[str, JsonValue]:
        return {
            "object": "database",
            "id": "db-1",
            "url": "https://www.notion.so/db-1",
            "title": [{"plain_text": "Roadmap"}],
            "properties": {
                "Name": {"id": "title", "name": "Name", "type": "title", "title": {}},
                "Status": {
                    "id": "s",
                    "name": "Status",
                    "type": "status",
                    "status": {"options": self._options(self.STATUSES)},
                },
                "Kind": {"id": "k", "name": "Kind", "type": "select", "select": {"options": []}},
                "Labels": {
                    "id": "l",
                    "name": "Labels",
                    "type": "multi_select",
                    "multi_select": {"options": self._options(["bug", "docs"])},
                },
                "Assignee": {"id": "a", "name": "Assignee", "type": "people", "people": {}},
                "Parent": {"id": "p", "name": "Parent", "type": "relation", "relation": {}},
                "Blocked by": {"id": "b", "name": "Blocked by", "type": "relation", "relation": {}},
            },
        }

    def _bare(self) -> Dict[str, JsonValue]:
        return {
            "object": "database",
            "id": "db-2",
            "properties": {"Title": {"id": "title", "name": "Title", "type": "title", "title": {}}},
        }

    def _mapping(self) -> ColumnMapping:
        return ColumnMapping(
            backlog="Backlog",
            ready="Ready",
            planned="Planned",
            running="Running",
            in_review="In review",
            done="Done",
        )

    def test_a_full_database_gives_every_field(self) -> None:
        database = NotionDatabase(self._full())

        assert database.tool_id == "db-1"
        assert database.name == "Roadmap"
        assert database.url == "https://www.notion.so/db-1"
        assert database.title_property == "Name"
        assert database.status_property == "Status"
        assert database.status_type == "status"
        assert database.status_options == self.STATUSES
        assert database.people_property == "Assignee"
        assert database.kind_property == "Kind"
        assert database.labels_property == "Labels"
        assert database.label_options == ["bug", "docs"]
        assert database.relation_properties == {
            LinkKind.PARENT: "Parent",
            LinkKind.BLOCKED_BY: "Blocked by",
        }

    def test_a_bare_database_gives_none_and_empty_values(self) -> None:
        database = NotionDatabase(self._bare())

        assert database.tool_id == "db-2"
        assert database.name == ""
        assert database.url is None
        assert database.title_property == "Title"
        assert database.status_property is None
        assert database.status_type is None
        assert database.status_options == []
        assert database.people_property is None
        assert database.kind_property is None
        assert database.labels_property is None
        assert database.label_options == []
        assert database.relation_properties == {}

    def test_a_database_without_a_title_property_uses_the_default_name(self) -> None:
        payload = self._bare()
        payload["properties"] = {}

        assert NotionDatabase(payload).title_property == NotionDatabase.TITLE_PROPERTY_DEFAULT

    def test_a_select_property_named_status_is_used_when_there_is_no_status_property(self) -> None:
        payload = self._full()
        properties = payload["properties"]
        assert isinstance(properties, dict)
        properties["Status"] = {
            "id": "s",
            "name": "Status",
            "type": "select",
            "select": {"options": self._options(["Ready", "Done"])},
        }

        database = NotionDatabase(payload)

        assert database.status_property == "Status"
        assert database.status_type == "select"
        assert database.status_options == ["Ready", "Done"]

    def test_a_status_property_wins_over_a_select_named_status(self) -> None:
        payload = self._full()
        properties = payload["properties"]
        assert isinstance(properties, dict)
        properties["Stage"] = {
            "id": "g",
            "name": "Stage",
            "type": "status",
            "status": {"options": self._options(["Ready"])},
        }
        properties["Status"] = {"id": "s", "name": "Status", "type": "select", "select": {"options": []}}

        database = NotionDatabase(payload)

        assert database.status_property == "Stage"
        assert database.status_type == "status"

    def test_a_select_property_with_another_name_is_not_a_status(self) -> None:
        payload = self._bare()
        properties = payload["properties"]
        assert isinstance(properties, dict)
        properties["State"] = {"id": "s", "name": "State", "type": "select", "select": {"options": []}}

        assert NotionDatabase(payload).status_property is None

    def test_missing_statuses_is_empty_when_every_column_exists(self) -> None:
        assert NotionDatabase(self._full()).missing_statuses(self._mapping()) == []

    def test_missing_statuses_gives_the_absent_states_in_board_order_and_warns(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        payload = self._full()
        properties = payload["properties"]
        assert isinstance(properties, dict)
        properties["Status"] = {
            "id": "s",
            "name": "Status",
            "type": "status",
            "status": {"options": self._options(["Backlog", "Planned", "Done"])},
        }
        database = NotionDatabase(payload)

        with caplog.at_level(logging.WARNING):
            missing = database.missing_statuses(self._mapping())

        assert missing == [TicketState.READY, TicketState.RUNNING, TicketState.IN_REVIEW]
        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert len(warnings) == 3
        assert "ready" in warnings[0].getMessage()
        assert "Status" in warnings[0].getMessage()

    def test_missing_statuses_gives_all_six_states_without_a_status_property(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        database = NotionDatabase(self._bare())

        with caplog.at_level(logging.WARNING):
            missing = database.missing_statuses(self._mapping())

        assert missing == list(ColumnMapping.STATES)
        assert len([record for record in caplog.records if record.levelno == logging.WARNING]) == 6

    def test_relation_property_gives_the_name_of_each_kind(self) -> None:
        database = NotionDatabase(self._full())

        assert database.relation_property(LinkKind.PARENT) == "Parent"
        assert database.relation_property(LinkKind.BLOCKED_BY) == "Blocked by"

    @pytest.mark.parametrize("kind", [LinkKind.PARENT, LinkKind.BLOCKED_BY])
    def test_relation_property_is_none_when_it_is_missing(self, kind: LinkKind) -> None:
        assert NotionDatabase(self._bare()).relation_property(kind) is None

    def test_missing_relations_is_empty_when_both_exist(self) -> None:
        assert NotionDatabase(self._full()).missing_relations() == []

    def test_missing_relations_names_parent_then_blocked_by(self) -> None:
        assert NotionDatabase(self._bare()).missing_relations() == ["Parent", "Blocked by"]

    def test_a_property_of_the_wrong_type_counts_as_a_missing_relation(self) -> None:
        payload = self._full()
        properties = payload["properties"]
        assert isinstance(properties, dict)
        properties["Parent"] = {"id": "p", "name": "Parent", "type": "rich_text", "rich_text": {}}

        database = NotionDatabase(payload)

        assert database.missing_relations() == ["Parent"]
        assert database.relation_property(LinkKind.PARENT) is None

    def test_relation_schema_gives_the_body_of_each_missing_relation(self) -> None:
        assert NotionDatabase(self._bare()).relation_schema() == {
            "Parent": {"relation": {"database_id": "db-2", "single_property": {}}},
            "Blocked by": {"relation": {"database_id": "db-2", "single_property": {}}},
        }

    def test_relation_schema_is_empty_when_nothing_is_missing(self) -> None:
        assert NotionDatabase(self._full()).relation_schema() == {}
