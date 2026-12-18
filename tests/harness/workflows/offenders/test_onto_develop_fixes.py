"""An ``onto develop`` failure reaches the owner of its file whole, with how the file merges (TKT-6, TKT-19).

On T6.05 (2026-12-18) the doc-writer that owned ``src/hscaffold/command/README.md`` was told only to merge develop's
version into its change. It wrote the file again with its own wording in the paragraph develop had also changed, and
three check rounds failed on the same file. ``checks.py`` now quotes each conflicting hunk in the failure's detail:
here the whole detail, longer than the old cut of 1500 characters, must reach the README's owner with the rule of how
the file merges, and the paths the quoted lines name must start no other fixer.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, gate_commands, simulate, step

README = "src/hscaffold/command/README.md"
RUNNER = "src/hscaffold/command/run.py"
TASKS: List[Dict[str, JsonValue]] = [
    {"id": "K01", "title": "Code", "agent": "implementer", "depends_on": [], "files": [RUNNER], "wave": 1},
    {"id": "K02", "title": "Docs", "agent": "doc-writer", "depends_on": [], "files": [README], "wave": 1},
]
TICKET_SIDE = "\n".join(f"    The ticket's line {number} names {RUNNER}." for number in range(15))
DEVELOP_SIDE = "\n".join(f"    Develop's line {number} names {RUNNER} too." for number in range(15))
DETAIL = (
    f"{README}: origin/develop 0123456789ab changed this file too, and the ticket's change does not merge with it.\n"
    "The 3-way merge of the file is in docs/tickets/T9.99/tests-evidences/onto-develop/"
    "src-hscaffold-command-README.md.merge: 1 conflicting hunk.\n"
    "The file merges once each conflicting hunk equals develop's text or the base text.\n"
    f"Hunk 1, at line 12 of the merge, the ticket's side:\n{TICKET_SIDE}\nHunk 1, develop's side:\n{DEVELOP_SIDE}"
)
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}


def fix_prompts(tmp_path: Path) -> Dict[str, str]:
    commands = gate_commands(**{"plan.py outline": step([json.dumps(TASKS)])})
    failing = {"passed": False, "failures": [{"check": "onto develop", "file": README, "detail": DETAIL}]}
    ran = simulate(tmp_path, RUN, commands, {"verifier": [failing, PASSED]})
    calls = ran["calls"]
    assert isinstance(calls, list)
    labels = [str(call["label"]) for call in calls if isinstance(call, dict)]
    start, end = labels.index("verifier round 1"), labels.index("verifier round 2")
    return {
        str(call["label"]): str(call["prompt"])
        for call in calls[start + 1 : end]
        if isinstance(call, dict) and str(call["label"]).endswith("(fix)")
    }


class TestOntoDevelopFixes:
    def test_the_owner_of_the_file_gets_the_whole_detail_and_how_the_file_merges(self, tmp_path: Path) -> None:
        prompts = fix_prompts(tmp_path)
        assert len(DETAIL) > 1500
        prompt = prompts["K02 doc-writer (fix)"]
        assert json.dumps(DETAIL)[1:-1] in prompt
        assert "Make each of those hunks equal develop's side" in prompt
        assert "never rewrite the file from your own version" in prompt

    def test_a_path_quoted_in_the_hunks_starts_no_other_fixer(self, tmp_path: Path) -> None:
        assert sorted(fix_prompts(tmp_path)) == ["K02 doc-writer (fix)"]
