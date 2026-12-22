from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.checks.check_commands import CheckCommands


class PlanView:
    """The readable view of a ticket's ``PLAN.md``, drawn in the tree its ``plan view`` check runs in (TKT-6).

    Attributes:
        RENDER (Tuple[str, ...]): The command that draws the view, the ticket's ID after it.
        JSON_BLOCK (re.Pattern[str]): A fenced json block of ``PLAN.md``, the task graph the view is drawn from.
        runner (CheckCommands): Runs the renderer.
        logger (Logger): Logger instance.

    Notes:
        - The check judges the view with the renderer of its own tree: ``origin/develop`` (or the shared branch's
          commit) with the ticket's own changes, never the main checkout's. Another running ticket may change the
          renderer there, uncommitted, so a view drawn in the main checkout failed the next round again on "the
          readable view is out of date" (T8.05, T9.05 and T5.09, 2026-12-22).
        - **Only the ticket's ``PLAN.md`` comes back to the main checkout**, and only when its json blocks are the
          ones the main checkout holds, byte for byte: the view changes, never the task graph the person approved.
    """

    RENDER: ClassVar[Tuple[str, ...]] = ("python3", ".claude/scripts/tickets/plan.py", "render", "--ticket")
    JSON_BLOCK: ClassVar[re.Pattern[str]] = re.compile(r"^```json[ \t]*\n.*?^```[ \t]*$", re.MULTILINE | re.DOTALL)

    def __init__(self, runner: Optional[CheckCommands] = None, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            runner (Optional[CheckCommands]): Runs the renderer. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.runner = runner if runner else CheckCommands()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def plan_file(self, ticket: str, root: Path) -> Path:
        """Return the ``PLAN.md`` of a ticket in a tree.

        Args:
            ticket (str): The ticket ID.
            root (Path): The tree.

        Returns:
            Path: ``<root>/docs/tickets/<ID>/PLAN.md``.
        """
        return root / "docs" / "tickets" / ticket / "PLAN.md"

    def draw(self, ticket: str, tree: Path, root: Path) -> List[str]:
        """Draw the view of the ticket's ``PLAN.md`` in ``tree`` and write it back to ``root``, and return the problems.

        Args:
            ticket (str): The ticket ID.
            tree (Path): The tree the ``plan view`` check runs in, which may be ``root`` itself.
            root (Path): The main checkout, whose ``PLAN.md`` is drawn.

        Returns:
            List[str]: Why the view could not be drawn, empty when ``root``'s ``PLAN.md`` holds the drawn view.

        Notes:
            The main checkout's ``PLAN.md`` is copied into the tree first, so that the view is drawn from the task
            graph as it is now. Nothing is written back when the renderer fails or changes a json block.
        """
        source, target = self.plan_file(ticket, root), self.plan_file(ticket, tree)
        if not source.is_file():
            self.logger.warning("%s has no PLAN.md to draw.", ticket)
            return [f"docs/tickets/{ticket}/PLAN.md does not exist: there is no plan to draw."]
        text = source.read_text(encoding="utf-8")
        if target != source:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        code, out = self.runner.run([*self.RENDER, ticket], tree)
        if code != 0:
            self.logger.warning("plan.py render failed on %s with exit code %d.", ticket, code)
            return [f"plan.py render --ticket {ticket} failed with exit code {code}: {out.strip()}"]
        drawn = target.read_text(encoding="utf-8")
        if self.JSON_BLOCK.findall(drawn) != self.JSON_BLOCK.findall(text):
            self.logger.warning("plan.py render changed the task graph of %s: nothing is written back.", ticket)
            return [f"plan.py render changed the json block of docs/tickets/{ticket}/PLAN.md: nothing was written."]
        if drawn != text:
            source.write_text(drawn, encoding="utf-8")
        self.logger.info("Drew the view of %s's PLAN.md in %s.", ticket, tree.name)
        return []
