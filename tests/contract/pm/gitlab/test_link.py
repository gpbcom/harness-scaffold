from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Dict, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.gitlab.gitlab import GitLabIssueAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, LinkKind
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from tests.contract.pm.gitlab.fake.server import GitLabStandIn


class TestGitLabLink:
    def _create(self, adapter: GitLabIssueAdapter) -> Dict[str, str]:
        asyncio.run(adapter.ensure_project())
        ids: Dict[str, str] = {}
        for kind, roadmap_id in (
            (BoardItemKind.EPIC, "E4.2"),
            (BoardItemKind.TICKET, "T4.11"),
            (BoardItemKind.TICKET, "T4.10"),
        ):
            item = asyncio.run(adapter.create_item(kind, roadmap_id, f"Item {roadmap_id}", "Body.", [], None))
            assert isinstance(item, BoardItem)
            assert item.tool_id
            ids[roadmap_id] = str(item.tool_id)
        return ids

    def _read(self, adapter: GitLabIssueAdapter, tool_id: str) -> BoardItem:
        item = asyncio.run(adapter.read_item(tool_id))
        assert isinstance(item, BoardItem)
        return item

    def _link(self, link: Union[ItemLink, Degradation]) -> ItemLink:
        assert isinstance(link, ItemLink)
        return link

    def test_a_parent_is_a_gitlab_epic_and_reads_back_as_the_parent(self, gitlab_adapter: GitLabIssueAdapter) -> None:
        ids = self._create(gitlab_adapter)
        link = self._link(asyncio.run(gitlab_adapter.link(LinkKind.PARENT, ids["T4.11"], ids["E4.2"])))
        assert link.exact is True
        assert link.from_id == ids["T4.11"]
        assert link.to_id == ids["E4.2"]
        assert self._read(gitlab_adapter, ids["T4.11"]).parent == "E4.2"

    @pytest.mark.parametrize("limit", ["without_epics", "in_user_namespace"])
    def test_a_parent_the_instance_cannot_make_an_epic_of_is_a_relates_to_link_with_a_warning(
        self,
        gitlab_adapter: GitLabIssueAdapter,
        gitlab_stand_in: GitLabStandIn,
        caplog: pytest.LogCaptureFixture,
        limit: str,
    ) -> None:
        getattr(gitlab_stand_in, limit)()
        ids = self._create(gitlab_adapter)
        with caplog.at_level(logging.DEBUG):
            link = self._link(asyncio.run(gitlab_adapter.link(LinkKind.PARENT, ids["T4.11"], ids["E4.2"])))
        assert link.tool_link == "relates_to"
        assert link.exact is False
        assert [record for record in caplog.records if record.levelno == logging.WARNING]
        assert self._read(gitlab_adapter, ids["T4.11"]).parent == "E4.2"

    def test_a_blocked_by_link_is_exact_and_reads_back_in_blocked_by(self, gitlab_adapter: GitLabIssueAdapter) -> None:
        ids = self._create(gitlab_adapter)
        link = self._link(asyncio.run(gitlab_adapter.link(LinkKind.BLOCKED_BY, ids["T4.11"], ids["T4.10"])))
        assert link.tool_link == "is_blocked_by"
        assert link.exact is True
        assert self._read(gitlab_adapter, ids["T4.11"]).blocked_by == ["T4.10"]

    def test_without_blocking_a_blocked_by_link_is_a_relates_to_link_that_is_not_exact(
        self,
        gitlab_adapter: GitLabIssueAdapter,
        gitlab_stand_in: GitLabStandIn,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        gitlab_stand_in.without_blocking()
        ids = self._create(gitlab_adapter)
        with caplog.at_level(logging.DEBUG):
            link = self._link(asyncio.run(gitlab_adapter.link(LinkKind.BLOCKED_BY, ids["T4.11"], ids["T4.10"])))
        assert link.tool_link == "relates_to"
        assert link.exact is False
        assert [record for record in caplog.records if record.levelno == logging.WARNING]

    @pytest.mark.parametrize("kind", [LinkKind.PARENT, LinkKind.BLOCKED_BY])
    def test_an_item_linked_to_itself_sends_nothing(
        self, gitlab_adapter: GitLabIssueAdapter, gitlab_stand_in: GitLabStandIn, kind: LinkKind
    ) -> None:
        ids = self._create(gitlab_adapter)
        sent = len(gitlab_stand_in.requests)
        link = self._link(asyncio.run(gitlab_adapter.link(kind, ids["T4.11"], ids["T4.11"])))
        assert link.tool_link == "none"
        assert link.exact is False
        assert len(gitlab_stand_in.requests) == sent
