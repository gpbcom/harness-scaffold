from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.core.config.orchestrator.exception import (
    SEInvalidOrchestratorConfigException,
    SEOrchestratorConfigInvalidMaxAgents,
    SEOrchestratorConfigInvalidMaxCpuPercent,
    SEOrchestratorConfigInvalidMaxMemoryPercent,
    SEOrchestratorConfigInvalidReportInterval,
)


class TestOrchestratorConfig:
    def test_defaults(self) -> None:
        config = OrchestratorConfig()
        assert config.max_agents == 8
        assert config.max_cpu_percent == 85
        assert config.max_memory_percent == 80
        assert config.report_interval_s == 120
        assert OrchestratorConfig.SECTION == "orchestrator"

    def test_full_valid_construction(self) -> None:
        config = OrchestratorConfig.model_validate(
            {"max-agents": 3, "max-cpu-percent": 50, "max-memory-percent": 60, "report-interval-s": 30}
        )
        assert config.max_agents == 3
        assert config.max_cpu_percent == 50
        assert config.max_memory_percent == 60
        assert config.report_interval_s == 30

    def test_none_becomes_the_default(self) -> None:
        config = OrchestratorConfig.model_validate(
            {"max-agents": None, "max-cpu-percent": None, "max-memory-percent": None, "report-interval-s": None}
        )
        assert config == OrchestratorConfig()

    @pytest.mark.parametrize(
        ("key", "value", "error"),
        [
            ("max-agents", 0, SEOrchestratorConfigInvalidMaxAgents),
            ("max-agents", True, SEOrchestratorConfigInvalidMaxAgents),
            ("max-agents", 2.5, SEOrchestratorConfigInvalidMaxAgents),
            ("max-agents", "4", SEOrchestratorConfigInvalidMaxAgents),
            ("max-cpu-percent", 0, SEOrchestratorConfigInvalidMaxCpuPercent),
            ("max-cpu-percent", 101, SEOrchestratorConfigInvalidMaxCpuPercent),
            ("max-cpu-percent", True, SEOrchestratorConfigInvalidMaxCpuPercent),
            ("max-cpu-percent", 85.5, SEOrchestratorConfigInvalidMaxCpuPercent),
            ("max-cpu-percent", "85", SEOrchestratorConfigInvalidMaxCpuPercent),
            ("max-memory-percent", 0, SEOrchestratorConfigInvalidMaxMemoryPercent),
            ("max-memory-percent", 101, SEOrchestratorConfigInvalidMaxMemoryPercent),
            ("max-memory-percent", False, SEOrchestratorConfigInvalidMaxMemoryPercent),
            ("max-memory-percent", 80.5, SEOrchestratorConfigInvalidMaxMemoryPercent),
            ("max-memory-percent", "80", SEOrchestratorConfigInvalidMaxMemoryPercent),
            ("report-interval-s", 0, SEOrchestratorConfigInvalidReportInterval),
            ("report-interval-s", True, SEOrchestratorConfigInvalidReportInterval),
            ("report-interval-s", 1.5, SEOrchestratorConfigInvalidReportInterval),
            ("report-interval-s", "120", SEOrchestratorConfigInvalidReportInterval),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        with pytest.raises(error):
            OrchestratorConfig.model_validate({key: value})

    @pytest.mark.parametrize("key", ["colour", "max_agents", "max_cpu_percent", "report_interval_s"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        data: Dict[str, JsonValue] = {key: 3}
        with pytest.raises(SEHarnessConfigUnknownKey):
            OrchestratorConfig.model_validate(data)

    def test_round_trip(self) -> None:
        config = OrchestratorConfig.model_validate({"max-agents": 2, "report-interval-s": 10})
        dumped = config.model_dump()
        assert list(dumped) == ["max-agents", "max-cpu-percent", "max-memory-percent", "report-interval-s"]
        assert OrchestratorConfig.model_validate(dumped) == config

    @pytest.mark.parametrize(
        "error",
        [
            SEOrchestratorConfigInvalidMaxAgents,
            SEOrchestratorConfigInvalidMaxCpuPercent,
            SEOrchestratorConfigInvalidMaxMemoryPercent,
            SEOrchestratorConfigInvalidReportInterval,
        ],
    )
    def test_every_exception_is_an_invalid_orchestrator_config_exception(
        self, error: Type[SEInvalidModelException]
    ) -> None:
        assert issubclass(error, SEInvalidOrchestratorConfigException)
        assert issubclass(error, SEInvalidModelException)
