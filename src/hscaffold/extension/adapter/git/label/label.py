from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError


class ApprovalLabelGuard:
    """Role guard of a Git host adapter that keeps the approval label for a person.

    Attributes:
        OPERATION (ClassVar[str]): The name of the guarded operation, as the refusal reports it.
        adapter (GitHostAdapter): The adapter whose caller is checked.
        label (str): The approval label, stripped.
        logger (Logger): Logger of the guard.

    Notes:
        - **An agent never removes the approval label: only a person does.**
    """

    OPERATION: ClassVar[str] = "remove_approval_label"

    def __init__(self, adapter: GitHostAdapter, label: str, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            adapter (GitHostAdapter): The adapter whose caller is checked.
            label (str): The approval label to keep for a person.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.adapter = adapter
        self.label = label.strip()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_removal(self, label: str) -> None:
        """Refuse an agent the removal of the approval label.

        Args:
            label (str): The label about to be removed.

        Raises:
            SEGitHostReservedError: When the label is the approval label and the caller is an agent.
        """
        if label.strip() == self.label and self.adapter.caller == GitCaller.AGENT:
            self.logger.error("Adapter %s refuses an agent the removal of the label %s.", self.adapter.ID, self.label)
            raise SEGitHostReservedError(
                self.adapter.ID,
                self.OPERATION,
                f"The label {self.label!r} is the approval of a person.",
                "Ask a person to remove it.",
            )
        self.logger.debug("Adapter %s allows the removal of %s.", self.adapter.ID, label.strip())
