from __future__ import annotations

# Standard library imports
import re
from datetime import datetime
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Pattern, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.efficiency.parsing.progress_text import ProgressText


class EventReader:
    """The Events and Follow-ups of a ``PROGRESS.md``, counted into the facts of the rework.

    Attributes:
        progress (ProgressText): Reads the text of ``PROGRESS.md``.
        logger (Logger): Logger instance.
    """

    EVENT_KINDS: ClassVar[Tuple[Tuple[str, Pattern[str]], ...]] = (
        ("plan_written", re.compile(r"^Plan written")),
        ("plan_check_failed", re.compile(r"^Plan check failed")),
        ("plan_approved", re.compile(r"^Plan approved")),
        ("plan_changes", re.compile(r"^Plan change")),
        ("push_approved", re.compile(r"^Push approved")),
        ("code_review_start", re.compile(r"^Code review started")),
        ("code_review_end", re.compile(r"^Code review ended")),
        ("code_review_waits", re.compile(r"^Waiting for the person's code review")),
        ("blocked_rounds", re.compile(r"blocking file\(s\) sent to their owners")),
        ("wave_stops", re.compile(r"^Stopped in wave")),
        ("verify_rounds", re.compile(r"^Verify \d+")),
        ("check_stops", re.compile(r"^Stopped: checks failing")),
        ("environment_stops", re.compile(r"^Stopped: environment problem")),
        ("review_full", re.compile(r"^Review \d+ \(full\)")),
        ("review_confirm", re.compile(r"^Review \d+ \(confirm fixes\)")),
        ("review_stops", re.compile(r"^Stopped: blocking review findings")),
        ("waits_harness", re.compile(r"^Waits for the harness fix")),
        ("waits_ticket", re.compile(r"^Waits for T\d")),
        ("work_left", re.compile(r"^Work left uncommitted")),
        ("start_holds", re.compile(r"^Start held: ")),
        ("hook_give_ups", re.compile(r"^Hook gave up on a heavy-work slot")),
    )
    PERSON_BY: ClassVar[Pattern[str]] = re.compile(r"person|👤|coordinator")
    SEEN_AS_APPROVAL: ClassVar[Tuple[str, ...]] = (
        "plan_approved",
        "push_approved",
        "plan_changes",
        "code_review_start",
        "code_review_end",
    )

    def __init__(self, progress: Optional[ProgressText] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            progress (Optional[ProgressText]): Reads the text of ``PROGRESS.md``. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.progress = progress if progress else ProgressText()

    ############################
    # Publicly Exposed Methods #
    ############################

    def events(self, text: str) -> List[Dict[str, str]]:
        """Return the rows of the Events table of a ``PROGRESS.md``: time, event, by, result.

        Args:
            text (str): The text.

        Returns:
            List[Dict[str, str]]: Rows of the Events table of a ``PROGRESS.md``: time, event, by, result.
        """
        self.logger.debug("Returning the rows of the Events table of a ``PROGRESS.md``: time, event, by, result.")
        found: List[Dict[str, str]] = []
        for line in self.progress.section(text, "Events").splitlines():
            if not re.match(r"^\| \d{4}-\d\d-\d\d", line):
                continue
            row = line.strip().strip("|").split("|")
            if len(row) < 4:
                continue
            found.append(
                {
                    "time": row[0].strip(),
                    "event": "|".join(row[1:-2]).strip(),
                    "by": row[-2].strip(),
                    "result": row[-1].strip(),
                }
            )
        return found

    def event_facts(self, rows: List[Dict[str, str]]) -> JsonTypes.Object:
        """Count each kind of event, the blocking findings and blocked files, and the person's waiting times.

        Args:
            rows (List[Dict[str, str]]): The rows.

        Returns:
            JsonTypes.Object: Count each kind of event, the blocking findings and blocked files, and the person's waiting times.
        """  # noqa: E501
        self.logger.debug(
            "Counting each kind of event, the blocking findings and blocked files, and the person's waiting times."
        )
        counts: Dict[str, int] = {name: 0 for name, _ in self.EVENT_KINDS}
        blocking = 0
        blocked_files = 0
        verify_failed = 0
        person: List[str] = []
        harness_waits: List[int] = []
        plan_wait: Optional[int] = None
        review_waits: List[int] = []
        review_times: List[int] = []
        reviewing: Optional[datetime] = None
        written: Optional[datetime] = None
        approved_at = ""
        holds: List[str] = []
        give_up_s: List[int] = []
        waiting: Optional[datetime] = None
        for row in rows:
            kind = next((name for name, pattern in self.EVENT_KINDS if pattern.search(row["event"])), "")
            if kind:
                counts[kind] += 1
            when = self.progress.moment(row["time"])
            if kind == "plan_written" and written is None:
                written = when
            if kind == "plan_approved" and not approved_at:
                approved_at = row["time"]
            if kind == "start_holds":
                holds.append(row["event"].partition(": ")[2])
            if kind == "hook_give_ups":
                found = re.search(r"after (\d+) s", row["event"])
                give_up_s.append(int(found.group(1)) if found else 0)
            if kind == "plan_approved" and plan_wait is None:
                plan_wait = self.progress.minutes_between(written, when)
            if kind == "code_review_waits":
                waiting = when
            if kind == "push_approved" and waiting is not None:
                gap = self.progress.minutes_between(waiting, when)
                if gap is not None:
                    review_waits.append(gap)
                waiting = None
            if kind == "code_review_start":
                reviewing = when
            if kind == "code_review_end" and reviewing is not None:
                took = self.progress.minutes_between(reviewing, when)
                if took is not None:
                    review_times.append(took)
                reviewing = None
            if kind in ("review_full", "review_confirm"):
                found = re.search(r"(\d+) blocking", row["result"])
                blocking += int(found.group(1)) if found else 0
            if kind == "blocked_rounds":
                found = re.search(r"(\d+) blocking file", row["event"])
                blocked_files += int(found.group(1)) if found else 0
            if kind == "verify_rounds" and "❌" in row["result"]:
                verify_failed += 1
            if kind == "waits_harness":
                harness_waits += [int(n) for n in re.findall(r"#(\d+)", row["event"])]
            if self.PERSON_BY.search(row["by"]) and kind not in self.SEEN_AS_APPROVAL:
                text = row["event"] if len(row["event"]) <= 220 else row["event"][:220].rsplit(" ", 1)[0] + " …"
                person.append(f"{row['time']} {text}")
        return {
            "counts": counts,  # type: ignore
            "blocking_findings": blocking,
            "blocked_files": blocked_files,
            "verify_failed": verify_failed,
            "person_actions": person,  # type: ignore
            "harness_waits": harness_waits,  # type: ignore
            "plan_wait_min": plan_wait,
            "approved_at": approved_at,
            "holds": holds,  # type: ignore
            "hook_give_up_s": give_up_s,  # type: ignore
            "code_review_wait_min": review_waits,  # type: ignore
            "code_review_min": review_times,  # type: ignore
        }

    def follow_ups(self, text: str) -> Tuple[int, int]:
        """Return the follow-ups of ``PROGRESS.md``, and how many of them name a harness file (``.claude/``).

        Args:
            text (str): The text.

        Returns:
            Tuple[int, int]: Follow-ups of ``PROGRESS.md``, and how many of them name a harness file (``.claude/``).
        """
        self.logger.debug(
            "Returning the follow-ups of ``PROGRESS.md``, and how many of them name a harness file (``.claude/``)."
        )
        rows = [
            row
            for row in self.progress.table_rows(self.progress.section(text, "Follow-ups"))
            if row and row[0] != "File"
        ]
        return len(rows), sum(1 for row in rows if ".claude/" in row[0])
