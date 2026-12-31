from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Mapping, Optional

# First-party imports
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.format.format import FormatEditedHook
from hscaffold.module.rule.hook.git.git import GitHook
from hscaffold.module.rule.hook.set.set import HookSetFile


class GitCommitHook(GitHook):
    """Refuse a commit on a long-lived branch, else format the staged files and stage them again.

    Attributes:
        TOOL (ClassVar[str]): The tool named by the events given to the format hook.
        git (GitProcess): Runs Git.
        sets (Optional[List[HookSet]]): The hook sets, those of the installed packs when ``None``.
        logger (Logger): The logger of the hook.

    Notes:
        - **A missing formatter or need is a note** (BR-F7-03), never a refusal.
        - **A file with changes that are not staged is left as it is**, since staging it again would commit them.
        - Each formatter runs through ``FormatEditedHook``, which restores a file its formatter fails on.
    """

    TOOL: ClassVar[str] = "git"

    def __init__(
        self,
        root: Path,
        environment: Optional[Mapping[str, str]] = None,
        git: Optional[GitProcess] = None,
        sets: Optional[List[HookSet]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the pre-commit hook.

        Args:
            root (Path): The top folder of the work tree.
            environment (Optional[Mapping[str, str]]): The environment, that of the process when ``None``.
            git (Optional[GitProcess]): The Git process, a new one when ``None``.
            sets (Optional[List[HookSet]]): The hook sets, those of the installed packs when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(root, environment)
        self.git = git if git else GitProcess()
        self.sets = sets
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _names(self, arguments: List[str]) -> List[str]:
        """List the files a ``git diff`` names.

        Args:
            arguments (List[str]): The options of ``git diff`` that select the files.

        Returns:
            List[str]: The POSIX paths relative to the top folder.
        """
        output = await self.git.call(["diff", "--name-only", "-z", "--no-renames", *arguments], self.root)
        names = [name for name in output.split("\0") if name]
        self.logger.debug("Git named %d files.", len(names))
        return names

    async def _format_file(self, sets: List[HookSet], path: str) -> List[str]:
        """Run every formatter that matches one staged file, then stage the file again.

        Args:
            sets (List[HookSet]): The hook sets, in order.
            path (str): The POSIX path of the file, relative to the top folder.

        Returns:
            List[str]: The notes of the formatters that could not format the file.
        """
        event = HookEvent(name=HookName.FORMAT_EDITED, tool=self.TOOL, cwd=str(self.root), paths=[path])
        matching = [
            HookSet(pack=hook_set.pack, formatters=[formatter], checks=[])
            for hook_set in sets
            for formatter in hook_set.formatters
            if re.search(formatter.pattern, path)
        ]
        notes: List[str] = []
        for single in matching:
            decision = await FormatEditedHook([single]).decide(event, RuleHooksConfig())
            notes.extend(decision.messages)
        if matching:
            await self.git.call(["add", "--", f":(literal){path}"], self.root)
        self.logger.debug("Ran %d formatters on a staged file.", len(matching))
        return notes

    async def _format_staged(self) -> List[str]:
        """Format the staged files.

        Returns:
            List[str]: The notes about the files that were not formatted.
        """
        staged = await self._names(["--cached", "--diff-filter=ACM"])
        if not staged:
            self.logger.debug("No file is staged for formatting.")
            return []
        unstaged = set(await self._names([]))
        sets = self.sets if self.sets is not None else HookSetFile().installed()
        notes: List[str] = []
        for path in staged:
            if path in unstaged:
                self.logger.warning("A staged file has changes that are not staged, so it is not formatted.")
                notes.append(f"{path} has changes that are not staged, so it was not formatted.")
                continue
            notes.extend(await self._format_file(sets, path))
        self.logger.info("Went through %d staged files with %d notes.", len(staged), len(notes))
        return notes

    ############################
    # Publicly Exposed Methods #
    ############################

    async def judge(self) -> HookDecision:
        """Judge a commit, formatting the staged files when it is allowed.

        Returns:
            HookDecision: The refusal of a commit on a long-lived branch, else the allowance with its notes.
        """
        branch = (await self.git.call(["branch", "--show-current"], self.root)).strip()
        if branch in self.long_lived() and not self.bypassed():
            self.logger.warning("A commit on a long-lived branch is refused.")
            return HookDecision(
                verdict=HookVerdict.REFUSE,
                messages=[
                    "Refused: a commit on a long-lived branch.",
                    self.RULE,
                    "Work on a feature branch and open a pull request.",
                ],
            )
        return HookDecision(verdict=HookVerdict.ALLOW, messages=await self._format_staged())
