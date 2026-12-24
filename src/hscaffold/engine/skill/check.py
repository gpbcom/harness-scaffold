from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.skill.catalog.catalog import HarnessCommandCatalogFile
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.skill.catalog.catalog import HarnessCommandCatalog
from hscaffold.model.core.skill.command.command import HarnessCommand


class CommandSkillCheck:
    """The check that each person command of the harness is a skill of each chosen AI coding tool (REQ-T13-10).

    Attributes:
        lookup (AdapterLookup): Finds the scopes and the adapters of the configuration.
        catalog(Optional[HarnessCommandCatalog]): The commands of the harness, read on first use when not given.
        logger (Logger): Logger of the check.

    Notes:
        - **The check writes nothing.**
        - A tool with no form for the commands has no problem here: its gap is reported by ``lacks``.
    """

    def __init__(
        self,
        lookup: Optional[AdapterLookup] = None,
        catalog: Optional[HarnessCommandCatalog] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            lookup (Optional[AdapterLookup]): The lookup of the adapters, a new one when ``None``.
            catalog(Optional[HarnessCommandCatalog]): The commands, the shipped catalogue when ``None``.
            logger (Optional[Logger]): Logger to use, the module's own when ``None``.
        """
        self.lookup = lookup if lookup else AdapterLookup()
        self.catalog = catalog
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _commands(self) -> List[HarnessCommand]:
        """List the person commands, reading the shipped catalogue on first use.

        Returns:
            List[HarnessCommand]: The person commands, in catalogue order.

        Raises:
            SESkillCatalogInvalid: When the shipped catalogue cannot be read.
        """
        if self.catalog is None:
            self.logger.debug("Reading the harness commands.")
            self.catalog = HarnessCommandCatalogFile().read()
        return self.catalog.person_commands()

    def _root(self, adapter: AiToolAdapter, scope: AiToolScope, project_root: Path, home_root: Path) -> Path:
        """Find the folder the paths of an adapter start from.

        Args:
            adapter (AiToolAdapter): The adapter.
            scope (AiToolScope): The scope being checked.
            project_root (Path): The folder of the project.
            home_root (Path): The home folder of the person.

        Returns:
            Path: The project folder, or the tool's global root below the home folder.
        """
        if scope is AiToolScope.GLOBAL:
            self.logger.debug("Checking %s below the home folder.", adapter.ID)
            return home_root / str(adapter.GLOBAL_ROOT).removeprefix("~/")
        self.logger.debug("Checking %s below the project folder.", adapter.ID)
        return project_root

    def _problem(self, adapter: AiToolAdapter, command: HarnessCommand, path: Path) -> Optional[str]:
        """Check one skill file of one command.

        Args:
            adapter (AiToolAdapter): The tool the file is a skill of.
            command (HarnessCommand): The command the file runs.
            path (Path): The skill file.

        Returns:
            Optional[str]: The problem, or ``None`` when the file runs the command.

        Notes:
            - A file that cannot be read as UTF-8 does not run its command.
        """
        line = command.line()
        if not path.is_file():
            self.logger.debug("No skill file at %s.", path)
            return f"{adapter.DISPLAY_NAME}: command {line} has no skill {command.name} at {path}."
        try:
            if line in TextFile().read(path):
                self.logger.debug("The skill at %s runs its command.", path)
                return None
        except SETextFileUnreadable as error:
            self.logger.debug("The skill at %s is unreadable: %s.", path, type(error).__name__)
        return f"{adapter.DISPLAY_NAME}: skill {command.name} at {path} does not run {line}."

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, config: HarnessConfig, project_root: Path, home_root: Path) -> List[str]:
        """List the person commands whose skill is missing or does not run them.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            project_root (Path): The folder of the project.
            home_root (Path): The home folder of the person.

        Returns:
            List[str]: One sentence per problem, sorted, empty for a clean folder.

        Raises:
            SESkillCatalogInvalid: When the shipped catalogue cannot be read.
        """
        commands = self._commands()
        found: List[str] = []
        for scope in self.lookup.scopes(config, None):
            for adapter in self.lookup.ai_tools(config, scope, None):
                if adapter.command_form() is None:
                    self.logger.debug("%s has no form for the commands.", adapter.ID)
                    continue
                root = self._root(adapter, scope, project_root, home_root)
                for command in commands:
                    for path in adapter.command_paths(command, scope):
                        problem = self._problem(adapter, command, root / path)
                        if problem is not None:
                            found.append(problem)
        found.sort()
        for problem in found:
            self.logger.warning("%s", problem)
        self.logger.info("Found %d problems with the command skills.", len(found))
        return found
