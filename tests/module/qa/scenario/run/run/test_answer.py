from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path
from typing import Dict

from pydantic import JsonValue

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.answer.answer import ScenarioAnswer
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.scenario.agent.agent import ScenarioCompilerAgent
from hscaffold.module.qa.scenario.run.run import ScenarioCompileRun
from hscaffold.module.qa.scenario.store.store import ScenarioStore
from tests.module.qa.scenario.agent.stand_in_adapter import RecordingAdapter
from tests.module.qa.scenario.run.run.helpers import (
    ADDED,
    ALL_IDS,
    CHANGED,
    CURRENT,
    PERSONA,
    ambiguity_for,
    answer_for,
    build_config,
    build_run,
    default_answers,
    rule_answer,
    write_manifest,
)
from tests.module.qa.scenario.run.stand_in_agent import StandInCompilerAgent


class TestAnswer:
    def test_a_rule_that_forbids_gives_a_negative_scenario_beside_the_positive_one(
        self, project: Dict[str, Path]
    ) -> None:
        answers = default_answers(ALL_IDS)
        answers[ADDED] = answer_for(ADDED, ["R-FORBID"], forbids=["R-FORBID"])
        run = build_run(project, StandInCompilerAgent(project["specs"], answers))

        asyncio.run(run.execute())

        titles = [
            scenario.title for scenario in ScenarioStore(project["scenarios"]).read(CURRENT) if ADDED in scenario.id
        ]
        assert titles == ["R-FORBID holds", "R-FORBID is refused"]
        assert [scenario.id for scenario in run.scenarios if ADDED in scenario.id] == [
            f"SC-{CURRENT}-{ADDED}-01",
            f"SC-{CURRENT}-{ADDED}-02",
        ]

    def test_an_ambiguous_answer_writes_draft_scenarios_with_their_ambiguity_and_records_a_finding(
        self, project: Dict[str, Path]
    ) -> None:
        answers = default_answers(ALL_IDS)
        answers[ADDED] = ScenarioAnswer(rules=[rule_answer(ADDED, "R-OPEN")], ambiguity=ambiguity_for(ADDED))
        run = build_run(project, StandInCompilerAgent(project["specs"], answers))

        asyncio.run(run.execute())

        written = [scenario for scenario in ScenarioStore(project["scenarios"]).read(CURRENT) if ADDED in scenario.id]
        assert written
        assert all(scenario.status.value == "draft" and scenario.ambiguity is not None for scenario in written)
        assert run.compilation is not None
        findings = [finding for finding in run.compilation.findings if finding.spec_id == ADDED]
        assert len(findings) == 1
        assert findings[0].kind.value == "ambiguity"
        assert findings[0].scenarios == [scenario.id for scenario in written]
        assert findings[0].question == "Is the line refused or only flagged?"

    def test_an_answer_that_is_only_an_ambiguity_records_the_finding_and_writes_nothing(
        self, project: Dict[str, Path]
    ) -> None:
        answers = default_answers(ALL_IDS)
        answers[ADDED] = ScenarioAnswer(rules=[], ambiguity=ambiguity_for(ADDED))
        run = build_run(project, StandInCompilerAgent(project["specs"], answers))

        asyncio.run(run.execute())

        assert not [scenario for scenario in ScenarioStore(project["scenarios"]).read(CURRENT) if ADDED in scenario.id]
        assert run.compilation is not None
        assert [finding.spec_id for finding in run.compilation.findings] == [ADDED]
        assert run.compilation.findings[0].scenarios == []
        assert CHANGED not in [finding.spec_id for finding in run.compilation.findings]

    def test_an_answer_with_only_the_keys_the_shipped_template_names_is_accepted(
        self, project: Dict[str, Path], tmp_path: Path
    ) -> None:
        template = ScenarioCompilerAgent(project["specs"]).template.read_text(encoding="utf-8")
        line = next(item for item in template.splitlines() if item.startswith("- Each scenario is a mapping"))
        keys = re.findall(r"`([a-z-]+)`", line)
        example = FleetContract(ContractName.SCENARIO).example().model_dump(mode="json", exclude_unset=True)
        scenario: Dict[str, JsonValue] = {key: example[key] for key in keys}
        scenario["persona"] = PERSONA
        scenario["spec-refs"] = [ADDED]
        scenario["then"] = [f"The line is accepted ({ADDED})"]
        result = {
            "status": "done",
            "rules": [{"rule": "R-ONE", "forbids": False, "positive": scenario}],
            "ambiguity": None,
        }
        adapter = RecordingAdapter(f"print({json.dumps(result)!r})")
        write_manifest(project["manifest"], CURRENT, [ADDED])
        credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
        agent = ScenarioCompilerAgent(
            project["specs"],
            routing=AgentRouting(build_config(), adapters={"claude-code": adapter}),
            throttle=MachineThrottle(None, str(project["specs"]), credit=credit, folder=tmp_path / "throttle"),
            credit=credit,
            journal=CallJournal(project["specs"], home=tmp_path / "home"),
        )
        run = ScenarioCompileRun(
            build_config(),
            project["specs"],
            project["manifest"],
            project["personas"],
            project["scenarios"],
            agent=agent,
        )

        asyncio.run(run.execute())

        assert run.compilation is not None
        assert run.compilation.failed == []
        assert [item.id for item in run.scenarios] == [f"SC-{CURRENT}-{ADDED}-01"]
