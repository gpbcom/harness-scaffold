from __future__ import annotations

# Standard library imports
import logging
from typing import Dict, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.shortcut.reader.reader import ShortcutStoryReader
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class TestShortcutStoryReader:
    STATES: Dict[int, str] = {500: "Ready", 501: "Done", 502: "Unmapped"}
    MEMBERS: Dict[str, str] = {"m1": "Ada Lovelace"}
    EPICS: Dict[int, str] = {7: "E4.3 Project management", 8: "Plain epic"}
    STORIES: Dict[int, str] = {11: "T4.14 GitHub adapter", 12: "T4.13 Jira adapter", 13: "No roadmap id"}

    @pytest.fixture
    def mapping(self) -> ColumnMapping:
        return ColumnMapping(
            backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="In review", done="Done"
        )

    @pytest.fixture
    def story(self) -> Dict[str, JsonValue]:
        return {
            "id": 4150,
            "name": "T4.15 Shortcut adapter",
            "app_url": "https://app.shortcut.com/demo/story/4150",
            "description": "Body.",
            "workflow_state_id": 500,
            "completed": True,
            "owner_ids": ["m1", "m2"],
            "epic_id": 7,
            "labels": [{"name": "backend"}, {"name": "pm"}],
            "story_links": [
                {"verb": "blocks", "type": "object", "subject_id": 11},
                {"verb": "blocks", "type": "subject", "subject_id": 12},
                {"verb": "relates to", "type": "object", "subject_id": 12},
                {"verb": "blocks", "type": "object", "subject_id": 13},
                {"verb": "blocks", "type": "object", "subject_id": 99},
                {"verb": "blocks", "type": "object", "subject_id": 12},
            ],
        }

    def read(
        self, story: Dict[str, JsonValue], mapping: Optional[ColumnMapping], logger: Optional[logging.Logger] = None
    ) -> Optional[BoardItem]:
        reader = ShortcutStoryReader(mapping, logger)
        return reader.read(story, self.STATES, self.MEMBERS, self.EPICS, self.STORIES)

    @pytest.mark.parametrize(
        ("title", "expected"),
        [
            ("T4.15 Shortcut adapter", "T4.15"),
            ("P4: Git hosts", "P4"),
            ("E4.3 Project management", "E4.3"),
            ("T4.15", "T4.15"),
            ("A bug", None),
            ("T4.150x", None),
        ],
    )
    def test_the_roadmap_id_opens_the_title(self, title: str, expected: Optional[str]) -> None:
        assert ShortcutStoryReader().roadmap_id(title) == expected

    @pytest.mark.parametrize(
        ("roadmap_id", "kind"),
        [("P4", BoardItemKind.PHASE), ("E4.3", BoardItemKind.EPIC), ("T4.15", BoardItemKind.TICKET)],
    )
    def test_the_kind_follows_the_first_letter(self, roadmap_id: str, kind: BoardItemKind) -> None:
        assert ShortcutStoryReader().kind_of(roadmap_id) == kind

    def test_the_reader_keeps_its_mapping_and_logger(self, mapping: ColumnMapping) -> None:
        logger = logging.getLogger("test-reader")
        reader = ShortcutStoryReader(mapping, logger)
        assert reader.mapping == mapping
        assert reader.logger is logger

    def test_a_full_story_becomes_a_board_item(self, story: Dict[str, JsonValue], mapping: ColumnMapping) -> None:
        item = self.read(story, mapping)
        assert item is not None
        assert item.roadmap_id == "T4.15"
        assert item.kind == BoardItemKind.TICKET
        assert item.title == "T4.15 Shortcut adapter"
        assert item.tool_id == "4150"
        assert item.url == "https://app.shortcut.com/demo/story/4150"
        assert item.column == TicketState.READY
        assert item.closed is True
        assert item.assignee == ToolAccount(id="m1", display_name="Ada Lovelace")
        assert item.parent == "E4.3"
        assert item.blocked_by == ["T4.14", "T4.13"]
        assert item.labels == ["backend", "pm"]
        assert item.milestone is None
        assert item.pull_request is None

    def test_only_the_blocks_links_of_type_object_block_the_story(
        self, story: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        story["story_links"] = [{"verb": "blocks", "type": "subject", "subject_id": 11}]
        item = self.read(story, mapping)
        assert item is not None
        assert item.blocked_by == []

    @pytest.mark.parametrize("name", ["A bug", "T4.150x", "Shortcut adapter"])
    def test_a_story_with_no_roadmap_id_gives_none_and_a_debug_log(
        self, story: Dict[str, JsonValue], mapping: ColumnMapping, caplog: pytest.LogCaptureFixture, name: str
    ) -> None:
        story["name"] = name
        with caplog.at_level(logging.DEBUG):
            assert self.read(story, mapping) is None
        assert any(record.levelno == logging.DEBUG for record in caplog.records)

    @pytest.mark.parametrize(
        ("key", "value"),
        [("id", "4150"), ("id", None), ("name", 12), ("name", None)],
    )
    def test_a_story_without_an_int_id_or_a_str_name_gives_none_and_a_warning(
        self,
        story: Dict[str, JsonValue],
        mapping: ColumnMapping,
        caplog: pytest.LogCaptureFixture,
        key: str,
        value: JsonValue,
    ) -> None:
        story[key] = value
        with caplog.at_level(logging.DEBUG):
            assert self.read(story, mapping) is None
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_missing_optional_keys_give_the_defaults(self, mapping: ColumnMapping) -> None:
        item = self.read({"id": 1, "name": "T1.01 Minimal"}, mapping)
        assert item is not None
        assert item.url is None
        assert item.column is None
        assert item.closed is False
        assert item.assignee is None
        assert item.parent is None
        assert item.blocked_by == []
        assert item.labels == []
        assert item.milestone is None

    @pytest.mark.parametrize(("use_mapping", "state_id"), [(False, 500), (True, 999), (True, 502)])
    def test_the_column_is_none_without_a_mapping_or_a_known_state(
        self, story: Dict[str, JsonValue], mapping: ColumnMapping, use_mapping: bool, state_id: int
    ) -> None:
        story["workflow_state_id"] = state_id
        item = self.read(story, mapping if use_mapping else None)
        assert item is not None
        assert item.column is None

    def test_the_column_comes_from_the_mapping(self, story: Dict[str, JsonValue], mapping: ColumnMapping) -> None:
        story["workflow_state_id"] = 501
        item = self.read(story, mapping)
        assert item is not None
        assert item.column == TicketState.DONE

    def test_an_owner_absent_from_the_members_keeps_their_id_as_display_name(
        self, story: Dict[str, JsonValue], mapping: ColumnMapping
    ) -> None:
        story["owner_ids"] = ["m9"]
        item = self.read(story, mapping)
        assert item is not None
        assert item.assignee == ToolAccount(id="m9", display_name="m9")

    @pytest.mark.parametrize("epic_id", [8, 999, None])
    def test_an_epic_without_a_roadmap_id_or_unknown_gives_no_parent(
        self, story: Dict[str, JsonValue], mapping: ColumnMapping, epic_id: Optional[int]
    ) -> None:
        story["epic_id"] = epic_id
        item = self.read(story, mapping)
        assert item is not None
        assert item.parent is None

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("owner_ids", []),
            ("labels", []),
            ("story_links", []),
            ("epic_id", None),
            ("completed", None),
            ("app_url", None),
        ],
    )
    def test_the_reader_never_raises_on_empty_or_null_optional_values(
        self, story: Dict[str, JsonValue], mapping: ColumnMapping, key: str, value: JsonValue
    ) -> None:
        story[key] = value
        item = self.read(story, mapping)
        assert item is not None
        assert item.roadmap_id == "T4.15"

    def test_the_reader_logs_what_it_reads(
        self, story: Dict[str, JsonValue], mapping: ColumnMapping, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            self.read(story, mapping)
        assert caplog.records
