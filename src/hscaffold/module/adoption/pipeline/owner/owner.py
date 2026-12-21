from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.module.adoption.pipeline.number.number import RuleNumbering


class CodeOwnerRuleReader:
    """The reader that turns the lines of a code owners file into extracted rules.

    Attributes:
        READ_BY (ClassVar[str]): The id given as the reader of every source.
        root (Path): The project root.
        numbering (RuleNumbering): The counter of rule ids.
        logger (Logger): The logger of the reader.

    Notes:
        - A file is read as UTF-8 text.
        - An unreadable file is a gap and never an exception.
    """

    READ_BY: ClassVar[str] = "hscaffold"

    def __init__(self, root: Path, numbering: RuleNumbering, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            root (Path): The project root.
            numbering (RuleNumbering): The counter of rule ids.
            logger (Optional[Logger]): The logger of the reader.
        """
        self.root = root
        self.numbering = numbering
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _owned(self, line: str) -> Optional[Tuple[str, List[str]]]:
        """Split one line into its pattern and its owners.

        Args:
            line (str): One line of the file.

        Returns:
            Optional[Tuple[str, List[str]]]: The pattern and its owners, or ``None`` for a line that gives no rule.
        """
        self.logger.debug("Splitting a line of %d characters.", len(line))
        text = line.strip()
        if not text or text.startswith(("#", "[", "^[")):
            return None
        words: List[str] = []
        for word in text.split():
            if word.startswith("#"):
                break
            words.append(word)
        if len(words) < 2:
            return None
        return words[0], words[1:]

    def _rule(self, path: str, line: int, pattern: str, owners: List[str]) -> ExtractedRule:
        """Build the rule of one line.

        Args:
            path (str): The relative path of the file.
            line (int): The 1-based line.
            pattern (str): The pattern of the line.
            owners (List[str]): The owners of the line.

        Returns:
            ExtractedRule: The rule.
        """
        self.logger.debug("Building the rule of the pattern %s.", pattern)
        source = RuleSource(kind=RuleSourceKind.CODEOWNERS, path=path, line_start=line, read_by=self.READ_BY)
        return ExtractedRule(
            id=self.numbering.take(),
            statement=f"Changes under `{pattern}` are reviewed by {', '.join(owners)}.",
            origin=ExtractedRuleOrigin.CODEOWNERS,
            sources=[source],
            enforcers=[f"CODEOWNERS {pattern}"],
            enforced=True,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, files: Sequence[FileFinding]) -> Tuple[List[ExtractedRule], List[ScanGap]]:
        """Read every code owners file found.

        Args:
            files (Sequence[FileFinding]): The code owners files found.

        Returns:
            Tuple[List[ExtractedRule], List[ScanGap]]: One rule per line holding a pattern and an owner, and one gap
                per file that cannot be read.
        """
        rules: List[ExtractedRule] = []
        gaps: List[ScanGap] = []
        for found in files:
            try:
                text = (self.root / found.path).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as error:
                self.logger.warning("Cannot read the code owners file %s: %s.", found.path, type(error).__name__)
                reason = f"The file cannot be read: {type(error).__name__}."
                gaps.append(ScanGap(kind=GapKind.NOT_READ, part=ScanPart.CODE_OWNER, subject=found.path, reason=reason))
                continue
            for number, line in enumerate(text.splitlines(), start=1):
                owned = self._owned(line)
                if owned:
                    rules.append(self._rule(found.path, number, owned[0], owned[1]))
        self.logger.info("Read %d code owner rules and %d gaps.", len(rules), len(gaps))
        return rules, gaps
