from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.efficiency.parsing.coordinator_reader import CoordinatorReader
from bootstrap_harness.reports.efficiency.queue.phase_queues import PhaseQueues
from bootstrap_harness.reports.efficiency.render.facts_figures import FactsFigures
from bootstrap_harness.reports.progress.progress_format import ProgressFormat


class FactsRenderer:
    """The facts of a phase as the Markdown tables its harness-efficiency report is written from.

    Attributes:
        figures (FactsFigures): The small figures of the tables.
        progress_format (ProgressFormat): Writes the durations.
        logger (Logger): Logger instance.

    Notes:
        The report is written from these tables and never from memory (TKT-8): a figure that is not known reads
        ``not known``.
    """

    def __init__(
        self,
        figures: Optional[FactsFigures] = None,
        progress_format: Optional[ProgressFormat] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the renderer.

        Args:
            figures (Optional[FactsFigures]): The small figures of the tables. Defaults to a new one.
            progress_format (Optional[ProgressFormat]): Writes the durations. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.progress_format = progress_format if progress_format else ProgressFormat()
        self.figures = figures if figures else FactsFigures(self.progress_format)

    ############################
    # Publicly Exposed Methods #
    ############################

    def totals_row(self, rows: List[JsonTypes.Object]) -> str:
        """Return the **All** row of the rework table: the sums over the phase's tickets, the waits as total and count.

        Args:
            rows (List[JsonTypes.Object]): The rows.

        Returns:
            str: **All** row of the rework table: the sums over the phase's tickets, the waits as total and count.
        """
        self.logger.debug("Returning the **All** row of the rework table.")
        plan_waits = [int(r["events"]["plan_wait_min"]) for r in rows if r["events"]["plan_wait_min"] is not None]  # type: ignore
        review_waits = [int(w) for r in rows for w in r["events"]["code_review_wait_min"]]  # type: ignore
        review_times = [int(w) for r in rows for w in r["events"].get("code_review_min", [])]  # type: ignore
        return (
            f"| **All** | {self.figures.total(rows, 'events', 'verify_failed')}/{self.figures.total(rows, 'events', 'counts', 'verify_rounds')} | "  # noqa: E501
            f"{self.figures.total(rows, 'events', 'counts', 'check_stops')} | {self.figures.total(rows, 'events', 'counts', 'environment_stops')} | "  # noqa: E501
            f"{self.figures.total(rows, 'events', 'counts', 'blocked_rounds')} ({self.figures.total(rows, 'events', 'blocked_files')}) | "  # noqa: E501
            f"{self.figures.total(rows, 'events', 'counts', 'wave_stops')} | {self.figures.total(rows, 'events', 'counts', 'review_full')}/"  # noqa: E501
            f"{self.figures.total(rows, 'events', 'counts', 'review_confirm')} | {self.figures.total(rows, 'events', 'blocking_findings')} | "  # noqa: E501
            f"{self.figures.total(rows, 'events', 'counts', 'review_stops')} | {self.figures.total(rows, 'events', 'counts', 'plan_changes')} | "  # noqa: E501
            f"{self.figures.total(rows, 'events', 'counts', 'waits_ticket')}/{self.figures.total(rows, 'events', 'counts', 'waits_harness')} | "  # noqa: E501
            f"{self.figures.total(rows, 'events', 'person_actions')} | {self.figures.minutes(sum(plan_waits))} over {len(plan_waits)} | "  # noqa: E501
            f"{self.figures.minutes(sum(review_waits))} over {len(review_waits)} | "
            f"{(self.figures.minutes(sum(review_times)) + f' over {len(review_times)}') if review_times else 'not known'} | "  # noqa: E501
            f"{self.figures.total(rows, 'follow_ups')} ({self.figures.total(rows, 'harness_follow_ups')}) | "
            f"{self.figures.total(rows, 'review', 'assumptions')} | {self.figures.total(rows, 'evidences')} |"
        )

    def ci_summary(self, rows: List[JsonTypes.Object]) -> str:
        """Return one line on the tickets' pull requests: how many, how many commits, how many with a failing check.

        Args:
            rows (List[JsonTypes.Object]): The rows.

        Returns:
            str: One line on the tickets' pull requests: how many, how many commits, how many with a failing check.
        """
        self.logger.debug("Returning one line on the tickets' pull requests.")
        seen: Dict[int, JsonTypes.Object] = {}
        for r in rows:
            merge = r["merge"]
            if isinstance(merge, dict) and merge.get("pr") and isinstance(r["ci"], dict):
                seen[int(merge["pr"])] = r["ci"]  # type: ignore
        if not seen:
            return "Distinct pull requests: not known (no GitHub)."
        failing = sorted(number for number, ci in seen.items() if ci.get("failing"))
        commits = sum(int(ci.get("commits", 0)) for ci in seen.values())  # type: ignore
        waits = [int(ci["open_to_merge_min"]) for ci in seen.values() if ci.get("open_to_merge_min") is not None]  # type: ignore
        return (
            f"Distinct pull requests: {len(seen)} · commits pushed: {commits} · with a failing check run: {len(failing)} "  # noqa: E501
            f"({', '.join(f'#{n}' for n in failing) or 'none'}) · open to merge: {self.figures.minutes(sum(waits))} in all, "  # noqa: E501
            f"{self.figures.minutes(max(waits)) if waits else 'not known'} at most."
        )

    def coordinator_lines(self, facts: JsonTypes.Object) -> List[str]:
        """Return the section of the coordinator's work: the main session and its helper agents, by kind of branch.

        Args:
            facts (JsonTypes.Object): The facts.

        Returns:
            List[str]: Section of the coordinator's work: the main session and its helper agents, by kind of branch.
        """
        self.logger.debug("Returning the section of the coordinator's work.")
        work: JsonTypes.Object = facts["coordinator"]  # type: ignore
        name = CoordinatorReader.WORK_FILE.format(number=str(facts["phase"])[1:])
        out = ["", f"## Coordinator's work (`docs/tickets/{name}`)", ""]
        if not work.get("found"):
            command = f"python3 .claude/scripts/reports/progress.py coordinator --phase {facts['phase']} --write"
            return [*out, f"Not known: run `{command}` on the machine that holds the transcripts."]
        out += [
            f"From {work['from']} to {work['to']}: {work['sessions']} main sessions, {work['agents']} helper agents, "
            f"{self.progress_format.span(work['active_s']) if work['active_s'] is not None else 'not known'} active, {self.figures.k(int(work['tokens_total']))} tokens.",  # type: ignore  # noqa: E501
            "",
            "| Work | Active time | Tokens | Share of the phase's ticket tokens |",
            "| --- | --- | --- | --- |",
        ]
        rows: List[JsonTypes.Object] = facts["tickets"]  # type: ignore
        ticket_tokens = sum(int(r["timings"]["tokens_total"]) for r in rows)  # type: ignore
        kinds: Dict[str, JsonTypes.Object] = work["work"]  # type: ignore
        for kind, used in kinds.items():
            spent = int(used["tokens"].get("total", 0))  # type: ignore
            active = self.progress_format.span(used["active_s"]) if used["active_s"] is not None else "?"  # type: ignore
            out.append(f"| {kind} | {active} | {self.figures.k(spent)} | {self.figures.pct(spent, ticket_tokens)} |")
        return out

    def render(self, facts: JsonTypes.Object) -> str:
        """Return the facts as Markdown tables, the data every number of the report comes from.

        Args:
            facts (JsonTypes.Object): The facts.

        Returns:
            str: Facts as Markdown tables, the data every number of the report comes from.
        """
        self.logger.debug("Returning the facts as Markdown tables, the data every number of the report comes from.")
        rows: List[JsonTypes.Object] = facts["tickets"]  # type: ignore
        window: JsonTypes.Object = facts["window"]  # type: ignore
        total_tokens = sum(int(r["timings"]["tokens_total"]) for r in rows)  # type: ignore
        agent = sum(int(r["timings"]["agent_s"] or 0) for r in rows)  # type: ignore
        between = sum(int(r["timings"]["between_s"] or 0) for r in rows)  # type: ignore
        overall = sum(int(r["timings"]["overall_s"] or 0) for r in rows)  # type: ignore
        runs = sum(int(r["timings"]["runs"]) for r in rows)  # type: ignore
        merged = sum(1 for r in rows if r["merge"])
        out = [
            f"# Facts of {facts['phase']} {facts['name']}",
            "",
            f"Collected by `python3 .claude/scripts/reports/efficiency.py collect --phase {facts['phase']}` from "
            f"`docs/tickets/`, the ticket graph and `{facts['develop']}`; GitHub: {facts['github']}.",
            "",
            "## Phase",
            "",
            "| Measure | Value |",
            "| --- | --- |",
            f"| Tickets in the graph | {len(rows)} |",
            f"| Tickets merged | {merged} |",
            f"| First ticket started | {window['start'] or 'not known'} |",
            f"| Last ticket merged | {window['end'] or 'not known'} |",
            f"| Wall time (first start to last merge) | {self.progress_format.span(window['wall_s']) if window['wall_s'] is not None else 'not known'} |",  # type: ignore  # noqa: E501
            f"| Most tickets in flight at once (start to merge) | {window['most_tickets_at_once']} |",
            f"| Most workflow runs at once (plan or run) | {window['most_plan_or_run_at_once']} |",
            f"| Most ticket-run workflows at once | {window['most_ticket_runs_at_once']} |",
            f"| Wall time with at least one run working | {self.progress_format.span(window['busy_s'])} |",  # type: ignore
            f"| Sum of overall ticket times | {self.progress_format.span(overall)} |",
            f"| Sum of agent time (runs) | {self.progress_format.span(agent)} |",
            f"| Sum of time between runs (approvals, reviews, fixes) | {self.progress_format.span(between)} |",
            f"| Workflow runs | {runs} ({', '.join(f'{n} {name}' for name, n in sorted(facts['workflows'].items()))}) |",  # type: ignore  # noqa: E501
            f"| Runs per ticket | {runs / len(rows):.1f} |" if rows else "| Runs per ticket | 0 |",
            f"| Tokens | {self.figures.k(total_tokens)} |",
            f"| Critical path by agent time | {' → '.join(facts['critical_path']['tickets'])} = {self.progress_format.span(facts['critical_path']['agent_s'])} |",  # type: ignore  # noqa: E501
            "",
            "## Tokens by model",
            "",
            "| Model | Input | Output | Cache write | Cache read | Total | Share | Cache hit |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        for model, used in sorted(facts["tokens_by_model"].items(), key=lambda item: -item[1].get("total", 0)):  # type: ignore
            out.append(
                f"| {model} | {self.figures.k(used.get('in', 0))} | {self.figures.k(used.get('out', 0))} | {self.figures.k(used.get('cache_write', 0))} | "  # noqa: E501
                f"{self.figures.k(used.get('cache_read', 0))} | {self.figures.k(used.get('total', 0))} | {self.figures.pct(used.get('total', 0), total_tokens)} | "  # noqa: E501
                f"{self.figures.cache_ratio(used)} |"
            )
        out += [
            "",
            "## Agent kinds",
            "",
            "| Kind | Model | Steps | ❌ Failed | 🔁 Fixes | Agent time | Tokens | Share | Output | Cache hit | Smallest step |",  # noqa: E501
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        kinds: Dict[str, JsonTypes.Object] = facts["kinds"]  # type: ignore
        for name, bucket in sorted(kinds.items(), key=lambda item: -int(item[1]["tokens"].get("total", 0))):  # type: ignore
            used: Dict[str, int] = bucket["tokens"]  # type: ignore
            out.append(
                f"| {name} | {' '.join(bucket['models'])} | {bucket['steps']} | {bucket['failed']} | {bucket['fixes']} | "  # type: ignore  # noqa: E501
                f"{self.progress_format.span(int(bucket['agent_s']))} | {self.figures.k(used.get('total', 0))} | {self.figures.pct(used.get('total', 0), total_tokens)} | "  # type: ignore  # noqa: E501
                f"{self.figures.k(used.get('out', 0))} | {self.figures.cache_ratio(used)} | {self.figures.k(int(bucket['min_total']))} |"  # type: ignore  # noqa: E501
            )
        steps = sum(int(bucket["steps"]) for bucket in kinds.values())  # type: ignore
        out += ["", f"Steps in all: {steps}."]
        out += [
            "",
            f"## Instruction files loaded into every session, on {facts['develop']}",
            "",
            "| File | Bytes |",
            "| --- | --- |",
        ]
        sizes: Dict[str, int] = facts["context_bytes"]  # type: ignore
        out += [f"| `{name}` | {size} |" for name, size in sizes.items()]
        out.append(f"| **All** | {sum(sizes.values())} |")
        context: Optional[JsonTypes.Object] = facts["context_first_call"]  # type: ignore
        out += [
            "",
            "Tokens of a step's first call (system prompt, tools, instruction files and brief; `📦` of the timings): "
            + (
                f"smallest {self.figures.k(int(context['smallest']))}, median of the tickets' medians {self.figures.k(int(context['median_of_tickets']))}, "  # type: ignore  # noqa: E501
                f"largest {self.figures.k(int(context['largest']))}, over {context['tickets']} tickets."  # type: ignore
                if context
                else "not known (the timings predate the measure)."
            ),
        ]
        out += self.coordinator_lines(facts)
        out += PhaseQueues(progress_format=self.progress_format).lines(facts)
        out += ["", "## Workflow phases (sum over runs)", "", "| Workflow · phase | Time |", "| --- | --- |"]
        for name, total in sorted(facts["workflow_phases_s"].items(), key=lambda item: -item[1]):  # type: ignore
            out.append(f"| {name} | {self.progress_format.span(total)} |")
        out += [
            "",
            "## Tickets",
            "",
            "| Ticket | Size | Estimate | Agent time | Overall | Between runs | Runs | Tokens | Tasks · waves | Retries | Merge |",  # noqa: E501
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        for r in rows:
            t: JsonTypes.Object = r["timings"]  # type: ignore
            p: JsonTypes.Object = r["plan"]  # type: ignore
            merge: Optional[JsonTypes.Object] = r["merge"]  # type: ignore
            merge_cell = (
                f"#{merge['pr']} {str(merge['date'])[:16]}{'' if merge['by_automerge'] else ' (GitHub default title)'}"
                if merge
                else "not merged"
            )
            out.append(
                f"| {r['ticket']} {r['title']} | {r['size']} | {self.progress_format.span(r['estimate_agent_s']) if r['estimate_agent_s'] is not None else '?'} | "  # type: ignore  # noqa: E501
                f"{self.progress_format.span(t['agent_s'])} | {self.progress_format.span(t['overall_s'])} | {self.progress_format.span(t['between_s'])} | {t['runs']} | {self.figures.k(int(t['tokens_total']))} | "  # type: ignore  # noqa: E501
                f"{p['tasks']} · {p['waves']} | {r['retries']} | {merge_cell} |"
            )
        out += [
            "",
            "## Rework and the person",
            "",
            "| Ticket | Verify ❌/all | Check stops | Env stops | Blocked rounds (files) | Wave stops | Reviews full/confirm | Blocking | Review stops | Plan changes | Waits (ticket/harness) | Person actions | Plan wait | Code review wait | Code review (person) | Follow-ups (harness) | Assumptions | Evidence files |",  # noqa: E501
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",  # noqa: E501
        ]
        for r in rows:
            e: JsonTypes.Object = r["events"]  # type: ignore
            c: Dict[str, int] = e["counts"]  # type: ignore
            waits = e["code_review_wait_min"]
            out.append(
                f"| {r['ticket']} | {e['verify_failed']}/{c['verify_rounds']} | {c['check_stops']} | {c['environment_stops']} | "  # noqa: E501
                f"{c['blocked_rounds']} ({e['blocked_files']}) | {c['wave_stops']} | {c['review_full']}/{c['review_confirm']} | "  # noqa: E501
                f"{e['blocking_findings']} | {c['review_stops']} | {c['plan_changes']} | {c['waits_ticket']}/{c['waits_harness']} | "  # noqa: E501
                f"{len(e['person_actions'])} | {self.figures.minutes(e['plan_wait_min'])} | "  # type: ignore
                f"{', '.join(self.figures.minutes(w) for w in waits) or 'none'} | "  # type: ignore
                f"{', '.join(self.figures.minutes(w) for w in e.get('code_review_min', [])) or 'not known'} | "  # type: ignore
                f"{r['follow_ups']} ({r['harness_follow_ups']}) | "
                f"{r['review']['assumptions']} | {r['evidences']} |"  # type: ignore
            )
        out.append(self.totals_row(rows))
        out += ["", "## Person actions (decisions, hand fixes, waits)", ""]
        for r in rows:
            for action in r["events"]["person_actions"]:  # type: ignore
                out.append(f"- {r['ticket']} · {action}")
        out += [
            "",
            "## CI of the tickets' pull requests",
            "",
            "| Ticket | PR | Commits pushed | Open to merge | Check runs | Failing checks | Left to a person |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for r in rows:
            ci: Optional[JsonTypes.Object] = r["ci"]  # type: ignore
            merge = r["merge"]  # type: ignore
            if ci is None:
                out.append(
                    f"| {r['ticket']} | {('#' + str(merge['pr'])) if merge else '-'} | not known | not known | not known | not known | not known |"  # noqa: E501
                )
                continue
            checks = ci.get("checks")
            tally = (
                " ".join(f"{name}={n}" for name, n in sorted(checks.items()))
                if isinstance(checks, dict)
                else "not known"
            )
            failing = ", ".join(ci.get("failing", [])) if isinstance(checks, dict) else "not known"  # type: ignore
            out.append(
                f"| {r['ticket']} | #{merge['pr']} | {ci['commits']} | {self.figures.minutes(ci['open_to_merge_min'])} | {tally} | {failing or 'none'} | "  # type: ignore  # noqa: E501
                f"{'yes (needs-person)' if ci.get('needs_person') else 'no'} |"
            )
        out += ["", self.ci_summary(rows)]
        out += [
            "",
            "## Harness, CI and fix merges (during the phase, and after it before the next phase)",
            "",
            "| When | Kind | PR | Merged | Files · lines | First commit to merge | Open to merge | Tickets waiting | Commits |",  # noqa: E501
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        for gap in facts["gaps"]:  # type: ignore
            size = f"{gap['files']} · {gap['lines']}" if gap["files"] is not None else "(inside a ticket merge)"  # type: ignore
            out.append(
                f"| {gap['when']} | {gap['kind']} | {('#' + str(gap['pr'])) if gap['pr'] else gap['sha']} | {gap['date'][:16]} | {size} | "  # type: ignore  # noqa: E501
                f"{self.figures.minutes(gap['first_commit_to_merge_min'])} | {self.figures.minutes(gap['open_to_merge_min'])} | "  # type: ignore  # noqa: E501
                f"{', '.join(gap['tickets_waiting']) or 'none'} | {'; '.join(gap['commits'])[:400]} |"  # type: ignore
            )
        return "\n".join(out)
