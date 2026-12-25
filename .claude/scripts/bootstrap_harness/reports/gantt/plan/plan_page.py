from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional

# First-party imports
from bootstrap_harness.reports.gantt.plan.parallel_plan import ParallelPlan
from bootstrap_harness.reports.gantt.plan.plan_markdown import PlanMarkdown
from bootstrap_harness.reports.gantt.plan.plan_renderer import PlanRenderer
from bootstrap_harness.reports.gantt.roadmap.roadmap_paths import RoadmapPaths


class PlanPage:
    """The two outputs of the parallel plan, ``parallel-plan.html`` and ``parallel-plan.md``.

    Attributes:
        TITLE (str): The words of the page's title.
        PAGE_HEAD (str): The top of ``parallel-plan.md`` when the page does not exist yet, below its title.
        paths (RoadmapPaths): Where the roadmap and its outputs are.
        logger (Logger): Logger instance.

    Notes:
        Only the text between the markers of ``parallel-plan.md`` is written: the rest of the page is kept.
    """

    TITLE: ClassVar[str] = "Parallel plan"
    PAGE_HEAD: ClassVar[str] = """
Which roadmap tickets can run at the same time, and when the software tickets can be built. Everything between the
markers below is written by `python3 .claude/scripts/reports/roadmap_gantt.py build`, never by hand.
"""

    def __init__(self, paths: Optional[RoadmapPaths] = None, logger: Optional[Logger] = None) -> None:
        """Create the writer of the outputs.

        Args:
            paths (Optional[RoadmapPaths]): Where the roadmap is. Defaults to the environment's repository.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.paths = paths if paths else RoadmapPaths()

    ############################
    # Publicly Exposed Methods #
    ############################

    def with_block(self, page: str, block: str) -> str:
        """Put the generated block between the markers of a page, or at its end when it has none.

        Args:
            page (str): The page.
            block (str): The generated part, markers included.

        Returns:
            str: The page with the block.
        """
        self.logger.debug("Putting the generated block between the markers of a page, or at its end.")
        if PlanMarkdown.START not in page or PlanMarkdown.END not in page:
            return page.rstrip() + "\n\n" + block + "\n"
        start, end = page.index(PlanMarkdown.START), page.index(PlanMarkdown.END) + len(PlanMarkdown.END)
        return page[:start] + block + page[end:]

    def outputs(self) -> Dict[Path, str]:
        """Return the text each output should hold now.

        Returns:
            Dict[Path, str]: The interactive page and the plan page, each with its text.
        """
        self.logger.debug("Returning the text each output should hold now.")
        plan = ParallelPlan(self.paths)
        renderer = PlanRenderer(plan)
        markdown = PlanMarkdown(plan, renderer)
        if self.paths.page.is_file():
            page = self.paths.page.read_text(encoding="utf-8")
        else:
            page = markdown.heading(self.TITLE, 1) + "\n" + self.PAGE_HEAD
        return {
            self.paths.html: renderer.html(),
            self.paths.page: self.with_block(page, markdown.markdown()),
        }

    def build(self) -> None:
        """Write both outputs."""
        for path, text in self.outputs().items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            self.logger.info("Wrote %s.", path)

    def stale(self) -> Dict[Path, str]:
        """Return the outputs that are missing or differ from what ``build`` would write.

        Returns:
            Dict[Path, str]: The stale outputs, each with the text it should hold.
        """
        return {
            path: text
            for path, text in self.outputs().items()
            if not path.is_file() or path.read_text(encoding="utf-8") != text
        }
