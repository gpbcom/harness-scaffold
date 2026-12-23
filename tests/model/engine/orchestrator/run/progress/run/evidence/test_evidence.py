from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence import AgentEvidence
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.exception import SEAgentEvidenceInvalidTaskId
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence import RunEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.exception import (
    SEInvalidRunEvidenceException,
    SERunEvidenceDuplicateTask,
    SERunEvidenceInvalidAgents,
    SERunEvidenceInvalidLive,
)


def agent_data(task_id: str) -> Dict[str, Union[JsonValue, datetime]]:
    return {"task_id": task_id, "last_row_at": datetime(2026, 12, 23, 10, 5, tzinfo=UTC), "turns": 3}


class TestRunEvidence:
    def test_defaults(self) -> None:
        evidence = RunEvidence()

        assert evidence.live is True
        assert evidence.agents == []

    def test_full_valid_construction(self) -> None:
        agents: List[AgentEvidence] = [AgentEvidence(task_id="K01"), AgentEvidence(task_id="K02", failed=True)]

        evidence = RunEvidence(live=False, agents=agents)

        assert evidence.live is False
        assert evidence.agents == agents

    def test_agents_given_as_dicts_become_evidence_in_the_same_order(self) -> None:
        evidence = RunEvidence.model_validate({"agents": [agent_data("K02"), agent_data("K01")]})

        assert all(isinstance(agent, AgentEvidence) for agent in evidence.agents)
        assert [agent.task_id for agent in evidence.agents] == ["K02", "K01"]

    def test_none_becomes_the_default(self) -> None:
        evidence = RunEvidence.model_validate({"live": None, "agents": None})

        assert evidence.live is True
        assert evidence.agents == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("live", 0, SERunEvidenceInvalidLive),
            ("live", 1, SERunEvidenceInvalidLive),
            ("live", "true", SERunEvidenceInvalidLive),
            ("agents", "K01", SERunEvidenceInvalidAgents),
            ("agents", 5, SERunEvidenceInvalidAgents),
            ("agents", ["K01"], SERunEvidenceInvalidAgents),
            ("agents", [{}], SERunEvidenceInvalidAgents),
            ("agents", [{"task_id": ""}], SERunEvidenceInvalidAgents),
            ("agents", [{"task_id": "K01", "colour": "red"}], SERunEvidenceInvalidAgents),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            RunEvidence.model_validate({field: value})

    def test_a_refused_agent_keeps_its_error_as_the_cause(self) -> None:
        with pytest.raises(SERunEvidenceInvalidAgents) as caught:
            RunEvidence.model_validate({"agents": [{"task_id": ""}]})

        assert isinstance(caught.value.__cause__, SEAgentEvidenceInvalidTaskId)

    @pytest.mark.parametrize("second", ["K01", " K01 "])
    def test_two_agents_with_the_same_task_id_are_refused(self, second: str) -> None:
        with pytest.raises(SERunEvidenceDuplicateTask):
            RunEvidence.model_validate({"agents": [agent_data("K01"), agent_data(second)]})

    @pytest.mark.parametrize(
        "exception",
        [SERunEvidenceDuplicateTask, SERunEvidenceInvalidAgents, SERunEvidenceInvalidLive],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRunEvidenceException)
        assert issubclass(SEInvalidRunEvidenceException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RunEvidence.model_validate({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        evidence = RunEvidence()

        with pytest.raises(ValidationError):
            evidence.live = False

    def test_round_trip(self) -> None:
        evidence = RunEvidence.model_validate({"live": False, "agents": [agent_data("K01"), agent_data("K02")]})

        assert RunEvidence.model_validate(evidence.model_dump()) == evidence
