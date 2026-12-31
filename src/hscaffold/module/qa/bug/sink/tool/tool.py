from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Callable, ClassVar, Coroutine, Dict, List, Mapping, Optional, ParamSpec, TypeVar, Union

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.call.policy.policy import RetryPolicy
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import FiledIssueKind
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRateLimitedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.filing.enums import SinkKind
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.module.qa.bug.exception import SEBugSinkRefused, SEBugToolUnauthorized, SEBugToolUnreachable
from hscaffold.module.qa.bug.sink.sink import BugSink

ParamsT = ParamSpec("ParamsT")
ResultT = TypeVar("ResultT")


class ToolBugSink(BugSink):
    """The sink that files through the project-management adapter (REQ-T04-01, I-T04-01).

    Attributes:
        KIND (ClassVar[SinkKind]): ``SinkKind.TOOL``.
        KINDS (ClassVar[Dict[FindingKind, FiledIssueKind]]): The kind of issue of each kind of finding filed.
        RETRIES (ClassVar[int]): The attempts in all.
        DELAY_S (ClassVar[float]): The default delay before the second attempt, doubled before the third.
        CREDENTIALS_ACTION (ClassVar[str]): What to do when the credential is refused.
        adapter (ProjectToolAdapter): The adapter.
        delay_s (float): The delay between attempts, in seconds.
        logger (Logger): The logger of the sink.

    Notes:
        - **Attachments are never sent**, as the interface has no upload.
        - The retries and the error mapping are those of ``AsyncCallGuard``. A wait the tool asks for replaces the
          delay, never longer than twice ``delay_s``.
        - The doubled wait is the delay times the attempt number only while ``RETRIES`` is 3 or less.
        - Nothing logged holds a title, a body, an attachment or a credential.
    """

    KIND: ClassVar[SinkKind] = SinkKind.TOOL
    KINDS: ClassVar[Dict[FindingKind, FiledIssueKind]] = {
        FindingKind.BUG: FiledIssueKind.BUG,
        FindingKind.USABILITY_ISSUE: FiledIssueKind.USABILITY,
        FindingKind.AMBIGUITY: FiledIssueKind.AMBIGUITY,
    }
    RETRIES: ClassVar[int] = 3
    DELAY_S: ClassVar[float] = 2.0
    CREDENTIALS_ACTION: ClassVar[str] = "Set the credential of {adapter} with hscaffold credentials set."

    def __init__(
        self, adapter: ProjectToolAdapter, delay_s: Optional[float] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the sink.

        Args:
            adapter (ProjectToolAdapter): The adapter to file through.
            delay_s (Optional[float]): The delay between attempts, ``DELAY_S`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.adapter = adapter
        self.delay_s = self.DELAY_S if delay_s is None else delay_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _policy(self) -> RetryPolicy:
        """Give the retry policy of a call to the tool.

        Returns:
            RetryPolicy: ``RETRIES`` attempts, waiting ``delay_s`` and then twice it, on an unreachable or rate
                limited tool only.
        """
        return RetryPolicy(
            attempts=self.RETRIES,
            wait_s=self.delay_s,
            factor=2.0,
            max_wait_s=self.delay_s * (self.RETRIES - 1),
            retried=[SEProjectToolUnreachableError.__name__, SEProjectToolRateLimitedError.__name__],
        )

    def _refused(self) -> AsyncCallGuard:
        """Build the guard of a refused credential, which is never retried.

        Returns:
            AsyncCallGuard: The guard that raises ``SEBugToolUnauthorized`` at once.
        """
        return AsyncCallGuard(
            SEBugToolUnauthorized,
            cause=f"The credential of {self.adapter.ID} is missing or cannot create items.",
            action=self.CREDENTIALS_ACTION.format(adapter=self.adapter.ID),
            mapped=(SEProjectToolUnauthorizedError,),
        )

    def _retried(
        self, function: Callable[ParamsT, Coroutine[None, None, ResultT]]
    ) -> Callable[ParamsT, Coroutine[None, None, ResultT]]:
        """Guard a call that is retried while the tool is unreachable or rate limited.

        Args:
            function (Callable[ParamsT, Coroutine[None, None, ResultT]]): The call to the adapter.

        Returns:
            Callable[ParamsT, Coroutine[None, None, ResultT]]: The call, which raises ``SEBugToolUnauthorized`` for a
                refused credential and ``SEBugToolUnreachable`` once every attempt has failed.
        """
        unreachable = AsyncCallGuard(
            SEBugToolUnreachable,
            policy=self._policy(),
            cause=f"{self.adapter.ID} stayed unreachable after {self.RETRIES} attempts.",
            action="Check the network and the tool, then run the command again.",
            mapped=(SEProjectToolUnreachableError, SEProjectToolRateLimitedError),
        )
        self.logger.debug("Guarding a call to %s.", self.adapter.ID)
        return self._refused()(unreachable(function))

    async def _check_access(self) -> Union[AccessCheck, Degradation]:
        """Ask the adapter to check its access.

        Returns:
            Union[AccessCheck, Degradation]: The check, or the degradation of the adapter.
        """
        return await self.adapter.check_access()

    async def _read_item(self, remote: str) -> Union[BoardItem, Degradation]:
        """Ask the adapter to read one item.

        Args:
            remote (str): The tool id of the item.

        Returns:
            Union[BoardItem, Degradation]: The item, or the degradation of the adapter.
        """
        return await self.adapter.read_item(remote)

    async def _file_issue(
        self, title: str, body: str, labels: List[str], fingerprint: str, kind: FiledIssueKind
    ) -> Union[FiledIssue, Degradation]:
        """Ask the adapter to file one issue.

        Args:
            title (str): The redacted title.
            body (str): The redacted body.
            labels (List[str]): The labels.
            fingerprint (str): The fingerprint of the finding.
            kind (FiledIssueKind): The kind of issue.

        Returns:
            Union[FiledIssue, Degradation]: The issue, or the degradation of the adapter.
        """
        return await self.adapter.file_issue(title, body, labels, fingerprint, kind)

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self) -> str:
        """Give the name the report shows.

        Returns:
            str: The display name of the adapter.
        """
        return self.adapter.DISPLAY_NAME

    async def check(self) -> None:
        """Check the credential of the adapter.

        Raises:
            SEBugToolUnauthorized: If the tool refuses the credential.
        """
        result = await self._refused()(self._check_access)()
        if isinstance(result, Degradation):
            self.logger.warning("%s cannot check its access, so it is accepted.", self.adapter.ID)
            return
        self.logger.debug("The access of %s is checked.", self.adapter.ID)

    async def closed(self, remote: str) -> bool:
        """Tell whether the team closed an item, retrying while the tool is unreachable or rate limited.

        Args:
            remote (str): The tool id of the item.

        Returns:
            bool: ``True`` when the item is closed, ``False`` for a degradation.

        Raises:
            SEBugToolUnauthorized: If the tool refuses the credential.
            SEBugToolUnreachable: If the tool failed every attempt.
        """
        item = await self._retried(self._read_item)(remote)
        if isinstance(item, Degradation):
            self.logger.warning("%s cannot read an item, so it is taken as open.", self.adapter.ID)
            return False
        self.logger.debug("Read an item of %s, closed: %s.", self.adapter.ID, item.closed)
        return item.closed

    async def file(
        self, report: BugReport, title: str, body: str, labels: List[str], attachments: Mapping[str, str]
    ) -> Optional[str]:
        """File one item, retrying while the tool is unreachable or rate limited.

        Args:
            report (BugReport): The report of the finding.
            title (str): The redacted title.
            body (str): The redacted body.
            labels (List[str]): The labels.
            attachments (Mapping[str, str]): The attachments, counted and never sent.

        Returns:
            Optional[str]: The tool id of the issue, or ``None`` for a degradation.

        Raises:
            SEBugSinkRefused: If the kind of finding is never filed on the board.
            SEBugToolUnauthorized: If the tool refuses the credential.
            SEBugToolUnreachable: If the tool failed every attempt.
        """
        kind = self.KINDS.get(report.kind)
        if kind is None:
            self.logger.error("The finding %s is of a kind never filed on the board.", report.fingerprint)
            raise SEBugSinkRefused(
                f"The finding {report.fingerprint} is of a kind never filed on the board.",
                "File only a bug, a usability issue or an ambiguity.",
            )
        self.logger.debug("Not sending %d attachments of %s.", len(attachments), report.fingerprint)
        issue = await self._retried(self._file_issue)(title, body, labels, report.fingerprint, kind)
        if isinstance(issue, Degradation):
            self.logger.warning("%s cannot file %s, so it is not filed.", self.adapter.ID, report.fingerprint)
            return None
        self.logger.info("Filed %s through %s.", report.fingerprint, self.adapter.ID)
        return issue.tool_id
