from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.git.process.process import GitProcess


class GitHookSetup:
    """Install the Git hooks of a project, each a shim that runs ``hscaffold``.

    Attributes:
        FOLDER (ClassVar[str]): The folder of the hooks, below the top folder of the project.
        HOOKS (ClassVar[Tuple[str, str]]): The names of the hooks, sorted.
        TEMPLATE_FOLDER (ClassVar[str]): The folder of the shim templates, below ``conf/templates``.
        MODE (ClassVar[int]): The permissions of a hook file.
        root (Path): The top folder of the work tree.
        git (GitProcess): Runs Git.
        logger (Logger): The logger of the setup.
    """

    FOLDER: ClassVar[str] = ".githooks"
    HOOKS: ClassVar[Tuple[str, str]] = ("pre-commit", "pre-push")
    TEMPLATE_FOLDER: ClassVar[str] = "rule/hook"
    MODE: ClassVar[int] = 0o755

    def __init__(self, root: Path, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None:
        """Create the setup.

        Args:
            root (Path): The top folder of the work tree.
            git (Optional[GitProcess]): The Git process, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def install(self) -> List[str]:
        """Write the hooks and point Git at their folder.

        Returns:
            List[str]: The sorted POSIX paths of the written files, relative to the top folder.

        Notes:
            - The files keep ``LF`` line ends on every platform, as ``sh`` needs.
        """
        templates = AppConfigFile().templates() / self.TEMPLATE_FOLDER
        folder = self.root / self.FOLDER
        folder.mkdir(parents=True, exist_ok=True)
        written: List[str] = []
        for name in self.HOOKS:
            target = folder / name
            text = (templates / f"{name}.txt").read_text(encoding="utf-8")
            target.write_text(text, encoding="utf-8", newline="\n")
            target.chmod(self.MODE)
            written.append(f"{self.FOLDER}/{name}")
        await self.git.call(["config", "core.hooksPath", self.FOLDER], self.root)
        self.logger.info("Installed %d Git hooks.", len(written))
        return sorted(written)
