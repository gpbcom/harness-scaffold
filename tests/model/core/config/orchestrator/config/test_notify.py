from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.exception import SEOrchestratorNotifyConfigInvalidSection

NOTIFY: Dict[str, JsonValue] = {
    "sinks": [{"kind": "command", "command": ["notify-send", "{summary}"], "events": ["run-failed"]}]
}


class TestOrchestratorConfigNotify:
    @pytest.mark.parametrize("data", [{}, {"notify": None}])
    def test_an_absent_notify_is_none_and_left_out_of_the_dump(self, data: Dict[str, JsonValue]) -> None:
        config = OrchestratorConfig.model_validate(data)

        assert config.notify is None
        assert "notify" not in config.model_dump()
        assert config == OrchestratorConfig()

    def test_a_mapping_under_notify_becomes_a_notify_config(self) -> None:
        config = OrchestratorConfig.model_validate({"notify": NOTIFY})

        assert isinstance(config.notify, OrchestratorNotifyConfig)
        assert config.notify == OrchestratorNotifyConfig.model_validate(NOTIFY)

    def test_a_notify_config_is_accepted_as_the_notify(self) -> None:
        notify = OrchestratorNotifyConfig.model_validate(NOTIFY)

        config = OrchestratorConfig.model_validate({"notify": notify})

        assert config.notify == notify

    @pytest.mark.parametrize("value", [[], ["sinks"], "command", 3, True])
    def test_a_notify_that_is_no_mapping_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEOrchestratorNotifyConfigInvalidSection):
            OrchestratorConfig.model_validate({"notify": value})

    def test_a_notify_with_a_sink_survives_a_round_trip(self) -> None:
        config = OrchestratorConfig.model_validate({"notify": NOTIFY})

        dumped = config.model_dump()

        assert dumped["notify"] == NOTIFY
        assert OrchestratorConfig.model_validate(dumped) == config
