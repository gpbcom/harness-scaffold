from __future__ import annotations

# Standard library imports
import hashlib
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import TopicState
from hscaffold.model.module.spec.generation.item.enums import GenerationPageKind
from hscaffold.model.module.spec.generation.item.item import GenerationItem
from hscaffold.model.module.spec.generation.ledger.ledger import GenerationLedger


class GenerationItems:
    """The pages a confirmed record asks for: a decision per answered answer, a question per open topic.

    Attributes:
        logger (Logger): The logger of the items.

    Notes:
        - **No answer's text is ever logged**, only counts.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the items maker.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def digest(self, facts: str) -> str:
        """Give the digest of some facts.

        Args:
            facts (str): The text of the facts.

        Returns:
            str: The SHA-256 of its UTF-8 bytes, in 64 lower-case hexadecimal characters.
        """
        return hashlib.sha256(facts.encode("utf-8")).hexdigest()

    def items(self, record: InterviewRecord) -> List[GenerationItem]:
        """List the pages the record asks for.

        Args:
            record (InterviewRecord): The confirmed record.

        Returns:
            List[GenerationItem]: The decisions, in the order of the record, then the questions, sorted by topic id.
        """
        found: List[GenerationItem] = []
        for topic in record.topics:
            if topic.state != TopicState.ANSWERED:
                continue
            for answer in topic.answers:
                if answer.state != AnswerState.ANSWERED:
                    continue
                found.append(
                    GenerationItem(
                        item_id=answer.id,
                        topic_id=topic.id,
                        kind=GenerationPageKind.DECISION,
                        title=answer.question.rstrip(" ?"),
                        digest=self.digest(answer.model_dump_json(by_alias=True)),
                    )
                )
        decisions = len(found)
        for topic in record.open_topics:
            found.append(
                GenerationItem(
                    item_id=topic.id,
                    topic_id=topic.id,
                    kind=GenerationPageKind.QUESTION,
                    title=topic.title,
                    digest=self.digest(topic.model_dump_json(by_alias=True)),
                )
            )
        self.logger.info("Found %d decisions and %d questions.", decisions, len(found) - decisions)
        return found

    def pending(self, items: Sequence[GenerationItem], ledger: GenerationLedger) -> List[GenerationItem]:
        """List the items whose page is missing or out of date.

        Args:
            items (Sequence[GenerationItem]): The items of the record.
            ledger (GenerationLedger): The pages generated so far.

        Returns:
            List[GenerationItem]: The items with no entry, or whose entry holds another digest, in their order.
        """
        waiting: List[GenerationItem] = []
        for item in items:
            entry = ledger.entry(item.item_id)
            if entry is None or entry.digest != item.digest:
                waiting.append(item)
        self.logger.debug("%d of %d items are pending.", len(waiting), len(items))
        return waiting
