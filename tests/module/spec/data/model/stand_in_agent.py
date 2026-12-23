from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import Callable, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.module.spec.data.model.agent.agent import DataModelAgent
from hscaffold.module.spec.data.model.exception import SEDataModelAgentFailed


class StandInAgent(DataModelAgent):
    """A data model agent that gives a set draft, or fails, and counts its calls.

    Attributes:
        drafts (List[DataModelDraft]): What each call gives, the last one again when the calls outnumber them.
        failure (Optional[SEDataModelAgentFailed]): What every call raises, ``None`` for none.
        observe (Optional[Callable[[], List[str]]]): Read at each call, to see the project as the agent is asked.
        calls (int): How many times the agent was called.
        givens (List[Optional[DataModelDraft]]): The ``given`` draft of each call.
        seen (List[List[str]]): What ``observe`` returned at each call.
    """

    def __init__(
        self,
        drafts: Sequence[DataModelDraft] = (),
        failure: Optional[SEDataModelAgentFailed] = None,
        observe: Optional[Callable[[], List[str]]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent.

        Args:
            drafts (Sequence[DataModelDraft]): What each call gives.
            failure (Optional[SEDataModelAgentFailed]): What every call raises, ``None`` for none.
            observe (Optional[Callable[[], List[str]]]): Read at each call, ``None`` for nothing.
            logger (Optional[Logger]): Logger to use.
        """
        super().__init__(logger)
        self.drafts = list(drafts)
        self.failure = failure
        self.observe = observe
        self.calls = 0
        self.givens: List[Optional[DataModelDraft]] = []
        self.seen: List[List[str]] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft:
        """Give the next set draft, or fail.

        Args:
            record (InterviewRecord): The record, not read.
            given (Optional[DataModelDraft]): The draft to redo, kept in ``givens``.

        Returns:
            DataModelDraft: The draft of this call.

        Raises:
            SEDataModelAgentFailed: When a failure was set.
        """
        self.calls += 1
        self.givens.append(given)
        if self.observe is not None:
            self.seen.append(self.observe())
        if self.failure is not None:
            raise self.failure
        return self.drafts[min(self.calls, len(self.drafts)) - 1]
