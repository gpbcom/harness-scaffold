from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.model.module.spec.data.model.enums import StorageGateState
from hscaffold.module.spec.data.model.agent.agent import DataModelAgent
from hscaffold.module.spec.data.model.exception import SEDataModelNotConfirmed
from hscaffold.module.spec.data.model.gate.gate import StorageGate


class DataModelDrafting:
    """Drafts the data model once the personas and the entities are confirmed complete (BR-F11-09).

    Attributes:
        agent (DataModelAgent): The agent that drafts.
        gate (StorageGate): The gate that says when the draft may be made.
        logger (Logger): The logger of the drafting.

    Notes:
        - **The drafting never changes the record, a persona or an entity**: the agent drafts and never decides.
        - A new entity is only a proposal, and comes back with ``known`` set to ``False`` (BR-F11-03).
    """

    def __init__(
        self, agent: DataModelAgent, gate: Optional[StorageGate] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the drafting.

        Args:
            agent (DataModelAgent): The agent that drafts.
            gate (Optional[StorageGate]): The gate, or ``None`` for a new one.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.agent = agent
        self.gate = gate if gate else StorageGate()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def known(self, record: InterviewRecord, name: str) -> bool:
        """Tell whether the answered entities of the record name an entity.

        Args:
            record (InterviewRecord): The record.
            name (str): The entity name.

        Returns:
            bool: ``True`` when ``name`` appears, ignoring case, as whole words in an answered answer of FT-11.
        """
        topic = record.topic(StorageGate.ENTITIES_TOPIC)
        if topic is None:
            self.logger.debug("The record has no topic %s.", StorageGate.ENTITIES_TOPIC)
            return False
        pattern = re.compile(r"(?<!\w)" + re.escape(name.strip()) + r"(?!\w)", re.IGNORECASE)
        for answer in topic.answers:
            if answer.state == AnswerState.ANSWERED and answer.answer and pattern.search(answer.answer):
                return True
        self.logger.debug("The entity %s is not named in the record.", name)
        return False

    async def draft(self, record: InterviewRecord, given: Optional[DataModelDraft] = None) -> DataModelDraft:
        """Draft the data model with one agent call.

        Args:
            record (InterviewRecord): The record, which is never changed.
            given (Optional[DataModelDraft]): The person's own model, which the agent only checks.

        Returns:
            DataModelDraft: The draft, each entity's ``known`` set from the record.

        Raises:
            SEDataModelNotConfirmed: If the personas and the entities are not confirmed complete.
        """
        if self.gate.state(record) != StorageGateState.OPEN:
            missing: List[str] = self.gate.missing(record)
            both = [StorageGate.PERSONAS_TOPIC, StorageGate.ENTITIES_TOPIC]
            named = ", ".join(missing if missing and missing != [StorageGate.CONFIRMATION] else both)
            self.logger.error("The data model cannot be drafted yet: %s.", named)
            raise SEDataModelNotConfirmed(
                f"Cannot draft the data model: {named}.",
                "Answer and confirm the personas and the entities first.",
            )
        drafted = await self.agent.draft(record, given)
        entities = [entity.model_copy(update={"known": self.known(record, entity.name)}) for entity in drafted.entities]
        self.logger.info("Drafted %d entities of the data model.", len(entities))
        return drafted.model_copy(update={"entities": entities})
