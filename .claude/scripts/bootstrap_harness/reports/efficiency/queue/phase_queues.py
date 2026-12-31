from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.checks.verdicts.times_file import CheckTimesFile
from bootstrap_harness.hooks.touched.slot.give_up_record import SlotGiveUpRecord
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.record.wait_log import WaitLog
from bootstrap_harness.reports.progress.progress_format import ProgressFormat
from bootstrap_harness.throttle.api_throttle import ApiThrottle
from bootstrap_harness.throttle.throttle_state_file import ThrottleStateFile


class PhaseQueues:
    """What the tickets of a phase waited for, and where their checks' time went (TKT-30).

    Attributes:
        state (ThrottleStateFile): Finds the throttle's folder and the repository's identity.
        give_ups (SlotGiveUpRecord): Finds the record of the hooks of no known ticket.
        progress_format (ProgressFormat): Writes the durations.
        logger (Logger): Logger instance.

    Notes:
        - The times of the checks and the events of a ticket are in its folder, so every machine reads them. The
          throttle's record and the hooks' record are on the machine that waited: without them, the figure is
          ``not known`` (TKT-8).
    """

    def __init__(
        self,
        state: Optional[ThrottleStateFile] = None,
        give_ups: Optional[SlotGiveUpRecord] = None,
        progress_format: Optional[ProgressFormat] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            state (Optional[ThrottleStateFile]): Finds the throttle's folder. Defaults to a new one.
            give_ups (Optional[SlotGiveUpRecord]): Finds the hooks' record. Defaults to a new one.
            progress_format (Optional[ProgressFormat]): Writes the durations. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.state = state if state else ThrottleStateFile()
        self.give_ups = give_ups if give_ups else SlotGiveUpRecord()
        self.progress_format = progress_format if progress_format else ProgressFormat()

    ############################
    # Internal Helpers Methods #
    ############################

    def _number(self, value: JsonTypes.Value) -> float:
        """Return a number read from a record, 0 for anything else.

        Args:
            value (JsonTypes.Value): The value read.

        Returns:
            float: The number.
        """
        return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else 0.0

    def _within(self, at: float, start: Optional[datetime], end: Optional[datetime]) -> bool:
        """Tell whether a moment falls in the window of the phase.

        Args:
            at (float): The moment, in seconds since the epoch.
            start (Optional[datetime]): The start of the window, None when no ticket started.
            end (Optional[datetime]): Its end, None while a ticket is left.

        Returns:
            bool: True when it does.
        """
        if start is None:
            return False
        moment = datetime.fromtimestamp(at)
        return moment >= start and (end is None or moment <= end)

    def _tally(self, path: Optional[Path], rows: List[JsonTypes.Object]) -> Optional[JsonTypes.Object]:
        """Return the count and the sum of the waits of a record.

        Args:
            path (Optional[Path]): The record.
            rows (List[JsonTypes.Object]): The waits of the phase.

        Returns:
            Optional[JsonTypes.Object]: ``waits`` and ``waited_s``, or None when the machine holds no record.
        """
        if path is None or not path.is_file():
            return None
        return {"waits": len(rows), "waited_s": round(sum(self._number(row.get("waited_s")) for row in rows))}

    ############################
    # Publicly Exposed Methods #
    ############################

    def ticket(self, root: Path, ticket: str) -> JsonTypes.Object:
        """Return the runs of a ticket's code checks: their count, slot waits and time by check.

        Args:
            root (Path): The checkout.
            ticket (str): The ticket ID.

        Returns:
            JsonTypes.Object: ``verify_runs``, ``slot_wait_s`` and ``checks``, the seconds of each check by name.
        """
        runs = CheckTimesFile(root).runs(ticket)
        checks: Dict[str, float] = {}
        for run in runs:
            listed = run.get("checks")
            for check in listed if isinstance(listed, list) else []:
                if isinstance(check, dict):
                    name = str(check.get("name"))
                    checks[name] = round(checks.get(name, 0.0) + self._number(check.get("duration_s")), 1)
        self.logger.debug("Read %d runs of checks of %s.", len(runs), ticket)
        return {
            "verify_runs": len(runs),
            "slot_wait_s": round(sum(self._number(run.get("slot_wait_s")) for run in runs)),
            "checks": dict(checks),
        }

    def phase(
        self, root: Path, members: List[str], start: Optional[datetime], end: Optional[datetime]
    ) -> JsonTypes.Object:
        """Return the waits of the phase that the machine recorded outside the ticket folders.

        Args:
            root (Path): The checkout.
            members (List[str]): The tickets of the phase.
            start (Optional[datetime]): The start of the phase's window.
            end (Optional[datetime]): Its end.

        Returns:
            JsonTypes.Object: ``throttle`` and ``hook_no_ticket``, each None when the machine holds no record.

        Notes:
            A throttle wait counts when its ticket is one of the phase's, or, of no known ticket, when it falls in the
            phase's window; a wait of another repository never counts.
        """
        folder = self.state.location(root, make=False)
        throttle_path = folder / ApiThrottle.WAITS if folder is not None else None
        identity = self.state.repository_id(root)
        waits = [
            row
            for row in (WaitLog(throttle_path).read() if throttle_path is not None else [])
            if row.get("repository") == identity
            and (
                row.get("ticket") in members
                or (not row.get("ticket") and self._within(self._number(row.get("at")), start, end))
            )
        ]
        hook_path = self.give_ups.log_path(root)
        hooks = [
            row
            for row in (WaitLog(hook_path).read() if hook_path is not None else [])
            if self._within(self._number(row.get("at")), start, end)
        ]
        self.logger.debug("The phase holds %d throttle waits and %d hook give-ups.", len(waits), len(hooks))
        return {"throttle": self._tally(throttle_path, waits), "hook_no_ticket": self._tally(hook_path, hooks)}

    def lines(self, facts: JsonTypes.Object) -> List[str]:
        """Return the Queues section of the collector's Markdown.

        Args:
            facts (JsonTypes.Object): The facts of the phase.

        Returns:
            List[str]: The lines of the section.
        """
        span = self.progress_format.span
        out = [
            "",
            "## Queues",
            "",
            "| Ticket | Verify runs timed | Slot wait | Hook give-ups | Approval to first build | Held by |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        checks: Dict[str, float] = {}
        rows = facts["tickets"]
        for row in rows if isinstance(rows, list) else []:
            queues, events = row["queues"], row["events"]  # type: ignore
            for name, seconds in queues["checks"].items():  # type: ignore
                checks[name] = checks.get(name, 0.0) + self._number(seconds)
            waits = events["hook_give_up_s"]  # type: ignore
            gave_up = f"{len(waits)} ({span(sum(waits))})" if waits else "none"  # type: ignore
            to_build = row["approval_to_build_min"]  # type: ignore
            out.append(
                f"| {row['ticket']} | {queues['verify_runs']} | "  # type: ignore
                f"{span(queues['slot_wait_s']) if queues['verify_runs'] else 'not known'} | {gave_up} | "  # type: ignore
                f"{'not known' if to_build is None else span(to_build * 60)} | "  # type: ignore
                f"{'; '.join(events['holds']).replace('|', '/') or 'nothing'} |"  # type: ignore
            )
        out += ["", "| Check | Time over the timed runs |", "| --- | --- |"]
        for name, seconds in sorted(checks.items(), key=lambda item: -item[1]):
            out.append(f"| {name} | {span(round(seconds))} |")
        if not checks:
            out.append("| not known | not known |")
        queues = facts["queues"]
        for label, key in (("API throttle waits", "throttle"), ("Hook give-ups of no ticket", "hook_no_ticket")):
            found = queues[key] if isinstance(queues, dict) else None
            text = f"{found['waits']}, {span(found['waited_s'])} in all" if isinstance(found, dict) else "not known"
            out += ["", f"{label}: {text}."]
        self.logger.debug("Wrote the queues of %d tickets.", len(rows) if isinstance(rows, list) else 0)
        return out
