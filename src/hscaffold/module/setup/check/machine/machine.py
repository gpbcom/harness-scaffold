from __future__ import annotations

# Standard library imports
import os
import platform
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.setup.check.result.enums import CheckStatus
from hscaffold.model.module.setup.check.result.result import CheckResult
from hscaffold.module.setup.exception import SESetupFolderUnwritableError, SESetupGitMissingError


class MachineCheck:
    """Check the machine of the setup: system, terminal, Git and write access, writing nothing.

    Attributes:
        GIT_EXECUTABLE (ClassVar[str]): The name of the Git program.
        VERSION_TIMEOUT_S (ClassVar[int]): The seconds ``git --version`` may take.
        folder (Path): The folder of the setup.
        probe (ModeProbe): Tells the mode and the width of the terminal.
        environment (Mapping[str, str]): The environment, whose ``PATH`` is where Git is looked up.
        logger (Logger): The logger of the check.

    Notes:
        - ``git --version`` runs through ``GitCommand``, as every Git call does (REQ-T03-09, D63).
    """

    GIT_EXECUTABLE: ClassVar[str] = "git"
    VERSION_TIMEOUT_S: ClassVar[int] = 10

    def __init__(
        self,
        folder: Path,
        probe: ModeProbe,
        environment: Optional[Mapping[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            folder (Path): The folder of the setup.
            probe (ModeProbe): The mode probe.
            environment (Optional[Mapping[str, str]]): The environment, ``os.environ`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.folder = folder
        self.probe = probe
        self.environment: Mapping[str, str] = os.environ if environment is None else environment
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _system(self) -> CheckResult:
        """Describe the operating system.

        Returns:
            CheckResult: The ``Operating system`` result.
        """
        detail = f"{platform.system()} {platform.release()} {platform.machine()}".strip()
        self.logger.debug("The system is %s.", detail)
        return CheckResult(name="Operating system", status=CheckStatus.OK, detail=detail or "unknown")

    def _terminal(self) -> CheckResult:
        """Describe the terminal from the probe.

        Returns:
            CheckResult: The ``Terminal`` result.
        """
        mode = "interactive" if self.probe.is_interactive() else "not interactive"
        width = self.probe.width()
        declared = self.probe.environment.get(self.probe.COLUMNS_VARIABLE, "").strip()
        columns = f"{width or declared} columns" if width or declared.isdecimal() else "width unknown"
        colour = "plain" if self.probe.is_plain() else "colour"
        self.logger.debug("The terminal is %s, %s, %s.", mode, columns, colour)
        return CheckResult(name="Terminal", status=CheckStatus.OK, detail=f"{mode}, {columns}, {colour}")

    def _write_access(self) -> CheckResult:
        """Test the write access of the folder, or of its nearest existing parent.

        Returns:
            CheckResult: The ``Write access`` result.
        """
        target = self.folder
        while not target.exists() and target != target.parent:
            target = target.parent
        writable = target.is_dir() and os.access(target, os.W_OK | os.X_OK)
        if not writable:
            self.logger.warning("The folder %s cannot be written.", target)
            return CheckResult(name="Write access", status=CheckStatus.FAIL, detail=f"{self.folder} is not writable")
        self.logger.debug("The folder %s can be written.", target)
        return CheckResult(name="Write access", status=CheckStatus.OK, detail=f"{self.folder} is writable")

    async def _git(self) -> CheckResult:
        """Find Git on the path and read its version.

        Returns:
            CheckResult: The ``Git`` result, failed with ``not found`` when Git is missing.
        """
        path = shutil.which(self.GIT_EXECUTABLE, path=self.environment.get("PATH", ""))
        if path is None:
            self.logger.warning("Git is not on the path.")
            return CheckResult(name="Git", status=CheckStatus.FAIL, detail="not found")
        cwd = self.folder
        while not cwd.is_dir() and cwd != cwd.parent:
            cwd = cwd.parent
        command = GitCommandFactory(os.path.abspath(path), ["--version"], cwd, self.VERSION_TIMEOUT_S).create()
        try:
            await command.execute()
        except SEGitError as error:
            self.logger.warning("Git cannot be run (%s).", type(error).__name__)
            return CheckResult(name="Git", status=CheckStatus.FAIL, detail="not found")
        version = command.stdout.decode("utf-8", errors="replace").strip()
        if command.exit_code != 0 or not version:
            self.logger.warning("Git gave no version.")
            return CheckResult(name="Git", status=CheckStatus.FAIL, detail="not found")
        self.logger.debug("Found Git at %s.", path)
        return CheckResult(name="Git", status=CheckStatus.OK, detail=version)

    ############################
    # Publicly Exposed Methods #
    ############################

    def require(self, results: Sequence[CheckResult]) -> None:
        """Refuse to go on when a required check failed.

        Args:
            results (Sequence[CheckResult]): The results of ``check``.

        Raises:
            SESetupGitMissingError: If ``Git`` failed.
            SESetupFolderUnwritableError: If ``Write access`` failed.
        """
        for result in results:
            if not result.required or result.status != CheckStatus.FAIL:
                continue
            match result.name:
                case "Git":
                    self.logger.error("Git is missing.")
                    raise SESetupGitMissingError("Git was not found.", "Install Git, then run `hscaffold init` again.")
                case "Write access":
                    self.logger.error("The folder %s is not writable.", self.folder)
                    raise SESetupFolderUnwritableError(
                        f"The folder {self.folder} is not writable.",
                        "Give write access to it, or choose another folder.",
                    )
                case _:
                    self.logger.debug("The failed check %s has no refusal.", result.name)

    async def check(self) -> List[CheckResult]:
        """Run the four checks.

        Returns:
            List[CheckResult]: The results, in order: system, terminal, Git and write access.
        """
        self.logger.debug("Checking the machine for %s.", self.folder)
        system = self._system()
        terminal = self._terminal()
        git = await self._git()
        return [system, terminal, git, self._write_access()]
