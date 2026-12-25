from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.reports.gantt.plan.parallel_plan import ParallelPlan
from bootstrap_harness.reports.gantt.plan.plan_labels import PlanLabels
from bootstrap_harness.reports.gantt.plan.plan_renderer import PlanRenderer
from bootstrap_harness.tickets.icons.icon_list import IconList


class PlanMarkdown:
    """The generated part of the parallel plan page: its timeline, dependencies and external acceptance.

    Attributes:
        START (str): The marker that opens the generated part.
        END (str): The marker that closes it.
        plan (ParallelPlan): The plan written.
        renderer (PlanRenderer): The figures the text quotes.
        labels (PlanLabels): The words and dates of the outputs.
        icons (IconList): The one list of icons the headings take theirs from.
        logger (Logger): Logger instance.

    Notes:
        **Every heading takes its icon from the list** (``IconList.for_heading``), as ``icons.py check`` wants: written
        here by hand, the Timeline and External acceptance headings had other icons than the list's, so each
        ``build`` wrote a page the check refused, and the committed page went stale rather than fail it.
    """

    START: ClassVar[str] = "<!-- gantt:plan -->"
    END: ClassVar[str] = "<!-- /gantt:plan -->"

    def __init__(
        self,
        plan: ParallelPlan,
        renderer: Optional[PlanRenderer] = None,
        labels: Optional[PlanLabels] = None,
        icons: Optional[IconList] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the writer of one plan.

        Args:
            plan (ParallelPlan): The plan to write.
            renderer (Optional[PlanRenderer]): The figures the text quotes.
            labels (Optional[PlanLabels]): The words and dates of the outputs.
            icons (Optional[IconList]): The list of icons. Defaults to the harness's own, as its template is.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.plan = plan
        self.labels = labels if labels else PlanLabels()
        self.renderer = renderer if renderer else PlanRenderer(plan, self.labels)
        self.icons = icons if icons else IconList(plan.paths.harness)

    ############################
    # Internal Helpers Methods #
    ############################

    def _field_after(self, ticket: str) -> str:
        """Return the external item a ticket only exists after.

        Args:
            ticket (str): A ticket of the plan that only exists after an external item.

        Returns:
            str: The item's ID, or an empty string when the ticket waits for none.
        """
        self.logger.debug("Returning the external item a ticket only exists after.")
        field = self.plan.nodes[ticket].field
        return field.after if field else ""

    ############################
    # Publicly Exposed Methods #
    ############################

    def heading(self, words: str, level: int, anchor: str = "") -> str:
        """Return a heading with the icon the list gives its words.

        Args:
            words (str): The heading's words, such as ``Timeline``.
            level (int): Its level, 1 for the page's title.
            anchor (str): The ID of its anchor tag, none when empty.

        Returns:
            str: The heading's line, such as ``## <a id="timeline"></a>🛣️ Timeline``.
        """
        entry = self.icons.for_heading(words)
        if entry is None:
            self.logger.warning("The list of icons has no entry for the heading %s.", words)
        tag = f'<a id="{anchor}"></a>' if anchor else ""
        icon = f"{entry.icon} " if entry else ""
        return f"{'#' * level} {tag}{icon}{words}"

    def markdown(self) -> str:
        """Return the generated part of the parallel plan page.

        Returns:
            str: The text between the markers, the markers included.
        """
        plan, labels, text = self.plan, self.labels, self.plan.text
        n = self.renderer.numbers()
        out: List[str] = [
            self.START,
            "",
            self.heading("Timeline", 2, "timeline"),
            "",
            (
                f"As of {n['__AS_OF__']}: {n['__MERGED__']} of the {n['__TOTAL__']} tickets are merged. The "
                f"{n['__SOFT__']} software tickets left are scheduled in working days of {plan.per_day:.0f} hours, "
                "without holidays. The [interactive Gantt chart](gantt/parallel-plan.html) shows every ticket."
            ),
            "",
            "| Scenario | Lanes | Review time | Working days | Built by | Review load |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for name, lanes, factor in plan.lanes:
            review = "full" if factor == 1 else "halved off the security-critical code"
            out.append(
                f"| {labels.scenario_name(name)} | {lanes} | {review} | {plan.end(name) / plan.per_day:.0f} | "
                f"{labels.human_date(plan.date(plan.end(name)), True)} | {plan.busy(name) * 100:.0f} % |"
            )
        if plan.road:
            out.append(
                f"| Roadmap plan, the phases' own dates | | | {plan.road['months']} months | "
                f"{labels.human_date(str(plan.road['end']), True)} | |"
            )
        out += [
            "",
            "```mermaid",
            "gantt",
            "    title Building the software tickets, by scenario",
            "    dateFormat YYYY-MM-DD",
            "    axisFormat %d %b",
        ]
        for name, _, _ in plan.lanes:
            out.append(
                f"    {labels.scenario_name(name).replace(',', '')} :{name}, {plan.as_of.isoformat()}, "
                f"{plan.date(plan.end(name))}"
            )
        out += [
            "```",
            "",
            "With 4 tickets at once, every phase overlaps the others:",
            "",
            "```mermaid",
            "gantt",
            "    title Phases, 4 tickets at once",
            "    dateFormat YYYY-MM-DD",
            "    axisFormat %d %b",
        ]
        run = plan.runs["k4"]
        for phase, title in zip(plan.phases, plan.phase_titles(), strict=True):
            mine = [t for t in plan.soft if plan.rows[t]["phase"] == phase["number"]]
            if not mine:
                continue
            first, last = min(run["start"][t] for t in mine), max(run["end"][t] for t in mine)
            out.append(f"    {title} ({len(mine)}) :p{phase['number']}, {plan.date(first)}, {plan.date(last)}")
        out += [
            "```",
            "",
            self.heading("Dependencies", 2, "dependencies"),
            "",
            "**Ready now**, every ticket they need merged:",
            "",
        ]
        out += [f"- {t}: {plan.rows[t]['title']}" for t in sorted(plan.soft, key=text.key) if plan.wave[t] == 1]
        out += [
            "",
            (
                f"**Critical path**, {n['__CRIT_N__']} tickets and {n['__CRIT_H__']} hours of work: the floor, "
                "whatever the number of lanes."
            ),
            "",
            " \u203a ".join(plan.critical),
            "",
            (
                "**Waves**: a ticket's wave is one more than the latest wave of the tickets it needs. Tickets of a "
                "wave can run together when they share no area."
            ),
            "",
            "| Wave | Tickets | Count |",
            "| --- | --- | --- |",
        ]
        for wave in range(1, max(plan.wave.values()) + 1):
            mine = [t for t in sorted(plan.soft, key=text.key) if plan.wave[t] == wave]
            out.append(f"| {wave} | {' '.join(mine)} | {len(mine)} |")
        out += [
            "",
            self.heading("External acceptance", 2, "external"),
            "",
            (
                f"{n['__EXT_N__']} software tickets are built and tested here first, but their acceptance waits for "
                f"an external item: a partner, a real company or a certification. {n['__FIELD_N__']} more only exist "
                "once an external item has happened. These keep the dates of the roadmap: parallel work does not "
                "move them."
            ),
            "",
            "```mermaid",
            "gantt",
            "    title External acceptance",
            "    dateFormat YYYY-MM-DD",
            "    axisFormat %b %Y",
            "    section Software",
            f"    {n['__SOFT__']} tickets, 4 at once :sw, {plan.as_of.isoformat()}, {plan.date(plan.end('k4'))}",
        ]
        for group, items in plan.external_items.items():
            out.append(f"    section {labels.group_title(group).split(' ', 1)[1]}")
            for item in items:
                label = f"{item[0]} {item[2]}".replace(",", "")
                if len(item) > 4:
                    out.append(f"    {label} :{item[0].lower()}, {item[1]}, {item[4]}")
                else:
                    out.append(f"    {label} :milestone, {item[0].lower()}, {item[1]}, 0d")
        out += ["```", "", "| Item | Date | Tickets waiting for it | Tickets after it |", "| --- | --- | --- | --- |"]
        for group, items in plan.external_items.items():
            for item in items:
                waiting = plan.waiting_on(item[0])
                after = [t for t in plan.field if self._field_after(t) == item[0]]
                if waiting or after:
                    icon = labels.group_title(group).split()[0]
                    out.append(
                        f"| [{icon} {item[0]}]({item[3]}) {item[2]} | {labels.human_date(item[1], True)} | "
                        f"{' '.join(waiting) or '➖'} | {' '.join(after) or '➖'} |"
                    )
        self.logger.debug("Wrote %d lines of the parallel plan page.", len(out))
        return "\n".join([*out, "", self.END])
