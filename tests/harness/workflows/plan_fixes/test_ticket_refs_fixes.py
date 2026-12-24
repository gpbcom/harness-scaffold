"""A document's fixer is given the fixed command of its failure and runs nothing more (TKT-7).

On 2026-12-24 the ``DOC-PLAN.md`` scribe sent to fix T7.05's ``ticket refs`` failure ran ``ticket_refs.py sync``, which
fixed it in seconds, then the whole ``checks.py --ticket T7.05`` on its own, for 10 minutes 12 seconds. Its prompt now
names ``ticket_refs.py sync`` and tells it to run only that and the document's check, and ``guard_git.py`` refuses the
full ``checks.py`` to a document agent (``tests/harness/checks/guard/test_checks_guard.py``).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, gate_commands, simulate, step

PLAN = "docs/tickets/T9.99/PLAN.md"
RUNNER = "src/hscaffold/command/run.py"
TASKS: List[Dict[str, JsonValue]] = [
    {"id": "K01", "title": "Code", "agent": "implementer", "depends_on": [], "files": [RUNNER], "wave": 1},
]
DETAIL = f"{PLAN}: the 📚 Specifications section is out of date. Run sync."
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}
SYNC = "python3 .claude/scripts/tickets/ticket_refs.py sync --ticket T9.99"
CHECK = "python3 .claude/scripts/tickets/ticket_refs.py check --ticket T9.99"
SCRIBE = "DOC-PLAN.md scribe (fix)"


def fix_prompts(tmp_path: Path, check: str) -> Dict[str, str]:
    commands = gate_commands(**{"plan.py outline": step([json.dumps(TASKS)])})
    failing: Dict[str, JsonValue] = {"passed": False, "failures": [{"check": check, "file": PLAN, "detail": DETAIL}]}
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


class TestTicketRefsFixes:
    def test_the_scribe_of_a_failed_ticket_refs_is_given_ticket_refs_sync_and_its_check(self, tmp_path: Path) -> None:
        prompts = fix_prompts(tmp_path, "ticket refs")
        assert sorted(prompts) == [SCRIBE]
        assert SYNC in prompts[SCRIBE]
        assert CHECK in prompts[SCRIBE]

    def test_every_document_fixer_is_told_never_to_run_the_full_checks(self, tmp_path: Path) -> None:
        for check in ("ticket refs", "plan view"):
            prompt = fix_prompts(tmp_path, check)[SCRIBE]
            assert "Run only the command that fixes your document and its own check" in prompt
            assert "never a full checks.py run" in prompt

    def test_another_failure_of_the_plan_is_not_sent_to_ticket_refs_sync(self, tmp_path: Path) -> None:
        assert "ticket_refs.py sync" not in fix_prompts(tmp_path, "plan view")[SCRIBE]

    def test_the_scribe_s_definition_names_ticket_refs_sync_and_forbids_the_full_checks(self) -> None:
        text = (Path(__file__).resolve().parents[4] / ".claude" / "agents" / "scribe.md").read_text(encoding="utf-8")
        assert "ticket_refs.py sync --ticket <ID>" in text
        assert "**Never run the full checks** (TKT-7)" in text
