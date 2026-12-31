from __future__ import annotations

# Standard library imports
import json
from datetime import datetime, timedelta
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.efficiency.collect.phase_measures import PhaseMeasures
from bootstrap_harness.reports.efficiency.parsing.coordinator_reader import CoordinatorReader
from bootstrap_harness.reports.efficiency.parsing.document_reader import DocumentReader
from bootstrap_harness.reports.efficiency.parsing.event_reader import EventReader
from bootstrap_harness.reports.efficiency.parsing.progress_text import ProgressText
from bootstrap_harness.reports.efficiency.parsing.timings_reader import TimingsReader
from bootstrap_harness.reports.efficiency.queue.phase_queues import PhaseQueues
from bootstrap_harness.reports.efficiency.repository.github_reader import GithubReader
from bootstrap_harness.reports.efficiency.repository.history_reader import HistoryReader
from bootstrap_harness.reports.phases.phase_numbers import PhaseNumbers
from bootstrap_harness.tickets.group.done_tickets import DoneTickets
from bootstrap_harness.tickets.start.ticket_graph_file import TicketGraphFile


class PhaseCollector:
    """Every fact of a finished phase that the repository holds, and GitHub when it is reachable (TKT-30).

    Attributes:
        progress (ProgressText): Reads the text of ``PROGRESS.md``.
        timings_reader (TimingsReader): Reads the timings of a ticket.
        event_reader (EventReader): Reads the events and the follow-ups of a ticket.
        coordinator_reader (CoordinatorReader): Reads the coordinator's work of the phase.
        documents (DocumentReader): Reads the other documents of a ticket.
        history (HistoryReader): Reads the history of ``develop``.
        github (GithubReader): Reads the pull requests.
        measures (PhaseMeasures): The sums and chains of the phase.
        queues (PhaseQueues): What the tickets waited for (TKT-30).
        numbers (PhaseNumbers): The phases of the tickets.
        graph_file (TicketGraphFile): The ticket graph.
        done (DoneTickets): The definition of done, which also finds ``develop``.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is invented** (TKT-8): a fact the repository or GitHub does not hold is ``not known``.
        - Times read from ``PROGRESS.md`` are the local times of the machine that wrote them.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the collector, with the readers it needs.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.progress = ProgressText()
        self.timings_reader = TimingsReader(self.progress)
        self.event_reader = EventReader(self.progress)
        self.coordinator_reader = CoordinatorReader(self.progress)
        self.documents = DocumentReader(self.progress)
        self.history = HistoryReader(progress=self.progress)
        self.github = GithubReader(self.progress)
        self.measures = PhaseMeasures()
        self.numbers = PhaseNumbers()
        self.graph_file = TicketGraphFile()
        self.done = DoneTickets()
        self.queues = PhaseQueues()

    ############################
    # Publicly Exposed Methods #
    ############################

    def collect(self, root: Path, number: int, offline: bool = False) -> JsonTypes.Object:
        """Return every fact of phase ``number`` that the repository holds (and GitHub, unless ``offline``).

        Args:
            root (Path): The root.
            number (int): The number.
            offline (bool): The offline.

        Returns:
            JsonTypes.Object: Every fact of phase ``number`` that the repository holds (and GitHub, unless ``offline``).
        """  # noqa: E501
        self.logger.debug(
            "Returning every fact of phase ``number`` that the repository holds (and GitHub, unless ``offline``)."
        )
        tickets = self.graph_file.graph(root)
        members = self.numbers.phases_of(tickets.keys()).get(number, [])
        hours = (
            json.loads(
                (root / "docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json").read_text(encoding="utf-8")
            ).get("hours", {})
            if (root / "docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json").is_file()
            else {}
        )
        ref = self.done.ledger.develop_ref(root)
        history = self.history.merges(root, ref)
        merge_of: Dict[str, JsonTypes.Object] = {}
        for merge in history:
            for ticket in self.history.merged_tickets_of(merge):
                merge_of.setdefault(ticket, merge)
        repo = "" if offline else self.github.repository_name(root)
        github_known = bool(repo) and self.github.gh(root, "auth", "status") is not None
        rows: List[JsonTypes.Object] = []
        kinds: Dict[str, JsonTypes.Object] = {}
        phases_time: Dict[str, int] = {}
        workflows: Dict[str, int] = {}
        model_tokens: Dict[str, Dict[str, int]] = {}
        spans: List[Tuple[datetime, datetime]] = []
        run_spans: List[Tuple[datetime, datetime]] = []
        build_spans: List[Tuple[datetime, datetime]] = []
        for ticket in members:
            folder = root / "docs" / "tickets" / ticket
            progress_text = (
                (folder / "PROGRESS.md").read_text(encoding="utf-8") if (folder / "PROGRESS.md").is_file() else ""
            )
            timing = self.timings_reader.timings(progress_text)
            ticket_events = self.event_reader.event_facts(self.event_reader.events(progress_text))
            follow, harness_follow = self.event_reader.follow_ups(progress_text)
            retries = 0
            built: Optional[datetime] = None
            for run in timing["run_list"]:  # type: ignore
                workflows[str(run["workflow"])] = workflows.get(str(run["workflow"]), 0) + 1  # type: ignore
                run_start = self.progress.moment(str(run["start"]))  # type: ignore
                if run["workflow"] == "ticket-run" and run_start and (built is None or run_start < built):  # type: ignore
                    built = run_start
                if run_start and run["elapsed_s"] is not None:  # type: ignore
                    run_spans.append((run_start, run_start + timedelta(seconds=int(run["elapsed_s"]))))  # type: ignore
                    if run["workflow"] == "ticket-run":  # type: ignore
                        build_spans.append(run_spans[-1])
                for stage in run["phases"]:  # type: ignore
                    phases_time[f"{run['workflow']} · {stage['phase']}"] = phases_time.get(  # type: ignore
                        f"{run['workflow']} · {stage['phase']}",  # type: ignore
                        0,  # type: ignore
                    ) + (stage["elapsed_s"] or 0)  # type: ignore
                seen: Set[str] = set()
                for step in run["steps"]:  # type: ignore
                    kind, fix = self.documents.step_kind(str(step["label"]))  # type: ignore
                    bucket = kinds.setdefault(
                        kind,
                        {"steps": 0, "failed": 0, "fixes": 0, "agent_s": 0, "tokens": {}, "models": [], "min_total": 0},
                    )
                    bucket["steps"] += 1  # type: ignore
                    bucket["failed"] += 1 if step["icon"] == "❌" else 0  # type: ignore
                    bucket["fixes"] += 1 if fix else 0  # type: ignore
                    bucket["agent_s"] += step["elapsed_s"] or 0  # type: ignore
                    self.measures.add(bucket["tokens"], step["tokens"])  # type: ignore
                    smallest = int(step["tokens"].get("total", 0))  # type: ignore
                    if smallest and (not bucket["min_total"] or smallest < bucket["min_total"]):  # type: ignore
                        bucket["min_total"] = smallest
                    if step["model"] not in bucket["models"]:  # type: ignore
                        bucket["models"].append(step["model"])  # type: ignore
                    task = DocumentReader.STEP_LABEL.match(str(step["label"]))  # type: ignore
                    if task and not fix:
                        retries += 1 if task.group(1) in seen else 0
                        seen.add(task.group(1))
            for model, used in timing["by_model"].items():  # type: ignore
                self.measures.add(model_tokens.setdefault(model, {}), used)  # type: ignore
            merge = merge_of.get(ticket)  # type: ignore
            started = self.progress.moment(str(timing["started"]))
            merged_at = self.progress.local(str(merge["date"])) if merge else None
            if started and merged_at:
                spans.append((started, merged_at))
            ci: Optional[JsonTypes.Object] = None
            if merge and merge.get("pr") and github_known:
                ci = self.github.pull_request(root, repo, int(merge["pr"]), with_checks=True)  # type: ignore
            size = str(tickets.get(ticket, {}).get("size", ""))
            estimate = hours.get("agent", {}).get(size) if isinstance(hours.get("agent"), dict) else None
            rows.append(
                {
                    "ticket": ticket,
                    "title": self.documents.title(folder, ticket),
                    "size": size,
                    "estimate_agent_s": int(float(estimate) * 3600) if estimate is not None else None,
                    "timings": {key: value for key, value in timing.items() if key != "run_list"},
                    "events": ticket_events,
                    "approval_to_build_min": self.progress.minutes_between(
                        self.progress.moment(str(ticket_events["approved_at"])), built
                    ),
                    "queues": self.queues.ticket(root, ticket),
                    "retries": retries,
                    "follow_ups": follow,
                    "harness_follow_ups": harness_follow,
                    "review": self.documents.review(
                        (folder / "REVIEW.md").read_text(encoding="utf-8") if (folder / "REVIEW.md").is_file() else ""
                    ),
                    "plan": self.documents.plan(
                        (folder / "PLAN.md").read_text(encoding="utf-8") if (folder / "PLAN.md").is_file() else ""
                    ),
                    "evidences": len(list((folder / "tests-evidences").iterdir()))
                    if (folder / "tests-evidences").is_dir()
                    else 0,
                    "merge": {
                        "sha": merge["sha"],
                        "date": str(self.progress.local(str(merge["date"])) or ""),
                        "pr": merge["pr"],
                        "subject": merge["subject"],
                        "by_automerge": not str(merge["subject"]).startswith("Merge pull request"),
                    }
                    if merge
                    else None,
                    "ci": ci,
                }
            )
        starts = [start for start, _ in spans] + [
            self.progress.moment(str(r["timings"]["started"]))  # type: ignore
            for r in rows
            if not r["merge"]  # type: ignore
        ]  # type: ignore
        starts = [start for start in starts if start]
        ends = [end for _, end in spans]
        window_start = min(starts) if starts else None
        window_end = max(ends) if ends and len(ends) == len(members) else None
        next_members = self.numbers.phases_of(tickets.keys()).get(number + 1, [])
        next_starts = []
        for ticket in next_members:
            path = root / "docs" / "tickets" / ticket / "PROGRESS.md"
            if path.is_file():
                next_starts.append(
                    self.progress.moment(str(self.timings_reader.timings(path.read_text(encoding="utf-8"))["started"]))
                )
        next_start = min((start for start in next_starts if start), default=None)
        gaps: List[JsonTypes.Object] = []
        for merge in history:
            when = self.progress.local(str(merge["date"]))
            kind = self.history.merge_kind(merge)
            if when is None or window_start is None or when < window_start:
                continue
            during = window_end is None or when <= window_end
            if not during and next_start is not None and when >= next_start:
                continue
            own = [c for c in merge["commits"] if str(c["subject"]).startswith(("Harness:", "CI:"))]  # type: ignore
            if kind not in ("harness", "ci", "fix") and not own:
                continue
            first = min(  # type: ignore
                (self.progress.local(str(c["date"])) for c in merge["commits"] if self.progress.local(str(c["date"]))),  # type: ignore
                default=None,
            )  # type: ignore
            pr_facts = (
                self.github.pull_request(root, repo, int(merge["pr"]), with_checks=False)  # type: ignore
                if github_known and merge["pr"]
                else None
            )  # type: ignore
            waited = sorted(
                str(r["ticket"])
                for r in rows
                if merge["pr"] and merge["pr"] in r["events"]["harness_waits"]  # type: ignore
            )
            gaps.append(
                {
                    "when": "during" if during else "after",
                    "kind": kind if kind in ("harness", "ci", "fix") else "carried by a ticket merge",
                    "sha": merge["sha"],
                    "date": str(when),
                    "pr": merge["pr"],
                    "subject": merge["subject"],
                    "files": merge["files"] if kind in ("harness", "ci", "fix") else None,
                    "lines": merge["lines"] if kind in ("harness", "ci", "fix") else None,
                    "commits": [c["subject"] for c in (merge["commits"] if kind in ("harness", "ci", "fix") else own)],  # type: ignore
                    "first_commit_to_merge_min": self.progress.minutes_between(first, when),
                    "open_to_merge_min": pr_facts.get("open_to_merge_min") if pr_facts else None,
                    "tickets_waiting": waited,  # type: ignore
                }
            )
        work_file = root / "docs" / "tickets" / CoordinatorReader.WORK_FILE.format(number=number)
        contexts = [r["timings"]["context_first_call"] for r in rows if r["timings"].get("context_first_call")]  # type: ignore
        medians = sorted(int(c["median"]) for c in contexts)  # type: ignore
        deps = {t: [d for d in tickets.get(t, {}).get("deps", []) if d in members] for t in members}  # type: ignore
        weight = {str(r["ticket"]): int(r["timings"]["agent_s"] or 0) for r in rows}  # type: ignore
        chain, chain_s = self.measures.critical_path(members, deps, weight)
        return {
            "phase": f"P{number}",
            "name": self.documents.phase_name(root, number),
            "tickets": rows,  # type: ignore
            "window": {
                "start": str(window_start or ""),
                "end": str(window_end or ""),
                "wall_s": int((window_end - window_start).total_seconds()) if window_start and window_end else None,
                "most_tickets_at_once": self.measures.most_at_once(spans),
                "most_plan_or_run_at_once": self.measures.most_at_once(run_spans),
                "most_ticket_runs_at_once": self.measures.most_at_once(build_spans),
                "busy_s": self.measures.busy_seconds(run_spans),
            },
            "critical_path": {"tickets": chain, "agent_s": chain_s},  # type: ignore
            "queues": self.queues.phase(root, members, window_start, window_end),
            "kinds": kinds,  # type: ignore
            "workflow_phases_s": phases_time,  # type: ignore
            "workflows": workflows,  # type: ignore
            "tokens_by_model": model_tokens,  # type: ignore
            "gaps": gaps,  # type: ignore
            "github": "known" if github_known else "not known",
            "context_bytes": self.history.context_bytes(root, ref),  # type: ignore
            "context_first_call": {
                "smallest": min(int(c["smallest"]) for c in contexts),  # type: ignore
                "median_of_tickets": medians[len(medians) // 2],
                "largest": max(int(c["largest"]) for c in contexts),  # type: ignore
                "tickets": len(contexts),
            }
            if contexts
            else None,
            "coordinator": self.coordinator_reader.coordinator(
                work_file.read_text(encoding="utf-8") if work_file.is_file() else ""
            ),
            "develop": ref,
        }
