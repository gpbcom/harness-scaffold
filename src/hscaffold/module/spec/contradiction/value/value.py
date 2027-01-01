from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from operator import itemgetter
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.module.spec.contradiction.enums import ContradictionValueKind
from hscaffold.model.module.spec.contradiction.value.value import StatementValue
from hscaffold.model.module.spec.contradiction.vocabulary.vocabulary import ContradictionVocabulary


class StatementValues:
    """Read the values of one line and compare the values of two lines.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the vocabulary.
        NUMBER (ClassVar[str]): The pattern of a number, never preceded by a letter, a digit, ``_``, ``-`` or ``.``.
        ENUM (ClassVar[str]): The pattern of a code span holding one kebab-case lower-case token.
        WORD_BEFORE (ClassVar[str]): The pattern that keeps a spelling from starting inside a word.
        WORD_AFTER (ClassVar[str]): The pattern that keeps a spelling from ending inside a word.
        vocabulary (ContradictionVocabulary): The spellings recognised.
        logger (Logger): The logger of the reader.
        unit_keys (Dict[str, str]): The key of each unit spelling.
        limit_keys (Dict[str, str]): The key of each limit spelling.
        modal_keys (Dict[str, str]): The key of each modal spelling.
        limit_pattern (Pattern[str]): The expression of a limit with its number and unit.
        number_pattern (Pattern[str]): The expression of a number with its unit.
        modal_pattern (Pattern[str]): The expression of a modal.
        enum_pattern (Pattern[str]): The expression of an enum code span.

    Notes:
        - The expressions are built once, in the constructor, so a line costs one pass per kind.
        - **A number with no known unit gives nothing.**
        - **The text of a line is never logged.**
    """

    SECTION: ClassVar[str] = "spec-contradiction"
    NUMBER: ClassVar[str] = r"(?<![A-Za-z0-9_\-.])\d+(?:,\d{3})*(?:\.\d+)?"
    ENUM: ClassVar[str] = r"`([a-z0-9]+(?:-[a-z0-9]+)*)`"
    WORD_BEFORE: ClassVar[str] = r"(?<![A-Za-z0-9_])"
    WORD_AFTER: ClassVar[str] = r"(?![A-Za-z0-9_])"

    def __init__(self, vocabulary: Optional[ContradictionVocabulary] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader and build its expressions.

        Args:
            vocabulary (Optional[ContradictionVocabulary]): The spellings to recognise, the packaged ones by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.vocabulary = (
            vocabulary if vocabulary else ContradictionVocabulary.model_validate(AppConfigFile().section(self.SECTION))
        )
        self.unit_keys = self._spellings(self.vocabulary.units)
        self.limit_keys = self._spellings(self.vocabulary.limits)
        self.modal_keys = self._spellings(self.vocabulary.modals)
        units = self._alternation(self.unit_keys)
        limits = self._alternation(self.limit_keys)
        modals = self._alternation(self.modal_keys)
        unit = rf"(?P<unit>{units})(?![A-Za-z0-9])"
        self.limit_pattern = re.compile(
            rf"{self.WORD_BEFORE}(?P<limit>{limits}){self.WORD_AFTER}\s+(?P<number>{self.NUMBER})\s*{unit}",
            re.IGNORECASE,
        )
        self.number_pattern = re.compile(rf"(?P<number>{self.NUMBER})\s*{unit}", re.IGNORECASE)
        self.modal_pattern = re.compile(rf"{self.WORD_BEFORE}(?P<modal>{modals}){self.WORD_AFTER}", re.IGNORECASE)
        self.enum_pattern = re.compile(self.ENUM)
        self.logger.debug(
            "Built the value expressions for %d units, %d limits and %d modals.",
            len(self.unit_keys),
            len(self.limit_keys),
            len(self.modal_keys),
        )

    ############################
    # Internal Helpers Methods #
    ############################

    def _spellings(self, vocabulary: List[ListEntry]) -> Dict[str, str]:
        """Give the key of each spelling.

        Args:
            vocabulary (List[ListEntry]): The spellings of each key.

        Returns:
            Dict[str, str]: The key by spelling.
        """
        keys: Dict[str, str] = {}
        for entry in vocabulary:
            for spelling in entry.values:
                keys[spelling] = entry.key
        self.logger.debug("Listed %d spellings.", len(keys))
        return keys

    def _alternation(self, keys: Dict[str, str]) -> str:
        """Give the alternation of the spellings, the longest first.

        Args:
            keys (Dict[str, str]): The key by spelling.

        Returns:
            str: The pattern, with whitespace inside a spelling matching any whitespace.
        """
        spellings = sorted(keys, key=len, reverse=True)
        self.logger.debug("Ordered %d spellings, the longest first.", len(spellings))
        return "|".join(r"\s+".join(re.escape(word) for word in spelling.split()) for spelling in spellings)

    def _unit_key(self, spelling: str) -> str:
        """Give the key of a unit as written.

        Args:
            spelling (str): The unit as found in the line.

        Returns:
            str: The key of the unit.
        """
        key = self.unit_keys[spelling.lower()]
        self.logger.debug("Read the unit as %s.", key)
        return key

    def _spelling_key(self, keys: Dict[str, str], spelling: str) -> str:
        """Give the key of a limit or modal as written, its whitespace normalised.

        Args:
            keys (Dict[str, str]): The key by spelling.
            spelling (str): The spelling as found in the line.

        Returns:
            str: The key of the spelling.
        """
        key = keys[" ".join(spelling.lower().split())]
        self.logger.debug("Read the spelling as %s.", key)
        return key

    ############################
    # Publicly Exposed Methods #
    ############################

    def of_line(self, text: str) -> List[StatementValue]:
        """Read the numbers with units, limits, modals and enum values of one line.

        Args:
            text (str): The line.

        Returns:
            List[StatementValue]: The values, in the order of their start in the line.
        """
        found: List[Tuple[int, StatementValue]] = []
        limit_spans: List[Tuple[int, int]] = []
        for match in self.limit_pattern.finditer(text):
            limit_spans.append(match.span())
            found.append(
                (
                    match.start(),
                    StatementValue(
                        kind=ContradictionValueKind.LIMIT,
                        unit=self._unit_key(match.group("unit")),
                        value=f"{self._spelling_key(self.limit_keys, match.group('limit'))} "
                        f"{match.group('number').replace(',', '')}",
                        span=match.group(0),
                    ),
                )
            )
        for match in self.number_pattern.finditer(text):
            if any(start <= match.start() < end for start, end in limit_spans):
                continue
            found.append(
                (
                    match.start(),
                    StatementValue(
                        kind=ContradictionValueKind.NUMBER,
                        unit=self._unit_key(match.group("unit")),
                        value=match.group("number").replace(",", ""),
                        span=match.group(0),
                    ),
                )
            )
        for match in self.modal_pattern.finditer(text):
            found.append(
                (
                    match.start(),
                    StatementValue(
                        kind=ContradictionValueKind.MODAL,
                        value=self._spelling_key(self.modal_keys, match.group("modal")),
                        span=match.group(0),
                    ),
                )
            )
        for match in self.enum_pattern.finditer(text):
            found.append(
                (
                    match.start(),
                    StatementValue(kind=ContradictionValueKind.ENUM, value=match.group(1), span=match.group(0)),
                )
            )
        found.sort(key=itemgetter(0))
        self.logger.debug("Read %d values from a line of %d characters.", len(found), len(text))
        return [value for _, value in found]

    def differences(
        self, first: Sequence[StatementValue], second: Sequence[StatementValue]
    ) -> List[Tuple[StatementValue, StatementValue]]:
        """Pair the values of two lines that are about the same thing and differ.

        Args:
            first (Sequence[StatementValue]): The values of the first line.
            second (Sequence[StatementValue]): The values of the second line.

        Returns:
            List[Tuple[StatementValue, StatementValue]]: One pair per shared key whose sets of values differ,
                in the order the keys first appear in ``first``.
        """
        by_key: Dict[Tuple[str, str], List[StatementValue]] = {}
        for value in first:
            by_key.setdefault(value.key, []).append(value)
        other: Dict[Tuple[str, str], List[StatementValue]] = {}
        for value in second:
            other.setdefault(value.key, []).append(value)
        pairs: List[Tuple[StatementValue, StatementValue]] = []
        for key, values in by_key.items():
            if key not in other:
                continue
            if {value.value for value in values} != {value.value for value in other[key]}:
                pairs.append((values[0], other[key][0]))
        self.logger.debug("Found %d differing keys among %d.", len(pairs), len(by_key))
        return pairs
