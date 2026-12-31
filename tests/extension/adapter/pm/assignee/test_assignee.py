from __future__ import annotations

# Standard library imports
import asyncio
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError, SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.extension.adapter.pm.assignee.stand_in_assignee import StandInAssignee
from tests.extension.adapter.pm.stub_pm_tool import StubPmToolAdapter

ME = ToolAccount(id="u-1", display_name="Ada Lovelace", handle="ada")
OTHER = ToolAccount(id="u-2", display_name="Grace Hopper", handle="grace")


class TestItemAssignee:
    def test_the_holder_is_read_from_the_raw_issue(self) -> None:
        issue: Dict[str, JsonValue] = {"holder": {"id": "u-2", "name": "Grace Hopper"}}

        assert StandInAssignee().holder(issue) == ToolAccount(id="u-2", display_name="Grace Hopper")

    def test_an_issue_without_holder_has_none(self) -> None:
        assert StandInAssignee().holder({}) is None

    def test_a_free_item_is_not_held(self) -> None:
        assert StandInAssignee().check("assign", "42", None, ME) is False

    def test_an_item_held_by_the_same_account_is_held_already(self) -> None:
        assert StandInAssignee().check("assign", "42", ME, ME) is True

    def test_an_item_held_by_another_account_is_refused_naming_the_holder(self) -> None:
        with pytest.raises(SEProjectToolClaimedError) as raised:
            StandInAssignee().check("assign", "42", OTHER, ME)

        assert "Grace Hopper" in str(raised.value)
        assert "u-2" in str(raised.value)
        assert "42" in str(raised.value)
        assert raised.value.adapter_id == "stand-in"
        assert raised.value.operation == "assign"

    def test_a_refused_claim_is_logged_at_error(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level("ERROR"), pytest.raises(SEProjectToolClaimedError):
            StandInAssignee().check("assign", "42", OTHER, ME)

        assert any(record.levelname == "ERROR" for record in caplog.records)

    def test_the_adapter_gives_the_assignee_of_the_item(self, monkeypatch: pytest.MonkeyPatch) -> None:
        adapter = StubPmToolAdapter()
        item = BoardItem(roadmap_id="T0.01", kind=BoardItemKind.TICKET, title="Held", tool_id="42", assignee=OTHER)

        async def read(tool_id: str) -> BoardItem:
            return item

        monkeypatch.setattr(adapter, "read_item", read)

        assert asyncio.run(adapter.assignee("42")) == OTHER

    def test_the_adapter_gives_none_for_an_item_without_assignee(self) -> None:
        assert asyncio.run(StubPmToolAdapter().assignee("42")) is None

    def test_the_adapter_gives_the_degradation_of_the_read(self, monkeypatch: pytest.MonkeyPatch) -> None:
        adapter = StubPmToolAdapter()
        degradation = Degradation(adapter="stub", operation="read_item", reason="no read", instead="look it up")

        async def read(tool_id: str) -> Degradation:
            return degradation

        monkeypatch.setattr(adapter, "read_item", read)

        assert asyncio.run(adapter.assignee("42")) == degradation

    def test_the_adapter_raises_what_the_read_raises(self, monkeypatch: pytest.MonkeyPatch) -> None:
        adapter = StubPmToolAdapter()

        async def refuse(tool_id: str) -> BoardItem:
            raise SEProjectToolRefusedError("stub", "read_item", "Not found.", "Check the id.")

        monkeypatch.setattr(adapter, "read_item", refuse)

        with pytest.raises(SEProjectToolRefusedError):
            asyncio.run(adapter.assignee("42"))
