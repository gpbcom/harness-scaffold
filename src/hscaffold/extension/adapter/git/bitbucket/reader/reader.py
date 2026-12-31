from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple
from urllib.parse import quote

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.model.extension.adapter.git.access.access import GitAccess
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.branch.branch import GitBranch
from hscaffold.model.extension.adapter.git.enums import CheckState, GitAccountKind, PullRequestState, ReviewState
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostNotFoundError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
)
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun


class BitbucketReader:
    """Read and write the accounts, branches, pull requests, comments, checks and restrictions of a repository.

    Attributes:
        NEEDED_SCOPES (ClassVar[Tuple[str, ...]]): The scopes the engine needs.
        OPERATION_LIST (ClassVar[str]): The operation named when branches are listed.
        OPERATION_DELETE (ClassVar[str]): The operation named when a branch is deleted.
        PULL_STATES (ClassVar[Dict[PullRequestState, str]]): The state of the host that each state asks for.
        CHECK_STATES (ClassVar[Dict[str, CheckState]]): The check state of each Bitbucket build state.
        KIND_APPROVALS (ClassVar[str]): The kind of restriction that requires approvals.
        KIND_BUILDS (ClassVar[str]): The kind of restriction that requires passing builds.
        KIND_FORCE (ClassVar[str]): The kind of restriction that forbids a force push.
        MATCH_KIND (ClassVar[str]): The way a pattern matches branches.
        OPERATION_COMMENTS (ClassVar[str]): The operation named when comments are read.
        OPERATION_REPLY (ClassVar[str]): The operation named when a comment is answered.
        FORBIDDEN_MARK (ClassVar[str]): What the cause of the client's error says of a status 403.
        api (BitbucketApi): The client of the Bitbucket API.
        logger (Logger): Logger of the class.

    Notes:
        - **The token is never read here, and never appears in an answer.**
        - **An unauthorised answer is left to propagate**, as the adapter turns it into a degradation. Only the
          status 403 of an answer to a comment is raised as a refusal of the host.
        - The long-lived branch guard is the base adapter's (``check_branch``), and is not repeated here.
    """

    NEEDED_SCOPES: ClassVar[Tuple[str, ...]] = ("account", "pullrequest:write", "repository:admin", "repository:write")
    OPERATION_LIST: ClassVar[str] = "list_branches"
    OPERATION_DELETE: ClassVar[str] = "delete_branch"
    PULL_STATES: ClassVar[Dict[PullRequestState, str]] = {
        PullRequestState.OPEN: "OPEN",
        PullRequestState.MERGED: "MERGED",
        PullRequestState.CLOSED: "DECLINED",
    }
    CHECK_STATES: ClassVar[Dict[str, CheckState]] = {
        "SUCCESSFUL": CheckState.SUCCESS,
        "FAILED": CheckState.FAILURE,
        "STOPPED": CheckState.FAILURE,
        "INPROGRESS": CheckState.PENDING,
    }
    KIND_APPROVALS: ClassVar[str] = "require_approvals_to_merge"
    KIND_BUILDS: ClassVar[str] = "require_passing_builds_to_merge"
    KIND_FORCE: ClassVar[str] = "force"
    MATCH_KIND: ClassVar[str] = "glob"
    OPERATION_COMMENTS: ClassVar[str] = "review_comments"
    OPERATION_REPLY: ClassVar[str] = "reply_to_comment"
    FORBIDDEN_MARK: ClassVar[str] = "status 403"

    def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None:
        """Create the reader of one client.

        Args:
            api (BitbucketApi): The client of the Bitbucket API.
            logger (Optional[Logger]): The logger, one of the class when ``None``.
        """
        self.api = api
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, value: JsonValue) -> str:
        """Read a text of an answer.

        Args:
            value (JsonValue): The raw value.

        Returns:
            str: The value when it is a string, else an empty string.
        """
        return value if isinstance(value, str) else ""

    def _child(self, value: JsonValue, key: str) -> JsonValue:
        """Read one key of an object of an answer.

        Args:
            value (JsonValue): The raw object.
            key (str): The key to read.

        Returns:
            JsonValue: The value of the key, ``None`` when the object has none.
        """
        return value.get(key) if isinstance(value, dict) else None

    def _pull_state(self, raw: str) -> PullRequestState:
        """Map the state of the host to a pull request state.

        Args:
            raw (str): The state of the host.

        Returns:
            PullRequestState: ``MERGED`` for ``MERGED``, ``CLOSED`` for ``DECLINED`` and ``SUPERSEDED``, else ``OPEN``.
        """
        match raw:
            case "MERGED":
                return PullRequestState.MERGED
            case "DECLINED" | "SUPERSEDED":
                return PullRequestState.CLOSED
            case _:
                return PullRequestState.OPEN

    def _account(self, user: JsonValue) -> GitAccount:
        """Map a Bitbucket user to an account.

        Args:
            user (JsonValue): The user, as the API answers it.

        Returns:
            GitAccount: The account, a person for the type ``user`` and an automation otherwise.

        Notes:
            - A user with no ``nickname`` is refused by ``GitAccount`` itself.
        """
        kind = GitAccountKind.PERSON if self._child(user, "type") == "user" else GitAccountKind.AUTOMATION
        display_name = self._child(user, "display_name")
        account = GitAccount(
            login=self._text(self._child(user, "nickname")),
            display_name=display_name if isinstance(display_name, str) else None,
            kind=kind,
        )
        self.logger.debug("Mapped a Bitbucket user of kind %s.", kind.value)
        return account

    def _approvals(self, raw: JsonValue) -> List[Approval]:
        """Build the approvals of the approved participants of a pull request.

        Args:
            raw (JsonValue): The pull request of the host.

        Returns:
            List[Approval]: One approval for each participant whose ``approved`` is true.
        """
        participants = self._child(raw, "participants")
        approvals: List[Approval] = []
        for participant in participants if isinstance(participants, list) else []:
            if self._child(participant, "approved") is True:
                approvals.append(
                    Approval.model_validate(
                        {
                            "account": self._account(self._child(participant, "user")),
                            "approved_at": self._child(participant, "participated_on"),
                        }
                    )
                )
        self.logger.debug("Mapped %d approvals.", len(approvals))
        return approvals

    def _review_state(self, raw: JsonValue) -> ReviewState:
        """Read the review state of a pull request from its participants.

        Args:
            raw (JsonValue): The pull request of the host.

        Returns:
            ReviewState: ``CHANGES_REQUESTED`` when any participant asks for changes, else ``APPROVED`` when any
            approved, else ``NONE``.
        """
        participants = self._child(raw, "participants")
        found = participants if isinstance(participants, list) else []
        states = [self._child(participant, "state") for participant in found]
        approved = any(self._child(participant, "approved") is True for participant in found)
        if "changes_requested" in states:
            review = ReviewState.CHANGES_REQUESTED
        elif approved or "approved" in states:
            review = ReviewState.APPROVED
        else:
            review = ReviewState.NONE
        self.logger.debug("Mapped the review state %s.", review.value)
        return review

    def _pull(self, raw: JsonValue) -> PullRequest:
        """Map a pull request of the host, written once for every read.

        Args:
            raw (JsonValue): The pull request of the host.

        Returns:
            PullRequest: The pull request, with its approvals and no labels.
        """
        draft = self._child(raw, "draft")
        commit = self._child(self._child(self._child(raw, "source"), "commit"), "hash")
        pull = PullRequest.model_validate(
            {
                "number": self._child(raw, "id"),
                "address": self._child(self._child(self._child(raw, "links"), "html"), "href"),
                "head": self._child(self._child(self._child(raw, "source"), "branch"), "name"),
                "base": self._child(self._child(self._child(raw, "destination"), "branch"), "name"),
                "state": self._pull_state(self._text(self._child(raw, "state"))),
                "draft": draft is True,
                "labels": [],
                "approvals": self._approvals(raw),
                "head_commit": commit if isinstance(commit, str) and commit else None,
                "review_state": self._review_state(raw),
                "mergeable": None,
            }
        )
        self.logger.debug("Mapped pull request %d.", pull.number)
        return pull

    def _root(self, identifier: str, parents: Dict[str, str]) -> str:
        """Find the root of the parent chain of a comment.

        Args:
            identifier (str): The id of the comment.
            parents (Dict[str, str]): The parent id of each comment read that has one.

        Returns:
            str: The id of the last parent of the chain, the comment's own when it has none.
        """
        current = identifier
        seen = {current}
        while current in parents and parents[current] not in seen:
            current = parents[current]
            seen.add(current)
        self.logger.debug("Walked %d parents of a comment.", len(seen) - 1)
        return current

    def _comment(self, raw: JsonValue, thread: str) -> ReviewComment:
        """Map a comment of the host.

        Args:
            raw (JsonValue): The comment of the host.
            thread (str): The id of the thread of the comment.

        Returns:
            ReviewComment: The comment.

        Notes:
            - **The body is untrusted text, and is never logged.**
        """
        inline = self._child(raw, "inline")
        created = self._child(raw, "created_on")
        updated = self._child(raw, "updated_on")
        edited = updated is not None and updated != created
        new_line, old_line = self._child(inline, "to"), self._child(inline, "from")
        line = new_line if isinstance(new_line, int) else old_line
        comment = ReviewComment.model_validate(
            {
                "id": self._child(raw, "id"),
                "author": self._account(self._child(raw, "user")).login,
                "body": self._text(self._child(self._child(raw, "content"), "raw")),
                "path": self._child(inline, "path"),
                "line": line if isinstance(line, int) else None,
                "thread": thread,
                "posted_at": created,
                "edited": edited,
                "changed_at": updated if edited else None,
            }
        )
        self.logger.debug("Mapped the comment %s.", comment.id)
        return comment

    def _when(self, status: Dict[str, JsonValue]) -> Optional[datetime]:
        """Read the time of one status.

        Args:
            status (Dict[str, JsonValue]): One status of the host.

        Returns:
            Optional[datetime]: The ``updated_on`` of the status as an aware time, ``None`` when absent or unreadable.
        """
        updated = status.get("updated_on")
        if not isinstance(updated, str):
            return None
        try:
            moment = datetime.fromisoformat(updated)
        except ValueError:
            self.logger.warning("Ignored an unreadable status time.")
            return None
        return moment if moment.tzinfo else moment.replace(tzinfo=UTC)

    def _moment(self, status: Dict[str, JsonValue]) -> datetime:
        """Read the time of one status for comparing, the earliest possible when it has none.

        Args:
            status (Dict[str, JsonValue]): One status of the host.

        Returns:
            datetime: The time of the status.
        """
        return self._when(status) or datetime.min.replace(tzinfo=UTC)

    def _check_state(self, raw: JsonValue) -> CheckState:
        """Map a Bitbucket build state to a check state.

        Args:
            raw (JsonValue): The ``state`` of one status.

        Returns:
            CheckState: The check state, ``PENDING`` when the state is unknown.
        """
        if isinstance(raw, str) and raw in self.CHECK_STATES:
            return self.CHECK_STATES[raw]
        self.logger.warning("Unknown Bitbucket build state %r, taken as pending.", raw)
        return CheckState.PENDING

    def _field(self, status: Dict[str, JsonValue], field: str) -> str:
        """Read one text field of a status, empty when absent.

        Args:
            status (Dict[str, JsonValue]): One status of the host.
            field (str): The field to read.

        Returns:
            str: The field's text, or an empty string.
        """
        return str(status.get(field) or "")

    async def _pulls(self, operation: str, query: Dict[str, str]) -> List[PullRequest]:
        """List the pull requests that a query selects.

        Args:
            operation (str): The operation that asks.
            query (Dict[str, str]): The query of the host.

        Returns:
            List[PullRequest]: The pull requests, in the host's order.
        """
        path = self.api.repository_path(operation, "pullrequests")
        found = [self._pull(raw) for raw in await self.api.pages(operation, path, query)]
        self.logger.debug("Listed %d pull requests for %s.", len(found), operation)
        return found

    async def _latest(self, operation: str, path: str) -> List[CheckRun]:
        """Read every page of statuses and keep the latest one of each build key.

        Args:
            operation (str): The operation that asks.
            path (str): The path of the statuses.

        Returns:
            List[CheckRun]: One check per build key, sorted by name.
        """
        latest: Dict[str, Dict[str, JsonValue]] = {}
        for item in await self.api.pages(operation, path):
            if not isinstance(item, dict):
                continue
            key = self._field(item, "key")
            known = latest.get(key)
            if known is None or self._moment(item) > self._moment(known):
                latest[key] = item
        runs = [
            CheckRun(
                name=self._field(status, "name").strip() or key,
                state=self._check_state(status.get("state")),
                address=self._field(status, "url") or None,
                run_at=self._when(status),
            )
            for key, status in latest.items()
        ]
        self.logger.debug("Kept %d latest statuses for %s.", len(runs), operation)
        return sorted(runs, key=lambda run: run.name)

    async def _restrictions_of(self, operation: str, branch: str) -> List[Dict[str, JsonValue]]:
        """Read the restrictions of one pattern.

        Args:
            operation (str): The operation that reads.
            branch (str): The branch pattern.

        Returns:
            List[Dict[str, JsonValue]]: The restrictions of the pattern, in the host's order.
        """
        values = await self.api.pages(
            operation, self.api.repository_path(operation, "branch-restrictions"), {"pattern": branch}
        )
        found = [value for value in values if isinstance(value, dict)]
        self.logger.debug("Found %d restrictions of %s.", len(found), branch)
        return found

    async def _write_restriction(
        self,
        branch: str,
        kind: str,
        value: Optional[int],
        existing: List[Dict[str, JsonValue]],
    ) -> None:
        """Update the restriction of a kind when it exists, and create it otherwise.

        Args:
            branch (str): The branch pattern.
            kind (str): The kind of restriction.
            value (Optional[int]): The value of the restriction, left out when ``None``.
            existing (List[Dict[str, JsonValue]]): The restrictions the pattern already has.
        """
        operation = "set_branch_protection"
        body: Dict[str, JsonValue] = {"kind": kind, "branch_match_kind": self.MATCH_KIND, "pattern": branch}
        if value is not None:
            body["value"] = value
        identifiers = [item.get("id") for item in existing if item.get("kind") == kind]
        path = self.api.repository_path(operation, "branch-restrictions")
        if identifiers:
            await self.api.request(operation, "PUT", f"{path}/{identifiers[0]}", body=body)
            self.logger.info("Updated the %s restriction of %s.", kind, branch)
        else:
            await self.api.request(operation, "POST", path, body=body)
            self.logger.info("Created the %s restriction of %s.", kind, branch)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def me(self) -> GitAccount:
        """Read the account behind the token.

        Returns:
            GitAccount: The current account.
        """
        account = self._account(await self.api.request("current_account", "GET", "/user"))
        self.logger.info("Read the current Bitbucket account.")
        return account

    async def look_up(self, handle: str) -> Optional[GitAccount]:
        """Look an account up by its handle.

        Args:
            handle (str): The handle of the account.

        Returns:
            Optional[GitAccount]: The account, ``None`` when Bitbucket does not know it.
        """
        try:
            raw = await self.api.request("find_account", "GET", f"/users/{quote(handle, safe='')}")
        except SEGitHostNotFoundError:
            self.logger.debug("No Bitbucket account for the handle asked.")
            return None
        account = self._account(raw)
        self.logger.info("Found a Bitbucket account.")
        return account

    async def access(self) -> GitAccess:
        """Check the account and the scopes of the token.

        Returns:
            GitAccess: The account, the scopes the token holds and the scopes needed.
        """
        raw, scopes = await self.api.user("check_access")
        access = GitAccess(account=self._account(raw), scopes=scopes, needed_scopes=list(self.NEEDED_SCOPES))
        self.logger.info("Checked the Bitbucket access, %d scopes held.", len(scopes))
        return access

    async def branches(self) -> List[GitBranch]:
        """List every branch of the repository.

        Returns:
            List[GitBranch]: Each branch with its last commit.
        """
        path = self.api.repository_path(self.OPERATION_LIST, "refs/branches")
        found: List[GitBranch] = []
        for value in await self.api.pages(self.OPERATION_LIST, path):
            if not isinstance(value, dict):
                self.logger.warning("Skipped a branch that is not an object.")
                continue
            name = value.get("name")
            target = value.get("target")
            commit = target.get("hash") if isinstance(target, dict) else None
            if not isinstance(name, str):
                self.logger.warning("Skipped a branch with no name.")
                continue
            found.append(GitBranch(name=name, commit=commit if isinstance(commit, str) else None))
        self.logger.info("Listed %d branches.", len(found))
        return found

    async def remove_branch(self, name: str) -> None:
        """Delete one branch.

        Args:
            name (str): The name of the branch.
        """
        path = self.api.repository_path(self.OPERATION_DELETE, f"refs/branches/{quote(name, safe='/')}")
        await self.api.request(self.OPERATION_DELETE, "DELETE", path)
        self.logger.info("Deleted the branch %s.", name)

    async def find_open_pull_request(self, branch: str) -> Optional[PullRequest]:
        """Find the open pull request of a branch.

        Args:
            branch (str): The branch the changes come from.

        Returns:
            Optional[PullRequest]: The first open pull request of the branch, ``None`` when there is none.
        """
        query = {"q": f'source.branch.name="{branch}" AND state="OPEN"'}
        found = await self._pulls("find_pull_request", query)
        self.logger.debug("Found %d open pull requests of %s.", len(found), branch)
        return found[0] if found else None

    async def open_pull_request(
        self, branch: str, base: str, title: str, body: str, draft: bool = False
    ) -> PullRequest:
        """Open a pull request, unless the branch has one open.

        Args:
            branch (str): The branch the changes come from.
            base (str): The branch the changes go to.
            title (str): The title of the pull request.
            body (str): The description of the pull request.
            draft (bool): Whether to open it as a draft.

        Returns:
            PullRequest: The open pull request of the branch, the new one when there was none.
        """
        existing = await self.find_open_pull_request(branch)
        if existing is not None:
            self.logger.info("Pull request %d is already open for %s.", existing.number, branch)
            return existing
        path = self.api.repository_path("open_pull_request", "pullrequests")
        payload: JsonValue = {
            "title": title,
            "description": body,
            "source": {"branch": {"name": branch}},
            "destination": {"branch": {"name": base}},
            "draft": draft,
        }
        created = self._pull(await self.api.request("open_pull_request", "POST", path, body=payload))
        self.logger.info("Opened pull request %d for %s.", created.number, branch)
        return created

    async def read_pull_request(self, number: int) -> PullRequest:
        """Read one pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            PullRequest: The pull request.
        """
        path = self.api.repository_path("get_pull_request", f"pullrequests/{number}")
        pull = self._pull(await self.api.request("get_pull_request", "GET", path))
        self.logger.debug("Read pull request %d.", number)
        return pull

    async def pull_requests_in_state(self, state: PullRequestState) -> List[PullRequest]:
        """List the pull requests in a state.

        Args:
            state (PullRequestState): The state to list.

        Returns:
            List[PullRequest]: The pull requests in that state.
        """
        found = await self._pulls("list_pull_requests", {"state": self.PULL_STATES[state]})
        self.logger.debug("Listed %d pull requests in state %s.", len(found), state.value)
        return found

    async def approvals_of(self, number: int) -> List[Approval]:
        """List the approvals of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            List[Approval]: One approval for each participant who approved.
        """
        path = self.api.repository_path("approvals", f"pullrequests/{number}")
        approvals = self._approvals(await self.api.request("approvals", "GET", path))
        self.logger.debug("Read %d approvals of pull request %d.", len(approvals), number)
        return approvals

    async def merge_pull_request(self, number: int) -> PullRequest:
        """Merge a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            PullRequest: The pull request, merged.
        """
        path = self.api.repository_path("merge_pull_request", f"pullrequests/{number}/merge")
        merged = self._pull(await self.api.request("merge_pull_request", "POST", path))
        self.logger.info("Merged pull request %d.", number)
        return merged

    async def checks_of_ref(self, ref: str) -> List[CheckRun]:
        """Read the checks of a branch, or of a commit when the ref is no branch.

        Args:
            ref (str): A branch name or a commit hash.

        Returns:
            List[CheckRun]: The latest check of each build, sorted by name.
        """
        operation = "check_status"
        repository = self.api.repository_path(operation, "")
        commit = ref
        try:
            branch = await self.api.request(operation, "GET", f"{repository}/refs/branches/{ref}")
            target = branch.get("target") if isinstance(branch, dict) else None
            hash_value = target.get("hash") if isinstance(target, dict) else None
            if isinstance(hash_value, str) and hash_value:
                commit = hash_value
        except SEGitHostNotFoundError:
            self.logger.debug("%s is no branch, so it is read as a commit hash.", ref)
        runs = await self._latest(operation, f"{repository}/commit/{commit}/statuses")
        self.logger.info("Read %d checks of %s.", len(runs), ref)
        return runs

    async def checks_of_pull_request(self, number: int) -> List[CheckRun]:
        """Read the checks of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            List[CheckRun]: The latest check of each build, sorted by name.
        """
        operation = "get_pull_request"
        repository = self.api.repository_path(operation, "")
        runs = await self._latest(operation, f"{repository}/pullrequests/{number}/statuses")
        self.logger.info("Read %d checks of pull request %d.", len(runs), number)
        return runs

    async def read_protection(self, branch: str) -> BranchProtection:
        """Read the protection of a branch from its restrictions.

        Args:
            branch (str): The branch pattern.

        Returns:
            BranchProtection: The protection, with the kinds it cannot map as notes.
        """
        approvals = 0
        force_push_allowed = True
        notes: List[str] = []
        for item in await self._restrictions_of("read_branch_protection", branch):
            kind = str(item.get("kind"))
            value = item.get("value")
            if kind == self.KIND_APPROVALS:
                if isinstance(value, int) and not isinstance(value, bool):
                    approvals = max(approvals, value)
            elif kind == self.KIND_FORCE:
                force_push_allowed = False
            else:
                notes.append(kind if value is None else f"{kind}: {value}")
        self.logger.debug("Mapped the restrictions of %s.", branch)
        return BranchProtection(
            branch=branch,
            required_approvals=approvals,
            force_push_allowed=force_push_allowed,
            notes=notes,
        )

    async def write_protection(self, branch: str, rules: BranchProtection) -> None:
        """Write the protection of a branch as restrictions, without creating any twice.

        Args:
            branch (str): The branch pattern.
            rules (BranchProtection): The protection to write.
        """
        existing = await self._restrictions_of("set_branch_protection", branch)
        if rules.required_approvals > 0:
            await self._write_restriction(branch, self.KIND_APPROVALS, rules.required_approvals, existing)
        if rules.required_checks:
            await self._write_restriction(branch, self.KIND_BUILDS, len(rules.required_checks), existing)
        if not rules.force_push_allowed:
            await self._write_restriction(branch, self.KIND_FORCE, None, existing)
        self.logger.info("Wrote the restrictions of %s.", branch)

    async def comments_of(self, number: int) -> List[ReviewComment]:
        """List the comments of a pull request, without the deleted ones.

        Args:
            number (int): The number of the pull request.

        Returns:
            List[ReviewComment]: The comments of every page, in the host's order.
        """
        operation = self.OPERATION_COMMENTS
        path = self.api.repository_path(operation, f"pullrequests/{number}/comments")
        values = [value for value in await self.api.pages(operation, path) if isinstance(value, dict)]
        parents: Dict[str, str] = {}
        for value in values:
            parent = self._child(value.get("parent"), "id")
            if parent is not None:
                parents[str(value.get("id"))] = str(parent)
        comments = [
            self._comment(value, self._root(str(value.get("id")), parents))
            for value in values
            if value.get("deleted") is not True
        ]
        self.logger.info("Read %d comments of pull request %d.", len(comments), number)
        return comments

    async def reply(self, number: int, comment: ReviewComment, body: str) -> ReviewComment:
        """Answer a comment in its thread, which is never resolved.

        Args:
            number (int): The number of the pull request.
            comment (ReviewComment): The comment answered.
            body (str): The text of the answer.

        Returns:
            ReviewComment: The posted comment, in the thread of the comment answered.

        Raises:
            SEGitHostRefusedError: If Bitbucket forbids the answer.
            SEGitHostUnauthorizedError: If the token is missing or refused.
        """
        operation = self.OPERATION_REPLY
        path = self.api.repository_path(operation, f"pullrequests/{number}/comments")
        payload: JsonValue = {"content": {"raw": body}, "parent": {"id": int(comment.id)}}
        try:
            raw = await self.api.request(operation, "POST", path, body=payload)
        except SEGitHostUnauthorizedError as error:
            if self.FORBIDDEN_MARK not in error.cause:
                self.logger.error("Bitbucket refused the token when answering a comment of pull request %d.", number)
                raise
            self.logger.error("Bitbucket forbids answering a comment of pull request %d.", number)
            raise SEGitHostRefusedError(error.adapter_id, operation, error.cause, error.action) from error
        posted = self._comment(raw, comment.thread)
        self.logger.info("Answered a comment of pull request %d.", number)
        return posted
