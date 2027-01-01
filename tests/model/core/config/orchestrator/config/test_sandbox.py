from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.core.config.orchestrator.enums import SandboxRequirement
from hscaffold.model.core.config.orchestrator.exception import SEOrchestratorConfigInvalidSandbox


class TestOrchestratorConfigSandbox:
    @pytest.mark.parametrize("data", [{}, {"sandbox": None}])
    def test_an_absent_sandbox_is_none_and_left_out_of_the_dump(self, data: Dict[str, JsonValue]) -> None:
        config = OrchestratorConfig.model_validate(data)

        assert config.sandbox is None
        assert "sandbox" not in config.model_dump()
        assert config == OrchestratorConfig()

    @pytest.mark.parametrize("value", ["required", " required ", SandboxRequirement.REQUIRED])
    def test_a_required_sandbox_becomes_the_requirement(self, value: str) -> None:
        config = OrchestratorConfig.model_validate({"sandbox": value})

        assert config.sandbox is SandboxRequirement.REQUIRED

    @pytest.mark.parametrize("value", ["optional", "Required", "", True, 1, ["required"]])
    def test_any_other_sandbox_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEOrchestratorConfigInvalidSandbox):
            OrchestratorConfig.model_validate({"sandbox": value})

    def test_a_required_sandbox_is_written_back_unchanged(self) -> None:
        config = OrchestratorConfig.model_validate({"sandbox": "required"})

        dumped = config.model_dump(mode="json")

        assert dumped["sandbox"] == "required"
        assert OrchestratorConfig.model_validate(dumped) == config

    def test_a_section_without_the_new_keys_dumps_as_before(self) -> None:
        config = OrchestratorConfig.model_validate({"max-agents": 3})

        assert config.model_dump(mode="json") == {
            "max-agents": 3,
            "max-cpu-percent": 85,
            "max-memory-percent": 80,
            "report-interval-s": 120,
            "stall-after-s": 1200,
            "ci-roles": None,
        }
