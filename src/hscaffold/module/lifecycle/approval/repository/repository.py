from __future__ import annotations

# Standard library imports
import asyncio
import tomllib
from concurrent.futures import ThreadPoolExecutor
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError
from hscaffold.module.lifecycle.exception import SELifecycleDogfoodingOff


class OwnRepositoryGuard:
    """Refuse to manage the engine's own repository unless ``dogfooding`` is on (BR-F3-09).

    Attributes:
        PROJECT_NAME (ClassVar[str]): The name of the engine's project.
        PROJECT_FILE (ClassVar[str]): The project file that names the project.
        CONFIG_FILE (ClassVar[str]): The configuration file that holds the key.
        DOGFOODING_KEY (ClassVar[str]): The top-level key that allows it.
        REMOTE (ClassVar[str]): The remote whose address is compared.
        GIT_TIMEOUT_S (ClassVar[int]): The time Git may take, in seconds.
        executable (str): The Git executable to run.
        logger (Logger): Logger instance.

    Notes:
        - **The remote address and the file contents are never logged.**
    """

    PROJECT_NAME: ClassVar[str] = "harness-scaffold"
    PROJECT_FILE: ClassVar[str] = "pyproject.toml"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    DOGFOODING_KEY: ClassVar[str] = "dogfooding"
    REMOTE: ClassVar[str] = "origin"
    GIT_TIMEOUT_S: ClassVar[int] = 10

    def __init__(self, executable: str = "git", logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            executable (str): The Git executable to run.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.executable = executable
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _project_name(self, root: Path) -> Optional[str]:
        """Read the name of the project of a folder.

        Args:
            root (Path): The folder.

        Returns:
            Optional[str]: The ``[project]`` name, ``None`` when the file is absent, unreadable or has none.
        """
        path = root / self.PROJECT_FILE
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
            self.logger.debug("No readable %s: %s.", self.PROJECT_FILE, type(error).__name__)
            return None
        project = data.get("project")
        name = project.get("name") if isinstance(project, dict) else None
        return name if isinstance(name, str) else None

    def _origin_url(self, root: Path) -> Optional[str]:
        """Ask Git for the address of the origin remote.

        Args:
            root (Path): The repository folder.

        Returns:
            Optional[str]: The address, ``None`` when Git cannot run, fails or has no origin.
        """
        command = GitCommandFactory(
            self.executable, ["remote", "get-url", self.REMOTE], root, self.GIT_TIMEOUT_S
        ).create()
        try:
            with ThreadPoolExecutor(max_workers=1) as pool:
                pool.submit(asyncio.run, command.execute()).result()
        except SEGitError as error:
            self.logger.debug("Git could not give the origin: %s.", type(error).__name__)
            return None
        if command.exit_code != 0:
            self.logger.debug("Git has no origin for the folder.")
            return None
        return command.stdout.decode("utf-8", errors="replace").strip()

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_own(self, root: Path) -> bool:
        """Tell whether a folder is the engine's own repository.

        Args:
            root (Path): The folder.

        Returns:
            bool: ``True`` when the project is named after the engine and its origin, if any, is too.
        """
        if self._project_name(root) != self.PROJECT_NAME:
            self.logger.debug("The folder is not named after the engine.")
            return False
        url = self._origin_url(root)
        if url is None:
            self.logger.debug("No origin to compare: the name alone decides.")
            return True
        segments = [part for part in url.replace(":", "/").split("/") if part]
        last = segments[-1].lower().removesuffix(".git") if segments else ""
        own = last == self.PROJECT_NAME
        self.logger.debug("The origin %s the engine.", "is" if own else "is not")
        return own

    def dogfooding_on(self, root: Path) -> bool:
        """Tell whether ``harness.yaml`` sets ``dogfooding`` to true.

        Args:
            root (Path): The folder.

        Returns:
            bool: ``True`` only for a mapping whose ``dogfooding`` value is the boolean true.
        """
        path = root / self.CONFIG_FILE
        if not path.exists():
            self.logger.debug("No %s: dogfooding is off.", self.CONFIG_FILE)
            return False
        try:
            data = HarnessConfigFile().read_data(path)
        except SEHarnessFileError as error:
            self.logger.debug("Unreadable %s: %s.", self.CONFIG_FILE, type(error).__name__)
            return False
        on = isinstance(data, dict) and data.get(self.DOGFOODING_KEY) is True
        self.logger.debug("Dogfooding is %s.", "on" if on else "off")
        return on

    def check(self, root: Path) -> None:
        """Refuse the engine's own repository while dogfooding is off.

        Args:
            root (Path): The folder.

        Raises:
            SELifecycleDogfoodingOff: If the folder is the engine's own and ``dogfooding`` is not true.
        """
        if self.is_own(root) and not self.dogfooding_on(root):
            self.logger.error("Refused %s: the engine's own repository with dogfooding off.", root)
            raise SELifecycleDogfoodingOff(
                f"The folder {root} is the {self.PROJECT_NAME} repository and dogfooding is off.",
                "Ask a maintainer to set dogfooding: true in harness.yaml once P5 has replaced the bootstrap harness.",
            )
        self.logger.debug("The folder may be managed.")
