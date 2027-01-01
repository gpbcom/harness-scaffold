from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import PurePosixPath
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.skill.pack.pack import SkillPackFile
from hscaffold.extension.registry.source.exception import SEPackSourceClashError
from hscaffold.model.core.skill.definition.definition import SkillDefinition
from hscaffold.model.extension.registry.source.hook.hook import PackHooks
from hscaffold.model.extension.registry.source.server.server import PackServers
from hscaffold.model.module.rule.hook.enums import HookName


class PackClash:
    """The check that a pack takes no name of the harness and removes none of its guards (BR-F5-12).

    Attributes:
        RESERVED_PREFIX (ClassVar[str]): What starts a name only the harness may take.
        ENGINE_EXECUTABLE (ClassVar[str]): The program of the engine, which a pack hook may never run.
        skills (SkillPackFile): What lists the shipped skills.
        logger (Logger): The logger of the class.

    Notes:
        - No pack hook runs before a guard: the renders append pack hooks after those of the harness.
    """

    RESERVED_PREFIX: ClassVar[str] = "hscaffold"
    ENGINE_EXECUTABLE: ClassVar[str] = "hscaffold"

    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            skills (Optional[SkillPackFile]): What lists the shipped skills.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.skills = skills if skills else SkillPackFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _check_names(self, what: str, names: Sequence[str]) -> None:
        """Check that no name of a pack is one of the harness.

        Args:
            what (str): What the names are of, such as ``skill``.
            names (Sequence[str]): The names.

        Raises:
            SEPackSourceClashError: At the first name that is reserved or starts with ``RESERVED_PREFIX``.
        """
        reserved = set(self.reserved())
        for name in names:
            if name in reserved or name.startswith(self.RESERVED_PREFIX):
                self.logger.error("The pack %s %s takes a name of the harness.", what, name)
                raise SEPackSourceClashError(
                    f"The pack {what} {name} clashes with a name of the harness.",
                    f"Rename the {what}, then tag a new version.",
                )
        self.logger.debug("None of the %d %s names clashes.", len(names), what)

    ############################
    # Publicly Exposed Methods #
    ############################

    def reserved(self) -> List[str]:
        """Give the names only the harness may take.

        Returns:
            List[str]: The sorted names of the shipped skills and of the hooks of the harness.

        Raises:
            SESkillPackUnreadable: If the shipped skills cannot be listed.
        """
        names = sorted([*self.skills.names(), *(hook.value for hook in HookName)])
        self.logger.debug("The harness reserves %d names.", len(names))
        return names

    def check_skills(self, skills: Sequence[SkillDefinition]) -> None:
        """Check that no skill of a pack is named like one of the harness.

        Args:
            skills (Sequence[SkillDefinition]): The skills of the pack.

        Raises:
            SEPackSourceClashError: When a skill takes a name of the harness.
        """
        self._check_names("skill", [skill.name for skill in skills])
        self.logger.info("The %d skills of the pack clash with nothing.", len(skills))

    def check_hooks(self, hooks: PackHooks) -> None:
        """Check that no hook of a pack is named like one of the harness, or runs the engine.

        Args:
            hooks (PackHooks): The hooks of the pack.

        Raises:
            SEPackSourceClashError: When a hook takes a name of the harness, or runs the engine and so could replace
                or disable a guard.
        """
        self._check_names("hook", [hook.name for hook in hooks.hooks])
        for hook in hooks.hooks:
            if PurePosixPath(hook.executable).name == self.ENGINE_EXECUTABLE:
                self.logger.error("The pack hook %s runs the engine.", hook.name)
                raise SEPackSourceClashError(
                    f"The pack hook {hook.name} runs {self.ENGINE_EXECUTABLE}, so it could replace or disable a guard.",
                    "Run another program in the hook, then tag a new version.",
                )
        self.logger.info("The %d hooks of the pack clash with nothing.", len(hooks.hooks))

    def check_servers(self, servers: PackServers) -> None:
        """Check that no server of a pack is named like one of the harness.

        Args:
            servers (PackServers): The servers of the pack.

        Raises:
            SEPackSourceClashError: When a server takes a name of the harness.
        """
        self._check_names("server", [server.name for server in servers.servers])
        self.logger.info("The %d servers of the pack clash with nothing.", len(servers.servers))
