from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft


class DataModelAgent(ABC):
    """An agent that drafts the data model from the confirmed personas and entities.

    Attributes:
        logger (Logger): The logger of the agent.

    Notes:
        - **Its draft stays a proposal until the person approves each entity** (BR-F11-03).
        - It is started through the AI coding tool adapter (REQ-T06-02).
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the agent.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft:
        """Draft the entities from the personas, entities, use cases and business rules of the record.

        Args:
            record (InterviewRecord): The record, whose personas and entities are confirmed.
            given (Optional[DataModelDraft]): The person's own model, which the agent only checks and whose gaps it
                lists in each entity's questions.

        Returns:
            DataModelDraft: The drafted entities.

        Raises:
            SEDataModelAgentFailed: If the AI tool call fails.
        """
