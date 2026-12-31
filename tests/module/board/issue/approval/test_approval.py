from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.issue.label.label import IssueLabels
from hscaffold.module.board.issue.approval.approval import IssueApproval
from tests.module.board.issue.approval.stand_in_tool import StandInTool


def an_item(labels: List[str]) -> BoardItem:
    return BoardItem(roadmap_id="T1.01", kind=BoardItemKind.TICKET, title="An issue", tool_id="7", labels=labels)


class TestIssueApproval:
    def approval(self, caller: GitCaller, tool: StandInTool, tmp_path: Path) -> IssueApproval:
        host = PlainGitAdapter(GitConfig.model_validate({"host": "plain"}), caller, root=tmp_path)
        return IssueApproval(host, tool, IssueLabels())

    def test_an_agent_cannot_remove_the_approval_label(self, tmp_path: Path) -> None:
        tool = StandInTool()
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(self.approval(GitCaller.AGENT, tool, tmp_path).remove("7"))

    def test_a_refused_removal_is_logged_at_error_and_never_reaches_the_tool(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        tool = StandInTool()
        with caplog.at_level(logging.DEBUG), pytest.raises(SEGitHostReservedError):
            asyncio.run(self.approval(GitCaller.AGENT, tool, tmp_path).remove("7"))
        assert [record.levelno for record in caplog.records].count(logging.ERROR) >= 1
        assert tool.removed == []

    def test_a_person_removes_the_approval_label_through_the_tool(self, tmp_path: Path) -> None:
        tool = StandInTool()
        assert asyncio.run(self.approval(GitCaller.PERSON, tool, tmp_path).remove("7")) is None
        assert tool.removed == [("7", "needs-maintainer-approval")]

    def test_the_result_of_the_tool_is_returned(self, tmp_path: Path) -> None:
        degradation = Degradation(adapter="stand-in", operation="remove_label", reason="No labels.", instead="Do it.")
        tool = StandInTool(result=degradation)
        assert asyncio.run(self.approval(GitCaller.PERSON, tool, tmp_path).remove("7")) == degradation

    def test_an_item_with_the_approval_label_is_not_plannable(self, tmp_path: Path) -> None:
        tool = StandInTool()
        item = an_item(["USER-REPORTED-BUG", "needs-maintainer-approval"])
        assert self.approval(GitCaller.AGENT, tool, tmp_path).plannable(item) is False

    def test_an_item_is_plannable_once_a_maintainer_removed_the_label(self, tmp_path: Path) -> None:
        tool = StandInTool()
        approval = self.approval(GitCaller.PERSON, tool, tmp_path)
        item = an_item(["USER-REPORTED-BUG", "needs-maintainer-approval"])
        asyncio.run(approval.remove("7"))
        approved = item.model_copy(update={"labels": ["USER-REPORTED-BUG"]})
        assert approval.plannable(approved) is True

    @pytest.mark.parametrize("labels", [[], ["USER-REPORTED-BUG"], ["USER-FEATURE-REQUEST", "other"]])
    def test_a_different_label_does_not_block_planning(self, labels: List[str], tmp_path: Path) -> None:
        tool = StandInTool()
        assert self.approval(GitCaller.AGENT, tool, tmp_path).plannable(an_item(labels)) is True
