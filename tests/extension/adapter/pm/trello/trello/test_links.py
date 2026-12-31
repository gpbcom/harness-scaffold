from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.extension.adapter.pm.trello.reader.reader import TrelloReader
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, LinkKind
from tests.contract.pm.trello.server.server import TrelloStandIn


class TestTrelloAdapterLinks:
    KEYS = {LinkKind.PARENT: TrelloReader.PARENT_KEY, LinkKind.BLOCKED_BY: TrelloReader.BLOCKED_BY_KEY}
    REASONS = {LinkKind.PARENT: "Trello has no parent link.", LinkKind.BLOCKED_BY: "Trello has no blocked-by link."}

    @pytest.mark.parametrize("kind", [LinkKind.PARENT, LinkKind.BLOCKED_BY])
    def test_a_link_returns_a_degradation(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem], kind: LinkKind
    ) -> None:
        source = new_card(roadmap_id="T4.13")
        target = new_card(roadmap_id="E4.2", kind=BoardItemKind.EPIC)
        assert source.tool_id is not None
        assert target.tool_id is not None
        degradation = asyncio.run(trello_adapter.link(kind, source.tool_id, target.tool_id))
        assert isinstance(degradation, Degradation)
        assert degradation.adapter == "trello"
        assert degradation.operation == "link"
        assert degradation.reason == self.REASONS[kind]
        assert degradation.instead == (
            "The link is written in the card's description and attached to the card as a card link."
        )

    @pytest.mark.parametrize("kind", [LinkKind.PARENT, LinkKind.BLOCKED_BY])
    def test_a_link_is_written_in_the_description_and_attached(
        self,
        trello_adapter: TrelloAdapter,
        trello_stand_in: TrelloStandIn,
        new_card: Callable[..., BoardItem],
        kind: LinkKind,
    ) -> None:
        source = new_card(roadmap_id="T4.13")
        target = new_card(roadmap_id="E4.2", kind=BoardItemKind.EPIC)
        assert source.tool_id is not None
        assert target.tool_id is not None
        assert target.url is not None
        asyncio.run(trello_adapter.link(kind, source.tool_id, target.tool_id))
        text = str(trello_stand_in.card(source.tool_id)["desc"])
        assert TrelloReader(TrelloApi(), "").values_of(text, self.KEYS[kind]) == [f"E4.2 {target.url}"]
        assert trello_stand_in.attachments(source.tool_id) == [target.url]

    @pytest.mark.parametrize("kind", [LinkKind.PARENT, LinkKind.BLOCKED_BY])
    def test_linking_twice_adds_nothing(
        self,
        trello_adapter: TrelloAdapter,
        trello_stand_in: TrelloStandIn,
        new_card: Callable[..., BoardItem],
        kind: LinkKind,
    ) -> None:
        source = new_card(roadmap_id="T4.13")
        target = new_card(roadmap_id="E4.2", kind=BoardItemKind.EPIC)
        assert source.tool_id is not None
        assert target.tool_id is not None
        asyncio.run(trello_adapter.link(kind, source.tool_id, target.tool_id))
        asyncio.run(trello_adapter.link(kind, source.tool_id, target.tool_id))
        text = str(trello_stand_in.card(source.tool_id)["desc"])
        assert len(TrelloReader(TrelloApi(), "").values_of(text, self.KEYS[kind])) == 1
        assert len(trello_stand_in.attachments(source.tool_id)) == 1

    def test_read_item_gives_the_parent_and_the_blockers(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]
    ) -> None:
        source = new_card(roadmap_id="T4.13")
        epic = new_card(roadmap_id="E4.2", kind=BoardItemKind.EPIC)
        blocker = new_card(roadmap_id="T4.12")
        assert source.tool_id is not None
        assert epic.tool_id is not None
        assert blocker.tool_id is not None
        asyncio.run(trello_adapter.link(LinkKind.PARENT, source.tool_id, epic.tool_id))
        asyncio.run(trello_adapter.link(LinkKind.BLOCKED_BY, source.tool_id, blocker.tool_id))
        read = asyncio.run(trello_adapter.read_item(source.tool_id))
        assert isinstance(read, BoardItem)
        assert read.parent == "E4.2"
        assert read.blocked_by == ["T4.12"]

    def test_a_new_parent_replaces_the_old_one(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]
    ) -> None:
        source = new_card(roadmap_id="T4.13")
        first = new_card(roadmap_id="E4.1", kind=BoardItemKind.EPIC)
        second = new_card(roadmap_id="E4.2", kind=BoardItemKind.EPIC)
        assert source.tool_id is not None
        assert first.tool_id is not None
        assert second.tool_id is not None
        asyncio.run(trello_adapter.link(LinkKind.PARENT, source.tool_id, first.tool_id))
        asyncio.run(trello_adapter.link(LinkKind.PARENT, source.tool_id, second.tool_id))
        read = asyncio.run(trello_adapter.read_item(source.tool_id))
        assert isinstance(read, BoardItem)
        assert read.parent == "E4.2"

    @pytest.mark.parametrize("kind", [LinkKind.PARENT, LinkKind.BLOCKED_BY])
    def test_a_target_titled_with_a_colon_is_linked_by_its_id(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem], kind: LinkKind
    ) -> None:
        source = new_card(roadmap_id="T4.13")
        target = new_card(roadmap_id="E4.2", title="E4.2: Adapters", kind=BoardItemKind.EPIC)
        assert source.tool_id is not None
        assert target.tool_id is not None
        asyncio.run(trello_adapter.link(kind, source.tool_id, target.tool_id))
        read = asyncio.run(trello_adapter.read_item(source.tool_id))
        assert isinstance(read, BoardItem)
        assert (read.parent if kind == LinkKind.PARENT else read.blocked_by) in ("E4.2", ["E4.2"])
