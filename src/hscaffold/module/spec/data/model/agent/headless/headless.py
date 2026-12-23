from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentRunError
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus, AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.module.spec.data.model.agent.agent import DataModelAgent
from hscaffold.module.spec.data.model.exception import SEDataModelAgentFailed


class HeadlessDataModelAgent(DataModelAgent):
    """The data model agent that runs one agent per draft through the AI coding tool's headless mode.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time the agent may take, in seconds.
        ENTITIES_KEY (ClassVar[str]): The key of the answer that holds the entities.
        TASK_ID (ClassVar[str]): The task id of a run.
        TIER (ClassVar[AgentTier]): The tier of the agent.
        FIRST_TOPICS (ClassVar[List[str]]): The topics of the personas and the entities, listed first.
        INTRODUCTION (ClassVar[str]): The sentence that opens the brief.
        DRAFT_ASK (ClassVar[str]): What the agent does when there is no model of the person.
        CHECK_ASK (ClassVar[str]): What the agent does with the model of the person.
        LIMITS (ClassVar[str]): What the agent never does.
        SHAPE (ClassVar[str]): The shape of the answer.
        root (Path): The folder the agent works in.
        adapter (AiToolAdapter): The adapter of the tool that runs the agent.
        logger (Logger): The logger of the class.

    Notes:
        - The agent may not read, edit, write or run anything: its request holds no tool (REQ-T06-02).
        - **Neither the brief, the record text nor the output is ever logged.**
    """

    TIMEOUT_S: ClassVar[int] = 600
    ENTITIES_KEY: ClassVar[str] = "entities"
    TASK_ID: ClassVar[str] = "data-model"
    TIER: ClassVar[AgentTier] = AgentTier.MID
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

    def __init__(self, root: Path, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None:
        """Create the agent.

        Args:
            root (Path): The folder the agent works in.
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.root = root
        self.adapter = adapter
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _failed(self, cause: str) -> SEDataModelAgentFailed:
        """Build the exception of a failure.

        Args:
            cause (str): The sentence that says what went wrong, with no record or output text.

        Returns:
            SEDataModelAgentFailed: The exception to raise.
        """
        self.logger.debug("The data model agent failed.")
        return SEDataModelAgentFailed(cause, "Check the AI coding tool, then draft again.")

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

    def _last_object(self, text: str) -> Optional[Dict[str, JsonValue]]:
        """Find the last JSON object of a text that holds the entities.

        Args:
            text (str): The text.

        Returns:
            Optional[Dict[str, JsonValue]]: The object, or ``None``.
        """
        decoder = json.JSONDecoder()
        found: Optional[Dict[str, JsonValue]] = None
        start = text.find("{")
        while start >= 0:
            try:
                value, end = decoder.raw_decode(text, start)
            except json.JSONDecodeError:
                end = start + 1
            else:
                if isinstance(value, dict) and self.ENTITIES_KEY in value:
                    found = value
            start = text.find("{", end)
        self.logger.debug("The output %s the entities.", "holds" if found is not None else "does not hold")
        return found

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

    def read(self, text: str) -> DataModelDraft:
        """Read the draft of the agent's output.

        Args:
            text (str): The output.

        Returns:
            DataModelDraft: The draft of the last JSON object that holds the entities.

        Raises:
            SEDataModelAgentFailed: If there is no such object or it is invalid.
        """
        found = self._last_object(text)
        if found is None:
            self.logger.error("The output of the data model agent holds no entities.")
            raise self._failed("The agent gave no entities.")
        try:
            draft = DataModelDraft.model_validate(found)
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("The draft of the data model agent is invalid: %s.", type(error).__name__)
            raise self._failed(f"The draft is invalid: {type(error).__name__}.") from error
        self.logger.info("Read a draft of %d entities.", len(draft.entities))
        return draft

    async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft:
        """Run one agent and read its draft.

        Args:
            record (InterviewRecord): The record.
            given (Optional[DataModelDraft]): The model of the person, which the agent only checks.

        Returns:
            DataModelDraft: The drafted entities.

        Raises:
            SEDataModelAgentFailed: If the run fails or its output is unreadable.
        """
        request = AgentRequest(
            task_id=self.TASK_ID,
            tier=self.TIER,
            prompt=self.brief(record, given),
            tools=[],
            worktree=str(self.root),
            timeout_s=self.TIMEOUT_S,
        )
        run = AgentRunFactory(self.adapter, request).create()
        try:
            await run.execute()
        except SEAgentRunError as error:
            self.logger.error("The run of the data model failed: %s.", type(error).__name__)
            raise self._failed(f"The run failed with {type(error).__name__}.") from error
        result = run.result
        if result is None or result.status != AgentStatus.DONE:
            self.logger.error("The run of the data model did not end done.")
            raise self._failed("The run did not end done.")
        structured = result.output.result
        if structured is not None and self.ENTITIES_KEY in structured:
            return self.read(json.dumps(structured))
        return self.read(result.output.text)
