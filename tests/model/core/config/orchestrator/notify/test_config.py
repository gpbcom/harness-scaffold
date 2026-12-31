from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.orchestrator.notify.config import OrchestratorNotifyConfig
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent
from hscaffold.model.core.config.orchestrator.notify.exception import (
    SEInvalidOrchestratorNotifyConfigException,
    SEOrchestratorNotifyConfigInvalidSection,
    SEOrchestratorNotifyConfigInvalidSinks,
)
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.core.config.orchestrator.notify.sink.exception import SENotifySinkConfigKindMismatch

DESKTOP: Dict[str, JsonValue] = {
    "kind": "command",
    "command": ["notify-send", "{summary}"],
    "events": ["plan-to-approve", "run-failed"],
}
CHAT: Dict[str, JsonValue] = {"kind": "webhook", "url-key": "notify-webhook", "events": ["run-failed"]}


class TestOrchestratorNotifyConfig:
    def test_defaults(self) -> None:
        assert OrchestratorNotifyConfig.SECTION == "orchestrator.notify"
        assert OrchestratorNotifyConfig.TIMEOUT_S == 10
        with pytest.raises(SEHarnessConfigMissingKey):
            OrchestratorNotifyConfig.model_validate({})

    def test_full_valid_construction(self) -> None:
        config = OrchestratorNotifyConfig.model_validate({"sinks": [DESKTOP, CHAT]})

        assert config.sinks == [NotifySinkConfig.model_validate(DESKTOP), NotifySinkConfig.model_validate(CHAT)]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEOrchestratorNotifyConfigInvalidSinks):
            OrchestratorNotifyConfig.model_validate({"sinks": None})

    @pytest.mark.parametrize("value", [[], {}, DESKTOP, "command", 3, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEOrchestratorNotifyConfigInvalidSinks):
            OrchestratorNotifyConfig.model_validate({"sinks": value})

    @pytest.mark.parametrize("key", ["colour", "timeout-s"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey):
            OrchestratorNotifyConfig.model_validate({"sinks": [DESKTOP], key: 3})

    def test_round_trip(self) -> None:
        config = OrchestratorNotifyConfig.model_validate({"sinks": [DESKTOP, CHAT]})

        dumped = config.model_dump()

        assert [list(sink) for sink in dumped["sinks"]] == [list(DESKTOP), list(CHAT)]
        assert OrchestratorNotifyConfig.model_validate(dumped) == config

    def test_a_sink_that_is_refused_refuses_the_section(self) -> None:
        with pytest.raises(SENotifySinkConfigKindMismatch):
            OrchestratorNotifyConfig.model_validate({"sinks": [{"kind": "webhook", "events": ["run-failed"]}]})

    @pytest.mark.parametrize(
        ("event", "positions"),
        [
            (NotifyEvent.RUN_FAILED, [0, 1]),
            (NotifyEvent.PLAN_TO_APPROVE, [0]),
            (NotifyEvent.FIX_PUSHED, []),
        ],
    )
    def test_the_sinks_for_an_event_are_those_that_accept_it_in_order(
        self, event: NotifyEvent, positions: List[int]
    ) -> None:
        config = OrchestratorNotifyConfig.model_validate({"sinks": [DESKTOP, CHAT]})

        assert config.sinks_for(event) == [config.sinks[position] for position in positions]

    @pytest.mark.parametrize(
        "error", [SEOrchestratorNotifyConfigInvalidSection, SEOrchestratorNotifyConfigInvalidSinks]
    )
    def test_every_exception_is_an_invalid_orchestrator_notify_config_exception(
        self, error: Type[SEInvalidModelException]
    ) -> None:
        assert issubclass(error, SEInvalidOrchestratorNotifyConfigException)
        assert issubclass(SEInvalidOrchestratorNotifyConfigException, SEInvalidModelException)
