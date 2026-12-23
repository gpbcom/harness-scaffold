from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import List, Optional

# First-party imports
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.module.spec.data.model.agent.agent import DataModelAgent
from hscaffold.module.spec.data.model.exception import SEDataModelAgentFailed


class StandInDataModelAgent(DataModelAgent):
    """A data model agent that returns a set draft, or fails, and counts its calls.

    Attributes:
        result (DataModelDraft): The draft every call returns.
        fail (bool): True when every call raises ``SEDataModelAgentFailed``.
        calls (int): The number of calls.
        given_seen (List[Optional[DataModelDraft]]): The ``given`` argument of each call.
    """

    def __init__(self, result: DataModelDraft, fail: bool = False, logger: Optional[Logger] = None) -> None:
        super().__init__(logger)
        self.result = result
        self.fail = fail
        self.calls = 0
        self.given_seen: List[Optional[DataModelDraft]] = []

    async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft:
        """Return the set draft, or fail.

        Args:
            record (InterviewRecord): The record, unused.
            given (Optional[DataModelDraft]): The person's own model, kept.

        Returns:
            DataModelDraft: The set draft.

        Raises:
            SEDataModelAgentFailed: If ``fail`` is True.
        """
        self.calls += 1
        self.given_seen.append(given)
        if self.fail:
            raise SEDataModelAgentFailed("The AI tool call failed.", "Run it again.")
        return self.result
