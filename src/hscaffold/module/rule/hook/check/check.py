from __future__ import annotations

# Standard library imports
import asyncio
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.check.change import WorkerChange
from hscaffold.module.rule.hook.check.round import FixRound
from hscaffold.module.rule.hook.hook import Hook
from hscaffold.module.rule.hook.set.set import HookSetFile


class CheckTouchedHook(Hook):
    """Runs the light checks of the language packs on the files a worker changed, in its own worktree.

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        TIMEOUT_S (ClassVar[int]): The time one check may take, in seconds.
        TAIL_LINES (ClassVar[int]): The number of output lines a failure keeps.
        FIX_MESSAGE (ClassVar[str]): The last message sent back to the worker.
        sets (Optional[List[HookSet]]): The hook sets, read at the first decision when ``None``.
        change (WorkerChange): The finder of the worker's change.
        logger (Logger): The logger of the hook.

    Notes:
        - A missing tool or a missing need is a note, never a failure (BR-F7-03).
        - A heavy check is left to the verifier, as hooks have no heavy-work slot yet.
        - After ``fix_rounds`` rounds the worker is let go, and the verifier decides.
        - **A command's output is never logged.**
    """

    NAME: ClassVar[HookName] = HookName.CHECK_TOUCHED
    TIMEOUT_S: ClassVar[int] = 300
    TAIL_LINES: ClassVar[int] = 20
    FIX_MESSAGE: ClassVar[str] = "Fix these failures within the files of your task, or report the task as blocked."

    def __init__(
        self,
        sets: Optional[List[HookSet]] = None,
        change: Optional[WorkerChange] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the hook.

        Args:
            sets (Optional[List[HookSet]]): The hook sets, the installed ones when ``None``.
            change (Optional[WorkerChange]): The finder of the change, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.sets = sets
        self.change = change if change else WorkerChange()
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
        rounds = FixRound(git_dir)
        if not failures:
            rounds.reset()
            self.logger.info("No check failed.")
            return HookDecision(verdict=HookVerdict.ALLOW, messages=notes)
        names = ", ".join(name for name, _ in failures)
        if rounds.count() >= limit:
            self.logger.warning("Checks still failing after %d rounds: %s.", limit, names)
            still = f"Checks still failing ({names}): the verifier will report them."
            return HookDecision(verdict=HookVerdict.ALLOW, messages=[*notes, still])
        rounds.advance()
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
        found = await self.change.worktree(Path(event.cwd))
        if found is None:
            self.logger.debug("The event is not in a linked worktree.")
            return HookDecision(verdict=HookVerdict.ALLOW)
        top, git_dir = found
        if self.sets is None:
            self.sets = HookSetFile().installed()
        changed = await self.change.changed_paths(top)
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
