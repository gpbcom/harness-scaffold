from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.notion.reader.reader import NotionReader
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.notion.database.database import NotionDatabase
from hscaffold.model.extension.adapter.pm.notion.page.page import NotionPage
from hscaffold.model.extension.adapter.pm.notion.paragraph.paragraph import NotionParagraph
from hscaffold.model.extension.adapter.pm.notion.property.enums import NotionPropertyKind
from hscaffold.model.extension.adapter.pm.notion.property.property import NotionProperty
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class TestNotionReaderPages:
    STATUSES = ["Backlog", "Ready", "Planned", "Running", "In review", "Done"]

    def _database(self, status_type: str = "status", bare: bool = False) -> NotionDatabase:
        properties: Dict[str, JsonValue] = {"Name": {"id": "title", "name": "Name", "type": "title", "title": {}}}
        if not bare:
            options: List[JsonValue] = [{"name": name} for name in self.STATUSES]
            properties["Status"] = {
                "id": "s",
                "name": "Status",
                "type": status_type,
                status_type: {"options": options},
            }
            properties["Kind"] = {"id": "k", "name": "Kind", "type": "select", "select": {"options": []}}
            properties["Labels"] = {
                "id": "l",
                "name": "Labels",
                "type": "multi_select",
                "multi_select": {"options": []},
            }
            properties["Assignee"] = {"id": "a", "name": "Assignee", "type": "people", "people": {}}
            properties["Parent"] = {"id": "p", "name": "Parent", "type": "relation", "relation": {}}
            properties["Blocked by"] = {"id": "b", "name": "Blocked by", "type": "relation", "relation": {}}
        return NotionDatabase(
            id="db-1", name="Roadmap", properties=[JsonEntry(key=key, value=value) for key, value in properties.items()]
        )

    def _mapping(self) -> ColumnMapping:
        return ColumnMapping(
            backlog="Backlog",
            ready="Ready",
            planned="Planned",
            running="Running",
            in_review="In review",
            done="Done",
        )

    def _page(self, status_type: str = "status", bare: bool = False, with_mapping: bool = True) -> NotionReader:
        return NotionReader(self._database(status_type, bare), self._mapping() if with_mapping else None)

    def _item_page(
        self,
        title: str = "T4.14: Notion adapter",
        status: Optional[str] = "Ready",
        kind: Optional[str] = "ticket",
        archived: bool = False,
        people: Optional[List[JsonValue]] = None,
        labels: Optional[List[str]] = None,
        parent: Optional[List[str]] = None,
        blocked_by: Optional[List[str]] = None,
    ) -> NotionPage:
        values: Dict[str, JsonValue] = {
            "Name": {
                "id": "title",
                "type": "title",
                "title": [{"type": "text", "text": {"content": title}, "plain_text": title}],
            },
            "Status": {"id": "s", "type": "status", "status": {"name": status} if status else None},
            "Kind": {"id": "k", "type": "select", "select": {"name": kind} if kind else None},
            "Labels": {
                "id": "l",
                "type": "multi_select",
                "multi_select": [{"name": name} for name in labels or []],
            },
            "Assignee": {"id": "a", "type": "people", "people": people or []},
            "Parent": {"id": "p", "type": "relation", "relation": [{"id": i} for i in parent or []]},
            "Blocked by": {
                "id": "b",
                "type": "relation",
                "relation": [{"id": i} for i in blocked_by or []],
            },
        }
        return NotionPage(
            id="page-1",
            url="https://www.notion.so/page-1",
            archived=archived,
            properties=[JsonEntry(key=key, value=value) for key, value in values.items()],
        )

    @pytest.mark.parametrize(
        ("title", "expected"),
        [
            ("P4", "P4"),
            ("E4.3", "E4.3"),
            ("T4.14", "T4.14"),
            ("T4.14: x", "T4.14"),
            ("P4 Phase four", "P4"),
            ("A bug [abc]", None),
            ("T4 missing dot", None),
            ("T4.14x", None),
            ("", None),
        ],
    )
    def test_roadmap_id_of_reads_the_id_that_starts_the_title(self, title: str, expected: Optional[str]) -> None:
        assert self._page().roadmap_id_of(title) == expected

    def test_title_of_gives_the_plain_text_of_the_title_property(self) -> None:
        assert self._page().title_of(self._item_page(title="T4.14: x")) == "T4.14: x"

    def test_title_of_is_empty_when_the_title_is_empty(self) -> None:
        page = NotionPage(
            id="page-1", properties=[JsonEntry(key="Name", value={"id": "title", "type": "title", "title": []})]
        )

        assert self._page().title_of(page) == ""

    @pytest.mark.parametrize(
        ("roadmap_id", "title", "expected"),
        [
            ("T4.14", "T4.14: x", "T4.14: x"),
            ("T4.14", "T4.14", "T4.14"),
            ("T4.14", "x", "T4.14: x"),
            ("P4", "Phase four", "P4: Phase four"),
        ],
    )
    def test_page_title_prefixes_the_roadmap_id_only_when_needed(
        self, roadmap_id: str, title: str, expected: str
    ) -> None:
        assert self._page().page_title(roadmap_id, title) == expected

    def test_related_ids_gives_the_page_ids_in_order(self) -> None:
        found = self._item_page(parent=["p1"], blocked_by=["b2", "b1"])
        page = self._page()

        assert page.related_ids(found, LinkKind.PARENT) == ["p1"]
        assert page.related_ids(found, LinkKind.BLOCKED_BY) == ["b2", "b1"]

    @pytest.mark.parametrize("kind", [LinkKind.PARENT, LinkKind.BLOCKED_BY])
    def test_related_ids_is_empty_when_the_database_lacks_the_relation(self, kind: LinkKind) -> None:
        assert self._page(bare=True).related_ids(self._item_page(parent=["p1"]), kind) == []

    def test_item_gives_every_field_of_a_full_page(self) -> None:
        found = self._item_page(
            status="In review",
            people=[{"object": "user", "id": "u1", "name": "Ada"}],
            labels=["bug", "docs"],
            parent=["page-e", "page-x"],
            blocked_by=["page-a", "unknown", "page-b"],
        )
        roadmap_ids = {"page-e": "E4.3", "page-x": "E4.4", "page-a": "T4.1", "page-b": "T4.2"}

        item = self._page().item(found, roadmap_ids)

        assert item.roadmap_id == "T4.14"
        assert item.kind == BoardItemKind.TICKET
        assert item.title == "T4.14: Notion adapter"
        assert item.tool_id == "page-1"
        assert item.url == "https://www.notion.so/page-1"
        assert item.parent == "E4.3"
        assert item.blocked_by == ["T4.1", "T4.2"]
        assert item.column == TicketState.IN_REVIEW
        assert item.closed is False
        assert item.assignee == ToolAccount(id="u1", display_name="Ada", handle=None)
        assert item.labels == ["bug", "docs"]
        assert item.milestone is None
        assert item.pull_request is None

    @pytest.mark.parametrize(
        ("kind", "title", "expected"),
        [
            ("phase", "P4: Phase", BoardItemKind.PHASE),
            ("epic", "E4.3: Epic", BoardItemKind.EPIC),
            ("ticket", "T4.14: Ticket", BoardItemKind.TICKET),
            (None, "P4: Phase", BoardItemKind.PHASE),
            (None, "E4.3: Epic", BoardItemKind.EPIC),
            (None, "T4.14: Ticket", BoardItemKind.TICKET),
        ],
    )
    def test_item_takes_its_kind_from_the_kind_property_or_the_id_prefix(
        self, kind: Optional[str], title: str, expected: BoardItemKind
    ) -> None:
        assert self._page().item(self._item_page(title=title, kind=kind)).kind == expected

    def test_the_kind_property_wins_over_the_id_prefix(self) -> None:
        assert self._page().item(self._item_page(title="T4.14: x", kind="epic")).kind == BoardItemKind.EPIC

    @pytest.mark.parametrize(
        ("status", "column", "closed"),
        [
            ("Backlog", TicketState.BACKLOG, False),
            ("Running", TicketState.RUNNING, False),
            ("Done", TicketState.DONE, True),
            ("Unmapped", None, False),
            (None, None, False),
        ],
    )
    def test_item_maps_the_status_to_its_column_and_closes_on_done(
        self, status: Optional[str], column: Optional[TicketState], closed: bool
    ) -> None:
        item = self._page().item(self._item_page(status=status))

        assert item.column == column
        assert item.closed is closed

    def test_an_archived_page_is_closed(self) -> None:
        item = self._page().item(self._item_page(archived=True))

        assert item.closed is True
        assert item.column == TicketState.READY

    def test_a_page_read_without_a_mapping_has_no_column(self) -> None:
        item = self._page(with_mapping=False).item(self._item_page(status="Done"))

        assert item.column is None
        assert item.closed is False

    def test_an_assignee_without_a_name_shows_its_id(self) -> None:
        item = self._page().item(self._item_page(people=[{"object": "user", "id": "u2"}]))

        assert item.assignee == ToolAccount(id="u2", display_name="u2", handle=None)

    def test_the_first_person_is_the_assignee(self) -> None:
        people: List[JsonValue] = [
            {"object": "user", "id": "u1", "name": "Ada"},
            {"object": "user", "id": "u2", "name": "Bob"},
        ]

        assert self._page().item(self._item_page(people=people)).assignee == ToolAccount(
            id="u1", display_name="Ada", handle=None
        )

    def test_an_empty_people_list_gives_no_assignee(self) -> None:
        assert self._page().item(self._item_page(people=[])).assignee is None

    def test_a_database_without_properties_gives_a_bare_item(self) -> None:
        item = self._page(bare=True).item(self._item_page(kind=None, parent=["page-e"]), {"page-e": "E4.3"})

        assert item.kind == BoardItemKind.TICKET
        assert item.assignee is None
        assert item.labels == []
        assert item.parent is None
        assert item.blocked_by == []
        assert item.column is None

    def test_a_parent_missing_from_the_roadmap_ids_is_left_out(self) -> None:
        assert self._page().item(self._item_page(parent=["page-x"]), {}).parent is None

    def test_a_title_without_a_roadmap_id_is_refused(self) -> None:
        with pytest.raises(SEProjectToolRefusedError) as raised:
            self._page().item(self._item_page(title="A bug [abc]"))

        assert raised.value.adapter_id == "notion"
        assert raised.value.operation == "read_item"

    def _property(self, name: str, kind: NotionPropertyKind, *values: str) -> NotionProperty:
        return NotionProperty(name=name, kind=kind, values=list(values))

    def test_title_value_gives_the_title_property(self) -> None:
        assert self._page().title_value("T4.14: x") == self._property("Name", NotionPropertyKind.TITLE, "T4.14: x")

    def test_properties_gives_the_title_kind_and_labels(self) -> None:
        assert self._page().properties(BoardItemKind.EPIC, "E4.3: x", ["bug"]) == [
            self._property("Name", NotionPropertyKind.TITLE, "E4.3: x"),
            self._property("Kind", NotionPropertyKind.SELECT, "epic"),
            self._property("Labels", NotionPropertyKind.MULTI_SELECT, "bug"),
        ]

    def test_properties_leaves_out_the_kind_and_the_labels_a_database_lacks(self) -> None:
        assert self._page(bare=True).properties(BoardItemKind.TICKET, "T4.14: x", ["bug"]) == [
            self._property("Name", NotionPropertyKind.TITLE, "T4.14: x"),
        ]

    def test_properties_leaves_out_empty_labels(self) -> None:
        properties = self._page().properties(BoardItemKind.PHASE, "P4: x", [])

        assert [entry.name for entry in properties] == ["Name", "Kind"]

    @pytest.mark.parametrize("status_type", ["status", "select"])
    def test_status_sets_the_column_under_the_type_of_the_property(self, status_type: str) -> None:
        assert self._page(status_type).status("Ready") == [
            self._property("Status", NotionPropertyKind(status_type), "Ready")
        ]

    def test_status_is_empty_without_a_status_property(self) -> None:
        assert self._page(bare=True).status("Ready") == []

    @pytest.mark.parametrize("account_ids", [["u1", "u2"], []])
    def test_people_gives_the_accounts_of_the_people_property(self, account_ids: List[str]) -> None:
        assert self._page().people(account_ids) == [self._property("Assignee", NotionPropertyKind.PEOPLE, *account_ids)]

    def test_people_is_empty_without_a_people_property(self) -> None:
        assert self._page(bare=True).people(["u1"]) == []

    @pytest.mark.parametrize(("kind", "name"), [(LinkKind.PARENT, "Parent"), (LinkKind.BLOCKED_BY, "Blocked by")])
    def test_relation_gives_one_id_per_page(self, kind: LinkKind, name: str) -> None:
        assert self._page().relation(kind, ["a", "b"]) == [self._property(name, NotionPropertyKind.RELATION, "a", "b")]

    @pytest.mark.parametrize("kind", [LinkKind.PARENT, LinkKind.BLOCKED_BY])
    def test_relation_is_empty_when_the_relation_is_missing(self, kind: LinkKind) -> None:
        assert self._page(bare=True).relation(kind, ["a"]) == []

    def test_labels_gives_one_option_per_name(self) -> None:
        assert self._page().labels(["bug", "docs"]) == [
            self._property("Labels", NotionPropertyKind.MULTI_SELECT, "bug", "docs")
        ]

    def test_labels_is_empty_without_a_labels_property(self) -> None:
        assert self._page(bare=True).labels(["bug"]) == []

    def test_paragraphs_splits_on_blank_lines_and_drops_empty_ones(self) -> None:
        assert self._page().paragraphs("one\nstill one\n\n\n\ntwo\n\n   \n\nthree") == [
            NotionParagraph(chunks=["one\nstill one"]),
            NotionParagraph(chunks=["two"]),
            NotionParagraph(chunks=["three"]),
        ]

    @pytest.mark.parametrize("body", ["", "\n\n", "   \n\n  "])
    def test_paragraphs_is_empty_for_an_empty_body(self, body: str) -> None:
        assert self._page().paragraphs(body) == []

    def test_paragraphs_cuts_a_long_text_into_chunks_of_the_maximum_length(self) -> None:
        size = NotionReader.TEXT_LENGTH_MAX
        text = "a" * size + "b" * size + "c"

        assert self._page().paragraphs(text) == [NotionParagraph(chunks=["a" * size, "b" * size, "c"])]

    def test_paragraphs_keeps_a_text_of_the_maximum_length_in_one_chunk(self) -> None:
        text = "a" * NotionReader.TEXT_LENGTH_MAX

        assert self._page().paragraphs(text) == [NotionParagraph(chunks=[text])]
