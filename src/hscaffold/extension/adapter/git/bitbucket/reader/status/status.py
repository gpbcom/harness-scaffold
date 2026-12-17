from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.model.extension.adapter.git.enums import CheckState
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError
from hscaffold.model.extension.adapter.git.run.check.run import CheckRun


class BitbucketStatuses:
    """Read the latest build status of a branch, a commit or a pull request from Bitbucket Cloud.

    Attributes:
        STATES (ClassVar[Dict[str, CheckState]]): The check state of each Bitbucket build state.
        api (BitbucketApi): The client of the Bitbucket Cloud API.
        logger (Logger): Logger of the class.
    """

    STATES: ClassVar[Dict[str, CheckState]] = {
        "SUCCESSFUL": CheckState.SUCCESS,
        "FAILED": CheckState.FAILURE,
        "STOPPED": CheckState.FAILURE,
        "INPROGRESS": CheckState.PENDING,
    }

    def __init__(self, api: BitbucketApi, logger: Optional[Logger] = None) -> None:
        """Create one reader.

        Args:
            api (BitbucketApi): The client of the Bitbucket Cloud API.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.api = api
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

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

    def _state(self, raw: JsonValue) -> CheckState:
        """Map a Bitbucket build state to a check state.

        Args:
            raw (JsonValue): The ``state`` of one status.

        Returns:
            CheckState: The check state, ``PENDING`` when the state is unknown.
        """
        if isinstance(raw, str) and raw in self.STATES:
            return self.STATES[raw]
        self.logger.warning("Unknown Bitbucket build state %r, taken as pending.", raw)
        return CheckState.PENDING

    def _text(self, status: Dict[str, JsonValue], field: str) -> str:
        """Read one text field of a status, empty when absent.

        Args:
            status (Dict[str, JsonValue]): One status of the host.
            field (str): The field to read.

        Returns:
            str: The field's text, or an empty string.
        """
        return str(status.get(field) or "")

    def _latest(self, operation: str, path: str) -> List[CheckRun]:
        """Read every page of statuses and keep the latest one of each build key.

        Args:
            operation (str): The operation that asks.
            path (str): The path of the statuses.

        Returns:
            List[CheckRun]: One check per build key, sorted by name.
        """
        latest: Dict[str, Dict[str, JsonValue]] = {}
        for item in self.api.pages(operation, path):
            if not isinstance(item, dict):
                continue
            key = self._text(item, "key")
            known = latest.get(key)
            if known is None or self._moment(item) > self._moment(known):
                latest[key] = item
        runs = [
            CheckRun(
                name=self._text(status, "name").strip() or key,
                state=self._state(status.get("state")),
                address=self._text(status, "url") or None,
                run_at=self._when(status),
            )
            for key, status in latest.items()
        ]
        self.logger.debug("Kept %d latest statuses for %s.", len(runs), operation)
        return sorted(runs, key=lambda run: run.name)

    ############################
    # Publicly Exposed Methods #
    ############################

    def of_ref(self, ref: str) -> List[CheckRun]:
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
            branch = self.api.request(operation, "GET", f"{repository}/refs/branches/{ref}")
            target = branch.get("target") if isinstance(branch, dict) else None
            hash_value = target.get("hash") if isinstance(target, dict) else None
            if isinstance(hash_value, str) and hash_value:
                commit = hash_value
        except SEGitHostNotFoundError:
            self.logger.debug("%s is no branch, so it is read as a commit hash.", ref)
        runs = self._latest(operation, f"{repository}/commit/{commit}/statuses")
        self.logger.info("Read %d checks of %s.", len(runs), ref)
        return runs

    def of_pull_request(self, number: int) -> List[CheckRun]:
        """Read the checks of a pull request.

        Args:
            number (int): The number of the pull request.

        Returns:
            List[CheckRun]: The latest check of each build, sorted by name.
        """
        operation = "get_pull_request"
        repository = self.api.repository_path(operation, "")
        runs = self._latest(operation, f"{repository}/pullrequests/{number}/statuses")
        self.logger.info("Read %d checks of pull request %d.", len(runs), number)
        return runs
