from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.module.qa.enums import FindingKind, PersonaVerdict, ReleaseStatus
from hscaffold.model.module.qa.judge.enums import MissionOutcome
from hscaffold.model.module.qa.verdict.count.kind.kind import FindingCounts
from hscaffold.model.module.qa.verdict.enums import ScriptStatus
from hscaffold.model.module.qa.verdict.result.result import ScriptResult
from tests.module.qa.verdict.run.run.helpers import (
    CLERK,
    GUARD,
    SCENARIO_A,
    SCENARIO_B,
    TECHNICIAN,
    agent_finding,
    answer_for,
    build_record,
    build_run,
    failing,
    judge,
    passing,
    passing_attempts,
)
from tests.module.qa.verdict.run.stand_in_agent import CannedTriageAgent
from tests.module.qa.verdict.stand_in_runner import ScriptedRunner


def statuses(run_results: List[ScriptResult]) -> Dict[str, ScriptStatus]:
    return {result.id: result.status for result in run_results}


class TestJudging:
    def test_a_script_failing_three_times_out_of_three_is_re_run_triaged_and_blocks_the_release(
        self, folder: Path
    ) -> None:
        runner = ScriptedRunner({SCENARIO_A: [failing(SCENARIO_A), failing(SCENARIO_A)]})
        agent = CannedTriageAgent(folder, {SCENARIO_A: answer_for(SCENARIO_A)})
        attempts = [failing(SCENARIO_A), passing(SCENARIO_B)]

        run = judge(build_run(folder, runner, agent, attempts))

        assert runner.restores == 2
        assert runner.played == [SCENARIO_A, SCENARIO_A]
        assert agent.asked == [SCENARIO_A]
        assert run.verdict is not None
        assert run.verdict.counts == FindingCounts.model_validate({"bug": {"S1": 1}})
        assert run.verdict.release_status is ReleaseStatus.BLOCKED
        assert {item.persona_id: item.verdict for item in run.verdict.persona_verdicts}[
            TECHNICIAN
        ] is PersonaVerdict.NOT_USABLE
        assert statuses(run.results)[SCENARIO_A] is ScriptStatus.FAIL
        assert {result.id: result.attempts for result in run.results}[SCENARIO_A] == 3

    def test_an_agent_finding_with_no_scenario_is_a_usability_issue_and_never_a_bug(self, folder: Path) -> None:
        runner = ScriptedRunner({})
        agent = CannedTriageAgent(folder, {"F-1": answer_for("F-1", severity="S1")})

        run = judge(build_run(folder, runner, agent, findings=[agent_finding("F-1")]))

        assert run.verdict is not None
        assert run.verdict.counts.counts_for(FindingKind.BUG) == []
        assert run.verdict.counts == FindingCounts.model_validate({"usability-issue": {"high": 1}})
        assert run.verdict.release_status is not ReleaseStatus.BLOCKED
        assert runner.played == []

    def test_a_flaky_script_is_a_test_defect_and_no_agent_is_asked(self, folder: Path) -> None:
        runner = ScriptedRunner({SCENARIO_B: [passing(SCENARIO_B, "timeout"), passing(SCENARIO_B, "timeout")]})
        agent = CannedTriageAgent(folder, {})
        attempts = [passing(SCENARIO_A), failing(SCENARIO_B, "timeout")]

        run = judge(build_run(folder, runner, agent, attempts))

        assert agent.asked == []
        assert run.verdict is not None
        assert run.verdict.counts == FindingCounts.model_validate({"test-defect": {"unrated": 1}})
        assert statuses(run.results)[SCENARIO_B] is ScriptStatus.FLAKY

    def test_a_quarantined_script_creates_no_finding_but_keeps_its_script_result(self, folder: Path) -> None:
        runner = ScriptedRunner({SCENARIO_A: [failing(SCENARIO_A), failing(SCENARIO_A)]})
        agent = CannedTriageAgent(folder, {})
        attempts = [failing(SCENARIO_A), passing(SCENARIO_B)]
        history = {SCENARIO_A: [True, False, True]}

        run = judge(build_run(folder, runner, agent, attempts, history=history))

        assert agent.asked == []
        assert run.outcomes == []
        assert run.verdict is not None
        assert run.verdict.counts == FindingCounts()
        assert statuses(run.results)[SCENARIO_A] is ScriptStatus.FAIL

    def test_a_degraded_record_is_never_pass(self, folder: Path) -> None:
        runner = ScriptedRunner({})
        agent = CannedTriageAgent(folder, {})

        run = judge(build_run(folder, runner, agent, record=build_record(degraded=True)))

        assert run.verdict is not None
        assert run.verdict.degraded is True
        assert run.verdict.release_status is not ReleaseStatus.PASS

    def test_a_persona_with_no_delivered_item_is_not_applicable(self, folder: Path) -> None:
        runner = ScriptedRunner({})
        agent = CannedTriageAgent(folder, {})

        run = judge(build_run(folder, runner, agent))

        assert run.verdict is not None
        assert {item.persona_id: item.verdict for item in run.verdict.persona_verdicts}[
            GUARD
        ] is PersonaVerdict.NOT_APPLICABLE
        assert {item.persona_id: item.verdict for item in run.verdict.persona_verdicts}[
            TECHNICIAN
        ] is PersonaVerdict.USABLE
        assert run.verdict.release_status is ReleaseStatus.PASS

    @pytest.mark.parametrize(
        ("clerk_status", "expected"), [("approved", []), ("draft", [CLERK])], ids=["approved", "draft"]
    )
    def test_provisional_lists_the_personas_that_are_not_approved(
        self, folder: Path, clerk_status: str, expected: List[str]
    ) -> None:
        runner = ScriptedRunner({})
        agent = CannedTriageAgent(folder, {})

        run = judge(build_run(folder, runner, agent, clerk_status=clerk_status))

        assert run.verdict is not None
        assert run.verdict.provisional == expected

    def test_a_mission_that_failed_makes_its_persona_not_usable(self, folder: Path) -> None:
        runner = ScriptedRunner({})
        agent = CannedTriageAgent(folder, {})
        missions = {TECHNICIAN: MissionOutcome.SUCCEEDED, CLERK: MissionOutcome.FAILED}

        run = judge(build_run(folder, runner, agent, missions=missions))

        assert run.verdict is not None
        assert {item.persona_id: item.verdict for item in run.verdict.persona_verdicts}[
            CLERK
        ] is PersonaVerdict.NOT_USABLE
        assert run.verdict.release_status is ReleaseStatus.BLOCKED

    def test_verdicts_json_is_written_in_the_folder(self, folder: Path) -> None:
        runner = ScriptedRunner({})
        agent = CannedTriageAgent(folder, {})

        run = judge(build_run(folder, runner, agent, passing_attempts()))

        written = folder / "verdicts.json"
        assert run.path == written
        assert written.is_file()
        data = json.loads(written.read_text(encoding="utf-8"))
        assert data["release-status"] == "pass"
        assert run.verdict is not None
        assert data["run-id"] == run.verdict.run_id
