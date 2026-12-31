from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Union

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from tests.contract.git.host.fake.host import FakeGitHost


class RecordingGitHost(FakeGitHost):
    """The in-memory Git host of the contract suite, which records the name of each writing operation called."""

    def __init__(self, config: GitConfig, caller: GitCaller = GitCaller.AGENT, logger: Optional[Logger] = None) -> None:
        super().__init__(config, caller, logger)
        self.writes: List[str] = []

    async def push_branch(self, branch: str, lease: Optional[str] = None) -> Union[GitBranch, Degradation]:
        self.writes.append("push_branch")
        return await super().push_branch(branch, lease)

    async def delete_branch(self, name: str) -> Optional[Degradation]:
        self.writes.append("delete_branch")
        return await super().delete_branch(name)

    async def merge_pull_request(self, number: int) -> Union[PullRequest, Degradation]:
        self.writes.append("merge_pull_request")
        return await super().merge_pull_request(number)

    async def set_branch_protection(self, branch: str, rules: BranchProtection) -> Optional[Degradation]:
        self.writes.append("set_branch_protection")
        return await super().set_branch_protection(branch, rules)

    async def start_workflow(self, name: str, ref: str, inputs: Dict[str, str]) -> Union[WorkflowRun, Degradation]:
        self.writes.append("start_workflow")
        return await super().start_workflow(name, ref, inputs)

    async def create_release(
        self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None
    ) -> Optional[Degradation]:
        self.writes.append("create_release")
        return await super().create_release(tag, notes, assets)

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> Union[PullRequest, Degradation]:
        self.writes.append("open_pull_request")
        return await super().open_pull_request(branch, base, title, body, draft)

    async def ensure_label(self, name: str, colour: str) -> Optional[Degradation]:
        self.writes.append("ensure_label")
        return await super().ensure_label(name, colour)

    async def label_pull_request(self, number: int, label: str) -> Optional[Degradation]:
        self.writes.append("label_pull_request")
        return await super().label_pull_request(number, label)

    async def enable_automerge(self, number: int) -> Optional[Degradation]:
        self.writes.append("enable_automerge")
        return await super().enable_automerge(number)

    async def close_milestone(self, name: str) -> Optional[Degradation]:
        self.writes.append("close_milestone")
        return await super().close_milestone(name)

    async def create_issue(self, title: str, body: str, labels: List[str]) -> Union[GitIssue, Degradation]:
        self.writes.append("create_issue")
        return await super().create_issue(title, body, labels)
