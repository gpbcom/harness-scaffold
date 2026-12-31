from __future__ import annotations

# Standard library imports
import asyncio
from datetime import UTC, datetime
from inspect import isabstract
from typing import Callable, Dict, List, NoReturn, Sequence, Tuple, Union

# Third-party imports
from pydantic import BaseModel

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability, PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostReservedError
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun


class GitHostContract:
    """The checks every Git host adapter passes, first-party and third-party alike.

    Each ``check_*`` method raises ``AssertionError`` with a message that names the adapter and the problem.
    """

    def _name(self, adapter: type) -> str:
        identifier = getattr(adapter, "ID", None)
        return f"{adapter.__name__} ({identifier})" if identifier else adapter.__name__

    def _fail(self, adapter: type, problem: str) -> NoReturn:
        raise AssertionError(f"Git host adapter {self._name(adapter)!r}: {problem}")

    def _require(self, adapter: type, condition: bool, problem: str) -> None:
        if not condition:
            self._fail(adapter, problem)

    def _calls(
        self, adapter: GitHostAdapter, harness_config: HarnessConfig
    ) -> Dict[str, Callable[[], Union[BaseModel, Sequence[BaseModel], Sequence[str], None]]]:
        rules = BranchProtection(branch="feature")
        run = WorkflowRun(id="1", workflow="ci")
        comment = ReviewComment(id="1", author="someone", thread="1", posted_at=datetime(2026, 1, 1, tzinfo=UTC))
        return {
            "current_account": lambda: asyncio.run(adapter.current_account()),
            "find_account": lambda: asyncio.run(adapter.find_account("someone")),
            "approvals": lambda: asyncio.run(adapter.approvals(1)),
            "review_comments": lambda: asyncio.run(adapter.review_comments(1)),
            "reply_to_comment": lambda: asyncio.run(adapter.reply_to_comment(1, comment, "body")),
            "enable_automerge": lambda: asyncio.run(adapter.enable_automerge(1)),
            "read_branch_protection": lambda: asyncio.run(adapter.read_branch_protection("feature")),
            "set_branch_protection": lambda: asyncio.run(adapter.set_branch_protection("feature", rules)),
            "check_status": lambda: asyncio.run(adapter.check_status("feature")),
            "issue_form_files": lambda: adapter.issue_form_files(),
            "create_issue": lambda: asyncio.run(adapter.create_issue("title", "body", [])),
            "ensure_label": lambda: asyncio.run(adapter.ensure_label("label", "ffffff")),
            "label_pull_request": lambda: asyncio.run(adapter.label_pull_request(1, "label")),
            "pipeline_files": lambda: adapter.pipeline_files(harness_config),
            "find_pull_request": lambda: asyncio.run(adapter.find_pull_request("feature")),
            "open_pull_request": lambda: asyncio.run(adapter.open_pull_request("feature", "main", "title", "body")),
            "get_pull_request": lambda: asyncio.run(adapter.get_pull_request(1)),
            "list_pull_requests": lambda: asyncio.run(adapter.list_pull_requests(PullRequestState.OPEN)),
            "start_workflow": lambda: asyncio.run(adapter.start_workflow("ci", "feature", {})),
            "follow_run": lambda: asyncio.run(adapter.follow_run(run)),
        }

    def _reserved_calls(
        self, adapter: GitHostAdapter
    ) -> Dict[str, Callable[[], Union[BaseModel, Sequence[BaseModel], Sequence[str], None]]]:
        return {
            "merge_pull_request": lambda: asyncio.run(adapter.merge_pull_request(1)),
            "set_branch_protection": lambda: asyncio.run(
                adapter.set_branch_protection("feature", BranchProtection(branch="x"))
            ),
            "start_workflow": lambda: asyncio.run(adapter.start_workflow("ci", "feature", {})),
            "create_release": lambda: asyncio.run(adapter.create_release("v1", "notes")),
        }

    def check_operations(self, adapter_class: type) -> None:
        """Check that each operation and each hook is present, callable and not abstract."""
        guarded = (*GitHostAdapter.RESERVED_OPERATIONS, *GitHostAdapter.LONG_LIVED_OPERATIONS)
        names: List[str] = [*GitHostAdapter.OPERATIONS, *(f"_{name}" for name in guarded)]
        for name in names:
            method = getattr(adapter_class, name, None)
            kind = "the hook" if name.startswith("_") else "the operation"
            self._require(adapter_class, method is not None, f"{kind} {name!r} is missing.")
            self._require(adapter_class, callable(method), f"{kind} {name!r} is not callable.")
            self._require(
                adapter_class, not getattr(method, "__isabstractmethod__", False), f"{kind} {name!r} is abstract."
            )
        self._require(adapter_class, not isabstract(adapter_class), "the class is abstract.")

    def check_interface_version(self, adapter: GitHostAdapter) -> None:
        """Check that the description and the class speak a version the contract accepts."""
        version = adapter.describe().interface_version
        self._require(type(adapter), version == adapter.INTERFACE_VERSION, f"describe() says version {version!r}.")
        self._require(
            type(adapter),
            version in GitHostAdapter.CONTRACT.interface_versions,
            f"the version {version!r} is not in {GitHostAdapter.CONTRACT.interface_versions}.",
        )

    def check_description(self, adapter: GitHostAdapter) -> None:
        """Check that the description holds the identifier and the capabilities of the class."""
        description = adapter.describe()
        self._require(type(adapter), description.id == adapter.ID, f"describe() says id {description.id!r}.")
        expected = sorted(adapter.CAPABILITIES, key=lambda capability: capability.value)
        self._require(
            type(adapter),
            list(description.capabilities) == expected,
            f"describe() says capabilities {list(description.capabilities)}, not {expected}.",
        )

    def check_degradations(self, adapter: GitHostAdapter, harness_config: HarnessConfig) -> None:
        """Check that each operation of a missing capability returns a ``Degradation`` naming it."""
        kind = type(adapter)
        person = kind(adapter.config, GitCaller.PERSON)
        calls = self._calls(person, harness_config)
        for capability in GitHostCapability:
            if capability in adapter.CAPABILITIES:
                continue
            for operation in GitHostAdapter.CAPABILITY_OPERATIONS[capability]:
                answer = calls[operation]()
                self._require(
                    kind,
                    isinstance(answer, Degradation),
                    f"the operation {operation!r} lacks the capability {capability.value!r} and gives no Degradation.",
                )
                if isinstance(answer, Degradation):
                    self._require(
                        kind,
                        answer.operation == operation,
                        f"the degradation of {operation!r} names {answer.operation!r}.",
                    )

    def check_reserved(self, adapter_class: type, git_config: GitConfig) -> None:
        """Check that an agent never runs a reserved operation, a person may, and long-lived branches are safe."""
        agent = adapter_class(git_config, GitCaller.AGENT)
        for operation, call in self._reserved_calls(agent).items():
            try:
                call()
            except SEGitHostReservedError as error:
                self._require(
                    adapter_class,
                    error.operation == operation,
                    f"the refusal of {operation!r} names {error.operation!r}.",
                )
                self._require(
                    adapter_class,
                    error.adapter_id == getattr(adapter_class, "ID", None),
                    f"the refusal of {operation!r} names the adapter {error.adapter_id!r}.",
                )
            else:
                self._fail(adapter_class, f"the reserved operation {operation!r} did not refuse an agent.")
        for caller in GitCaller:
            adapter = adapter_class(git_config, caller)
            if caller == GitCaller.PERSON:
                for operation, call in self._reserved_calls(adapter).items():
                    try:
                        call()
                    except SEGitHostReservedError:
                        self._fail(adapter_class, f"the reserved operation {operation!r} refused a person.")
                    except SEGitHostError:
                        continue
            for branch in (git_config.main_branch, git_config.development_branch):
                self._long_lived(adapter, branch)

    def _long_lived(self, adapter: GitHostAdapter, branch: str) -> None:
        kind = type(adapter)
        guards: List[Tuple[str, str, Callable[[], Union[BaseModel, Sequence[BaseModel], Sequence[str], None]]]] = [
            ("push_branch", "push_branch", lambda: asyncio.run(adapter.push_branch(branch))),
            ("push_branch", "push_branch with a lease", lambda: asyncio.run(adapter.push_branch(branch, "c0ffee"))),
            ("delete_branch", "delete_branch", lambda: asyncio.run(adapter.delete_branch(branch))),
        ]
        for operation, label, call in guards:
            try:
                call()
            except SEGitHostReservedError as error:
                self._require(
                    kind, error.operation == operation, f"the refusal of {label!r} names {error.operation!r}."
                )
            else:
                self._fail(
                    kind,
                    f"the operation {label!r} did not refuse the branch {branch!r} for {adapter.caller.value}.",
                )

    def check_marked_apart(self, adapter: GitHostAdapter) -> None:
        """Check that the reserved and the agent operations share nothing and together give every operation."""
        kind = type(adapter)
        reserved = adapter.reserved_operations()
        agent = adapter.agent_operations()
        shared = sorted(set(reserved) & set(agent))
        self._require(kind, not shared, f"the operations {shared} are both reserved and open to agents.")
        self._require(
            kind,
            sorted([*reserved, *agent]) == sorted(GitHostAdapter.OPERATIONS),
            "the reserved and the agent operations do not give every operation.",
        )

    def check_idempotent_pull_request(self, adapter: GitHostAdapter) -> None:
        """Check that a second pull request for the same branch is the first one."""
        if GitHostCapability.PULL_REQUESTS not in adapter.CAPABILITIES:
            return
        first = asyncio.run(adapter.open_pull_request("feature", "main", "title", "body"))
        second = asyncio.run(adapter.open_pull_request("feature", "main", "title", "body"))
        self._require(
            type(adapter),
            not isinstance(first, Degradation)
            and not isinstance(second, Degradation)
            and first.number == second.number,
            "a second open_pull_request for the same branch gave another pull request.",
        )
