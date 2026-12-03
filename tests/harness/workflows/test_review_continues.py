from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, TREE, calls_of, gate_commands, simulate, step

OLD_TREE = "b" * 40
FINDING: Dict[str, JsonValue] = {
    "file": "src/a.py",
    "rule": "AGENT.md, Typing",
    "change": "Annotate run with -> None.",
    "severity": "blocking",
}
CHANGES: Dict[str, JsonValue] = {
    "verdict": "changes",
    "findings": [FINDING],
    "resolved": [],
    "assumptions_accepted": [],
    "note": "One blocking finding.",
}


class TestReviewContinues:
    """LV-P0-07, TKT-12: a re-run after a stop on blocking findings confirms them instead of a new full review."""

    def every_task_integrated(self, review: List[str], review_exit: int = 0) -> Dict[str, Dict[str, JsonValue]]:
        return gate_commands(
            **{
                "ticket_tree.py status": step([json.dumps({"integrated": ["K01", "K02"], "tree": TREE})]),
                "review-findings.json": step(review, review_exit),
            }
        )

    def reviewer_prompts(self, ran: Dict[str, JsonValue]) -> List[str]:
        return [str(call["prompt"]) for call in calls_of(ran, "reviewer")]

    def test_a_re_run_after_blocking_findings_confirms_them_with_no_full_review(self, tmp_path: Path) -> None:
        state = json.dumps({"tree": OLD_TREE, "blocking": [FINDING]})
        ran = simulate(tmp_path, RUN, self.every_task_integrated([state]), {})
        prompts = self.reviewer_prompts(ran)
        assert len(prompts) == 1
        assert "mode: confirm fixes" in prompts[0]
        assert "continuing the review of the previous run" in prompts[0]
        assert "Annotate run with -> None." in prompts[0]
        assert f"--from {OLD_TREE}" in prompts[0]
        assert not any("mode: full review" in prompt for prompt in prompts)

    def test_a_first_run_has_its_full_review(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        prompts = self.reviewer_prompts(ran)
        assert len(prompts) == 1
        assert "mode: full review" in prompts[0]

    def test_an_approved_review_left_no_finding_so_the_review_is_full_again(self, tmp_path: Path) -> None:
        state = json.dumps({"tree": OLD_TREE, "blocking": []})
        ran = simulate(tmp_path, RUN, self.every_task_integrated([state]), {})
        assert "mode: full review" in self.reviewer_prompts(ran)[0]

    def test_a_state_that_does_not_parse_falls_back_on_the_full_review(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, self.every_task_integrated(["{not json"]), {})
        assert "mode: full review" in self.reviewer_prompts(ran)[0]

    def test_the_blocking_findings_left_are_written_for_the_next_run(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"reviewer": CHANGES})
        assert len(self.reviewer_prompts(ran)) == 3
        finish = [str(c["prompt"]) for c in calls_of(ran, "scribe") if "review-findings.json" in str(c["prompt"])]
        assert len(finish) == 1
        written = json.dumps({"tree": TREE, "blocking": [FINDING]}, separators=(",", ":"))
        assert "docs/tickets/T9.99/tests-evidences/review-findings.json with exactly this JSON" in finish[0]
        assert written in finish[0]
        assert ran["result"]["review"] == "1 blocking left"

    def test_an_approval_clears_the_findings_for_the_next_run(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        finish = [str(c["prompt"]) for c in calls_of(ran, "scribe") if "review-findings.json" in str(c["prompt"])]
        assert json.dumps({"tree": TREE, "blocking": []}, separators=(",", ":")) in finish[0]
