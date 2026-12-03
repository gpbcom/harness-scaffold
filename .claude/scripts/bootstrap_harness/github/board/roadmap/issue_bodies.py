from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional, Tuple, cast

# First-party imports
from bootstrap_harness.github.board.board_config import BoardConfig
from bootstrap_harness.github.board.roadmap.board_roadmap import BoardRoadmap
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.roadmap.ticket_text import TicketText


class IssueBodies:
    """The title, the body and the labels of every issue of the board, written from the roadmap and the ticket graph.

    Attributes:
        config (BoardConfig): Where the board lives.
        roadmap (BoardRoadmap): The roadmap, which makes the links of a cell absolute.
        graph (JsonTypes.Object): The ticket graph.
        phases (List[Dict[str, str]]): The phases of the roadmap.
        epics (List[Dict[str, str]]): The epics of the roadmap.
        tickets (List[Dict[str, str]]): The tickets of the roadmap.
        critical (List[str]): The tickets of the critical path.
        text (TicketText): The reading of tickets and cells.
        by_id (Dict[str, Dict[str, str]]): The tickets by ID.
        external (Dict[str, List[str]]): The external items of the graph, by ID.
        logger (Logger): Logger instance.

    Notes:
        Every body ends with the marker ``<!-- erp:id=<ID> -->`` that names the issue's phase, epic or ticket.
    """

    def __init__(
        self,
        config: BoardConfig,
        roadmap: BoardRoadmap,
        graph: JsonTypes.Object,
        phases: List[Dict[str, str]],
        epics: List[Dict[str, str]],
        tickets: List[Dict[str, str]],
        critical: List[str],
        text: Optional[TicketText] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the writer.

        Args:
            config (BoardConfig): Where the board lives.
            roadmap (BoardRoadmap): The roadmap, which makes the links of a cell absolute.
            graph (JsonTypes.Object): The ticket graph.
            phases (List[Dict[str, str]]): The phases of the roadmap.
            epics (List[Dict[str, str]]): The epics of the roadmap.
            tickets (List[Dict[str, str]]): The tickets of the roadmap.
            critical (List[str]): The tickets of the critical path.
            text (Optional[TicketText]): The reading of tickets and cells.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.config = config
        self.roadmap = roadmap
        self.graph = graph
        self.phases = phases
        self.epics = epics
        self.tickets = tickets
        self.critical = critical
        self.text = text if text else TicketText()
        self.by_id = {t["id"]: t for t in tickets}
        self.external = {
            item[0]: item
            for items in cast(Dict[str, List[List[str]]], graph.get("external_items", {})).values()
            for item in items
        }

    ############################
    # Publicly Exposed Methods #
    ############################

    def ticket_body(self, ticket: Dict[str, str]) -> str:
        """Return the body of a ticket's issue, from its roadmap row and its entry of the ticket graph.

        Args:
            ticket (Dict[str, str]): The ticket's row of its phase page.

        Returns:
            str: The Markdown body, ending with the ``erp:id`` marker of the ticket.
        """
        blob = self.config.blob
        info = cast(Dict[str, JsonTypes.Object], self.graph["tickets"])[ticket["id"]]
        phase = next(p for p in self.phases if p["id"] == ticket["phase"])
        lines = [
            "> [!NOTE]",
            (
                f"> Roadmap ticket of [🛣️ {phase['id']}: {phase['name']}]({blob}{ticket['page']}#sprints), "
                f"sprint {ticket['sprint']}, epic {ticket['epic']}. "
                f"Worked by the harness: `/ticket-plan {ticket['id']}`, "
                f"then `/ticket-run {ticket['id']}`."
            ),
            "",
            "### 📦 Delivers",
            "",
            ticket["delivers"],
            "",
        ]
        if ticket["where"]:
            lines += ["### 🗂️ Where", "", ticket["where"], ""]
        lines += ["### ✅ Done when", "", ticket["done_when"], ""]
        if info["deps"]:
            lines += [
                "### ⛓️ Needs",
                "",
                "Shown as **Blocked by** links: " + ", ".join(cast(List[str], info["deps"])) + ".",
                "",
            ]
        if info["external"]:
            links = [
                f"[{e}]({blob}{self.external[e][3]})" if e in self.external else e
                for e in cast(List[str], info["external"])
            ]
            lines += [
                "### 🤝 External acceptance",
                "",
                "Built and tested in the repository first, accepted with " + ", ".join(links) + ".",
                "",
            ]
        lines += [
            (
                f"**Size:** {info['size']} · **Areas:** {info['area'] or '➖'} · "
                f"[⛓️ Parallel plan]({blob}{self.config.PLAN_PAGE})"
            ),
            "",
            f"<!-- erp:id={ticket['id']} -->",
        ]
        self.logger.debug("Wrote the body of the issue of %s.", ticket["id"])
        return "\n".join(lines)

    def epic_body(self, epic: Dict[str, str]) -> str:
        """Return the body of an epic's issue, from its roadmap row.

        Args:
            epic (Dict[str, str]): The epic's row of its phase page.

        Returns:
            str: The Markdown body, ending with the ``erp:id`` marker of the epic.
        """
        return "\n".join(
            [
                "> [!NOTE]",
                f"> Epic of [🛣️ {epic['phase']}]({self.config.blob}{epic['page']}#epics). "
                "Its tickets are its sub-issues.",
                "",
                "### 📦 Delivers",
                "",
                epic["delivers"],
                "",
                "### 🗂️ Where",
                "",
                epic["where"],
                "",
                "### 🧑‍💻 Parallel tasks for the agents",
                "",
                epic["tasks"] or "➖",
                "",
                f"<!-- erp:id={epic['id']} -->",
            ]
        )

    def phase_body(self, phase: Dict[str, str]) -> str:
        """Return the body of a phase's issue, from its phase page.

        Args:
            phase (Dict[str, str]): The phase, with its note, its dates and its page.

        Returns:
            str: The Markdown body, ending with the ``erp:id`` marker of the phase.
        """
        blob = self.config.blob
        self.logger.debug("Wrote the body of the issue of %s.", phase["id"])
        return "\n".join(
            [
                "> [!NOTE]",
                f"> {self.roadmap.absolute(phase['note'], phase['page'])}",
                "",
                (
                    f"**Roadmap dates:** {phase['start']} to {phase['end']} · [🛣️ Phase page]({blob}{phase['page']}) · "
                    f"[⛓️ Parallel plan]({blob}{self.config.PLAN_PAGE})"
                ),
                "",
                "Its epics are its sub-issues.",
                "",
                f"<!-- erp:id={phase['id']} -->",
            ]
        )

    def ticket_order(self) -> List[Dict[str, str]]:
        """Return the tickets with every prerequisite before the tickets that need it.

        Returns:
            List[Dict[str, str]]: The tickets, in order.
        """
        graph_tickets = cast(Dict[str, Dict[str, List[str]]], self.graph["tickets"])
        placed: List[str] = []
        pending = sorted(self.by_id, key=self.text.key)
        while pending:
            for ticket in list(pending):
                if all(d in placed or d not in self.by_id for d in graph_tickets[ticket]["deps"]):
                    placed.append(ticket)
                    pending.remove(ticket)
        self.logger.debug("Ordered %d tickets by prerequisite.", len(placed))
        return [self.by_id[t] for t in placed]

    def expected_issues(self) -> Dict[str, Tuple[str, str, List[str]]]:
        """Return the title, body and roadmap labels of every issue, phases first, tickets in prerequisite order.

        Returns:
            Dict[str, Tuple[str, str, List[str]]]: The title, body and labels of each issue, by ID.
        """
        graph_tickets = cast(Dict[str, JsonTypes.Object], self.graph["tickets"])
        expected: Dict[str, Tuple[str, str, List[str]]] = {}
        for phase in self.phases:
            labels = ["type:phase", f"phase:{phase['id']}"]
            expected[phase["id"]] = (f"{phase['id']}: {phase['name']}", self.phase_body(phase), labels)
        for epic in self.epics:
            labels = ["type:epic", f"phase:{epic['phase']}"]
            expected[epic["id"]] = (f"{epic['id']}: {epic['name']}", self.epic_body(epic), labels)
        for ticket in self.ticket_order():
            info = graph_tickets[ticket["id"]]
            labels = ["type:ticket", f"phase:{ticket['phase']}", f"size:{info['size']}"]
            labels += ["critical-path"] if ticket["id"] in self.critical else []
            labels += ["field"] if info["external"] or "field" in info else []
            expected[ticket["id"]] = (f"{ticket['id']}: {ticket['title']}", self.ticket_body(ticket), labels)
        self.logger.debug("Wrote the expected content of %d issues.", len(expected))
        return expected
