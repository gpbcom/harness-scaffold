from __future__ import annotations

# Standard library imports
import time
from functools import partial
from logging import Logger, getLogger
from typing import Callable, ClassVar, Dict, List, Mapping, Optional, TypeVar, Union

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import FiledIssueKind
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolRateLimitedError,
    SEProjectToolUnauthorizedError,
    SEProjectToolUnreachableError,
)
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.filing.enums import SinkKind
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.module.qa.bug.exception import SEBugSinkRefused, SEBugToolUnauthorized, SEBugToolUnreachable
from hscaffold.module.qa.bug.sink.sink import BugSink

ResultT = TypeVar("ResultT")


class ToolBugSink(BugSink):
    """The sink that files through the project-management adapter (REQ-T04-01, I-T04-01).

    Attributes:
        KIND (ClassVar[SinkKind]): ``SinkKind.TOOL``.
        KINDS (ClassVar[Dict[FindingKind, FiledIssueKind]]): The kind of issue of each kind of finding filed.
        RETRIES (ClassVar[int]): The attempts in all.
        DELAY_S (ClassVar[float]): The default delay between attempts, multiplied by the attempt number.
        CREDENTIALS_ACTION (ClassVar[str]): What to do when the credential is refused.
        adapter (ProjectToolAdapter): The adapter.
        delay_s (float): The delay between attempts, in seconds.
        logger (Logger): The logger of the sink.

    Notes:
        - **Attachments are never sent**, as the interface has no upload.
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

    def _unauthorized(self, error: SEProjectToolUnauthorizedError) -> SEBugToolUnauthorized:
        """Build the refusal for a missing or insufficient credential.

        Args:
            error (SEProjectToolUnauthorizedError): The error of the tool.

        Returns:
            SEBugToolUnauthorized: The refusal, to raise from the error.
        """
        return SEBugToolUnauthorized(
            f"The credential of {self.adapter.ID} is missing or cannot create items.",
            self.CREDENTIALS_ACTION.format(adapter=self.adapter.ID),
        )

    def _retried(self, call: Callable[[], ResultT], subject: str) -> ResultT:
        """Call the tool, retrying with a growing delay while it is unreachable or rate limited.

        Args:
            call (Callable[[], ResultT]): The call to the adapter.
            subject (str): The fingerprint or the tool id the call is about, for the log.

        Returns:
            ResultT: What the call returned.

        Raises:
            SEBugToolUnauthorized: If the tool refuses the credential.
            SEBugToolUnreachable: If the tool failed every attempt.
        """
        last: Union[SEProjectToolUnreachableError, SEProjectToolRateLimitedError, None] = None
        for attempt in range(1, self.RETRIES + 1):
            try:
                return call()
            except SEProjectToolUnauthorizedError as error:
                self.logger.error("The credential of %s is refused for %s.", self.adapter.ID, subject)
                raise self._unauthorized(error) from error
            except (SEProjectToolUnreachableError, SEProjectToolRateLimitedError) as error:
                last = error
                self.logger.warning(
                    "%s failed attempt %d of %d for %s.", self.adapter.ID, attempt, self.RETRIES, subject
                )
                if attempt < self.RETRIES:
                    time.sleep(self.delay_s * attempt)
        self.logger.error("%s stayed unreachable for %s.", self.adapter.ID, subject)
        raise SEBugToolUnreachable(
            f"{self.adapter.ID} stayed unreachable after {self.RETRIES} attempts.",
            "Check the network and the tool, then run the command again.",
        ) from last

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self) -> str:
        """Give the name the report shows.

        Returns:
            str: The display name of the adapter.
        """
        return self.adapter.DISPLAY_NAME

    def check(self) -> None:
        """Check the credential of the adapter.

        Raises:
            SEBugToolUnauthorized: If the tool refuses the credential.
        """
        try:
            result = self.adapter.check_access()
        except SEProjectToolUnauthorizedError as error:
            self.logger.error("The credential of %s is refused on the check.", self.adapter.ID)
            raise self._unauthorized(error) from error
        if isinstance(result, Degradation):
            self.logger.warning("%s cannot check its access, so it is accepted.", self.adapter.ID)
            return
        self.logger.debug("The access of %s is checked.", self.adapter.ID)

    def closed(self, remote: str) -> bool:
        """Tell whether the team closed an item, retrying while the tool is unreachable or rate limited.

        Args:
            remote (str): The tool id of the item.

        Returns:
            bool: ``True`` when the item is closed, ``False`` for a degradation.

        Raises:
            SEBugToolUnauthorized: If the tool refuses the credential.
            SEBugToolUnreachable: If the tool failed every attempt.
        """
        item = self._retried(partial(self.adapter.read_item, remote), remote)
        if isinstance(item, Degradation):
            self.logger.warning("%s cannot read an item, so it is taken as open.", self.adapter.ID)
            return False
        self.logger.debug("Read an item of %s, closed: %s.", self.adapter.ID, item.closed)
        return item.closed

    def file(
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
        issue = self._retried(
            partial(self.adapter.file_issue, title, body, labels, report.fingerprint, kind), report.fingerprint
        )
        if isinstance(issue, Degradation):
            self.logger.warning("%s cannot file %s, so it is not filed.", self.adapter.ID, report.fingerprint)
            return None
        self.logger.info("Filed %s through %s.", report.fingerprint, self.adapter.ID)
        return issue.tool_id
