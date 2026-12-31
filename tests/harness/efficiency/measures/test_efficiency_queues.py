from __future__ import annotations

# Standard library imports
import json
import os
from datetime import datetime
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.phases.phase_report_checker import PhaseReportChecker
from tests.harness.efficiency.helpers import FIRST, SECOND, efficiency, make_repo, report_text

HELD = "| 2020-01-01 10:12 | Start held: T7.01 not done yet | start rule | ⛔ |\n"
GAVE_UP = "| 2020-01-01 10:21 | Hook gave up on a heavy-work slot after 1200 s in worker | hook | ⏭️ |\n"
APPROVED = "| 2020-01-01 10:10 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |\n"


def a_phase(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The phase of the helpers, with the four waits recorded: in the first ticket and on the machine."""
    main = make_repo(tmp_path)
    folder = main / "docs" / "tickets" / FIRST
    progress = folder / "PROGRESS.md"
    progress.write_text(
        progress.read_text(encoding="utf-8").replace(APPROVED, APPROVED + HELD + GAVE_UP), encoding="utf-8"
    )
    run = {"slot_wait_s": 90, "checks": [{"name": "pytest tests", "duration_s": 600}]}
    (folder / "tests-evidences" / "check-times.json").write_text(
        json.dumps({"ticket": FIRST, "runs": [run, run]}), encoding="utf-8"
    )
    monkeypatch.setenv("HS_THROTTLE_DIR", str(tmp_path / "throttle"))
    (tmp_path / "throttle").mkdir()
    at = datetime(2020, 1, 1, 10, 30).timestamp()
    own = {"at": at, "waited_s": 30, "ticket": "", "repository": os.path.realpath(main / ".git")}
    other = {**own, "repository": "/elsewhere"}
    (tmp_path / "throttle" / "waits.jsonl").write_text(f"{json.dumps(own)}\n{json.dumps(other)}\n", encoding="utf-8")
    return main


class TestEfficiencyQueues:
    def test_it_reads_what_each_ticket_waited_for_and_where_its_checks_time_went(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        result = efficiency(a_phase(tmp_path, monkeypatch), "collect", "--phase", "P8", "--json", "--offline")
        assert result.returncode == 0, result.stderr
        facts: JsonTypes.Object = json.loads(result.stdout)
        first, second = facts["tickets"]  # type: ignore[misc]
        assert first["queues"] == {"verify_runs": 2, "slot_wait_s": 180, "checks": {"pytest tests": 1200}}
        assert first["events"]["holds"] == ["T7.01 not done yet"]
        assert first["events"]["hook_give_up_s"] == [1200]
        assert first["approval_to_build_min"] == 10
        assert (second["ticket"], second["queues"]["verify_runs"]) == (SECOND, 0)
        assert facts["queues"] == {"throttle": {"waits": 1, "waited_s": 30}, "hook_no_ticket": None}

    def test_the_markdown_holds_the_queues(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        result = efficiency(a_phase(tmp_path, monkeypatch), "collect", "--phase", "P8", "--offline")
        assert result.returncode == 0, result.stderr
        assert "## Queues" in result.stdout
        assert "| pytest tests | 20m00s |" in result.stdout
        assert "API throttle waits: 1, 0m30s in all." in result.stdout
        assert "Hook give-ups of no ticket: not known." in result.stdout

    def test_a_report_of_a_measured_phase_without_its_queues_is_refused(self) -> None:
        checker = PhaseReportChecker()
        text = report_text().replace("P8", "P10")
        assert any("### 🚦 Queues" in problem for problem in checker.report_problems(text, 10))
        assert not checker.report_problems(text + "\n### 🚦 Queues\n", 10)
        assert not checker.report_problems(report_text(), 8)
