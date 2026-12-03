from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import Dict, List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.gantt.plan.parallel_plan import ParallelPlan
from bootstrap_harness.reports.gantt.plan.plan_labels import PlanLabels
from bootstrap_harness.reports.gantt.roadmap.roadmap_pages import RoadmapPages


class PlanRenderer:
    """The data, the figures and the interactive page of a parallel plan.

    Attributes:
        plan (ParallelPlan): The plan drawn.
        labels (PlanLabels): The words and dates of the outputs.
        pages (RoadmapPages): The phase pages, for the phases' colours.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        plan: ParallelPlan,
        labels: Optional[PlanLabels] = None,
        pages: Optional[RoadmapPages] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the renderer of one plan.

        Args:
            plan (ParallelPlan): The plan to draw.
            labels (Optional[PlanLabels]): The words and dates of the outputs.
            pages (Optional[RoadmapPages]): The phase pages.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.plan = plan
        self.labels = labels if labels else PlanLabels()
        self.pages = pages if pages else RoadmapPages(plan.paths)

    ############################
    # Publicly Exposed Methods #
    ############################

    def data(self) -> JsonTypes.Object:
        """Return what the interactive page draws.

        Returns:
            JsonTypes.Object: The calendar, the critical path, the scenarios, the tickets and the phases.
        """
        self.logger.debug("Returning what the interactive page draws.")
        plan = self.plan
        rows = []
        for ticket in sorted(plan.nodes, key=plan.text.key):
            if ticket in plan.done:
                continue
            info = plan.nodes[ticket]
            row: JsonTypes.Object = {
                "id": ticket,
                "p": plan.index[int(plan.rows[ticket]["phase"])],
                "ti": plan.rows[ticket]["title"],
                "sz": info.size,
                "sp": plan.rows[ticket]["sprint"],
                "x": info.external,  # type: ignore
                "d": [d for d in info.deps if d not in plan.done],
                "a": sorted(plan.areas[ticket]),  # type: ignore
            }
            if ticket in plan.field and info.field:
                row["fd"] = [info.field.after, info.field.start, info.field.end]
            else:
                row["c"] = int(ticket in plan.critical)
                row["l"] = plan.wave[ticket]
                row["s"] = {n: round(r["start"][ticket], 2) for n, r in plan.runs.items()}
                row["f"] = {n: round(r["end"][ticket], 2) for n, r in plan.runs.items()}
            rows.append(row)
        scenarios = {
            name: {
                "name": self.labels.scenario_name(name),
                "K": lanes,
                "hf": factor,
                "end": round(plan.end(name), 2),
                "date": plan.date(plan.end(name)),
                "busy": round(plan.busy(name), 2),
            }
            for name, lanes, factor in plan.lanes
        }
        return {
            "cal": plan.calendar,  # type: ignore
            "hday": plan.per_day,
            "crit": plan.critical,  # type: ignore
            "sc": scenarios,  # type: ignore
            "t": rows,  # type: ignore
            "agent": plan.agent,  # type: ignore
            "ext": plan.external_items,  # type: ignore
            "groups": {group: self.labels.group_title(group) for group in plan.external_items},
            "phases": plan.phase_titles(),  # type: ignore
            "road": plan.road,
            "asOf": plan.as_of.isoformat(),
        }

    def numbers(self) -> Dict[str, str]:
        """Return the figures the page text quotes.

        Returns:
            Dict[str, str]: Each ``__TOKEN__`` of the template and the text that replaces it.
        """
        self.logger.debug("Returning the figures the page text quotes.")
        plan = self.plan
        k4, serial = plan.end("k4") / plan.per_day, plan.end("serial") / plan.per_day
        per_day_k4 = len(plan.soft) * plan.tokens / (plan.end("k4") / plan.per_day)
        per_day_serial = len(plan.soft) * plan.tokens / (plan.end("serial") / plan.per_day)
        return {
            "__TOTAL__": str(len(plan.nodes)),
            "__MERGED__": str(len(plan.done)),
            "__AS_OF__": self.labels.human_date(plan.as_of.isoformat(), True),
            "__SOFT__": str(len(plan.soft)),
            "__FIELD_N__": str(len(plan.field)),
            "__PHASE_N__": str(len(plan.phases)),
            "__CRIT_N__": str(len(plan.critical)),
            "__CRIT_H__": f"{plan.rank[plan.critical[0]]:.0f}",
            "__EXT_N__": str(sum(1 for t in plan.soft if plan.nodes[t].external)),
            "__WEEKS_K4__": f"{k4 / 5:.0f}",
            "__WEEKS_SERIAL__": f"{serial / 5:.0f}",
            "__K6_LOCK__": f"{plan.end('k6_light') / plan.per_day:.0f}",
            "__K4_DAYS__": f"{k4:.0f}",
            "__K6_NOLOCK__": f"{max(plan.unlocked['end'].values()) / plan.per_day:.0f}",
            "__K4_BUSY__": f"{plan.busy('k4') * 100:.0f}",
            "__K4_HOURS__": f"{plan.busy('k4') * plan.per_day:.0f}",
            "__K4L_DAYS__": f"{plan.end('k4_light') / plan.per_day:.0f}",
            "__TOKENS__": f"{plan.tokens:.0f}",
            "__TOK_K4__": f"{per_day_k4:.0f}",
            "__TOK_SERIAL__": f"{per_day_serial:.0f}",
            "__LINKS__": str(sum(len(node.deps) for node in plan.nodes.values())),
            "__AGENT_MIN__": f"{plan.agent_minutes:.0f}",
            "__M_MIN__": f"{plan.agent['M'] * 60:.0f}",
        }

    def phase_tokens(self) -> Dict[str, str]:
        """Return the CSS custom properties of the phase colours, light and dark.

        Returns:
            Dict[str, str]: The ``__PHASE_LIGHT__`` and ``__PHASE_DARK__`` tokens of the template.
        """
        self.logger.debug("Returning the CSS custom properties of the phase colours, light and dark.")
        phases: List[Dict[str, str]] = self.plan.phases
        light = ";".join(f"--p{i}:#{self.pages.phase_colour(int(p['number']))[0]}" for i, p in enumerate(phases))
        dark = ";".join(f"--p{i}:#{self.pages.phase_colour(int(p['number']))[1]}" for i, p in enumerate(phases))
        return {"__PHASE_LIGHT__": light, "__PHASE_DARK__": dark}

    def html(self) -> str:
        """Return the interactive Gantt page: the template with its figures, colours and data.

        Returns:
            str: The page.
        """
        text = self.plan.paths.template.read_text(encoding="utf-8")
        for token, value in {**self.numbers(), **self.phase_tokens()}.items():
            text = text.replace(token, value)
        self.logger.debug("Drew the interactive page of %d tickets.", len(self.plan.nodes))
        return text.replace("__DATA__", json.dumps(self.data(), ensure_ascii=False, separators=(",", ":")))
