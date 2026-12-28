"""A blocker claim runs its test with the blocked task's change as well as without it (TKT-19, L-195).

In T5.27 (2026-12-28, run ``wf_a895626e-276``) the doc-writer K16 added ``docs/technical/parity.md`` to the mkdocs
navigation, as its brief asked, and was blocked by ``tests/layout/documentation/test_site.py``, whose fixed
``TECHNICAL_PAGES`` list lacked the new page. The claim check found the test file unchanged from the ticket's base and
ran ``uv run pytest "tests/layout/documentation/test_site.py" -q -n 2`` in the ticket's home, without K16's hand-off:
it passed there, the claim was taken for disproved, K16 was retried with the same brief, blocked again, and the run
stopped with "K16 not done". A test that passes without the change and fails with it can never be confirmed so.

Now, once the check passes in the home, it runs again in the blocked task's own worktree, which holds its change. A
test that fails there confirms the claim: the file is never taken for disproved and goes to ``adopt``, which gives it
to the task or refuses it and stops the run for a plan change naming it, without a useless retry. A test that passes
with the change too still disproves the claim, as does a task whose worktree is gone, since it then holds no change.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

SITE = "tests/layout/documentation/test_site.py"
WORKTREE = "/tmp/w"
PROBLEM = (
    "TECHNICAL_PAGES (lines 33-44) does not list technical/parity.md, which the approved nav in mkdocs.yml now lists; "
    f"{SITE}::TestDocumentationSite::test_the_navigation_is_exactly_the_planned_one fails."
)
HOME_CHECK = f'uv run pytest "{SITE}" -q -n 2'
CHANGE_CHECK = f'uv run --directory "{WORKTREE}" pytest "{SITE}" -q -n 2'
CUT: Dict[str, JsonValue] = {
    "exit_code": -1,
    "output": [
        "HS_STEP=unchanged",
        json.dumps({"unchanged": [SITE], "changed": []}),
        "HS_EXIT_CODE=unchanged:0",
        "HS_STEP=claim0",
        "12 passed",
        "HS_EXIT_CODE=claim0:0",
        "HS_STEP=tree0",
        "HS_EXIT_CODE=tree0:0",
        "HS_STEP=change0",
        "(pytest progress lines, too large to show)",
    ],
}


def blocked(worktree: str = WORKTREE) -> Dict[str, JsonValue]:
    return {**DONE, "worktree": worktree, "status": "blocked", "blocked_by": [{"file": SITE, "problem": PROBLEM}]}


def commands(with_change: int = 1, tree: int = 0, refused: bool = False) -> Dict[str, Dict[str, JsonValue]]:
    printed = {"unchanged": [SITE], "changed": []}
    given = [] if refused else [{"task": "K02", "file": SITE}]
    no = [{"file": SITE, "reason": "not given"}] if refused else []
    adopted = {"adopted": given, "refused": no, "derived": [], "problems": []}
    failing = ["FAILED tests/layout/documentation/test_site.py::TestDocumentationSite::test_the_navigation"]
    return gate_commands(
        **{
            "ticket_tree.py unchanged": step([json.dumps(printed)]),
            "uv run --directory": step(failing if with_change else ["12 passed"], with_change),
            "test -d": step([], tree),
            "uv run pytest": step(["12 passed"]),
            "ticket_tree.py adopt": step([json.dumps(adopted)]),
        }
    )


def runner_prompts(ran: Dict[str, JsonValue]) -> str:
    return "\n".join(str(c["prompt"]) for c in calls_of(ran, "runner"))


def implementer_prompts(ran: Dict[str, JsonValue]) -> List[str]:
    return [str(c["prompt"]) for c in calls_of(ran, "implementer")]


class TestCheckedWithTheChange:
    def test_the_claim_runs_its_test_in_the_blocked_task_worktree_once_it_passes_in_the_home(
        self, tmp_path: Path
    ) -> None:
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(), DONE]})
        prompts = runner_prompts(ran)
        assert HOME_CHECK in prompts
        assert f'test -d "{WORKTREE}"' in prompts
        assert 'if [ "$HS_E_unchanged" = 0 ] && [ "$HS_E_claim0" = 0 ] && [ "$HS_E_tree0" = 0 ]; then ' in prompts
        assert CHANGE_CHECK in prompts

    def test_a_test_that_fails_with_the_change_and_passes_without_it_gives_the_file(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(), DONE]})
        prompts = runner_prompts(ran)
        assert f'ticket_tree.py adopt --ticket T9.99 --task "K02" --path "{SITE}"' in prompts
        assert f"{SITE} blocks K02, and {HOME_CHECK} passes in its home but fails with the change of K02" in prompts
        assert "claim confirmed (TKT-19)" in prompts
        assert "not given, K02 retried once" not in prompts
        retries = implementer_prompts(ran)
        assert len(retries) == 2
        assert "the failure you saw is in your own files" not in retries[1]
        assert f"Files you may change: src/a.py, {SITE}.\n" in retries[1]
        assert "stopped" not in ran["result"]

    def test_a_confirmed_claim_adopt_refuses_stops_the_run_for_a_plan_change_without_a_retry(
        self, tmp_path: Path
    ) -> None:
        ran = simulate(tmp_path, RUN, commands(refused=True), {"implementer": [blocked(), DONE]})
        assert len(implementer_prompts(ran)) == 1
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith(
            "Wave 2: blocked by file(s) no task of the approved plan owns, not retried (TKT-19): "
        )
        assert f"{SITE} blocks K02" in stopped
        assert f"No task of the approved plan owns {SITE}" in str(ran["result"]["next"])

    def test_a_test_that_passes_with_the_change_too_still_disproves_the_claim(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, commands(with_change=0), {"implementer": [blocked(), DONE]})
        prompts = runner_prompts(ran)
        assert "ticket_tree.py adopt" not in prompts
        assert f"base and {HOME_CHECK} passes in its home: not given, K02 retried once (TKT-19)" in prompts
        retry = implementer_prompts(ran)[1]
        assert "passes in the ticket's home and in your own worktree, with your change" in retry
        assert "the failure you saw is in your own files" in retry
        assert "stopped" not in ran["result"]

    def test_a_task_whose_worktree_is_gone_holds_no_change_and_its_claim_is_disproved(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, commands(tree=1), {"implementer": [blocked(), DONE]})
        prompts = runner_prompts(ran)
        assert "ticket_tree.py adopt" not in prompts
        assert "not given, K02 retried once (TKT-19)" in prompts

    def test_a_task_that_names_no_worktree_runs_no_check_with_a_change(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(worktree=""), DONE]})
        prompts = runner_prompts(ran)
        assert HOME_CHECK in prompts
        assert "uv run --directory" not in prompts
        assert "not given, K02 retried once (TKT-19)" in prompts

    def test_a_check_with_the_change_whose_runner_gives_no_exit_code_is_asked_once_and_not_disproved(
        self, tmp_path: Path
    ) -> None:
        first = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(), DONE]})
        runners = [str(c["prompt"]) for c in calls_of(first, "runner")]
        index = next(i for i, p in enumerate(runners) if CHANGE_CHECK in p)
        replies: List[JsonValue] = ["shell"] * index + [CUT]
        ran = simulate(tmp_path, RUN, commands(), {"implementer": [blocked(), DONE]}, replies=replies)
        prompts = runner_prompts(ran)
        assert prompts.count(CHANGE_CHECK) == 1
        assert f'ticket_tree.py adopt --ticket T9.99 --task "K02" --path "{SITE}"' in prompts
        assert "not given, K02 retried once" not in prompts
