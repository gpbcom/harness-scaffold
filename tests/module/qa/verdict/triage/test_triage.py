from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.model.module.qa.judge.candidate.candidate import TriageCandidate
from hscaffold.model.module.qa.judge.enums import TriageStatus
from hscaffold.module.qa.verdict.triage.agent.agent import TriageAgent
from hscaffold.module.qa.verdict.triage.triage import TriageStep
from tests.module.qa.verdict.triage.agent.stand_in_adapter import TriageStandInAdapter


def build_config() -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


def an_agent_candidate(candidate_id: str) -> TriageCandidate:
    return TriageCandidate.model_validate(
        {
            "id": candidate_id,
            "source": "agent",
            "persona": "field-technician",
            "spec-refs": ["BR-F8-03"],
            "evidence": ["evidence/screenshot-one.png"],
        }
    )


def a_flaky_script_candidate() -> TriageCandidate:
    return TriageCandidate.model_validate(
        {"id": "script-flaky", "source": "script", "persona": "field-technician", "scenario": "login-works"}
    )


def an_answer(candidate_id: str, **changes: JsonValue) -> Dict[str, JsonValue]:
    answer: Dict[str, JsonValue] = {"candidate": candidate_id, "kind": "usability-issue", "impact": "medium"}
    answer.update(changes)
    return answer


def a_step(tmp_path: Path, adapter: TriageStandInAdapter) -> TriageStep:
    folder = tmp_path / "run"
    folder.mkdir()
    credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
    agent = TriageAgent(
        folder,
        routing=AgentRouting(build_config(), adapters={"claude-code": adapter}),
        throttle=MachineThrottle(None, str(folder), credit=credit, folder=tmp_path / "throttle"),
        credit=credit,
        journal=CallJournal(folder, home=tmp_path / "home"),
    )
    return TriageStep(agent)


class TestTriageStep:
    def test_a_flaky_script_candidate_is_settled_without_asking_the_agent(self, tmp_path: Path) -> None:
        adapter = TriageStandInAdapter([an_answer("script-flaky")])
        step = a_step(tmp_path, adapter)
        outcomes = asyncio.run(step.triage(build_config(), [a_flaky_script_candidate()], []))
        assert (outcomes[0].kind, adapter.requests) == (FindingKind.TEST_DEFECT, [])

    def test_an_invalid_answer_twice_gives_a_triage_failed_outcome_that_is_never_a_bug(self, tmp_path: Path) -> None:
        adapter = TriageStandInAdapter([an_answer("finding-one", kind="bug")])
        step = a_step(tmp_path, adapter)
        outcomes = asyncio.run(step.triage(build_config(), [an_agent_candidate("finding-one")], []))
        assert (outcomes[0].status, outcomes[0].kind) == (TriageStatus.TRIAGE_FAILED, None)

    def test_the_outcomes_come_back_sorted_by_candidate_id(self, tmp_path: Path) -> None:
        adapter = TriageStandInAdapter([an_answer("finding-b"), an_answer("finding-a")])
        step = a_step(tmp_path, adapter)
        candidates: List[TriageCandidate] = [an_agent_candidate("finding-b"), an_agent_candidate("finding-a")]
        outcomes = asyncio.run(step.triage(build_config(), candidates, []))
        assert [outcome.candidate for outcome in outcomes] == ["finding-a", "finding-b"]
