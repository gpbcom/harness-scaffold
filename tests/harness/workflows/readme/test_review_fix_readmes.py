"""A review fix that changed a README has it checked at once, and a failure goes back to its owner once (L-180, TKT-12).

A doc-writer or another fixer run in the Review step after a blocking finding could leave a README out of shape, and
the run learnt it only from the next full verification, 21 minutes later. After each review fix round, the READMEs the
fixes changed are checked with ``readmes.py check`` on their folders before the verifier runs, and the reviewer of the
next round re-reads every README line a fix changed, since no check sees a false statement.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.workflows.helpers import RUN, calls_of, gate_commands, repo_root, simulate, step

README = "src/hscaffold/pkg/README.md"
TASKS: List[Dict[str, JsonValue]] = [
    {
        "id": "K01",
        "title": "Code",
        "agent": "implementer",
        "depends_on": [],
        "files": ["src/hscaffold/pkg/a.py"],
        "wave": 1,
    },
    {"id": "K02", "title": "README", "agent": "doc-writer", "depends_on": [], "files": [README], "wave": 1},
]
FINDING: Dict[str, JsonValue] = {
    "file": README,
    "rule": "TKT-29",
    "change": "Say what run does.",
    "severity": "blocking",
}
CHANGES: Dict[str, JsonValue] = {
    "verdict": "changes",
    "findings": [FINDING],
    "resolved": [],
    "assumptions_accepted": [],
    "note": "One blocking finding.",
}
APPROVED: Dict[str, JsonValue] = {
    "verdict": "approve",
    "findings": [],
    "resolved": [FINDING],
    "assumptions_accepted": [],
    "note": "Fine.",
}
PROBLEM = f"{README}: no Mermaid diagram in 'How it works'"


def review_fix(tmp_path: Path, check: Dict[str, JsonValue], folders: List[str]) -> Dict[str, JsonValue]:
    commands = gate_commands(
        **{
            "plan.py outline": step([json.dumps(TASKS)]),
            "ticket_tree.py diff": step([f"M\t{README}", "M\tsrc/hscaffold/pkg/a.py"]),
            "readmes.py folders": step(folders),
            "readmes.py check": check,
        }
    )
    return simulate(tmp_path, RUN, commands, {"reviewer": [CHANGES, APPROVED]})


def labels(ran: Dict[str, JsonValue]) -> List[str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    return [str(call["label"]) for call in calls if isinstance(call, dict)]


def fix_prompts(ran: Dict[str, JsonValue]) -> List[str]:
    return [str(call["prompt"]) for call in calls_of(ran, "doc-writer") if str(call["label"]).endswith("(fix)")]


def readme_checks(ran: Dict[str, JsonValue]) -> List[str]:
    runners = calls_of(ran, "runner")
    return [str(c["prompt"]) for c in runners if str(c["label"]).startswith("readmes.py check after review fix")]


class TestReviewFixReadmes:
    def test_a_failing_readme_after_a_review_fix_goes_back_to_its_owner_before_the_verifier(
        self, tmp_path: Path
    ) -> None:
        ran = review_fix(tmp_path, step([PROBLEM], 1), ["src/hscaffold", "src/hscaffold/pkg"])
        checks = readme_checks(ran)
        assert len(checks) == 1
        assert "readmes.py check --folder src/hscaffold/pkg" in checks[0]
        assert "--folder src/hscaffold " not in checks[0]
        prompts = fix_prompts(ran)
        assert len(prompts) == 2
        assert "Say what run does." in prompts[0]
        assert "readmes.py check --folder src/hscaffold/pkg fails after your review fix" in prompts[1]
        assert PROBLEM in prompts[1]
        found = labels(ran)
        fixes = [index for index, label in enumerate(found) if label == "K02 doc-writer (fix)"]
        assert fixes[1] < found.index("verifier after review 1")

    def test_a_readme_that_passes_its_check_goes_to_no_fixer_again(self, tmp_path: Path) -> None:
        ran = review_fix(tmp_path, step([]), ["src/hscaffold/pkg"])
        assert len(readme_checks(ran)) == 1
        assert len(fix_prompts(ran)) == 1

    def test_a_readme_of_no_readme_folder_is_not_checked(self, tmp_path: Path) -> None:
        ran = review_fix(tmp_path, step([PROBLEM], 1), ["src/hscaffold"])
        assert readme_checks(ran) == []
        assert len(fix_prompts(ran)) == 1

    def test_the_reviewer_re_reads_every_readme_line_a_fix_changed(self) -> None:
        text = (repo_root() / ".claude" / "agents" / "reviewer.md").read_text(encoding="utf-8")
        assert "**Re-read every README line a fix changed** (L-180)" in text
