from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.module.rule.index.index import RuleIndexFile
from hscaffold.module.setup.generation.pack.set import PackSet


class RuleSource:
    """The rule lines of a project: its own rules, then the rules of each chosen language pack.

    Attributes:
        packs (PackSet): The language packs of a configuration.
        index (RuleIndexFile): The reader of the index of the project's own rules.
        logger (Logger): The logger of the class.

    Notes:
        - **No content of a rule is logged at INFO**, only counts and keys.
    """

    def __init__(
        self,
        packs: Optional[PackSet] = None,
        index: Optional[RuleIndexFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the source.

        Args:
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            index (Optional[RuleIndexFile]): The index reader, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.packs = packs if packs else PackSet()
        self.index = index if index else RuleIndexFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _own_lines(self, config: HarnessConfig, project_root: Path) -> List[Tuple[str, str]]:
        """List the lines of the project's own rules.

        Args:
            config (HarnessConfig): The configuration of the project.
            project_root (Path): The root of the project.

        Returns:
            List[Tuple[str, str]]: The key and line of each own rule that is not retired.

        Raises:
            SERuleFileUnreadableError: If the index cannot be read.
            SERuleIndexMalformedError: If an entry of the index is malformed.
        """
        if not config.modules.rules:
            self.logger.debug("The rules module is off, so the project has no own rule.")
            return []
        settings = config.rules if config.rules else RulesConfig()
        path = project_root / settings.index_path
        if not path.exists():
            self.logger.debug("The index %s does not exist.", path)
            return []
        result: List[Tuple[str, str]] = []
        for entry in self.index.entries(path):
            if entry.retired:
                continue
            statement = " ".join(entry.statement.splitlines())
            line = f"- **{entry.id}** **{entry.title}.** {statement} See `{settings.pages_dir}/{entry.id}.md`."
            result.append((entry.id, line))
        return result

    def _pack_lines(self, config: HarnessConfig) -> List[Tuple[str, str]]:
        """List the lines of the rules of the chosen language packs.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            List[Tuple[str, str]]: The key and line of each pack rule.
        """
        result: List[Tuple[str, str]] = []
        for pack in self.packs.packs(config):
            pack_id = pack.describe().id
            for rule in pack.rules():
                key = f"{pack_id}:{rule.name}"
                result.append((key, f"- **{key}** {rule.statement}"))
            self.logger.debug("Read the rules of the pack %s.", pack_id)
        return result

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self, config: HarnessConfig, project_root: Path) -> List[Tuple[str, str]]:
        """List the rule lines of a project.

        Args:
            config (HarnessConfig): The configuration of the project.
            project_root (Path): The root of the project.

        Returns:
            List[Tuple[str, str]]: The key and Markdown line of each rule, the own ones first.

        Raises:
            SERuleFileUnreadableError: If the index cannot be read.
            SERuleIndexMalformedError: If an entry of the index is malformed.
        """
        own = self._own_lines(config, project_root)
        packed = self._pack_lines(config)
        self.logger.info("Listed %d own rules and %d pack rules.", len(own), len(packed))
        return own + packed
