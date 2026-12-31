from __future__ import annotations

# Standard library imports
import os
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Mapping, Optional, Set, Tuple

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.module.board.schedule.mark.mark import ScheduledMark


class GitHook(ABC):
    """The base of the Git hooks that refuse a direct change of a long-lived branch.

    Attributes:
        BYPASS_SETTING (ClassVar[str]): The setting a person sets to let a hook pass.
        RULE (ClassVar[str]): The rule a refusal names.
        DEFAULT_BRANCHES (ClassVar[Tuple[str, str]]): The main and development branches when ``harness.yaml`` gives
            none.
        CONFIG_FILE (ClassVar[str]): The name of the project's configuration file.
        root (Path): The top folder of the work tree.
        environment (Mapping[str, str]): The environment the bypass is read from.
        logger (Logger): The logger of the hook.
    """

    BYPASS_SETTING: ClassVar[str] = "HSCAFFOLD_GITFLOW_BYPASS"
    RULE: ClassVar[str] = "BR-F6-01, long-lived branches change only through pull requests."
    DEFAULT_BRANCHES: ClassVar[Tuple[str, str]] = ("main", "develop")
    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self, root: Path, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the hook.

        Args:
            root (Path): The top folder of the work tree.
            environment (Optional[Mapping[str, str]]): The environment, that of the process when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.environment = environment if environment is not None else os.environ
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def long_lived(self) -> List[str]:
        """Read the long-lived branches of the project.

        Returns:
            List[str]: The sorted main and development branches of ``harness.yaml``, each ``main`` or ``develop``
            when the file or its key is absent or unusable.

        Notes:
            - The file is read, not validated as a whole, so that a partial ``git`` section still gives its branches.
        """
        try:
            data = HarnessConfigFile().read_data(self.root / self.CONFIG_FILE)
        except SEHarnessFileError as error:
            self.logger.warning("Using the default long-lived branches: %s.", type(error).__name__)
            return sorted(self.DEFAULT_BRANCHES)
        section = data.get("git") if isinstance(data, dict) else None
        branches: Set[str] = set()
        for key, default in zip(("main-branch", "development-branch"), self.DEFAULT_BRANCHES, strict=True):
            value = section.get(key) if isinstance(section, dict) else None
            if isinstance(value, str) and value.strip():
                branches.add(value.strip())
            else:
                self.logger.debug("Using the default for the long-lived branch key %s.", key)
                branches.add(default)
        return sorted(branches)

    def bypassed(self) -> bool:
        """Tell whether the person bypasses the hooks.

        Returns:
            bool: True when the environment holds a non-empty ``BYPASS_SETTING`` and no scheduled mark.

        Notes:
            - **A scheduled run never bypasses the hooks** (REQ-T08-08).
        """
        if ScheduledMark(self.environment).is_set():
            self.logger.warning("A scheduled run cannot use %s, so the hooks stay on.", self.BYPASS_SETTING)
            return False
        return bool(self.environment.get(self.BYPASS_SETTING))

    @abstractmethod
    async def judge(self) -> HookDecision:
        """Judge the Git operation the hook guards.

        Returns:
            HookDecision: The allowance or the refusal.
        """
