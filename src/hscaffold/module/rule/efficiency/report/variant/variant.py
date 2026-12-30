from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple, TypeVar

# First-party imports
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.module.rule.efficiency.step.step import StepFigures
from hscaffold.model.module.rule.efficiency.variant.variant import VariantGroup

FigureT = TypeVar("FigureT", int, float)


class VariantComparison:
    """The comparison of the steps of an efficiency report between the values of one shaping input.

    Attributes:
        NOT_KNOWN (ClassVar[str]): What is written for a figure or an input that was not recorded.
        NONE (ClassVar[str]): What is written for a step that has no such input.
        HEADING (ClassVar[str]): The heading of the section.
        HEADER (ClassVar[str]): The header row of the table.
        SEPARATOR (ClassVar[str]): The row under the header.
        EMPTY (ClassVar[str]): The line written when there is nothing to compare.
        logger (Logger): The logger of the class.

    Notes:
        - Steps are compared only when every other input is the same, so one input changes at a time.
        - The time is linear in the number of steps, but for the sorting of the groups.
        - **No report text is logged**, only counts.
    """

    NOT_KNOWN: ClassVar[str] = "not known"
    NONE: ClassVar[str] = "none"
    HEADING: ClassVar[str] = "## Variants"
    HEADER: ClassVar[str] = "| Input | Value | Other inputs | Steps | Time (s) | Tokens | Cost | Rework | Findings |"
    SEPARATOR: ClassVar[str] = "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"
    EMPTY: ClassVar[str] = "No variant to compare: no input changed alone."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the comparison.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _total(self, figures: Sequence[Optional[FigureT]]) -> Optional[FigureT]:
        """Sum the known figures of a group.

        Args:
            figures (Sequence[Optional[FigureT]]): The figure of each step, ``None`` when not known.

        Returns:
            Optional[FigureT]: The sum of the known figures, ``None`` when none is known.

        Notes:
            - Runs for every event: ``groups`` logs the counts.
        """
        known = [figure for figure in figures if figure is not None]
        return sum(known[1:], known[0]) if known else None

    def _group(self, kind: ShapingInputKind, value: str, context: str, members: Sequence[StepFigures]) -> VariantGroup:
        """Build the group of the steps that share a context and a value.

        Args:
            kind (ShapingInputKind): The kind of input compared.
            value (str): The value of the input.
            context (str): The other inputs.
            members (Sequence[StepFigures]): The steps of the group.

        Returns:
            VariantGroup: The group and its summed figures.

        Notes:
            - Runs for every event: ``groups`` logs the counts.
        """
        return VariantGroup.model_validate(
            {
                "kind": kind.value,
                "value": value,
                "context": context,
                "steps": len(members),
                "time-s": self._total([step.time_s for step in members]),
                "tokens": self._total([step.tokens for step in members]),
                "cost": self._total([step.cost for step in members]),
                "rework": self._total([step.rework for step in members]),
                "findings": self._total([step.findings for step in members]),
            }
        )

    def _row(self, group: VariantGroup) -> str:
        """Write the table row of a group.

        Args:
            group (VariantGroup): The group.

        Returns:
            str: The row, an unknown figure written ``NOT_KNOWN``.

        Notes:
            - Runs for every event: ``section`` logs the number of rows.
        """
        figures = (group.time_s, group.tokens, group.cost, group.rework, group.findings)
        cells = [group.kind.value, group.value, group.context, str(group.steps)]
        cells.extend(self.NOT_KNOWN if figure is None else str(figure) for figure in figures)
        return f"| {' | '.join(cells)} |"

    ############################
    # Publicly Exposed Methods #
    ############################

    def value_of(self, step: StepFigures, kind: ShapingInputKind) -> str:
        """Give the value of one shaping input of a step.

        Args:
            step (StepFigures): The step.
            kind (ShapingInputKind): The kind of input.

        Returns:
            str: The sorted keys of its inputs of the kind, ``NONE`` without one, ``NOT_KNOWN`` without a record.

        Notes:
            - Runs for every event: ``groups`` logs the counts.
        """
        if step.shaping is None:
            return self.NOT_KNOWN
        return ", ".join(sorted(entry.key for entry in step.shaping.inputs_of(kind))) or self.NONE

    def context_of(self, step: StepFigures, kind: ShapingInputKind) -> str:
        """Give what shaped a step apart from one kind of input.

        Args:
            step (StepFigures): The step.
            kind (ShapingInputKind): The kind of input left out.

        Returns:
            str: The sorted keys of the other inputs then the company version, ``NONE`` without any, ``NOT_KNOWN``
            without a record.

        Notes:
            - Runs for every event: ``groups`` logs the counts.
        """
        if step.shaping is None:
            return self.NOT_KNOWN
        parts = sorted(entry.key for entry in step.shaping.inputs if entry.kind != kind)
        if step.shaping.company_version is not None:
            parts.append(f"company {step.shaping.company_version}")
        return ", ".join(parts) or self.NONE

    def groups(self, steps: Sequence[StepFigures], kind: ShapingInputKind) -> List[VariantGroup]:
        """Group the steps that differ only by one kind of input.

        Args:
            steps (Sequence[StepFigures]): The recorded steps.
            kind (ShapingInputKind): The kind of input compared.

        Returns:
            List[VariantGroup]: One group per context and value, for the contexts that hold at least two values,
            sorted by context then value.
        """
        members: Dict[Tuple[str, str], List[StepFigures]] = {}
        values: Dict[str, Set[str]] = {}
        for step in steps:
            context = self.context_of(step, kind)
            value = self.value_of(step, kind)
            members.setdefault((context, value), []).append(step)
            values.setdefault(context, set()).add(value)
        compared = [
            self._group(kind, value, context, members[(context, value)])
            for context, value in sorted(members)
            if len(values[context]) > 1
        ]
        single = sum(1 for found in values.values() if len(found) == 1)
        self.logger.debug("Left out %d of %d contexts, which hold a single value.", single, len(values))
        self.logger.info("Compared %d steps in %d groups.", len(steps), len(compared))
        return compared

    def section(self, groups: Sequence[VariantGroup]) -> str:
        """Write the variant section of the efficiency report.

        Args:
            groups (Sequence[VariantGroup]): The compared groups, in the order of the rows.

        Returns:
            str: The Markdown section, ending with a line end.
        """
        if groups:
            lines = [self.HEADING, "", self.HEADER, self.SEPARATOR, *(self._row(group) for group in groups)]
        else:
            self.logger.debug("There is no group, so the section says there is nothing to compare.")
            lines = [self.HEADING, "", self.EMPTY]
        self.logger.info("Wrote the variant section with %d rows.", len(groups))
        return "\n".join(lines) + "\n"
