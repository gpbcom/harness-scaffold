"""A file ``adopt`` gave one fixer of a round goes to it for every other fixer it blocks in that round (TKT-19).

In T9.71 (2027-01-01 16:33, run ``wf_e74c33b0-59a``) two fixers of one Verify round, K66 and the test-writer K56, were
blocked by ``tests/e2e/parity/team/test_worker.py``, which no task of the plan owned. The workflow ran one ``adopt`` per
fixer in one runner step: the first gave the file to K66 (LV-P0-02), and the second refused it to K56 as K66's. That
refusal was read as a file no task owns, and the run stopped for a plan change the plan no longer needed. The file's
problem now goes to K66, its owner since the same round, as any blocking file goes to its owner, and K56 is retried.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

SHARED = "tests/b.py"
PROBLEM = "test_worker expects the new team role."
FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [
        {"check": "pytest", "file": "src/a.py", "detail": "test_a fails"},
        {"check": "pytest", "file": "tests/a.py", "detail": "test_a is out of date"},
    ],
}
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}


def blocked() -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": SHARED, "problem": PROBLEM}]}


def adopt_gives_it_to_the_first(given: bool = True) -> Dict[str, Dict[str, JsonValue]]:
    outside = [{"file": SHARED, "owner": "", "reason": "outside the repository of T9.99"}]
    first = {"adopted": [{"task": "K02", "file": SHARED}] if given else [], "refused": [] if given else outside}
    reason = "owned by K02, which a fix round sends it to (TKT-19)"
    refused = {"adopted": [], "refused": [{"file": SHARED, "owner": "K02", "reason": reason}], "derived": []}
    return gate_commands(
        **{
            'adopt --ticket T9.99 --task "K02"': step([json.dumps({**first, "derived": [], "problems": []})]),
            'adopt --ticket T9.99 --task "K01"': step([json.dumps(refused)]),
        }
    )


def labels(ran: Dict[str, JsonValue], agent: str) -> List[str]:
    return [str(c["label"]) for c in calls_of(ran, agent)]


def runner_prompts(ran: Dict[str, JsonValue]) -> str:
    return "\n".join(str(c["prompt"]) for c in calls_of(ran, "runner"))


class TestSameRoundAdoptions:
    def test_a_file_given_to_one_fixer_goes_to_it_for_another_fixer_it_blocks_in_the_same_round(
        self, tmp_path: Path
    ) -> None:
        answers = {
            "implementer": [DONE, blocked(), DONE],
            "test-writer": [DONE, blocked(), DONE],
            "verifier": [FAILED, PASSED],
        }
        ran = simulate(tmp_path, RUN, adopt_gives_it_to_the_first(), answers)
        assert "stopped" not in ran["result"], ran["result"]
        fixes = [c for c in calls_of(ran, "implementer") if c["label"] == "K02 implementer (fix)"]
        assert len(fixes) == 3
        assert any(PROBLEM in str(c["prompt"]) and "reported by K01" in str(c["prompt"]) for c in fixes[1:])
        assert labels(ran, "test-writer").count("K01 test-writer (fix)") == 2
        prompts = runner_prompts(ran)
        assert f"{SHARED} blocked K02 and no task owned it: given to K02, retried once (LV-P0-02)" in prompts
        assert f"{SHARED} blocks K01, given to K02 in the same round: its problem goes to K02" in prompts
        assert "no task of the plan owns it, plan change needed" not in prompts

    def test_a_file_refused_as_a_task_s_that_was_not_given_it_this_round_still_stops_the_run(
        self, tmp_path: Path
    ) -> None:
        answers = {
            "implementer": [DONE, blocked(), DONE],
            "test-writer": [DONE, blocked(), DONE],
            "verifier": [FAILED, PASSED],
        }
        ran = simulate(tmp_path, RUN, adopt_gives_it_to_the_first(given=False), answers)
        assert str(ran["result"]["stopped"]).startswith("Verify: blocked by file(s) no task of the approved plan owns")
        assert "given to K02 in the same round" not in runner_prompts(ran)
