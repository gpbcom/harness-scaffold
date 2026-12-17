from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.enums import GitAccountKind, PullRequestState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest


class BitbucketPullRequests:
    """The pull requests of a Bitbucket Cloud repository.

    Attributes:
        STATES (ClassVar[Dict[PullRequestState, str]]): The state of the host that each state asks for.
        api (BitbucketApi): The client of the Bitbucket Cloud API.
        logger (Logger): Logger of the class.
    """

    STATES: ClassVar[Dict[PullRequestState, str]] = {
        PullRequestState.OPEN: "OPEN",
        PullRequestState.MERGED: "MERGED",
        PullRequestState.CLOSED: "DECLINED",
    }

    def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None:
        """Store the client.

        Args:
            api (BitbucketApi): The client of the Bitbucket Cloud API.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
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

    def _state(self, raw: str) -> PullRequestState:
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
        """Map the user of a participant, by the rule of ``BitbucketAccounts.me``.

        Args:
            user (JsonValue): The ``user`` object of the participant.

        Returns:
            GitAccount: The account, a person when the type is ``user``, else an automation.
        """
        kind = GitAccountKind.PERSON if self._child(user, "type") == "user" else GitAccountKind.AUTOMATION
        display_name = self._child(user, "display_name")
        account = GitAccount(
            login=self._text(self._child(user, "nickname")),
            display_name=display_name if isinstance(display_name, str) else None,
            kind=kind,
        )
        self.logger.debug("Mapped the account %s as %s.", account.login, kind.value)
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

    def _pull(self, raw: JsonValue) -> PullRequest:
        """Map a pull request of the host, written once for every read.

        Args:
            raw (JsonValue): The pull request of the host.

        Returns:
            PullRequest: The pull request, with its approvals and no labels.
        """
        draft = self._child(raw, "draft")
        pull = PullRequest.model_validate(
            {
                "number": self._child(raw, "id"),
                "address": self._child(self._child(self._child(raw, "links"), "html"), "href"),
                "head": self._child(self._child(self._child(raw, "source"), "branch"), "name"),
                "base": self._child(self._child(self._child(raw, "destination"), "branch"), "name"),
                "state": self._state(self._text(self._child(raw, "state"))),
                "draft": draft is True,
                "labels": [],
                "approvals": self._approvals(raw),
            }
        )
        self.logger.debug("Mapped pull request %d.", pull.number)
        return pull

    def _pulls(self, operation: str, query: Dict[str, str]) -> List[PullRequest]:
        """List the pull requests that a query selects.

        Args:
            operation (str): The operation that asks.
            query (Dict[str, str]): The query of the host.

        Returns:
            List[PullRequest]: The pull requests, in the host's order.
        """
        path = self.api.repository_path(operation, "pullrequests")
        found = [self._pull(raw) for raw in self.api.pages(operation, path, query)]
        self.logger.debug("Listed %d pull requests for %s.", len(found), operation)
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def find_open(self, branch: str) -> Optional[PullRequest]:
        """Find the open pull request of a branch.

        Args:
            branch (str): The branch the changes come from.

        Returns:
            Optional[PullRequest]: The first open pull request of the branch, ``None`` when there is none.
        """
        query = {"q": f'source.branch.name="{branch}" AND state="OPEN"'}
        found = self._pulls("find_pull_request", query)
        self.logger.debug("Found %d open pull requests of %s.", len(found), branch)
        return found[0] if found else None

    def open_once(self, branch: str, base: str, title: str, body: str, draft: bool = False) -> PullRequest:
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
        existing = self.find_open(branch)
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
        created = self._pull(self.api.request("open_pull_request", "POST", path, body=payload))
        self.logger.info("Opened pull request %d for %s.", created.number, branch)
        return created

    def read(self, number: int) -> PullRequest:
        """Read one pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            PullRequest: The pull request.
        """
        path = self.api.repository_path("get_pull_request", f"pullrequests/{number}")
        pull = self._pull(self.api.request("get_pull_request", "GET", path))
        self.logger.debug("Read pull request %d.", number)
        return pull

    def in_state(self, state: PullRequestState) -> List[PullRequest]:
        """List the pull requests in a state.

        Args:
            state (PullRequestState): The state to list.

        Returns:
            List[PullRequest]: The pull requests in that state.
        """
        found = self._pulls("list_pull_requests", {"state": self.STATES[state]})
        self.logger.debug("Listed %d pull requests in state %s.", len(found), state.value)
        return found

    def approvals_of(self, number: int) -> List[Approval]:
        """List the approvals of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            List[Approval]: One approval for each participant who approved.
        """
        path = self.api.repository_path("approvals", f"pullrequests/{number}")
        approvals = self._approvals(self.api.request("approvals", "GET", path))
        self.logger.debug("Read %d approvals of pull request %d.", len(approvals), number)
        return approvals

    def merge(self, number: int) -> PullRequest:
        """Merge a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            PullRequest: The pull request, merged.
        """
        path = self.api.repository_path("merge_pull_request", f"pullrequests/{number}/merge")
        merged = self._pull(self.api.request("merge_pull_request", "POST", path))
        self.logger.info("Merged pull request %d.", number)
        return merged
