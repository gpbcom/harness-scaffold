from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional

# Third-party imports
import yaml


class AntigravityRuleCheck:
    """Name the rule files of ``.agents/rules/`` whose front matter Antigravity CLI would drop silently.

    Attributes:
        RULES_FOLDER (ClassVar[str]): The folder of the rules, below the project root.
        RULE_SUFFIX (ClassVar[str]): The suffix of a rule file.
        FRONT_MATTER_FENCE (ClassVar[str]): The line that opens and closes a front matter block.
        BYTE_ORDER_MARK (ClassVar[str]): The byte order mark a file may start with.
        ACCEPTED_KEYS (ClassVar[FrozenSet[str]]): The front matter keys Antigravity CLI reads in a rule.
        logger (Logger): The logger of the check.
    """

    RULES_FOLDER: ClassVar[str] = ".agents/rules"
    RULE_SUFFIX: ClassVar[str] = ".md"
    FRONT_MATTER_FENCE: ClassVar[str] = "---"
    BYTE_ORDER_MARK: ClassVar[str] = "﻿"
    ACCEPTED_KEYS: ClassVar[FrozenSet[str]] = frozenset()

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reason(self, path: Path) -> Optional[str]:
        """Give the reason a rule file would lose its front matter.

        Args:
            path (Path): The rule file.

        Returns:
            Optional[str]: The reason, or ``None`` when the file is fine.
        """
        self.logger.debug("Reading the front matter of %s.", path.name)
        try:
            with path.open("r", encoding="utf-8", newline="") as handle:
                text = handle.read()
        except (OSError, UnicodeDecodeError) as error:
            return f"the file cannot be read ({type(error).__name__})"
        if text.startswith(self.BYTE_ORDER_MARK):
            text = text[len(self.BYTE_ORDER_MARK) :]
        lines = text.splitlines()
        if not lines or lines[0].rstrip() != self.FRONT_MATTER_FENCE:
            return None
        end = next(
            (index for index, line in enumerate(lines[1:], start=1) if line.rstrip() == self.FRONT_MATTER_FENCE),
            None,
        )
        if end is None:
            return "the front matter is not closed"
        try:
            parsed = yaml.safe_load("\n".join(lines[1:end]))
        except yaml.YAMLError as error:
            return f"the front matter is not valid YAML ({type(error).__name__})"
        if parsed is None:
            return None
        if not isinstance(parsed, dict):
            return "the front matter is not a mapping"
        if any(key not in self.ACCEPTED_KEYS for key in parsed):
            return "the front matter holds keys Antigravity CLI does not read"
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def unread_rules(self, root: Path) -> List[str]:
        """List the rule files whose front matter would be dropped.

        Args:
            root (Path): The project root.

        Returns:
            List[str]: The POSIX paths of the files, relative to the root and sorted.
        """
        folder = root / self.RULES_FOLDER
        listed: List[str] = []
        if folder.is_dir():
            for path in folder.rglob(f"*{self.RULE_SUFFIX}"):
                if not path.is_file():
                    continue
                reason = self._reason(path)
                if reason is None:
                    continue
                relative = path.relative_to(root).as_posix()
                self.logger.warning("Rule %s would lose its front matter: %s.", relative, reason)
                listed.append(relative)
        self.logger.debug("Found %d rule files with unread front matter.", len(listed))
        return sorted(listed)
