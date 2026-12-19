from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.config.rule.hook.config import RuleHooksConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.module.rule.hook.decision.decision import HookDecision
from hscaffold.model.module.rule.hook.enums import HookName
from hscaffold.model.module.rule.hook.event.event import HookEvent
from hscaffold.module.rule.hook.guard.guard import GuardHook
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class GuardOwnershipHook(GuardHook):
    """The guard that refuses a write to a file another task of the wave owns (BR-F5-03).

    Attributes:
        NAME (ClassVar[HookName]): The name the hook answers to.
        MODULE (ClassVar[str]): The module that switches the hook.
        RULE (ClassVar[str]): The rule a refusal names.
        ALLOWED (ClassVar[str]): The way a refusal says is allowed.
        PLAN_FOLDER (ClassVar[Tuple[str, str]]): The folders, below the checkout, that hold the plan of a ticket.
        logger (Logger): The logger of the guard.

    Notes:
        - The plan is read only through ``TicketPlanFile``.
        - Paths are resolved without following a path that does not exist yet, and compared in POSIX form, with
          their case folded, so that the case rules of the disk change nothing.
        - **A path in neither the worktree nor the main checkout is allowed.**
        - No process is started.
    """

    NAME: ClassVar[HookName] = HookName.GUARD_OWNERSHIP
    MODULE: ClassVar[str] = "tickets"
    RULE: ClassVar[str] = "BR-F5-03, a file is owned by one task per wave."
    ALLOWED: ClassVar[str] = "Report the file as blocked to its owner, who changes it."
    PLAN_FOLDER: ClassVar[Tuple[str, str]] = ("docs", "tickets")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the guard.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _worktree(self, cwd: Path) -> Optional[Tuple[Path, Path, str, str]]:
        """Find the worker worktree that holds a folder.

        Args:
            cwd (Path): The resolved working folder.

        Returns:
            Optional[Tuple[Path, Path, str, str]]: The worktree root, the main checkout, the ticket and the task, or
            ``None`` when the folder is in no worker worktree.
        """
        for folder in [cwd, *cwd.parents]:
            parent = folder.parent
            suffix = WorktreeFolder.SUFFIX
            if not (parent.name.startswith(".") and parent.name.endswith(suffix)):
                continue
            ticket, separator, task = folder.name.rpartition("-")
            if not separator or not ticket or not task:
                continue
            checkout = parent.parent / parent.name[1 : -len(suffix)]
            self.logger.debug("Found the worktree of task %s of ticket %s.", task, ticket)
            return folder, checkout, ticket, task
        self.logger.debug("The working folder is in no worker worktree.")
        return None

    def _relative(self, path: Path, worktree: Path, checkout: Path) -> Optional[str]:
        """Make a path relative to the worktree or to the main checkout.

        Args:
            path (Path): The resolved path.
            worktree (Path): The worktree root.
            checkout (Path): The main checkout.

        Returns:
            Optional[str]: The POSIX relative path, or ``None`` when the path is in neither.
        """
        for root in (worktree, checkout):
            try:
                return path.relative_to(root).as_posix()
            except ValueError:
                continue
        self.logger.debug("A path is in neither the worktree nor the main checkout.")
        return None

    def _owns(self, task: PlanTask, relative: str) -> bool:
        """Say whether a task owns a path.

        Args:
            task (PlanTask): The task.
            relative (str): The POSIX path, relative to the root.

        Returns:
            bool: ``True`` when an entry of the task's files is the path or a folder above it.
        """
        target = relative.casefold()
        for entry in task.files:
            owned = entry.replace("\\", "/").strip().casefold().rstrip("/")
            while owned.startswith("./"):
                owned = owned[2:]
            if owned and (target == owned or target.startswith(f"{owned}/")):
                self.logger.debug("The task %s owns a path.", task.id)
                return True
        return False

    def _unreadable(self, plan: TicketPlanFile) -> HookDecision:
        """Build the refusal of a plan that cannot be read.

        Args:
            plan (TicketPlanFile): The plan.

        Returns:
            HookDecision: The refusal.
        """
        self.logger.info("The plan %s cannot be read.", plan.path)
        return self._refusal(
            "The wave plan cannot be read, so file ownership cannot be checked.",
            self.RULE,
            "Fix the plan, then write again.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision:
        """Refuse a write to a file another task of the wave owns.

        Args:
            event (HookEvent): The event, of which only ``cwd`` and ``paths`` are read.
            settings (RuleHooksConfig): The hook settings, unused.

        Returns:
            HookDecision: The refusal, or the allowance, with one message saying why when nothing was checked.
        """
        cwd = Path(event.cwd).resolve()
        found = self._worktree(cwd)
        if found is None:
            return self._allowed(["The working folder is in no worker worktree, so no ownership is checked."])
        worktree, checkout, ticket, task_id = found
        plan = TicketPlanFile(checkout.joinpath(*self.PLAN_FOLDER, ticket))
        if not plan.exists():
            self.logger.debug("The ticket %s has no plan.", ticket)
            return self._allowed(["No ownership is checked: the wave plan does not exist yet."])
        try:
            waves = plan.waves()
        except (SETicketPlanUnreadable, SEGraphError):
            return self._unreadable(plan)
        wave = next((tasks for tasks in waves if any(task.id == task_id for task in tasks)), None)
        if wave is None:
            self.logger.debug("The task %s is not in the plan of %s.", task_id, ticket)
            return self._allowed([f"The task {task_id} is not in the plan of {ticket}, so no ownership is checked."])
        others = [task for task in wave if task.id != task_id]
        mine = next(task for task in wave if task.id == task_id)
        self.logger.debug("The task %s has %d other tasks in its wave.", task_id, len(others))
        for raw in event.paths:
            relative = self._relative((cwd / raw).resolve(), worktree.resolve(), checkout.resolve())
            if relative is None or self._owns(mine, relative):
                continue
            for other in others:
                if self._owns(other, relative):
                    return self._refusal(
                        f"The file {relative} is owned by the task {other.id}, not by {task_id}.",
                        self.RULE,
                        self.ALLOWED,
                    )
        return self._allowed()
