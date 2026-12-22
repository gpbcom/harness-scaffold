"""The stop hook leaves the plans of done tickets unchecked: they are history, never run again (TKT-13, TKT-23, L-156).

T5.31's K19 restyled the icons of every ``docs/tickets/*/`` page, the ``PLAN.md`` of tickets merged long ago among
them. Their ``files`` lists hold paths from before the ``folder-names`` rule (``tests/commands``), so the plan check
failed on json lines K19 never touched, and the hook sent it back twice: the ticket run stopped.
"""

from __future__ import annotations

# Standard library imports
import copy
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.check_touched.helpers import (
    add_worktree,
    catalogue_text,
    make_repo,
    real_catalogue,
    run_hook,
    write,
)

DONE = "T0.05"
PLAN = f"docs/tickets/{DONE}/PLAN.md"
EXPLAIN = f"docs/tickets/{DONE}/EXPLAIN.md"
GITHUB_STATE = ".claude/github.json"
ISSUE = 7
OLD_PATH = "tests/commands/test_version.py"
OLD_PLAN = f'# {DONE}\n\n**Plan:** 🟢 Approved\n\n```json\n{{"tasks": [{{"files": ["{OLD_PATH}"]}}]}}\n```\n'
RESTYLED_PLAN = OLD_PLAN.replace("🟢", "✅")
PLAN_RULE = "check_plan {1}"
CHECK_CODE = (
    "import sys, pathlib\n"
    "text = pathlib.Path('docs/tickets', sys.argv[1], 'PLAN.md').read_text(encoding='utf-8')\n"
    "bad = 'tests/commands' in text\n"
    "print('folder-names: tests/commands is no singular word.' if bad else 'ok')\n"
    "sys.exit(1 if bad else 0)"
)


def plan_rule() -> Dict[str, JsonValue]:
    """Return the plan rule of this repository's catalogue, its command failing on a plan with an old plural path."""
    rules = json.loads(real_catalogue())["rules"]
    rule: Dict[str, JsonValue] = copy.deepcopy(next(r for r in rules if r["name"] == PLAN_RULE))
    rule["run"] = [sys.executable, "-c", CHECK_CODE, "{1}"]
    return rule


class TestCheckTouchedDonePlans:
    def hook(self, tmp_path: Path, committed: Dict[str, str], closed: Optional[List[int]] = None) -> Tuple[int, str]:
        main = make_repo(tmp_path, catalogue_text([plan_rule()]), {PLAN: OLD_PLAN, **committed})
        worker = add_worktree(main, tmp_path)
        write(worker, {PLAN: RESTYLED_PLAN, "notes.txt": "a change that is not only documentation\n"})
        env = {key: value for key, value in os.environ.items() if key != "HS_CLOSED_ISSUES"}
        if closed is not None:
            env["HS_CLOSED_ISSUES"] = ",".join(str(number) for number in closed)
        result = run_hook(worker, env=env)
        return result.returncode, result.stderr

    def test_the_plan_of_a_ticket_merged_on_develop_is_not_checked(self, tmp_path: Path) -> None:
        code, stderr = self.hook(tmp_path, {EXPLAIN: "# Explain\n"})
        assert code == 0, stderr
        assert f"{DONE} is done" in stderr
        assert "folder-names" not in stderr

    def test_the_plan_of_a_ticket_whose_issue_is_closed_is_not_checked(self, tmp_path: Path) -> None:
        state = json.dumps({"repo": "owner/name", "issues": {DONE: {"number": ISSUE}}})
        code, stderr = self.hook(tmp_path, {GITHUB_STATE: state}, closed=[ISSUE])
        assert code == 0, stderr
        assert f"its issue #{ISSUE} is closed" in stderr

    def test_the_same_plan_of_a_ticket_not_done_still_sends_the_worker_back(self, tmp_path: Path) -> None:
        code, stderr = self.hook(tmp_path, {})
        assert code == 2, stderr
        assert f"check_plan {DONE}" in stderr
        assert "folder-names" in stderr

    def test_a_plan_is_still_checked_when_done_cannot_be_read(self, tmp_path: Path) -> None:
        code, stderr = self.hook(tmp_path, {EXPLAIN: "# Explain\n", GITHUB_STATE: "{not json"})
        assert code == 2, stderr
        assert f"whether {DONE} is done is unknown" in stderr
        assert "folder-names" in stderr
