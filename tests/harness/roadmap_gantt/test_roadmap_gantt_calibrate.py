"""``roadmap_gantt.py calibrate`` sets the agent hours of each size from a finished phase (LV-P0-14).

P0 measured 15h51m of agent time for 22h24m estimated (0.71), with outliers both ways. A size with enough measured
tickets takes their median, which one outlier does not move; a size with fewer is scaled by the phase's ratio.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.roadmap_gantt.helpers import ROADMAP, git, make_roadmap_repo, run_script

SCRIPT = "reports/roadmap_gantt.py"
GRAPH = ROADMAP / "gantt" / "ticket-graph.json"
AGENT_TIMES = {"T0.01": "30m00s", "T0.02": "36m00s", "T0.03": "2h00m00s"}
PROGRESS = "| 🤖 Time with agents working (sum of runs) | {time} |\n"


def a_measured_phase(tmp_path: Path) -> Path:
    """Return a roadmap whose three P0 tickets are merged, all of size M, with their agent times measured."""
    repo = make_roadmap_repo(tmp_path)
    graph = json.loads((repo / GRAPH).read_text(encoding="utf-8"))
    for ticket, spent in AGENT_TIMES.items():
        graph["tickets"][ticket]["size"] = "M"
        folder = repo / "docs" / "tickets" / ticket
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "EXPLAIN.md").write_text("# Explain\n", encoding="utf-8")
        (folder / "PROGRESS.md").write_text(PROGRESS.format(time=spent), encoding="utf-8")
    (repo / GRAPH).write_text(json.dumps(graph, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "P0 merged")
    return repo


def hours(repo: Path) -> JsonTypes.Object:
    found: JsonTypes.Object = json.loads((repo / GRAPH).read_text(encoding="utf-8"))["hours"]
    return found


class TestRoadmapGanttCalibrate:
    def test_a_size_with_enough_tickets_takes_their_median_and_the_others_the_phase_s_ratio(
        self, tmp_path: Path
    ) -> None:
        repo = a_measured_phase(tmp_path)
        result = run_script(SCRIPT, repo, "calibrate", "--from-phase", "P0")
        assert result.returncode == 0, result.stderr
        assert "3 tickets, 3.1 h measured for 2.4 h estimated (ratio 1.29)" in result.stdout
        assert "| M | 3 | 0.8 | 0.6 | median | 0.6 |" in result.stdout
        assert "| S | 0 | 0.4 | - | ratio | 0.52 |" in result.stdout
        assert "| L | 0 | 1.6 | - | ratio | 2.07 |" in result.stdout
        assert hours(repo)["agent"] == {"S": 0.4, "M": 0.8, "L": 1.6}

    def test_write_records_the_hours_and_their_calibration_and_the_plan_builds_from_them(self, tmp_path: Path) -> None:
        repo = a_measured_phase(tmp_path)
        before = json.loads((repo / GRAPH).read_text(encoding="utf-8"))
        result = run_script(SCRIPT, repo, "calibrate", "--from-phase", "P0", "--write")
        assert result.returncode == 0, result.stderr
        found = hours(repo)
        assert found["agent"] == {"S": 0.52, "M": 0.6, "L": 2.07}
        calibration = found["calibration"]
        assert isinstance(calibration, dict)
        assert (calibration["phase"], calibration["tickets"], calibration["ratio"]) == ("P0", 3, 1.29)
        after = json.loads((repo / GRAPH).read_text(encoding="utf-8"))
        assert after["tickets"] == before["tickets"]
        assert after["hours"]["human"] == before["hours"]["human"]
        assert run_script(SCRIPT, repo, "build").returncode == 0
        assert run_script(SCRIPT, repo, "check").stdout == ""

    def test_a_phase_with_no_merged_ticket_measured_has_nothing_to_calibrate_from(self, tmp_path: Path) -> None:
        result = run_script(SCRIPT, make_roadmap_repo(tmp_path), "calibrate", "--from-phase", "P1")
        assert result.returncode == 1
        assert "nothing to calibrate from" in result.stderr
