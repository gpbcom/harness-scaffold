"""``efficiency.py collect`` reads what the P0 report could not measure (TKT-30, LV-P0-12, LV-P0-15).

The person's code review time (its start and end events), the context of each step's first call, the
coordinator's work written by ``progress.py coordinator``, and, from GitHub, the pull requests left to a person
(``needs-person``: they change ``.github/workflows/``, which ``automerge.yml`` may not merge, TKT-15).
"""

from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.efficiency.helpers import FIRST, SECOND, environment, make_repo, repo_root

REVIEW_ROWS = (
    "| 2020-01-01 11:16:00 | Code review started by the person | 👤 person | 👀 |\n"
    "| 2020-01-01 11:40:00 | Code review ended by the person | 👤 person | ✅ |\n"
)
CONTEXT_ROW = "| 📦 Context of a step's first call (smallest · median · largest) | {sizes} |\n"
WORK = """# 🧭 P8: The coordinator's work

<!-- coordinator -->
| Measure | Value |
| --- | --- |
| 🕒 From | 2020-01-01 09:00:00 |
| 🕒 To | 2020-01-02 09:00:00 |
| 💬 Main sessions | 2 |
| 🤖 Helper agents (outside the workflows) | 5 |
| ⏱️ Active time (rows at most 5 minutes apart) | 3h00m00s |
| 🪙 Tokens (input, output, cache write, cache read) | 7.00M |

| Work | Active time | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- |
| 🧰 Harness and fix branches (feature/harness-*, bugfix/*, hotfix/*) | 1h00m00s | 0k | 100k | 400k | 1.50M | 2.00M |
| 🎫 Tickets' branch (feature/tickets) | 1h30m00s | 0k | 100k | 400k | 3.50M | 4.00M |
| ⚪ Other branches (develop, specifications, none) | 30m00s | 0k | 50k | 50k | 900k | 1.00M |
<!-- /coordinator -->
"""
GH = """#!{python}
import json, sys
args = sys.argv[1:]
if args[:1] == ["auth"]:
    sys.exit(0)
if args[:2] == ["pr", "view"]:
    labels = [{{"name": "automerge"}}] + ([{{"name": "needs-person"}}] if args[2] == "11" else [])
    print(json.dumps({{"createdAt": "2020-01-01T10:00:00Z", "mergedAt": "2020-01-01T10:30:00Z",
                      "commits": [{{"oid": "abc"}}], "labels": labels}}))
    sys.exit(0)
print("")
"""


def with_measures(main: Path) -> None:
    """Add the code review events and the context measure to the first ticket, and the coordinator's work."""
    for ticket, sizes in ((FIRST, "30k · 40k · 60k"), (SECOND, "20k · 50k · 90k")):
        path = main / "docs" / "tickets" / ticket / "PROGRESS.md"
        text = path.read_text(encoding="utf-8")
        if ticket == FIRST:
            anchor = "| 2020-01-01 11:45 | Push approved"
            text = text.replace(anchor, REVIEW_ROWS + anchor)
        anchor = "| 🪙 **Tokens consumed**"
        text = text.replace(anchor, CONTEXT_ROW.format(sizes=sizes) + anchor)
        path.write_text(text, encoding="utf-8")
    (main / "docs" / "tickets" / "HARNESS-WORK-P8.md").write_text(WORK, encoding="utf-8")


def collect(main: Path, *args: str, env: Dict[str, str]) -> JsonTypes.Object:
    script = repo_root() / ".claude" / "scripts" / "reports" / "efficiency.py"
    result = subprocess.run(
        [sys.executable, str(script), "collect", "--phase", "P8", "--json", *args],
        cwd=main,
        capture_output=True,
        text=True,
        env=env,
        check=False,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    facts: JsonTypes.Object = json.loads(result.stdout)
    return facts


class TestEfficiencyMeasures:
    def test_it_reads_the_code_review_the_first_call_context_and_the_coordinator_s_work(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        with_measures(main)
        facts = collect(main, "--offline", env=environment(main))
        rows = facts["tickets"]
        assert isinstance(rows, list)
        assert rows[0]["events"]["code_review_min"] == [24]
        assert rows[1]["events"]["code_review_min"] == []
        assert rows[0]["events"]["person_actions"] == [
            "2020-01-01 10:40 Waits for the harness fix #12: the checks missed a path"
        ]
        assert facts["context_first_call"] == {
            "smallest": 20_000,
            "median_of_tickets": 50_000,
            "largest": 90_000,
            "tickets": 2,
        }
        work = facts["coordinator"]
        assert isinstance(work, dict)
        assert (work["sessions"], work["agents"], work["active_s"], work["tokens_total"]) == (2, 5, 10800, 7_000_000)
        assert work["work"]["harness"] == {
            "active_s": 3600,
            "tokens": {"in": 0, "out": 100_000, "cache_write": 400_000, "cache_read": 1_500_000, "total": 2_000_000},
        }

    def test_the_markdown_shows_them_and_says_when_they_are_not_known(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        script = repo_root() / ".claude" / "scripts" / "reports" / "efficiency.py"
        command = [sys.executable, str(script), "collect", "--phase", "P8", "--offline"]
        before = subprocess.run(command, cwd=main, capture_output=True, text=True, env=environment(main), check=True)
        assert "progress.py coordinator --phase P8 --write" in before.stdout
        assert "not known (the timings predate the measure)" in before.stdout
        with_measures(main)
        after = subprocess.run(command, cwd=main, capture_output=True, text=True, env=environment(main), check=True)
        assert "| harness | 1h00m00s | 2.00M |" in after.stdout
        assert "smallest 20k, median of the tickets' medians 50k, largest 90k, over 2 tickets." in after.stdout
        assert "| 24m00s over 1 |" in after.stdout

    def test_a_pull_request_left_to_a_person_is_named_with_gh(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        (main / ".claude" / "harness.json").write_text(json.dumps({"repo": "owner/name"}), encoding="utf-8")
        tools = tmp_path / "bin"
        tools.mkdir()
        (tools / "gh").write_text(GH.format(python=sys.executable), encoding="utf-8")
        (tools / "gh").chmod(0o755)
        env = {**environment(main), "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}
        facts = collect(main, env=env)
        rows = facts["tickets"]
        assert isinstance(rows, list)
        assert [(row["merge"]["pr"], row["ci"]["needs_person"]) for row in rows] == [(11, True), (13, False)]
