"""A run whose own worktree conflicts with develop only on READMEs has them merged and goes on (L-126, TKT-16).

On 2026-12-19, T3.13's merge stopped T3.35 and T3.26 at their gate with "The main checkout could not take the ticket on
feature/tickets": ``prepare`` refused to move their worktrees for conflicts in READMEs only, which the person merged by
hand before running ``follow-develop --resolved`` and the ticket again. The gate now prepares with ``--mark-readmes``:
on its exit 3 the integrator keeps both sides of each README, then ``follow-develop --resolved``, ``prepare`` and the
board move run again. Any other conflict still stops the run.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, cast

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.workflows.helpers import RUN, TREE, calls_of, gate_commands, simulate, step

README = "src/hscaffold/command/README.md"
OTHER_README = "src/hscaffold/module/rule/README.md"
HOME = "/repo-tickets/T9.99"
MARKED = json.dumps({"branch": "feature/T9.99", "home": HOME, "readmes": [README, OTHER_README], "path_count": 0})
PREPARED = json.dumps({"branch": "feature/T9.99", "home": HOME, "tree": TREE, "integrated": [], "path_count": 3})
FOLLOWED = json.dumps({"moved": True, "head": "b" * 40, "kept": [README, OTHER_README]})
REFUSED = "❌ develop and the running tickets both changed these files and they do not merge: a.py. Nothing changed."
STOPPED = "The main checkout could not take the ticket on feature/tickets (TKT-16)"
BLOCKED = f"{README}: both rewrote the same paragraph differently"
MERGED: Dict[str, JsonValue] = {
    "integrated": [],
    "conflicts_resolved": [README, OTHER_README],
    "blocked": [],
    "tree": "",
}


def readmes_conflict(follow_exit: int = 0) -> Dict[str, Dict[str, JsonValue]]:
    prepare: List[Dict[str, JsonValue]] = [step([MARKED], 3), step([PREPARED])]
    return {
        **gate_commands(**{"ticket_tree.py prepare": cast(Dict[str, JsonValue], prepare)}),
        "ticket_tree.py follow-develop": step([FOLLOWED] if follow_exit == 0 else [REFUSED], follow_exit),
    }


def runner_prompts(ran: Dict[str, JsonValue]) -> str:
    return "\n".join(str(call["prompt"]) for call in calls_of(ran, "runner"))


def result_of(ran: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
    return cast(Dict[str, JsonValue], ran["result"])


class TestReadmeConflictsWithDevelop:
    def test_the_gate_prepares_with_the_readmes_marked(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        gate = [call for call in calls_of(ran, "runner") if call["label"] == "gate T9.99"]
        assert "ticket_tree.py prepare --ticket T9.99 --brief --mark-readmes" in str(gate[0]["prompt"])
        assert not [call for call in calls_of(ran, "integrator") if call["label"] == "integrator readmes T9.99"]

    def test_readmes_in_conflict_are_merged_by_the_integrator_and_the_run_goes_on(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, readmes_conflict(), {"integrator": MERGED})
        assert "stopped" not in result_of(ran)
        merges = [call for call in calls_of(ran, "integrator") if call["label"] == "integrator readmes T9.99"]
        assert len(merges) == 1
        prompt = str(merges[0]["prompt"])
        assert README in prompt
        assert OTHER_README in prompt
        assert f"cd {HOME}" in prompt
        assert "keeping both sides' content" in prompt
        prompts = runner_prompts(ran)
        assert f"follow-develop --ticket T9.99 --resolved '{README}' --resolved '{OTHER_README}'" in prompts
        follow = [call for call in calls_of(ran, "runner") if call["label"] == "follow develop T9.99"]
        assert "board.py move --ticket T9.99 --status running" in str(follow[0]["prompt"])
        assert calls_of(ran, "implementer")
        assert f"Ticket T9.99 works in {HOME} on feature/T9.99" in cast(List[str], ran["logs"])

    def test_a_conflict_outside_the_readmes_still_stops_the_run(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"ticket_tree.py prepare": step([REFUSED], 1)})
        ran = simulate(tmp_path, RUN, commands, {"integrator": MERGED})
        assert result_of(ran)["stopped"] == STOPPED
        assert result_of(ran)["problems"] == [REFUSED]
        assert not calls_of(ran, "integrator")
        assert "follow-develop" not in runner_prompts(ran)

    def test_readmes_the_integrator_could_not_merge_stop_the_run(self, tmp_path: Path) -> None:
        blocked: Dict[str, JsonValue] = {**MERGED, "blocked": [BLOCKED]}
        ran = simulate(tmp_path, RUN, readmes_conflict(), {"integrator": blocked})
        result = result_of(ran)
        assert result["stopped"] == "The READMEs that conflict with develop could not be merged (L-126, TKT-16)"
        assert result["problems"] == [BLOCKED]
        assert f"--resolved {README}" in str(result["next"])
        assert "follow-develop" not in runner_prompts(ran)
        assert not calls_of(ran, "implementer")

    def test_a_follow_develop_that_still_refuses_stops_the_run_with_what_it_printed(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, readmes_conflict(follow_exit=1), {"integrator": MERGED})
        assert result_of(ran)["stopped"] == STOPPED
        assert result_of(ran)["problems"] == [REFUSED]
        assert not calls_of(ran, "implementer")
