from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.exception import SEInvalidReleaseDefinitionException
from hscaffold.model.module.board.release.definition.row.row import ReleaseRow
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.board.release.definition.step.step import ReleaseSteps
from hscaffold.module.board.release.version.version import ReleaseVersions


class ReleaseDefinitionCheck:
    """Check the rows of the releases page and build their definitions (E-F6-05, UC-F6-10).

    Attributes:
        UNTIL_FIXED (ClassVar[str]): The end of every message.
        NO_TABLE (ClassVar[str]): The page holds no releases table.
        BAD_VERSION (ClassVar[str]): A version is not ``x.y.z``.
        TWICE (ClassVar[str]): A version is used on several rows.
        OUT_OF_ORDER (ClassVar[str]): A version is below the one before it.
        NO_NAME (ClassVar[str]): A name is empty.
        NO_STEP (ClassVar[str]): A step is empty.
        UNKNOWN_ID (ClassVar[str]): A step names an ID the roadmap does not have.
        CLOSEST (ClassVar[str]): The IDs closest to an unknown one.
        MIXED (ClassVar[str]): A step mixes kinds.
        SAME_STEP (ClassVar[str]): Two releases have one step.
        UNDECLARED (ClassVar[str]): An artefact is not declared.
        TAG (ClassVar[str]): An untagged version is at or below the last tag.
        steps (ReleaseSteps): The steps of the roadmap.
        artefacts (Sequence[str]): The names declared in ``release.artefacts``.
        tags (Sequence[str]): The local tag names.
        logger (Logger): The logger of the check.

    Notes:
        - Versions are compared as numbers, never as text.
    """

    UNTIL_FIXED: ClassVar[str] = "The page defines no release until it is fixed."
    NO_TABLE: ClassVar[str] = "The page holds no table with the columns Version, Name, Reached when and Artefacts."
    BAD_VERSION: ClassVar[str] = "Release {version!r}: the version is not x.y.z."
    TWICE: ClassVar[str] = "Release {version}: the version is used twice, on lines {lines}."
    OUT_OF_ORDER: ClassVar[str] = "Release {version}: the version is out of order, after {previous}."
    NO_NAME: ClassVar[str] = "Release {version}: the name is empty."
    NO_STEP: ClassVar[str] = "Release {version}: the step is empty."
    UNKNOWN_ID: ClassVar[str] = "Release {version}: {roadmap_id} is not an ID of the roadmap."
    CLOSEST: ClassVar[str] = "Closest: {ids}."
    MIXED: ClassVar[str] = (
        "Release {version}: the step {step} mixes kinds. Name one phase, one epic or a list of tickets."
    )
    SAME_STEP: ClassVar[str] = "Release {version}: the step {step} is also the step of release {other}."
    UNDECLARED: ClassVar[str] = (
        "Release {version}: the artefact {name} is not declared. Declare it in release.artefacts of harness.yaml."
    )
    TAG: ClassVar[str] = "Release {version}: the version is at or below the last tag {tag}."

    def __init__(
        self,
        steps: ReleaseSteps,
        artefacts: Sequence[str],
        tags: Sequence[str],
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check of a releases page.

        Args:
            steps (ReleaseSteps): The steps of the roadmap.
            artefacts (Sequence[str]): The names declared in ``release.artefacts``.
            tags (Sequence[str]): The local tag names, such as ``v1.0.0``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.steps = steps
        self.artefacts = artefacts
        self.tags = tags
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _triple(self, version: str) -> Optional[Tuple[int, int, int]]:
        """Read a version as numbers.

        Args:
            version (str): The cell of the version.

        Returns:
            Optional[Tuple[int, int, int]]: The numbers, ``None`` when the version is not ``x.y.z``.
        """
        if re.fullmatch(ReleaseVersions.VERSION_PATTERN, version) is None:
            self.logger.debug("The version %r is not written x.y.z.", version)
            return None
        return ReleaseVersions().parse(version)

    def _artefact_names(self, cell: str) -> List[str]:
        """Split the cell of the artefacts.

        Args:
            cell (str): The cell, its names separated by commas.

        Returns:
            List[str]: The stripped names, each once, in the order written.
        """
        return list(dict.fromkeys(name.strip() for name in cell.split(ReleaseSteps.SEPARATOR) if name.strip()))

    def _version_messages(self, rows: Sequence[ReleaseRow]) -> List[Tuple[int, str]]:
        """Check the versions against the shape, each other and the tags.

        Args:
            rows (Sequence[ReleaseRow]): The rows of the page.

        Returns:
            List[Tuple[int, str]]: The line and the text of each refusal.
        """
        triples = [self._triple(row.version) for row in rows]
        last = ReleaseVersions().last_tag(self.tags)
        last_triple = self._triple(last.removeprefix(ReleaseVersions.TAG_PREFIX)) if last else None
        messages: List[Tuple[int, str]] = []
        previous: Optional[Tuple[Tuple[int, int, int], str]] = None
        for row, triple in zip(rows, triples, strict=True):
            if triple is None:
                messages.append((row.line, self.BAD_VERSION.format(version=row.version)))
                continue
            lines = [str(other.line) for other, value in zip(rows, triples, strict=True) if value == triple]
            if len(lines) > 1:
                messages.append((row.line, self.TWICE.format(version=row.version, lines=", ".join(lines))))
            if previous is not None and triple < previous[0]:
                messages.append((row.line, self.OUT_OF_ORDER.format(version=row.version, previous=previous[1])))
            previous = triple, row.version
            tagged = f"{ReleaseVersions.TAG_PREFIX}{row.version}" in self.tags
            if not tagged and last_triple is not None and triple <= last_triple:
                messages.append((row.line, self.TAG.format(version=row.version, tag=last)))
        self.logger.debug("The versions give %d refusals.", len(messages))
        return messages

    def _step_messages(self, row: ReleaseRow) -> List[Tuple[int, str]]:
        """Check the step of one row.

        Args:
            row (ReleaseRow): The row.

        Returns:
            List[Tuple[int, str]]: The line and the text of each refusal.
        """
        ids = self.steps.parse(row.reached_when)
        if not ids:
            self.logger.debug("The step of line %d is empty.", row.line)
            return [(row.line, self.NO_STEP.format(version=row.version))]
        messages: List[Tuple[int, str]] = []
        for roadmap_id in self.steps.unknown(ids):
            text = self.UNKNOWN_ID.format(version=row.version, roadmap_id=roadmap_id)
            closest = self.steps.closest(roadmap_id)
            if closest:
                text = f"{text} {self.CLOSEST.format(ids=', '.join(closest))}"
            messages.append((row.line, text))
        shaped = all(re.fullmatch(ReleaseDefinition.ID_PATTERN, part) for part in ids)
        if shaped and self.steps.kind(ids) is None:
            messages.append((row.line, self.MIXED.format(version=row.version, step=row.reached_when)))
        self.logger.debug("The step of line %d gives %d refusals.", row.line, len(messages))
        return messages

    def _same_step_messages(self, rows: Sequence[ReleaseRow]) -> List[Tuple[int, str]]:
        """Find the rows that share one step.

        Args:
            rows (Sequence[ReleaseRow]): The rows of the page.

        Returns:
            List[Tuple[int, str]]: The line and the text of each refusal.
        """
        parsed = [self.steps.parse(row.reached_when) for row in rows]
        keys = [(self.steps.kind(ids), frozenset(ids)) for ids in parsed]
        messages = [
            (row.line, self.SAME_STEP.format(version=row.version, step=row.reached_when, other=other.version))
            for index, (row, key) in enumerate(zip(rows, keys, strict=True))
            for position, (other, other_key) in enumerate(zip(rows, keys, strict=True))
            if index != position and key[0] is not None and key == other_key
        ]
        self.logger.debug("The shared steps give %d refusals.", len(messages))
        return messages

    def _row_messages(self, row: ReleaseRow) -> List[Tuple[int, str]]:
        """Check the name and the artefacts of one row.

        Args:
            row (ReleaseRow): The row.

        Returns:
            List[Tuple[int, str]]: The line and the text of each refusal.
        """
        messages: List[Tuple[int, str]] = []
        if not row.name:
            messages.append((row.line, self.NO_NAME.format(version=row.version)))
        names = self._artefact_names(row.artefacts)
        if names not in ([ReleaseDefinition.ALL], [ReleaseDefinition.NONE]):
            messages.extend(
                (row.line, self.UNDECLARED.format(version=row.version, name=name))
                for name in names
                if name not in self.artefacts
            )
        self.logger.debug("The name and artefacts of line %d give %d refusals.", row.line, len(messages))
        return messages

    def _messages(self, rows: Sequence[ReleaseRow]) -> List[Tuple[int, str]]:
        """Check every rule on the rows.

        Args:
            rows (Sequence[ReleaseRow]): The rows of the page.

        Returns:
            List[Tuple[int, str]]: The line and the text of each refusal, sorted by line then text.
        """
        messages = self._version_messages(rows) + self._same_step_messages(rows)
        for row in rows:
            messages.extend(self._row_messages(row))
            messages.extend(self._step_messages(row))
        self.logger.debug("%d rows are checked.", len(rows))
        return sorted(messages)

    ############################
    # Publicly Exposed Methods #
    ############################

    def findings(self, page: str, rows: Optional[Sequence[ReleaseRow]]) -> List[SpecFinding]:
        """Name each refused row of the releases page.

        Args:
            page (str): The path of the page, relative to the specifications folder.
            rows (Optional[Sequence[ReleaseRow]]): The rows of the table, ``None`` without a table.

        Returns:
            List[SpecFinding]: The findings, sorted by line then message.
        """
        messages = [(1, self.NO_TABLE)] if rows is None else self._messages(rows)
        self.logger.info("The releases page gives %d findings.", len(messages))
        return [
            SpecFinding(page=page, line=line, check=SpecCheckName.RELEASES, message=f"{text} {self.UNTIL_FIXED}")
            for line, text in messages
        ]

    def definitions(self, rows: Sequence[ReleaseRow]) -> List[ReleaseDefinition]:
        """Build the definitions of the rows of a valid page.

        Args:
            rows (Sequence[ReleaseRow]): The rows of the table.

        Returns:
            List[ReleaseDefinition]: The definitions, in page order.

        Raises:
            SEInvalidReleaseDefinitionException: If a row is refused.
        """
        refusals = self._messages(rows)
        if refusals:
            self.logger.error("The releases page has %d refusals, no definition is built.", len(refusals))
            raise SEInvalidReleaseDefinitionException(
                f"Invalid releases: {len(refusals)} refusals.",  # noqa: E501
                self.UNTIL_FIXED,
            )
        definitions: List[ReleaseDefinition] = []
        for row in rows:
            step = self.steps.parse(row.reached_when)
            definitions.append(
                ReleaseDefinition.model_validate(
                    {
                        "version": row.version,
                        "name": row.name,
                        "step_kind": self.steps.kind(step),
                        "step": step,
                        "artefacts": self._artefact_names(row.artefacts),
                        "line": row.line,
                    }
                )
            )
        self.logger.info("%d release definitions are built.", len(definitions))
        return definitions
