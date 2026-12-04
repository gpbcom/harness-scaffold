"""``roadmap_gantt.py pilots`` names the pilot tickets of a phase: one per kind of new area (TKT-20, LV-P0-10).

During P0 the harness changed twelve times while the tickets ran, most of them for the first ticket of a kind (the
first image, the first front end, the first chart); #878 held T0.03 and T0.05. A pilot of each new kind runs first,
alone, so that the gap stops one ticket, not the group.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.roadmap_gantt.helpers import git, make_roadmap_repo, run_script

SCRIPT = "reports/roadmap_gantt.py"
CLOSED_ENV = "HS_CLOSED_ISSUES"


class TestRoadmapGanttPilots:
    def test_each_kind_of_new_area_gets_the_ticket_that_can_start_first(self, tmp_path: Path) -> None:
        repo = make_roadmap_repo(tmp_path)
        result = run_script(SCRIPT, repo, "pilots", "--phase", "P1", "--json")
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout) == [
            {"kind": "🐳 service image", "pilot": "T1.01", "areas": ["backend/svc1"], "others": []},
            {"kind": "🧩 shared library", "pilot": "T1.03", "areas": ["backend/shared/lib1"], "others": []},
        ]

    def test_an_area_an_earlier_phase_already_built_needs_no_pilot(self, tmp_path: Path) -> None:
        repo = make_roadmap_repo(tmp_path)
        result = run_script(SCRIPT, repo, "pilots", "--phase", "P1")
        assert result.returncode == 0, result.stderr
        assert "T1.02" not in result.stdout
        assert "🖥️ front end" not in result.stdout
        assert result.stdout.splitlines()[1] == "T1.01 · 🐳 service image · backend/svc1 · then 0 other(s) of that kind"

    def test_a_kind_is_rehearsed_once_one_of_its_tickets_is_merged(self, tmp_path: Path) -> None:
        repo = make_roadmap_repo(tmp_path)
        result = run_script(SCRIPT, repo, "pilots", "--phase", "P0", "--json")
        assert result.returncode == 0, result.stderr
        assert [(item["kind"], item["pilot"]) for item in json.loads(result.stdout)] == [
            ("🖥️ front end", "T0.02"),
            ("🧩 shared library", "T0.03"),
        ]

    def test_a_ticket_whose_issue_is_closed_is_done_without_an_explain(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        repo = make_roadmap_repo(tmp_path)
        (repo / ".claude").mkdir()
        (repo / ".claude" / "github.json").write_text(
            json.dumps({"issues": {"T0.02": {"number": 12}}, "subissues": []}), encoding="utf-8"
        )
        monkeypatch.setenv(CLOSED_ENV, "12")
        result = run_script(SCRIPT, repo, "pilots", "--phase", "P0", "--json")
        assert result.returncode == 0, result.stderr
        assert [(item["kind"], item["pilot"]) for item in json.loads(result.stdout)] == [("🧩 shared library", "T0.03")]

    def test_a_stale_local_develop_does_not_hide_a_merged_ticket(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv(CLOSED_ENV, raising=False)
        origin = make_roadmap_repo(tmp_path)
        clone = tmp_path / "clone"
        git(tmp_path, "clone", "--quiet", str(origin), str(clone))
        (origin / "docs" / "tickets" / "T0.02").mkdir()
        (origin / "docs" / "tickets" / "T0.02" / "EXPLAIN.md").write_text("# Explain\n", encoding="utf-8")
        git(origin, "add", "-A")
        git(origin, "commit", "-q", "-m", "T0.02: done")
        git(clone, "fetch", "--quiet", "origin")
        result = run_script(SCRIPT, clone, "pilots", "--phase", "P0", "--json")
        assert result.returncode == 0, result.stderr
        assert [(item["kind"], item["pilot"]) for item in json.loads(result.stdout)] == [("🧩 shared library", "T0.03")]

    def test_a_phase_with_every_kind_rehearsed_says_so(self, tmp_path: Path) -> None:
        repo = make_roadmap_repo(tmp_path)
        graph_path = repo / "docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json"
        graph = json.loads(graph_path.read_text(encoding="utf-8"))
        for ticket in ("T1.01", "T1.03"):
            graph["tickets"][ticket]["area"] = "frontend/backoffice"
        graph_path.write_text(json.dumps(graph, indent=1), encoding="utf-8")
        result = run_script(SCRIPT, repo, "pilots", "--phase", "P1")
        assert result.returncode == 0, result.stderr
        assert result.stdout.startswith("no pilot left")

    def test_an_unknown_phase_is_refused(self, tmp_path: Path) -> None:
        result = run_script(SCRIPT, make_roadmap_repo(tmp_path), "pilots", "--phase", "one")
        assert result.returncode == 1
        assert "Unknown phase" in result.stderr
