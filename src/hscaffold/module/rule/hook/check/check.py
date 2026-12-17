from __future__ import annotations

# Standard library imports
import asyncio
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.hook import Hook
from hscaffold.module.rule.hook.set.set import HookSetFile


class CheckTouchedHook(Hook):
    """Runs the light checks of the language packs on the files a worker changed, in its own worktree.

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        TIMEOUT_S (ClassVar[int]): The time one check may take, in seconds.
        TAIL_LINES (ClassVar[int]): The number of output lines a failure keeps.
        FIX_MESSAGE (ClassVar[str]): The last message sent back to the worker.
        ROUND_FILE_NAME (ClassVar[str]): The name of the file that counts the fix rounds, in the worker's git dir.
        sets (Optional[List[HookSet]]): The hook sets, read at the first decision when ``None``.
        git (GitProcess): The Git runner, which finds the worker's worktree and its changed files.
        logger (Logger): The logger of the hook.

    Notes:
        - A missing tool or a missing need is a note, never a failure (BR-F7-03).
        - A heavy check is left to the verifier, as hooks have no heavy-work slot yet.
        - After ``fix_rounds`` rounds the worker is let go, and the verifier decides.
        - The round count is a decimal number in UTF-8, and an unreadable file counts as zero.
        - **Neither a command's output nor a changed path is logged.**
    """

    NAME: ClassVar[HookName] = HookName.CHECK_TOUCHED
    TIMEOUT_S: ClassVar[int] = 300
    TAIL_LINES: ClassVar[int] = 20
    FIX_MESSAGE: ClassVar[str] = "Fix these failures within the files of your task, or report the task as blocked."
    ROUND_FILE_NAME: ClassVar[str] = "hscaffold-check-touched-rounds"

    def __init__(
        self,
        sets: Optional[List[HookSet]] = None,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the hook.

        Args:
            sets (Optional[List[HookSet]]): The hook sets, the installed ones when ``None``.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.sets = sets
        self.git = git if git else GitProcess()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _command(self, check: HookCheck, matched: List[str]) -> List[str]:
        """Build the command, ``{files}`` replaced by the matched paths.

        Args:
            check (HookCheck): The check.
            matched (List[str]): The matched paths.

        Returns:
            List[str]: The argument list.
        """
        argv: List[str] = []
        self.logger.debug("Building the command of %s.", check.name)
        for item in check.command:
            if item == "{files}":
                argv.extend(matched)
            else:
                argv.append(item)
        return argv

    def _tail(self, output: str) -> str:
        """Keep the last lines of an output.

        Args:
            output (str): The whole output.

        Returns:
            str: The last ``TAIL_LINES`` lines.
        """
        return "\n".join(output.splitlines()[-self.TAIL_LINES :])

    def _skip(self, check: HookCheck, top: Path) -> Optional[str]:
        """Say why a check is not run, if it is not.

        Args:
            check (HookCheck): The check.
            top (Path): The top of the worktree.

        Returns:
            Optional[str]: The note, or ``None`` when the check can run.
        """
        for need in check.needs:
            if not (top / need).exists():
                self.logger.debug("The need %s of %s is missing.", need, check.name)
                return f"{check.name} skipped: {need} is missing."
        if check.cost_class == CostClass.HEAVY:
            self.logger.debug("The check %s is heavy.", check.name)
            return f"{check.name} left to the verifier: no heavy-work slot for hooks."
        return None

    def _decision(self, notes: List[str], failures: List[Tuple[str, str]], git_dir: Path, limit: int) -> HookDecision:
        """Turn the notes and failures into the decision.

        Args:
            notes (List[str]): The notes.
            failures (List[Tuple[str, str]]): The names and messages of the failures.
            git_dir (Path): The git dir of the worktree.
            limit (int): The number of fix rounds allowed.

        Returns:
            HookDecision: The decision.
        """
        if not failures:
            self.reset_rounds(git_dir)
            self.logger.info("No check failed.")
            return HookDecision(verdict=HookVerdict.ALLOW, messages=notes)
        names = ", ".join(name for name, _ in failures)
        if self.round_count(git_dir) >= limit:
            self.logger.warning("Checks still failing after %d rounds: %s.", limit, names)
            still = f"Checks still failing ({names}): the verifier will report them."
            return HookDecision(verdict=HookVerdict.ALLOW, messages=[*notes, still])
        self.advance_round(git_dir)
        self.logger.warning("Checks failing, sent back to the worker: %s.", names)
        messages = [*notes, *(message for _, message in failures), self.FIX_MESSAGE]
        return HookDecision(verdict=HookVerdict.REPORT, messages=messages)

    async def _run(self, check: HookCheck, matched: List[str], top: Path) -> Tuple[Optional[str], Optional[str]]:
        """Run one check.

        Args:
            check (HookCheck): The check.
            matched (List[str]): The matched paths.
            top (Path): The top of the worktree.

        Returns:
            Tuple[Optional[str], Optional[str]]: The note and the failure message, each ``None`` when absent.
        """
        argv = self._command(check, matched)
        command = FixedCommandFactory(argv, top).create()
        self.logger.info("Running the check %s on %d files.", check.name, len(matched))
        try:
            await asyncio.wait_for(command.execute(), self.TIMEOUT_S)
        except SEFixedCommandUnstartable:
            self.logger.warning("The check %s was not run: its tool is missing.", check.name)
            return f"{argv[0]} is not installed, {check.name} was not run.", None
        except TimeoutError:
            self.logger.warning("The check %s timed out.", check.name)
            return f"{check.name} timed out after {self.TIMEOUT_S} s.", None
        result = command.result
        if result is None:
            self.logger.warning("The check %s left no result.", check.name)
            return f"{check.name} left no result.", None
        if result.exit_code == 0:
            self.logger.debug("The check %s passed.", check.name)
            return None, None
        self.logger.warning("The check %s failed with exit code %d.", check.name, result.exit_code)
        return None, f"{check.name} failed:\n{self._tail(result.output)}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def round_count(self, git_dir: Path) -> int:
        """Read the number of rounds already returned to the worker.

        Args:
            git_dir (Path): The git dir of the worker's linked worktree.

        Returns:
            int: The count, zero when the file is missing or unreadable.
        """
        try:
            value = int((git_dir / self.ROUND_FILE_NAME).read_text(encoding="utf-8").strip())
        except FileNotFoundError:
            self.logger.debug("No fix round counted yet.")
            return 0
        except (OSError, ValueError):
            self.logger.warning("The fix round file is unreadable, counting zero.")
            return 0
        return max(value, 0)

    def advance_round(self, git_dir: Path) -> int:
        """Count one more round.

        Args:
            git_dir (Path): The git dir of the worker's linked worktree.

        Returns:
            int: The new count.
        """
        value = self.round_count(git_dir) + 1
        try:
            (git_dir / self.ROUND_FILE_NAME).write_text(str(value), encoding="utf-8")
        except OSError:
            self.logger.warning("The fix round file cannot be written.")
        self.logger.debug("Fix round %d.", value)
        return value

    def reset_rounds(self, git_dir: Path) -> None:
        """Remove the file that counts the fix rounds.

        Args:
            git_dir (Path): The git dir of the worker's linked worktree.
        """
        try:
            (git_dir / self.ROUND_FILE_NAME).unlink(missing_ok=True)
        except OSError:
            self.logger.warning("The fix round file cannot be removed.")
            return
        self.logger.debug("Fix rounds reset.")

    async def worktree(self, cwd: Path) -> Optional[Tuple[Path, Path]]:
        """Find the linked worktree a folder is in.

        Args:
            cwd (Path): A folder of the worker.

        Returns:
            Optional[Tuple[Path, Path]]: The resolved top and git dir, or ``None`` in a main checkout, outside
                Git, or when Git is missing or fails.
        """
        arguments = ["rev-parse", "--path-format=absolute", "--show-toplevel", "--absolute-git-dir", "--git-common-dir"]
        try:
            lines = (await self.git.call(arguments, cwd)).splitlines()
        except SEGitError:
            self.logger.warning("Git cannot tell whether the folder is a linked worktree.")
            return None
        if len(lines) != 3:
            self.logger.warning("Git answered %d lines instead of 3.", len(lines))
            return None
        top, git_dir, common = (Path(line).resolve() for line in lines)
        if git_dir == common:
            self.logger.debug("The folder is not in a linked worktree.")
            return None
        return top, git_dir

    async def changed_paths(self, top: Path) -> List[str]:
        """List the files the worker changed and did not delete.

        Args:
            top (Path): The top of the worker's worktree.

        Returns:
            List[str]: The sorted POSIX paths, relative to ``top``.
        """
        try:
            raw = await self.git.call(["status", "--porcelain", "-z", "--untracked-files=all"], top)
        except SEGitError:
            self.logger.warning("Git cannot list the changed files.")
            return []
        entries = raw.split("\0")
        paths = set()
        index = 0
        while index < len(entries):
            entry = entries[index]
            index += 1
            if len(entry) < 4:
                continue
            status, path = entry[:2], entry[3:]
            if status[0] in "RC":
                index += 1
            if "D" in status or not (top / path).is_file():
                continue
            paths.add(path)
        self.logger.debug("Found %d changed files.", len(paths))
        return sorted(paths)

    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Run the light checks on the worker's changed files.

        Args:
            event (HookEvent): The event the tool sent.
            settings (RuleHooksConfig): The hook settings of ``harness.yaml``.

        Returns:
            HookDecision: Allow, or report the failures while fix rounds are left.
        """
        if not settings.check:
            self.logger.debug("The check hook is disabled.")
            return HookDecision(verdict=HookVerdict.ALLOW)
        found = await self.worktree(Path(event.cwd))
        if found is None:
            self.logger.debug("The event is not in a linked worktree.")
            return HookDecision(verdict=HookVerdict.ALLOW)
        top, git_dir = found
        if self.sets is None:
            self.sets = HookSetFile().installed()
        changed = await self.changed_paths(top)
        notes: List[str] = []
        failures: List[Tuple[str, str]] = []
        for hook_set in self.sets:
            for check in hook_set.checks:
                matched = [path for path in changed if re.search(check.pattern, path)]
                if not matched:
                    self.logger.debug("The check %s matches no changed file.", check.name)
                    continue
                reason = self._skip(check, top)
                if reason is not None:
                    self.logger.warning("%s", reason)
                    notes.append(reason)
                    continue
                note, failure = await self._run(check, matched, top)
                if note is not None:
                    notes.append(note)
                if failure is not None:
                    failures.append((check.name, failure))
        return self._decision(notes, failures, git_dir, settings.fix_rounds)
