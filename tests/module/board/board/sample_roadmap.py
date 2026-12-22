from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import ClassVar, Dict, List


class SampleRoadmap:
    """Write a small roadmap, two phase pages and their ticket graph, for the tests of the board.

    Attributes:
        PHASES_FOLDER (ClassVar[str]): The folder of the phase pages, relative to the root.
        PAGE_ONE (ClassVar[str]): The first phase page.
        PAGE_TWO (ClassVar[str]): The second phase page.
    """

    PHASES_FOLDER: ClassVar[str] = "docs/specs/00-vision/roadmap/phases"
    PAGE_ONE: ClassVar[str] = "01-p1-foundations.md"
    PAGE_TWO: ClassVar[str] = "02-p2-delivery.md"

    ############################
    # Internal Helpers Methods #
    ############################

    def _page_one(self) -> str:
        """Build the text of the first phase page.

        Returns:
            str: The page.
        """
        return (
            "# 🛣️ P1: Foundations\n\n"
            "| Epic | Title | Goal | Done when | Tickets | Status |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| E1.1 | Setup | Set up | Set | T1.01 to T1.02 | open |\n"
            "| E1.2 | Config | Configure | Configured | T1.03, T1.04 | open |\n\n"
            '### <a id="s1"></a>S1: First sprint\n\n'
            "| Ticket | Delivers | Where | Done when |\n"
            "| --- | --- | --- | --- |\n"
            "| T1.01 Repository | Repository | `src/a/` | Repository exists |\n"
            "| T1.02 Settings | Settings | `src/b/` | Settings load |\n"
            "| T1.03 Loader | Loader | `src/c/` | Loader works |\n"
            "| T1.04 Checks | Checks | `src/d/` | Checks pass |\n"
        )

    def _page_two(self, orphan_ticket: bool) -> str:
        """Build the text of the second phase page.

        Args:
            orphan_ticket (bool): Whether to add a ticket row that no epic lists.

        Returns:
            str: The page.
        """
        orphan = "| T2.03 Orphan | Orphan | `src/f/` | Orphan done |\n" if orphan_ticket else ""
        return (
            "# 🛣️ P2: Delivery\n\n"
            "| Epic | Title | Goal | Done when | Tickets | Status |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| E2.1 | Ship | Ship it | Shipped | T2.01 to T2.02 | open |\n\n"
            '### <a id="s2"></a>S2: Second sprint\n\n'
            "| Ticket | Delivers | Where | Done when |\n"
            "| --- | --- | --- | --- |\n"
            "| T2.01 Package | Package | `src/e/` | Package built |\n"
            "| T2.02 Release | Release | `src/e/` | Release made |\n" + orphan
        )

    def _graph(self, unknown_prerequisite: bool, orphan_ticket: bool) -> str:
        """Build the text of the ticket graph.

        Args:
            unknown_prerequisite (bool): Whether T2.02 also depends on a ticket that has no row.
            orphan_ticket (bool): Whether to add the entry of the orphan ticket.

        Returns:
            str: The graph, as JSON.
        """
        deps: Dict[str, List[str]] = {
            "T1.01": [],
            "T1.02": ["T1.01"],
            "T1.03": ["T1.04"],
            "T1.04": [],
            "T2.01": ["T1.02", "T1.04"],
            "T2.02": ["T2.01"],
        }
        if unknown_prerequisite:
            deps["T2.02"].append("T9.99")
        if orphan_ticket:
            deps["T2.03"] = []
        return json.dumps({"tickets": {key: {"deps": value} for key, value in deps.items()}}, indent=2)

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, root: Path, unknown_prerequisite: bool = False, orphan_ticket: bool = False) -> Path:
        """Write the phase pages and the ticket graph under a root.

        Args:
            root (Path): The project root.
            unknown_prerequisite (bool): Add ``T9.99`` to the prerequisites of ``T2.02``.
            orphan_ticket (bool): Add a ticket row that no epic lists, with a graph entry.

        Returns:
            Path: The phases folder.
        """
        phases = root / self.PHASES_FOLDER
        (phases / "gantt").mkdir(parents=True, exist_ok=True)
        (phases / self.PAGE_ONE).write_text(self._page_one(), encoding="utf-8")
        (phases / self.PAGE_TWO).write_text(self._page_two(orphan_ticket), encoding="utf-8")
        (phases / "gantt" / "ticket-graph.json").write_text(
            self._graph(unknown_prerequisite, orphan_ticket), encoding="utf-8"
        )
        return phases
