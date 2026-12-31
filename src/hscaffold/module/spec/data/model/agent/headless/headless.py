from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.call.guard.coroutine.guard import AsyncCallGuard
from hscaffold.engine.orchestrator.routing.exception import SERoutingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.call.factory.factory import OneShotAgentFactory
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentKindError, SEAgentRunError
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEScratchError
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.module.spec.data.model.agent.agent import DataModelAgent
from hscaffold.module.spec.data.model.exception import SEDataModelAgentFailed


class HeadlessDataModelAgent(DataModelAgent):
    """The data model agent that asks a data-modeller for each draft through the one-off call.

    Attributes:
        TASK_ID (ClassVar[str]): The task id of a call.
        KIND (ClassVar[AgentKind]): The kind of agent asked.
        ACTION (ClassVar[str]): The action of the error of a failed call.
        FIRST_TOPICS (ClassVar[List[str]]): The topics of the personas and the entities, listed first.
        INTRODUCTION (ClassVar[str]): The sentence that opens the brief.
        DRAFT_ASK (ClassVar[str]): What the agent does when there is no model of the person.
        CHECK_ASK (ClassVar[str]): What the agent does with the model of the person.
        LIMITS (ClassVar[str]): What the agent never does.
        SHAPE (ClassVar[str]): The shape of the answer.
        root (Path): The project root.
        config (HarnessConfig): The validated ``harness.yaml``.
        routing (AgentRouting): The routing of the call.
        journal (Optional[CallJournal]): The journal of the call, ``None`` for the call's own.
        logger (Logger): The logger of the class.

    Notes:
        - The agent gets no tool and works in an empty throwaway folder that the call makes (REQ-T06-23).
        - **Neither the brief, the record text nor the answer is ever logged.**
    """

    TASK_ID: ClassVar[str] = "data-model"
    KIND: ClassVar[AgentKind] = AgentKind.DATA_MODELLER
    ACTION: ClassVar[str] = "Check the AI coding tool, then draft again."
    FIRST_TOPICS: ClassVar[List[str]] = ["FT-06", "FT-11"]
    INTRODUCTION: ClassVar[str] = "You work on the data model of a project, from the answers the person gave below."
    DRAFT_ASK: ClassVar[str] = (
        "Draft the data model: for each entity, give its fields with their types, its relations, its states, "
        "its invariants and your open questions."
    )
    CHECK_ASK: ClassVar[str] = (
        "Only check the model of the person below, keep its entities, fields with their types, relations, states "
        "and invariants as they are, and list the gaps as questions of each entity."
    )
    LIMITS: ClassVar[str] = (
        "Never add or change a persona or an entity of the answers. "
        "Name a new entity only as a proposal, with known set to false."
    )
    SHAPE: ClassVar[str] = (
        "Answer with one JSON object and nothing else, shaped as "
        '{"entities": [{"name": str, "fields": [{"name": str, "type": str, "required": bool, "rule": str or null}], '
        '"relations": [{"target": str, "description": str or null}], "states": [str], "invariants": [str], '
        '"questions": [str], "known": bool}]}.'
    )

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        routing: Optional[AgentRouting] = None,
        journal: Optional[CallJournal] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the agent.

        Args:
            root (Path): The project root.
            config (HarnessConfig): The validated ``harness.yaml``.
            routing (Optional[AgentRouting]): The routing, built from the configuration when ``None``.
            journal (Optional[CallJournal]): The journal of the call, or ``None`` for the call's own.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.root = root
        self.config = config
        self.routing = routing if routing else AgentRouting(config)
        self.journal = journal
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _answers(self, record: InterviewRecord) -> List[str]:
        """List the answered answers of the personas, the entities and the other functional topics.

        Args:
            record (InterviewRecord): The record.

        Returns:
            List[str]: A heading per topic with answers, then one line per answer.
        """
        topics = [item for item in record.topics if item.id in self.FIRST_TOPICS]
        topics.sort(key=lambda item: self.FIRST_TOPICS.index(item.id))
        topics += [
            item for item in record.topics if item.id not in self.FIRST_TOPICS and item.part == InterviewPart.FUNCTIONAL
        ]
        lines: List[str] = []
        for topic in topics:
            answers = [
                f"- {answer.question} {answer.answer}"
                for answer in topic.answers
                if answer.state == AnswerState.ANSWERED and answer.answer
            ]
            if answers:
                lines.extend([f"## {topic.id} {topic.title}", *answers])
        self.logger.debug("Listed %d lines of answers.", len(lines))
        return lines

    async def _ask(self, prompt: str) -> DataModelDraft:
        """Make the one-off call of the data-modeller.

        Args:
            prompt (str): The brief.

        Returns:
            DataModelDraft: The validated answer.

        Raises:
            SEDataModelAgentFailed: If the call ends with no answer.
        """
        call = OneShotAgentFactory(
            self.KIND,
            self.TASK_ID,
            prompt,
            DataModelDraft,
            self.config,
            self.root,
            folder=None,
            routing=self.routing,
            journal=self.journal,
        ).create()
        self.logger.debug("Asking the data-modeller.")
        await call.execute()
        if call.answer is None:
            self.logger.error("The call of the data model ended with no answer.")
            raise SEDataModelAgentFailed("The agent gave no answer.", self.ACTION)
        self.logger.info("Read a draft of %d entities.", len(call.answer.entities))
        return call.answer

    ############################
    # Publicly Exposed Methods #
    ############################

    def brief(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> str:
        """Build the brief of the agent.

        Args:
            record (InterviewRecord): The record.
            given (Optional[DataModelDraft]): The model of the person, which the agent only checks.

        Returns:
            str: The brief.
        """
        ask = self.DRAFT_ASK if given is None else self.CHECK_ASK
        parts = [self.INTRODUCTION, ask, self.LIMITS, self.SHAPE, "Answers:", *self._answers(record)]
        if given is not None:
            parts.extend(["Model of the person:", given.model_dump_json()])
        self.logger.debug("Built the brief of the data model.")
        return "\n".join(parts) + "\n"

    async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft:
        """Ask a data-modeller for one draft.

        Args:
            record (InterviewRecord): The record.
            given (Optional[DataModelDraft]): The model of the person, which the agent only checks.

        Returns:
            DataModelDraft: The drafted entities.

        Raises:
            SEDataModelAgentFailed: If the call fails or gives no valid answer.
        """
        guard = AsyncCallGuard(
            SEDataModelAgentFailed,
            action=self.ACTION,
            mapped=(SEAgentRunError, SEAgentKindError, SERoutingError, SEScratchError),
        )
        self.logger.debug("Guarding the call of the data model.")
        return await guard(self._ask)(self.brief(record, given))
