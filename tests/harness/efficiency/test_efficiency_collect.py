from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.efficiency.helpers import FIRST, SECOND, efficiency, make_repo


class TestEfficiencyCollect:
    def facts(self, tmp_path: Path) -> JsonTypes.Object:
        result = efficiency(make_repo(tmp_path), "collect", "--phase", "P8", "--json", "--offline")
        assert result.returncode == 0, result.stderr
        facts: JsonTypes.Object = json.loads(result.stdout)
        return facts

    def test_it_reads_the_timings_of_every_ticket_of_the_phase(self, tmp_path: Path) -> None:
        facts = self.facts(tmp_path)
        rows = facts["tickets"]
        assert [row["ticket"] for row in rows] == [FIRST, SECOND]  # type: ignore[attr-defined]
        timings = rows[0]["timings"]  # type: ignore[index]
        assert timings["overall_s"] == 6360
        assert timings["agent_s"] == 1800
        assert timings["between_s"] == 4560
        assert timings["runs"] == 2
        assert timings["tokens_total"] == 3_500_000
        assert timings["by_model"]["🔵 sonnet"]["cache_read"] == 2_000_000

    def test_it_counts_the_rework_and_the_waits_of_the_events(self, tmp_path: Path) -> None:
        events = self.facts(tmp_path)["tickets"][0]["events"]  # type: ignore[index]
        assert events["verify_failed"] == 1
        assert events["counts"]["verify_rounds"] == 2
        assert events["counts"]["check_stops"] == 1
        assert events["blocked_files"] == 2
        assert events["blocking_findings"] == 2
        assert events["counts"]["review_full"] == 1
        assert events["counts"]["review_confirm"] == 1
        assert events["plan_wait_min"] == 10
        assert events["code_review_wait_min"] == [30]
        assert events["harness_waits"] == [12]

    def test_it_sums_the_steps_by_kind_of_agent(self, tmp_path: Path) -> None:
        facts = self.facts(tmp_path)
        kinds = facts["kinds"]
        assert kinds["test-writer"]["steps"] == 4  # type: ignore[index]
        assert kinds["test-writer"]["fixes"] == 2  # type: ignore[index]
        assert kinds["implementer"]["failed"] == 2  # type: ignore[index]
        assert kinds["runner"]["steps"] == 2  # type: ignore[index]
        assert facts["tickets"][0]["retries"] == 1  # type: ignore[index]

    def test_it_reads_the_review_the_plan_the_follow_ups_and_the_evidence(self, tmp_path: Path) -> None:
        row = self.facts(tmp_path)["tickets"][0]  # type: ignore[index]
        assert row["review"]["assumptions"] == 2
        assert row["plan"] == {"tasks": 3, "waves": 2, "agents": {"test-writer": 1, "implementer": 1, "doc-writer": 1}}
        assert (row["follow_ups"], row["harness_follow_ups"]) == (2, 1)
        assert row["evidences"] == 1
        assert row["estimate_agent_s"] == 1440

    def test_it_finds_each_ticket_merge_and_the_harness_fix_merged_during_the_phase(self, tmp_path: Path) -> None:
        facts = self.facts(tmp_path)
        assert [row["merge"]["pr"] for row in facts["tickets"]] == [11, 13]  # type: ignore[attr-defined, index]
        gaps = facts["gaps"]
        assert [(gap["pr"], gap["kind"], gap["when"]) for gap in gaps] == [(12, "harness", "during")]  # type: ignore[attr-defined]
        assert gaps[0]["tickets_waiting"] == [FIRST, SECOND]  # type: ignore[index]
        assert facts["critical_path"]["tickets"] == [FIRST, SECOND]  # type: ignore[index]
        assert facts["github"] == "not known"

    def test_the_markdown_holds_every_table_and_says_what_is_not_known(self, tmp_path: Path) -> None:
        result = efficiency(make_repo(tmp_path), "collect", "--phase", "P8", "--offline")
        assert result.returncode == 0, result.stderr
        for heading in ("## Phase", "## Tokens by model", "## Agent kinds", "## Tickets", "## Rework and the person"):
            assert heading in result.stdout
        assert "| **All** |" in result.stdout
        assert "not known" in result.stdout
