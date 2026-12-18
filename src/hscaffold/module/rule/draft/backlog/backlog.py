from __future__ import annotations

# Standard library imports
import os
from asyncio import Semaphore, gather
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.scope.scope import RuleScope
from hscaffold.module.rule.enforcer.enforcer import RuleEnforcer
from hscaffold.module.rule.exception import SERuleEnforcerRunError


class RuleBacklog:
    """Lists the files a new rule covers and finds those that already break it.

    Attributes:
        JOBS_MAX (ClassVar[int]): The most files judged at once, as a ``command`` enforcer starts one process per file.
        HARNESS_FILE (ClassVar[str]): The configuration file of the harness, never judged.
        HARNESS_DIR (ClassVar[str]): The folder of the harness, never judged.
        root (Path): The root of the project.
        enforcer (RuleEnforcer): What judges one file.
        git (GitProcess): The Git runner.
        logger (Logger): Logger instance.

    Notes:
        - **Only paths and counts are logged, never a file's text.**
    """

    JOBS_MAX: ClassVar[int] = 8
    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    HARNESS_DIR: ClassVar[str] = ".harness"

    def __init__(
        self,
        root: Path,
        enforcer: Optional[RuleEnforcer] = None,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the backlog finder.

        Args:
            root (Path): The root of the project.
            enforcer (Optional[RuleEnforcer]): What judges a file, a new one when ``None``.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.root = root
        self.enforcer = enforcer if enforcer else RuleEnforcer()
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _walk(self) -> List[str]:
        """Walk the project folder without following links, leaving out ``.git``.

        Returns:
            List[str]: The project-relative POSIX paths of the files found.
        """
        found: List[str] = []
        for folder, names, files in os.walk(self.root, followlinks=False):
            names[:] = [name for name in names if name != ".git"]
            base = Path(folder)
            found.extend((base / name).relative_to(self.root).as_posix() for name in files)
        self.logger.debug("Walked %d files in %s.", len(found), self.root)
        return found

    def _excluded(self, settings: RulesConfig, managed: Set[str], relative: str) -> bool:
        """Tell whether a path belongs to the harness.

        Args:
            settings (RulesConfig): The rules settings, which name the harness's own files.
            managed (Set[str]): The paths listed in the harness manifest.
            relative (str): The project-relative POSIX path.

        Returns:
            bool: ``True`` when the path is a harness file.
        """
        pages = settings.pages_dir.strip("/")
        excluded = (
            relative in (self.HARNESS_FILE, settings.index_path, settings.registry_path)
            or relative.startswith(f"{self.HARNESS_DIR}/")
            or relative.startswith(f"{pages}/")
            or relative in managed
        )
        if excluded:
            self.logger.debug("Leaving out %s, which belongs to the harness.", relative)
        return excluded

    def _managed(self) -> Set[str]:
        """Read the paths the harness manifest lists.

        Returns:
            Set[str]: The listed paths, empty when there is no manifest.
        """
        manifest = ManifestFile().read(self.root)
        paths = {entry.path for entry in manifest.files} if manifest else set()
        self.logger.debug("The manifest lists %d managed files.", len(paths))
        return paths

    def _regular(self, relative: str) -> bool:
        """Tell whether a path is a regular file that still exists and is no link.

        Args:
            relative (str): The project-relative POSIX path.

        Returns:
            bool: ``True`` for a regular file that is not a symbolic link.
        """
        path = self.root / relative
        regular = path.is_file() and not path.is_symlink()
        if not regular:
            self.logger.debug("Leaving out %s, which is no regular file.", relative)
        return regular

    async def _listed(self) -> List[str]:
        """List the files Git knows, or walk the folder when Git cannot.

        Returns:
            List[str]: The project-relative paths, unsorted.
        """
        try:
            raw = await self.git.call_bytes(["ls-files", "--cached", "--others", "--exclude-standard", "-z"], self.root)
        except SEGitError:
            self.logger.warning("Git cannot list the files of %s, so the folder is walked.", self.root)
            return self._walk()
        return [name.decode("utf-8", errors="surrogateescape") for name in raw.split(b"\0") if name]

    async def _flag(self, gate: Semaphore, enforcer: Enforcer, relative: str) -> bool:
        """Judge one file, at most ``JOBS_MAX`` at once.

        Args:
            gate (Semaphore): The limit of files judged at once.
            enforcer (Enforcer): The enforcer to run.
            relative (str): The project-relative POSIX path.

        Returns:
            bool: ``True`` when the enforcer failed and names the file.
        """
        async with gate:
            try:
                outcome = await self.enforcer.judge(enforcer, self.root, relative)
            except SERuleEnforcerRunError:
                self.logger.warning("The enforcer cannot judge %s, so it is skipped.", relative)
                return False
        return outcome.failed and outcome.names(relative)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def files(self, settings: RulesConfig, scope: RuleScope) -> List[str]:
        """List the files a scope covers.

        Args:
            settings (RulesConfig): The rules settings.
            scope (RuleScope): The scope of the rule.

        Returns:
            List[str]: The project-relative POSIX paths of the regular files covered, sorted.
        """
        managed = self._managed()
        listed = await self._listed()
        kept = sorted(
            {
                relative
                for relative in listed
                if self._regular(relative)
                and not self._excluded(settings, managed, relative)
                and scope.covers(relative)
            }
        )
        self.logger.debug("The scope covers %d of %d files.", len(kept), len(listed))
        return kept

    async def find(self, enforcers: List[Enforcer], files: List[str]) -> List[str]:
        """Find the files that provable enforcers flag.

        Args:
            enforcers (List[Enforcer]): The enforcers of the rule.
            files (List[str]): The project-relative POSIX paths to judge.

        Returns:
            List[str]: The flagged files, sorted and without duplicates.
        """
        provable = [enforcer for enforcer in enforcers if enforcer.provable]
        gate = Semaphore(self.JOBS_MAX)
        pairs = [(enforcer, relative) for enforcer in provable for relative in files]
        flags = await gather(*(self._flag(gate, enforcer, relative) for enforcer, relative in pairs))
        found = sorted({relative for (_, relative), flag in zip(pairs, flags, strict=True) if flag})
        self.logger.info("%d of %d files break the rule.", len(found), len(files))
        return found
