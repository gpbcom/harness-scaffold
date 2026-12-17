from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.reader.reader import GitLabAccountReader
from hscaffold.model.extension.adapter.git.account.account import GitAccount
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun


class MergeRequestReader:
    """Translate GitLab merge requests and their notes into the engine's pull requests and approvals.

    Attributes:
        STATES (ClassVar[Dict[str, PullRequestState]]): The engine state of each GitLab state.
        QUERIES (ClassVar[Dict[PullRequestState, str]]): The GitLab ``state`` query value of each engine state.
        DRAFT_PREFIX (ClassVar[str]): The title prefix of a draft merge request.
        APPROVED_NOTE (ClassVar[str]): The body of the system note of an approval.
        UNAPPROVED_NOTE (ClassVar[str]): The body of the system note of a withdrawn approval.
        accounts (GitLabAccountReader): The reader of the users.
        logger (Logger): Logger of the class.
    """

    STATES: ClassVar[Dict[str, PullRequestState]] = {
        "opened": PullRequestState.OPEN,
        "merged": PullRequestState.MERGED,
        "closed": PullRequestState.CLOSED,
        "locked": PullRequestState.CLOSED,
    }
    QUERIES: ClassVar[Dict[PullRequestState, str]] = {
        PullRequestState.OPEN: "opened",
        PullRequestState.MERGED: "merged",
        PullRequestState.CLOSED: "closed",
    }
    DRAFT_PREFIX: ClassVar[str] = "Draft: "
    APPROVED_NOTE: ClassVar[str] = "approved this merge request"
    UNAPPROVED_NOTE: ClassVar[str] = "unapproved this merge request"

    def __init__(self, accounts: Optional[GitLabAccountReader] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            accounts (Optional[GitLabAccountReader]): The reader of the users, a new one when ``None``.
            logger (Optional[Logger]): The logger, one of the class when ``None``.
        """
        self.accounts = accounts if accounts else GitLabAccountReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _time_of(self, entry: Tuple[datetime, Dict[str, JsonValue]]) -> datetime:
        """Give the time of a dated note, to sort by.

        Args:
            entry (Tuple[datetime, Dict[str, JsonValue]]): The time and the note.

        Returns:
            datetime: The time.
        """
        return entry[0]

    def _approved_time_of(self, approval: Approval) -> datetime:
        """Give the time of an approval, to sort by.

        Args:
            approval (Approval): The approval.

        Returns:
            datetime: When it was given.
        """
        return approval.approved_at

    def _dated_system_notes(self, notes: List[JsonValue]) -> List[Tuple[datetime, Dict[str, JsonValue]]]:
        """Keep the system notes and date them, in ascending time.

        Args:
            notes (List[JsonValue]): The notes, as the API answers them.

        Returns:
            List[Tuple[datetime, Dict[str, JsonValue]]]: The system notes with their time, oldest first.
        """
        dated: List[Tuple[datetime, Dict[str, JsonValue]]] = []
        for note in notes:
            if not isinstance(note, dict) or note.get("system") is not True:
                self.logger.debug("Skipped a note that is not a system note.")
                continue
            created_at = note.get("created_at")
            if not isinstance(created_at, str):
                self.logger.warning("Skipped a system note with no creation time.")
                continue
            dated.append((datetime.fromisoformat(created_at), note))
        return sorted(dated, key=self._time_of)

    ############################
    # Publicly Exposed Methods #
    ############################

    def to_state(self, value: str) -> PullRequestState:
        """Translate a GitLab merge request state.

        Args:
            value (str): The GitLab state.

        Returns:
            PullRequestState: The engine state, ``CLOSED`` for an unknown value.
        """
        state = self.STATES.get(value)
        if state is None:
            self.logger.warning("Unknown GitLab merge request state %r, taken as closed.", value)
            return PullRequestState.CLOSED
        self.logger.debug("GitLab state %s is %s.", value, state.value)
        return state

    def state_query(self, state: PullRequestState) -> str:
        """Give the GitLab ``state`` query value of an engine state.

        Args:
            state (PullRequestState): The engine state.

        Returns:
            str: The query value.
        """
        return self.QUERIES[state]

    def to_pull_request(
        self, data: Dict[str, JsonValue], checks: List[CheckRun], approvals: List[Approval]
    ) -> PullRequest:
        """Translate one merge request into a pull request.

        Args:
            data (Dict[str, JsonValue]): The merge request, as the API answers it.
            checks (List[CheckRun]): The checks of the merge request.
            approvals (List[Approval]): The approvals of the merge request.

        Returns:
            PullRequest: The pull request, numbered by the project-scoped ``iid``.
        """
        state_value = data["state"]
        state = self.to_state(state_value if isinstance(state_value, str) else "")
        draft = data.get("draft") is True or data.get("work_in_progress") is True
        raw_labels = data.get("labels")
        labels = [label for label in raw_labels if isinstance(label, str)] if isinstance(raw_labels, list) else []
        self.logger.debug("Read merge request %s as a draft: %s.", data["iid"], draft)
        fields: Dict[str, JsonValue] = {
            "number": data["iid"],
            "address": data["web_url"],
            "head": data["source_branch"],
            "base": data["target_branch"],
            "state": state.value,
            "draft": draft,
            "labels": list(labels),
            "checks": [],
            "approvals": [],
        }
        return PullRequest.model_validate(fields).model_copy(update={"checks": checks, "approvals": approvals})

    def to_approvals(self, notes: List[JsonValue]) -> List[Approval]:
        """Replay the system notes of a merge request into the approvals still standing.

        Args:
            notes (List[JsonValue]): The notes, as the API answers them.

        Returns:
            List[Approval]: One approval per author still approving, oldest first.
        """
        standing: Dict[str, Approval] = {}
        for created_at, note in self._dated_system_notes(notes):
            author = note.get("author")
            if not isinstance(author, dict):
                self.logger.debug("Skipped a note with no author.")
                continue
            account: GitAccount = self.accounts.to_account(author)
            body = note.get("body")
            if body == self.APPROVED_NOTE:
                standing[account.login] = Approval(account=account, approved_at=created_at)
            elif body == self.UNAPPROVED_NOTE:
                standing.pop(account.login, None)
        self.logger.debug("Replayed the notes into %d approvals.", len(standing))
        return sorted(standing.values(), key=self._approved_time_of)
