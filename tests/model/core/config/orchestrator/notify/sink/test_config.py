from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigInvalidSection,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.orchestrator.notify.enums import NotifyEvent, NotifySinkKind
from hscaffold.model.core.config.orchestrator.notify.sink.config import NotifySinkConfig
from hscaffold.model.core.config.orchestrator.notify.sink.exception import (
    SEInvalidNotifySinkConfigException,
    SENotifySinkConfigInvalidCommand,
    SENotifySinkConfigInvalidEvents,
    SENotifySinkConfigInvalidKind,
    SENotifySinkConfigInvalidUrlKey,
    SENotifySinkConfigKindMismatch,
)

COMMAND_SINK: Dict[str, JsonValue] = {
    "kind": "command",
    "command": ["notify-send", "{summary}"],
    "events": ["plan-to-approve"],
}
WEBHOOK_SINK: Dict[str, JsonValue] = {"kind": "webhook", "url-key": "notify-webhook", "events": ["run-failed"]}


class TestNotifySinkConfig:
    def test_defaults(self) -> None:
        sink = NotifySinkConfig.model_validate(WEBHOOK_SINK)

        assert sink.command is None
        assert NotifySinkConfig.SECTION == "orchestrator.notify.sinks[]"
        assert NotifySinkConfig.KEY_PATTERN == r"[a-z0-9]+(-[a-z0-9]+)*"
        assert NotifySinkConfig.model_validate(COMMAND_SINK).url_key is None

    def test_full_valid_construction(self) -> None:
        command = NotifySinkConfig.model_validate(
            {
                "kind": "command",
                "command": [" notify-send ", "{summary}", "{event}", "{ticket}"],
                "events": ["run-failed", "code-to-review"],
            }
        )
        webhook = NotifySinkConfig.model_validate(WEBHOOK_SINK)

        assert command.kind is NotifySinkKind.COMMAND
        assert command.command == ["notify-send", "{summary}", "{event}", "{ticket}"]
        assert command.events == [NotifyEvent.RUN_FAILED, NotifyEvent.CODE_TO_REVIEW]
        assert webhook.kind is NotifySinkKind.WEBHOOK
        assert webhook.url_key == "notify-webhook"
        assert webhook.events == [NotifyEvent.RUN_FAILED]

    def test_none_becomes_the_default(self) -> None:
        command = NotifySinkConfig.model_validate({**COMMAND_SINK, "url-key": None})
        webhook = NotifySinkConfig.model_validate({**WEBHOOK_SINK, "command": None})

        assert command == NotifySinkConfig.model_validate(COMMAND_SINK)
        assert webhook == NotifySinkConfig.model_validate(WEBHOOK_SINK)

    @pytest.mark.parametrize(
        ("key", "value", "error"),
        [
            ("kind", None, SENotifySinkConfigInvalidKind),
            ("kind", "email", SENotifySinkConfigInvalidKind),
            ("kind", 3, SENotifySinkConfigInvalidKind),
            ("command", [], SENotifySinkConfigInvalidCommand),
            ("command", "notify-send", SENotifySinkConfigInvalidCommand),
            ("command", [""], SENotifySinkConfigInvalidCommand),
            ("command", ["notify-send", "  "], SENotifySinkConfigInvalidCommand),
            ("command", ["notify-send", 3], SENotifySinkConfigInvalidCommand),
            ("command", ["notify-send", None], SENotifySinkConfigInvalidCommand),
            ("url-key", "", SENotifySinkConfigInvalidUrlKey),
            ("url-key", "Notify Webhook", SENotifySinkConfigInvalidUrlKey),
            ("url-key", "notify_webhook", SENotifySinkConfigInvalidUrlKey),
            ("url-key", "-webhook", SENotifySinkConfigInvalidUrlKey),
            ("url-key", 3, SENotifySinkConfigInvalidUrlKey),
            ("url-key", True, SENotifySinkConfigInvalidUrlKey),
            ("events", None, SENotifySinkConfigInvalidEvents),
            ("events", [], SENotifySinkConfigInvalidEvents),
            ("events", "run-failed", SENotifySinkConfigInvalidEvents),
            ("events", ["run_failed"], SENotifySinkConfigInvalidEvents),
            ("events", ["unknown"], SENotifySinkConfigInvalidEvents),
            ("events", [3], SENotifySinkConfigInvalidEvents),
            ("events", ["run-failed", "run-failed"], SENotifySinkConfigInvalidEvents),
            ("events", ["run-failed", "code-to-review", "run-failed"], SENotifySinkConfigInvalidEvents),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        sink = WEBHOOK_SINK if key == "url-key" else COMMAND_SINK

        with pytest.raises(error):
            NotifySinkConfig.model_validate({**sink, key: value})

    @pytest.mark.parametrize(
        ("key", "error"),
        [
            ("colour", SEHarnessConfigUnknownKey),
            ("url", SEHarnessConfigUnknownKey),
            ("url_key", SEHarnessConfigUnknownKey),
            ("token", SEHarnessConfigCredential),
        ],
    )
    def test_rejects_unknown_keys(self, key: str, error: Type[SEInvalidModelException]) -> None:
        with pytest.raises(error):
            NotifySinkConfig.model_validate({**WEBHOOK_SINK, key: "value"})

    @pytest.mark.parametrize("sink", [COMMAND_SINK, WEBHOOK_SINK])
    def test_round_trip(self, sink: Dict[str, JsonValue]) -> None:
        config = NotifySinkConfig.model_validate(sink)

        dumped = config.model_dump()

        assert list(dumped) == list(sink)
        assert NotifySinkConfig.model_validate(dumped) == config

    @pytest.mark.parametrize("key", ["kind", "events"])
    def test_a_sink_without_a_required_key_is_refused(self, key: str) -> None:
        data = {name: value for name, value in COMMAND_SINK.items() if name != key}

        with pytest.raises(SEHarnessConfigMissingKey):
            NotifySinkConfig.model_validate(data)

    def test_a_sink_that_is_no_mapping_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigInvalidSection):
            NotifySinkConfig.model_validate("command")

    @pytest.mark.parametrize(
        "data",
        [
            {"kind": "command", "events": ["run-failed"]},
            {"kind": "command", "url-key": "notify-webhook", "events": ["run-failed"]},
            {**COMMAND_SINK, "url-key": "notify-webhook"},
            {"kind": "webhook", "events": ["run-failed"]},
            {"kind": "webhook", "command": ["notify-send"], "events": ["run-failed"]},
            {**WEBHOOK_SINK, "command": ["notify-send"]},
        ],
    )
    def test_a_sink_whose_keys_do_not_match_its_kind_is_refused(self, data: Dict[str, JsonValue]) -> None:
        with pytest.raises(SENotifySinkConfigKindMismatch):
            NotifySinkConfig.model_validate(data)

    def test_an_address_written_as_the_url_key_is_refused_and_never_quoted(self) -> None:
        address = "https://hooks.example.com/services/T000/B000/c3VwZXI"

        with pytest.raises(SENotifySinkConfigInvalidUrlKey) as raised:
            NotifySinkConfig.model_validate({**WEBHOOK_SINK, "url-key": address})

        assert address not in str(raised.value)
        assert "c3VwZXI" not in str(raised.value)

    @pytest.mark.parametrize(
        ("events", "event", "accepted"),
        [
            (["run-failed"], NotifyEvent.RUN_FAILED, True),
            (["run-failed", "run-stopped"], NotifyEvent.RUN_STOPPED, True),
            (["run-failed"], NotifyEvent.RUN_STOPPED, False),
        ],
    )
    def test_a_sink_accepts_only_its_events(self, events: List[str], event: NotifyEvent, accepted: bool) -> None:
        sink = NotifySinkConfig.model_validate({**WEBHOOK_SINK, "events": events})

        assert sink.accepts(event) is accepted

    @pytest.mark.parametrize(
        "error",
        [
            SENotifySinkConfigInvalidCommand,
            SENotifySinkConfigInvalidEvents,
            SENotifySinkConfigInvalidKind,
            SENotifySinkConfigInvalidUrlKey,
            SENotifySinkConfigKindMismatch,
        ],
    )
    def test_every_exception_is_an_invalid_notify_sink_config_exception(
        self, error: Type[SEInvalidModelException]
    ) -> None:
        assert issubclass(error, SEInvalidNotifySinkConfigException)
        assert issubclass(SEInvalidNotifySinkConfigException, SEInvalidModelException)
