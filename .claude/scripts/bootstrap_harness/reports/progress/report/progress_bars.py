from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple


class ProgressBars:
    """The progress bars of the 2-minute report: the milestone, a run's steps and a ticket's plan tasks (TKT-9).

    Attributes:
        WIDTH (int): The cells of a bar.
        DONE_CELL (str): A cell of a complete bar.
        BUSY_CELL (str): A cell of a bar still in progress.
        LEFT_CELL (str): A cell left to do.
        STEP_WEIGHTS (Dict[str, float]): What a step counts for, by its icon: done 1, running a half.
        WAVES (str): The phase of ``ticket-run`` where the plan's tasks are built.
        JSON_BLOCK (re.Pattern[str]): The json block of a ``PLAN.md``, its task graph (TKT-3).
        logger (Logger): Logger instance.

    Notes:
        - A bar is complete, and green, only at 100 %: 🟦 says "in progress", 🟩 "complete", ▫️ "left".
        - **The Waves step counts as done once every task of the plan is integrated**, even when the run that shows
          it is a re-run that skipped them (TKT-11): its journal starts no agent in Waves, and the step would read ⬜.
        - **Only the tasks of the plan count**: a fix task (``FIX-<file>``, TKT-19) is integrated too, but is no task
          of the plan, and counting it pushed the bar past its total.
        - The class is silent, because it formats every bar of every report.
    """

    WIDTH: ClassVar[int] = 10
    DONE_CELL: ClassVar[str] = "🟩"
    BUSY_CELL: ClassVar[str] = "🟦"
    LEFT_CELL: ClassVar[str] = "▫️"
    STEP_WEIGHTS: ClassVar[Dict[str, float]] = {"✅": 1.0, "🔄": 0.5}
    WAVES: ClassVar[str] = "Waves"
    JSON_BLOCK: ClassVar[re.Pattern[str]] = re.compile(r"```json\s*\n(.*?)\n```", re.S)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the bars.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def bar(self, done: float, total: int) -> str:
        """Return a bar of ten cells and its percentage.

        Args:
            done (float): What is done, halves included.
            total (int): What there is to do.

        Returns:
            str: Such as ``🟦🟦🟦🟦▫️▫️▫️▫️▫️▫️ 40%``, all green at 100 %, all left when ``total`` is 0.
        """
        self.logger.debug("Returning a bar of ten cells and its percentage.")
        ratio = 0.0 if total <= 0 else max(0.0, min(1.0, done / total))
        full = int(ratio * self.WIDTH + 0.5)
        cell = self.DONE_CELL if ratio >= 1 else self.BUSY_CELL
        return cell * full + self.LEFT_CELL * (self.WIDTH - full) + f" {int(ratio * 100 + 0.5)}%"

    def plan_task_ids(self, plan: Path) -> List[str]:
        """Return the task IDs of a ``PLAN.md``.

        Args:
            plan (Path): The ``PLAN.md``.

        Returns:
            List[str]: The ``id`` of every task of its json block, none when it has no plan or no block that parses.
        """
        self.logger.debug("Returning the task IDs of a ``PLAN.md``.")
        if not plan.is_file():
            return []
        found = self.JSON_BLOCK.search(plan.read_text(encoding="utf-8"))
        try:
            data = json.loads(found.group(1)) if found else []
        except json.JSONDecodeError:
            return []
        tasks = data.get("tasks", []) if isinstance(data, dict) else data
        return [str(task["id"]) for task in tasks if isinstance(task, dict) and "id" in task]

    def plan_file_owners(self, plan: Path) -> Dict[str, str]:
        """Return the task that owns each file of a ``PLAN.md``.

        Args:
            plan (Path): The ``PLAN.md``.

        Returns:
            Dict[str, str]: Each file of a task's ``files`` with that task's ``id``, the first task listing a file
                winning, none when the plan is missing or its block does not parse.
        """
        self.logger.debug("Returning the task that owns each file of a ``PLAN.md``.")
        if not plan.is_file():
            return {}
        found = self.JSON_BLOCK.search(plan.read_text(encoding="utf-8"))
        try:
            data = json.loads(found.group(1)) if found else []
        except json.JSONDecodeError:
            return {}
        tasks = data.get("tasks", []) if isinstance(data, dict) else data
        owners: Dict[str, str] = {}
        if not isinstance(tasks, list):
            return owners
        for task in tasks:
            if not isinstance(task, dict) or "id" not in task or not isinstance(task.get("files"), list):
                continue
            for path in task["files"]:
                owners.setdefault(str(path), str(task["id"]))
        return owners

    def step_states(self, phases: Sequence[Tuple[str, str]], tasks_done: bool) -> List[Tuple[str, str]]:
        """Return each step of a run with its icon, the Waves done once every task of its plan is integrated.

        Args:
            phases (Sequence[Tuple[str, str]]): Each phase of the run's workflow with its icon.
            tasks_done (bool): Whether every task of the ticket's plan is integrated.

        Returns:
            List[Tuple[str, str]]: The icon and the name of each step.
        """
        return [
            ("✅", name) if name == self.WAVES and icon == "⬜" and tasks_done else (icon, name)
            for icon, name in phases
        ]

    def steps_line(self, steps: Sequence[Tuple[str, str]]) -> str:
        """Return the 📶 line of a run: its steps bar, the steps done, the one running and every step's state.

        Args:
            steps (Sequence[Tuple[str, str]]): Each step with its icon, from ``step_states``.

        Returns:
            str: Such as ``📶 Steps 🟦🟦🟦🟦🟦▫️▫️▫️▫️▫️ 50% · 2/5 done, now Verify (✅ Gate ▸ ...)``.
        """
        self.logger.debug(
            "Returning the 📶 line of a run: its steps bar, the steps done, the one running and every step's state."
        )
        if not steps:
            return "📶 Steps: the workflow names no phase"
        done = sum(self.STEP_WEIGHTS.get(icon, 0.0) for icon, _ in steps)
        finished = sum(1 for icon, _ in steps if icon == "✅")
        current = next((name for icon, name in steps if icon == "🔄"), "")
        states = " ▸ ".join(f"{icon} {name}" for icon, name in steps)
        now = f", now {current}" if current else ""
        return f"📶 Steps {self.bar(done, len(steps))} · {finished}/{len(steps)} done{now} ({states})"

    def tasks_line(self, plan_ids: Sequence[str], integrated: Sequence[str]) -> str:
        """Return the 🧩 line of a ticket: the tasks of its plan that are integrated.

        Args:
            plan_ids (Sequence[str]): The task IDs of its ``PLAN.md``.
            integrated (Sequence[str]): The task IDs ``ticket_tree.py status`` lists as integrated, fix tasks included.

        Returns:
            str: Such as ``🧩 Tasks 🟦🟦🟦🟦🟦▫️▫️▫️▫️▫️ 50% · 2/4 plan tasks integrated``.
        """
        self.logger.debug("Returning the 🧩 line of a ticket: the tasks of its plan that are integrated.")
        if not plan_ids:
            return "🧩 Tasks: no plan tasks yet"
        done = len([task for task in plan_ids if task in set(integrated)])
        return f"🧩 Tasks {self.bar(done, len(plan_ids))} · {done}/{len(plan_ids)} plan tasks integrated"
