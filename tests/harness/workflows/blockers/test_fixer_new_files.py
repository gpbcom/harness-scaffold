"""A fixer may add files under its task's own folders, and the run takes them as that task's (TKT-19).

On 2026-12-01 T1.40 and T1.42 stopped for a plan change the person had to approve by hand, because each fix needed a
new path under a folder its task already owned (a new module beside K09's base classes, K01's tests moved to a new
``modules/`` sub-folder) and the fixer, told to stay within its files, reported it as blocked.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, TREE, calls_of, gate_commands, simulate, step

NEW = "src/sub/new.py"
FAILED_ON_NEW: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": NEW, "detail": "test_new fails"}],
}
FAILED: Dict[str, JsonValue] = {
    "passed": False,
    "failures": [{"check": "pytest", "file": "src/a.py", "detail": "test_a fails"}],
}
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}
OUTSIDE = {
    "task": "K02",
    "file": "other/new.py",
    "owner": "",
    "reason": "a new path outside the folders of K02 (TKT-19)",
}


def integrated(added: List[Dict[str, JsonValue]], refused: List[Dict[str, JsonValue]]) -> Dict[str, JsonValue]:
    printed = {"integrated": ["K01", "K02"], "refused": refused, "added": added, "tree": TREE}
    return {"ticket_tree.py integrate": step([json.dumps(printed)])}


def fix_prompts(ran: Dict[str, JsonValue]) -> List[str]:
    return [str(c["prompt"]) for c in calls_of(ran, "implementer") if "(fix)" in str(c["label"])]


class TestFixerNewFiles:
    def test_a_fixer_is_told_it_may_add_files_under_its_task_s_folders_and_nothing_else(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"verifier": [FAILED, PASSED]})
        prompts = fix_prompts(ran)
        assert prompts
        assert all("add new files, or move your own files, under the folders of your files" in p for p in prompts)
        assert all("Any other file goes to blocked_by (TKT-19)" in p for p in prompts)

    def test_a_path_integrate_added_to_a_task_is_that_task_s_in_the_next_fix_round(self, tmp_path: Path) -> None:
        commands = gate_commands(**integrated([{"task": "K02", "file": NEW}], []))
        ran = simulate(tmp_path, RUN, commands, {"verifier": [FAILED_ON_NEW, PASSED], "implementer": DONE})
        labels = [str(c["label"]) for c in calls_of(ran, "implementer")]
        assert "K02 implementer (fix)" in labels
        assert not [label for label in labels if label.startswith(f"FIX-{NEW}")]
        assert [line for line in ran["logs"] if f"{NEW} added to K02" in str(line)]

    def test_a_refused_path_is_logged_with_its_reason(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(**integrated([], [OUTSIDE])), {})
        assert [line for line in ran["logs"] if f"other/new.py ({OUTSIDE['reason']})" in str(line)]

    def test_a_fixer_is_told_a_guard_test_is_never_exempted_changed_or_dodged(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"verifier": [FAILED, PASSED]})
        prompts = fix_prompts(ran)
        assert prompts
        sentence = (
            "is never fixed by exempting a file from it, by changing the test, or by hiding the names it looks for "
            "(building them at run time, renaming to dodge the scanner)"
        )
        assert all(sentence in p for p in prompts)
        assert all("set status to blocked and name the test in blocked_by" in p for p in prompts)
