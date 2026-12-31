from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from re import fullmatch
from typing import Optional

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError
from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.module.qa.bug.body.body import BugBody
from hscaffold.module.qa.replay.exception import SEReplayItemUnreadable


class ReplayItem:
    """A filed item to replay, read for the fingerprint it carries (UC-F8-06, alternative flow 1).

    Attributes:
        adapter (ProjectToolAdapter): The project-management adapter, only ever read from.
        label_prefix (str): The prefix of the fingerprint label.
        logger (Logger): The logger of the item.

    Notes:
        - **Nothing is written to the tool**: ``read_item`` is the only operation called.
        - **The title and the body of the item are never logged.**
    """

    def __init__(
        self, adapter: ProjectToolAdapter, label_prefix: Optional[str] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the reader of the filed items.

        Args:
            adapter (ProjectToolAdapter): The project-management adapter.
            label_prefix (Optional[str]): The prefix of the fingerprint label, ``BugBody.LABEL_PREFIX`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.adapter = adapter
        self.label_prefix = label_prefix if label_prefix is not None else BugBody.LABEL_PREFIX
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _read(self, reference: str) -> BoardItem:
        """Read one item of the tool.

        Args:
            reference (str): The identifier of the item in the tool.

        Returns:
            BoardItem: The item.

        Raises:
            SEReplayItemUnreadable: If the read fails or is degraded.
        """
        try:
            answer = await self.adapter.read_item(reference)
        except SEProjectToolError as error:
            self.logger.error("The item %s cannot be read: %s.", reference, type(error).__name__)
            raise SEReplayItemUnreadable(
                f"The item {reference} cannot be read ({type(error).__name__}).",
                "Check the reference and the project tool, then run the command again.",
            ) from error
        if isinstance(answer, Degradation):
            self.logger.error("The adapter %s cannot read the item %s.", answer.adapter, reference)
            raise SEReplayItemUnreadable(
                f"The adapter {answer.adapter} cannot read the item {reference}.",
                "Give the fingerprint itself, or configure a project tool.",
            )
        return answer

    ############################
    # Publicly Exposed Methods #
    ############################

    async def fingerprint(self, reference: str) -> str:
        """Read the fingerprint of a filed item, from its label or else from its title.

        Args:
            reference (str): The identifier of the item in the tool.

        Returns:
            str: The fingerprint.

        Raises:
            SEReplayItemUnreadable: If the item cannot be read or carries no fingerprint.
        """
        item = await self._read(reference)
        for label in item.labels:
            rest = label[len(self.label_prefix) :]
            if label.startswith(self.label_prefix) and fullmatch(BugReport.FINGERPRINT_PATTERN, rest):
                self.logger.debug("Took the fingerprint of the item %s from its label.", reference)
                self.logger.info("Found the fingerprint %s of the item %s.", rest, reference)
                return rest
        words = item.title.split(maxsplit=1)
        if words and fullmatch(BugReport.FINGERPRINT_PATTERN, words[0]):
            self.logger.debug("Took the fingerprint of the item %s from its title.", reference)
            self.logger.info("Found the fingerprint %s of the item %s.", words[0], reference)
            return words[0]
        self.logger.error("The item %s carries no fingerprint.", reference)
        raise SEReplayItemUnreadable(
            f"The item {reference} carries no fingerprint.",
            "Give the fingerprint itself, or the item that filed the bug.",
        )
