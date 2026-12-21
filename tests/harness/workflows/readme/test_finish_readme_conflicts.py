"""The integrator finishes with the READMEs marked, keeps both sides of each and runs finish again (L-139, TKT-16).

On 2026-12-21, ``/ticket-run T8.03``, its push approved, reached Finish, and the integrator's ``ticket_tree.py finish``
refused on two READMEs of ``qa/`` that develop and the running tickets both changed: the run ended without its pull
request. The integrator now runs ``finish --mark-readmes``; on its exit 3 it merges each README listed as the gate's
integrator does (L-126), with the same brief, then runs ``finish`` again with them ``--resolved``.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.workflows.helpers import RUN, TREE, calls_of, gate_commands, repo_root, simulate, step

PUSH_APPROVED: Dict[str, Dict[str, JsonValue]] = {
    "grep -m1": step(["**Plan:** 🟢 Approved", "**Push:** 🟢 Approved"]),
    "ticket_tree.py status": step([json.dumps({"integrated": ["K01", "K02"], "tree": TREE})]),
}
FINISHED: Dict[str, JsonValue] = {
    "integrated": [],
    "conflicts_resolved": ["src/hscaffold/module/qa/README.md"],
    "blocked": [],
    "tree": TREE,
    "pull_request": "https://x/pull/1",
}


def finish_prompt(tmp_path: Path) -> str:
    ran = simulate(tmp_path, RUN, gate_commands(**PUSH_APPROVED), {"integrator": FINISHED})
    finishes: List[Dict[str, JsonValue]] = [
        call for call in calls_of(ran, "integrator") if call["label"] == "integrator finish T9.99"
    ]
    assert len(finishes) == 1
    return str(finishes[0]["prompt"])


class TestFinishReadmeConflicts:
    def test_the_integrator_finishes_with_the_readmes_marked(self, tmp_path: Path) -> None:
        prompt = finish_prompt(tmp_path)
        assert "ticket_tree.py finish --ticket T9.99 --mark-readmes" in prompt

    def test_on_exit_3_it_keeps_both_sides_then_finishes_again_with_them_resolved(self, tmp_path: Path) -> None:
        prompt = finish_prompt(tmp_path)
        assert "If finish exits 3" in prompt
        assert "keeping both sides' content" in prompt
        assert '"<<<<<<< ticket", "||||||| base", "=======" and ">>>>>>> develop"' in prompt
        assert "finish --ticket T9.99 --mark-readmes again with --resolved <file>" in prompt
        assert "any other refusal of finish, goes in blocked" in prompt

    def test_the_gate_and_finish_share_one_readme_merge_brief(self) -> None:
        text = (repo_root() / RUN).read_text(encoding="utf-8")
        assert text.count("keeping both sides' content") == 1
        assert text.count("${README_MERGE}") == 2

    def test_a_finish_the_integrator_reports_blocked_is_not_published(self, tmp_path: Path) -> None:
        blocked: Dict[str, JsonValue] = {**FINISHED, "blocked": ["finish: a.py conflicts with develop"]}
        ran = simulate(tmp_path, RUN, gate_commands(**PUSH_APPROVED), {"integrator": blocked})
        result = ran["result"]
        assert isinstance(result, dict)
        assert result["published"] is False
        assert "a.py conflicts with develop" in str(result["next"])
