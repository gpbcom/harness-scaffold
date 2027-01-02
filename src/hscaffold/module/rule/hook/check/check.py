from __future__ import annotations

# Standard library imports
import asyncio
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception import SEException
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalError
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.extension.pack.enums import CostClass
from hscaffold.model.extension.pack.hook.check.check import HookCheck
from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName, HookVerdict
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.model.module.rule.hook.owner.owner import FailureOwners
from hscaffold.module.rule.hook.check.failure.failure import FailureClassifier
from hscaffold.module.rule.hook.check.failure.owner.owner import FailureOwnersReader
from hscaffold.module.rule.hook.hook import Hook
from hscaffold.module.rule.hook.set.set import HookSetFile
from hscaffold.module.ticket.done.check.slot.slot import HeavySlot


class CheckTouchedHook(Hook):
    """Runs the checks of the language packs on the files a worker changed, in its own worktree.

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        TIMEOUT_S (ClassVar[int]): The time one check may take, in seconds.
        TAIL_LINES (ClassVar[int]): The number of output lines a failure keeps.
        FIX_MESSAGE (ClassVar[str]): The last message sent back to the worker.
        OTHERS_NOTE (ClassVar[str]): The note of a failed check that names only files of others.
        ROUND_FILE_NAME (ClassVar[str]): The name of the file that counts the fix rounds, in the worker's git dir.
        HARNESS_FILE_NAME (ClassVar[str]): The name of the file that sets the hand-back wait, at the worktree's top.
        SLOT_FOLDER (ClassVar[Path]): The folder of the heavy slots, below the common Git directory.
        GIVE_UP_REASON (ClassVar[str]): The reason of the event recorded when no slot came in time.
        WORKTREE_PATTERN (ClassVar[str]): The name of a task's worktree folder, ``<ticket>-<task>``.
        BY (ClassVar[str]): Who the journal names for the events of the hook.
        sets (Optional[List[HookSet]]): The hook sets, read at the first decision when ``None``.
        git (GitProcess): The Git runner, which finds the worker's worktree and its changed files.
        slot (Optional[HeavySlot]): The heavy slot, the repository's one when ``None``.
        hand_back_wait_s (Optional[int]): The seconds to wait for a slot, those of ``harness.yaml`` when ``None``.
        owners (Optional[FailureOwners]): Who holds the files, read for the worktree at each failure when ``None``.
        logger (Logger): The logger of the hook.

    Notes:
        - A missing tool or a missing need is a note, never a failure (BR-F7-03).
        - A heavy check runs inside a heavy slot, waited for at most ``orchestrator.hand-back-wait-s``.
        - **With no slot in time, no command runs:** the heavy check is left to the done check with a note.
        - One wait serves every heavy check of a decision, and the slot is released once the checks end.
        - Giving up on a slot records one event in the run's journal, which never changes the decision.
        - A failed check that names only files of others is a note: it advances no round (UC-F7-04).
        - When nobody can say who holds the files, every failure blocks.
        - After ``fix_rounds`` rounds the worker is let go, and the verifier decides.
        - The round count is a decimal number in UTF-8, and an unreadable file counts as zero.
        - **Neither a command's output nor a changed path is logged.**
    """

    NAME: ClassVar[HookName] = HookName.CHECK_TOUCHED
    TIMEOUT_S: ClassVar[int] = 300
    TAIL_LINES: ClassVar[int] = 20
    FIX_MESSAGE: ClassVar[str] = "Fix these failures within the files of your task, or report the task as blocked."
    OTHERS_NOTE: ClassVar[str] = "{name} failed only on files of others, left to the done check: {note}"
    ROUND_FILE_NAME: ClassVar[str] = "hscaffold-check-touched-rounds"
    HARNESS_FILE_NAME: ClassVar[str] = "harness.yaml"
    SLOT_FOLDER: ClassVar[Path] = Path("hscaffold") / "slot"
    GIVE_UP_REASON: ClassVar[str] = "No heavy-work slot within {wait_s} s: {checks} left to the done check."
    WORKTREE_PATTERN: ClassVar[str] = r"^(?P<ticket>.+)-(?P<task>[^-]+)$"
    BY: ClassVar[str] = "check-touched"

    def __init__(
        self,
        sets: Optional[List[HookSet]] = None,
        git: Optional[GitProcess] = None,
        slot: Optional[HeavySlot] = None,
        hand_back_wait_s: Optional[int] = None,
        owners: Optional[FailureOwners] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the hook.

        Args:
            sets (Optional[List[HookSet]]): The hook sets, the installed ones when ``None``.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            slot (Optional[HeavySlot]): The heavy slot, the repository's one when ``None``.
            hand_back_wait_s (Optional[int]): The seconds to wait for a slot, those of ``harness.yaml`` when ``None``.
            owners (Optional[FailureOwners]): Who holds the files, read for the worktree when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.sets = sets
        self.git = git if git else GitProcess()
        self.slot = slot
        self.hand_back_wait_s = hand_back_wait_s
        self.owners = owners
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
        """Say why a check cannot run in this worktree, if it cannot.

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
        return None

    def _wait_s(self, top: Path) -> int:
        """Say how long to wait for a heavy slot.

        Args:
            top (Path): The top of the worktree.

        Returns:
            int: The wait given to the hook, else that of the worktree's ``harness.yaml``, else the default.
        """
        if self.hand_back_wait_s is not None:
            self.logger.debug("Waiting at most %d s, as given.", self.hand_back_wait_s)
            return self.hand_back_wait_s
        path = top / self.HARNESS_FILE_NAME
        if not path.is_file():
            self.logger.debug("No harness file, the default hand-back wait applies.")
            return OrchestratorConfig.DEFAULT_HAND_BACK_WAIT_S
        try:
            config = HarnessConfigFile().load(path)
        except SEException as error:
            self.logger.warning("Unusable harness file, the default wait applies: %s.", type(error).__name__)
            return OrchestratorConfig.DEFAULT_HAND_BACK_WAIT_S
        if config.orchestrator is None:
            self.logger.debug("No orchestrator section, the default hand-back wait applies.")
            return OrchestratorConfig.DEFAULT_HAND_BACK_WAIT_S
        return config.orchestrator.effective_hand_back_wait_s

    def _judge(self, check: HookCheck, output: str, top: Path) -> Tuple[Optional[str], Optional[str]]:
        """Judge a failed check on its full output: the worker's to fix, or left to the done check.

        Args:
            check (HookCheck): The failed check.
            output (str): The whole output of the check.
            top (Path): The top of the worktree.

        Returns:
            Tuple[Optional[str], Optional[str]]: The note when only others hold the named files, else the failure
                message, the other one ``None``.
        """
        owners = self.owners if self.owners is not None else FailureOwnersReader().read(top)
        note = None if owners is None else FailureClassifier().others_only(output, owners)
        if note is not None:
            self.logger.info("The failure of %s is left to the done check.", check.name)
            return self.OTHERS_NOTE.format(name=check.name, note=note), None
        self.logger.debug("The failure of %s goes back to the worker.", check.name)
        return None, f"{check.name} failed:\n{self._tail(output)}"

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

    async def _locations(self, cwd: Path) -> Optional[Tuple[Path, Path, Path]]:
        """Find the folders of the linked worktree a folder is in.

        Args:
            cwd (Path): A folder of the worker.

        Returns:
            Optional[Tuple[Path, Path, Path]]: The resolved top, git dir and common Git directory, or ``None``
                in a main checkout, outside Git, or when Git is missing or fails.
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
        return top, git_dir, common

    async def _run(
        self, check: HookCheck, matched: List[str], top: Path, environment: Optional[Dict[str, str]]
    ) -> Tuple[Optional[str], Optional[str]]:
        """Run one check.

        Args:
            check (HookCheck): The check.
            matched (List[str]): The matched paths.
            top (Path): The top of the worktree.
            environment (Optional[Dict[str, str]]): The variables added for the check, ``None`` for none.

        Returns:
            Tuple[Optional[str], Optional[str]]: The note and the failure message, each ``None`` when absent.
        """
        argv = self._command(check, matched)
        command = FixedCommandFactory(argv, top, environment).create()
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
        return self._judge(check, result.output, top)

    async def _run_all(
        self, sets: List[HookSet], changed: List[str], top: Path, slot: HeavySlot
    ) -> Tuple[List[str], List[Tuple[str, str]], List[str]]:
        """Run every check that matches a changed file, the heavy ones inside the heavy slot.

        Args:
            sets (List[HookSet]): The hook sets.
            changed (List[str]): The changed paths.
            top (Path): The top of the worktree.
            slot (HeavySlot): The heavy slot, released once the checks end.

        Returns:
            Tuple[List[str], List[Tuple[str, str]], List[str]]: The notes, the names and messages of the failures,
                and the names of the heavy checks left because no slot came in time.
        """
        notes: List[str] = []
        failures: List[Tuple[str, str]] = []
        left: List[str] = []
        wait_s: Optional[int] = None
        gave_up = False
        try:
            for check in (check for hook_set in sets for check in hook_set.checks):
                matched = [path for path in changed if re.search(check.pattern, path)]
                if not matched:
                    self.logger.debug("The check %s matches no changed file.", check.name)
                    continue
                reason = self._skip(check, top)
                environment: Optional[Dict[str, str]] = None
                if reason is None and check.cost_class == CostClass.HEAVY:
                    wait_s = self._wait_s(top) if wait_s is None else wait_s
                    gave_up = gave_up or not await slot.take_within(wait_s)
                    if gave_up:
                        left.append(check.name)
                        reason = f"{check.name} left to the done check: no heavy-work slot within {wait_s} s."
                    else:
                        environment = {}
                        slot.apply(environment)
                if reason is not None:
                    self.logger.warning("%s", reason)
                    notes.append(reason)
                    continue
                note, failure = await self._run(check, matched, top, environment)
                if note is not None:
                    notes.append(note)
                if failure is not None:
                    failures.append((check.name, failure))
        finally:
            slot.release()
        self.logger.debug("Ran the checks: %d notes, %d failures.", len(notes), len(failures))
        return notes, failures, left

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

    def run_of(self, top: Path) -> Optional[Tuple[str, str]]:
        """Read the run a task's worktree folder names.

        Args:
            top (Path): The top of the worktree.

        Returns:
            Optional[Tuple[str, str]]: The ticket and the task, or ``None`` when the folder names no run.
        """
        match = re.match(self.WORKTREE_PATTERN, top.name)
        if match is None:
            self.logger.debug("The worktree folder names no run.")
            return None
        return match["ticket"], match["task"]

    def record_give_up(self, common: Path, top: Path, waited_s: float, checks: List[str]) -> bool:
        """Record in the run's journal that no heavy-work slot came in time.

        Args:
            common (Path): The common Git directory, which holds the journal.
            top (Path): The top of the worktree.
            waited_s (float): The seconds waited for a slot.
            checks (List[str]): The names of the heavy checks left to the done check.

        Returns:
            bool: ``True`` when the event is recorded, ``False`` when the folder names no run or the journal is
                missing or cannot be written.
        """
        run = self.run_of(top)
        if run is None:
            self.logger.debug("No run to record the slot give-up in.")
            return False
        ticket, task = run
        reason = self.GIVE_UP_REASON.format(wait_s=int(waited_s), checks=", ".join(checks))
        try:
            JournalRecorder(common, ticket).record_event(
                JournalEventKind.SLOT_GIVE_UP, by=self.BY, reason=reason, task=task, waited_s=waited_s
            )
        except SEJournalError as error:
            self.logger.warning("The slot give-up of %s is not recorded: %s.", task, type(error).__name__)
            return False
        self.logger.info("Recorded the slot give-up of the task %s.", task)
        return True

    async def worktree(self, cwd: Path) -> Optional[Tuple[Path, Path]]:
        """Find the linked worktree a folder is in.

        Args:
            cwd (Path): A folder of the worker.

        Returns:
            Optional[Tuple[Path, Path]]: The resolved top and git dir, or ``None`` in a main checkout, outside
                Git, or when Git is missing or fails.
        """
        locations = await self._locations(cwd)
        if locations is None:
            self.logger.debug("No linked worktree here.")
            return None
        return locations[0], locations[1]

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
        """Run the checks on the worker's changed files.

        Args:
            event (HookEvent): The event the tool sent.
            settings (RuleHooksConfig): The hook settings of ``harness.yaml``.

        Returns:
            HookDecision: Allow, or report the failures while fix rounds are left.
        """
        if not settings.check:
            self.logger.debug("The check hook is disabled.")
            return HookDecision(verdict=HookVerdict.ALLOW)
        found = await self._locations(Path(event.cwd))
        if found is None:
            self.logger.debug("The event is not in a linked worktree.")
            return HookDecision(verdict=HookVerdict.ALLOW)
        top, git_dir, common = found
        if self.sets is None:
            self.sets = HookSetFile().installed()
        changed = await self.changed_paths(top)
        slot = self.slot if self.slot else HeavySlot(common / self.SLOT_FOLDER)
        notes, failures, left = await self._run_all(self.sets, changed, top, slot)
        if left:
            self.record_give_up(common, top, slot.waited_s, left)
        return self._decision(notes, failures, git_dir, settings.fix_rounds)
