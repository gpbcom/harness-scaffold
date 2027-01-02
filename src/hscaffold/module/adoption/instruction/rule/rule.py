from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.instruction.secret.secret import SecretRemoval


class InstructionRules:
    """Builder of the extracted rules from the instructions read.

    Attributes:
        ID_FORMAT (ClassVar[str]): The format of a rule id.
        removal (SecretRemoval): The remover of secrets.
        logger (Logger): The logger of the builder.

    Notes:
        - **Only counts are logged, never a statement or an enforcer.**
    """

    ID_FORMAT: ClassVar[str] = "AR-{number:02d}"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            logger (Optional[Logger]): The logger of the builder.
        """
        self.removal = SecretRemoval()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _key(self, statement: str) -> str:
        """Normalise a statement to compare it.

        Args:
            statement (str): The statement.

        Returns:
            str: The statement lower-cased, with whitespace collapsed and a final full stop dropped.
        """
        collapsed = " ".join(statement.lower().split())
        self.logger.debug("Normalised a statement of %d characters.", len(collapsed))
        return collapsed[:-1] if collapsed.endswith(".") else collapsed

    def _source(self, instruction: ToolInstruction, statement: str) -> RuleSource:
        """Build the source of one instruction.

        Args:
            instruction (ToolInstruction): The instruction.
            statement (str): Its text, without any secret.

        Returns:
            RuleSource: The source.
        """
        return RuleSource(
            kind=RuleSourceKind.AI_INSTRUCTION,
            path=instruction.path,
            line_start=instruction.line_start,
            line_end=instruction.line_end if instruction.line_end != instruction.line_start else None,
            excerpt=statement[: RuleSource.EXCERPT_LENGTH_MAX].strip(),
            read_by=instruction.read_by,
            tool=instruction.read_by,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def next_number(self, existing: Sequence[ExtractedRule]) -> int:
        """Give the number the next rule takes.

        Args:
            existing (Sequence[ExtractedRule]): The rules already extracted.

        Returns:
            int: 1 plus the highest number among their ids, or 1 when there is none.
        """
        numbers = [int(found.group(1)) for rule in existing if (found := re.search(r"(\d+)$", rule.id))]
        self.logger.debug("Found %d numbered rules.", len(numbers))
        return max(numbers) + 1 if numbers else 1

    def build(self, instructions: Sequence[ToolInstruction], first_number: int) -> List[ExtractedRule]:
        """Build the rules of the instructions of kind ``RULE``.

        Args:
            instructions (Sequence[ToolInstruction]): The instructions read.
            first_number (int): The number of the first rule.

        Returns:
            List[ExtractedRule]: The rules, identical statements merged, in order of first appearance, with no secret
                in a statement or an enforcer.
        """
        statements: Dict[str, str] = {}
        sources: Dict[str, List[RuleSource]] = {}
        enforcers: Dict[str, List[str]] = {}
        for instruction in instructions:
            if instruction.kind != InstructionKind.RULE:
                continue
            statement = self.removal.remove(instruction.text)
            key = self._key(statement)
            source = self._source(instruction, statement)
            statements.setdefault(key, statement)
            known = sources.setdefault(key, [])
            if not any(
                (s.path, s.line_start, s.line_end) == (source.path, source.line_start, source.line_end) for s in known
            ):
                known.append(source)
            merged = enforcers.setdefault(key, [])
            for enforcer in instruction.enforcers:
                name = self.removal.remove(enforcer)
                if name not in merged:
                    merged.append(name)
        rules = [
            ExtractedRule(
                id=self.ID_FORMAT.format(number=first_number + index),
                statement=statements[key],
                origin=ExtractedRuleOrigin.INSTRUCTION,
                status=ExtractedRuleStatus.EXTRACTED,
                sources=sources[key],
                enforcers=enforcers[key],
                enforced=bool(enforcers[key]),
            )
            for index, key in enumerate(statements)
        ]
        self.logger.info("Built %d rules from %d instructions.", len(rules), len(instructions))
        return rules

    def context(self, instructions: Sequence[ToolInstruction]) -> List[RuleSource]:
        """Build the sources of the instructions of kind ``CONTEXT``.

        Args:
            instructions (Sequence[ToolInstruction]): The instructions read.

        Returns:
            List[RuleSource]: One source for each context instruction, in order.
        """
        sources = [
            self._source(instruction, self.removal.remove(instruction.text))
            for instruction in instructions
            if instruction.kind == InstructionKind.CONTEXT
        ]
        self.logger.debug("Built %d context sources.", len(sources))
        return sources
