from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile
from hscaffold.model.extension.adapter.ai.desktop.exception import (
    SEDesktopProfileCapabilityConflict,
    SEDesktopProfileInvalidLacks,
    SEDesktopProfileInvalidList,
    SEDesktopProfileInvalidText,
    SEDesktopProfileMissingParent,
    SEInvalidDesktopProfileException,
)
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack

TEXT_FIELDS = [
    "plugin_manifest",
    "plugin_marketplace",
    "mcp_file",
    "mcp_key",
    "notify_event",
    "scheduler",
    "pull_request_hint",
]
LIST_FIELDS = ["scheduler_steps", "conversation_commands", "unknowns"]
FIVE = [
    AdapterCapability.PLUGIN_BUNDLE,
    AdapterCapability.MCP_CLIENT,
    AdapterCapability.NOTIFY,
    AdapterCapability.SCHEDULED_RUN,
    AdapterCapability.CONVERSATION,
]
HAVING: Dict[AdapterCapability, Dict[str, JsonValue]] = {
    AdapterCapability.PLUGIN_BUNDLE: {"plugin_manifest": ".claude-plugin/plugin.json"},
    AdapterCapability.MCP_CLIENT: {"mcp_file": ".mcp.json"},
    AdapterCapability.NOTIFY: {"notify_event": "Notification"},
    AdapterCapability.SCHEDULED_RUN: {"scheduler": "cron"},
    AdapterCapability.CONVERSATION: {"conversation_commands": ["claude --resume"]},
}


def _lack(capability: AdapterCapability) -> Lack:
    return Lack(capability=capability, replacement="a manual step", message="This tool has none.")


def _full() -> Dict[str, JsonValue]:
    return {
        "plugin_manifest": ".claude-plugin/plugin.json",
        "plugin_marketplace": ".claude-plugin/marketplace.json",
        "mcp_file": ".mcp.json",
        "mcp_key": "mcpServers",
        "notify_event": "Notification",
        "scheduler": "cron",
        "scheduler_steps": ["Open the schedule.", "Save it."],
        "conversation_commands": ["/rename", "claude --resume"],
        "pull_request_hint": "claude --from-pr {number}",
        "unknowns": ["The limit is not documented."],
        "lacks": [],
    }


class TestDesktopProfile:
    def test_defaults(self) -> None:
        profile = DesktopProfile()

        for field in TEXT_FIELDS:
            assert getattr(profile, field) is None
        for field in LIST_FIELDS:
            assert getattr(profile, field) == []
        assert profile.lacks == []
        assert profile.has() == []
        assert profile.lacking() == []

    def test_full_valid_construction(self) -> None:
        data = _full()

        profile = DesktopProfile.model_validate(data)

        for field, value in data.items():
            assert getattr(profile, field) == value
        assert profile.has() == FIVE

    def test_the_capabilities_are_the_five_desktop_ones(self) -> None:
        assert tuple(FIVE) == DesktopProfile.CAPABILITIES

    def test_none_becomes_the_default(self) -> None:
        profile = DesktopProfile.model_validate({field: None for field in TEXT_FIELDS + LIST_FIELDS + ["lacks"]})

        assert profile == DesktopProfile()

    def test_texts_and_list_items_are_stripped(self) -> None:
        profile = DesktopProfile.model_validate({"mcp_file": "  .mcp.json ", "unknowns": [" It is not documented. "]})

        assert profile.mcp_file == ".mcp.json"
        assert profile.unknowns == ["It is not documented."]

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [(field, value, SEDesktopProfileInvalidText) for field in TEXT_FIELDS for value in ["", "   ", 3, ["a"]]]
        + [
            (field, value, SEDesktopProfileInvalidList)
            for field in LIST_FIELDS
            for value in ["a step", 3, [""], ["  "], [3], ["a", None]]
        ]
        + [
            ("lacks", "notify", SEDesktopProfileInvalidLacks),
            ("lacks", 3, SEDesktopProfileInvalidLacks),
            ("lacks", [5], SEDesktopProfileInvalidLacks),
            ("lacks", [{"capability": "notify"}], SEDesktopProfileInvalidLacks),
            (
                "lacks",
                [{"capability": "telepathy", "replacement": "a rule", "message": "No."}],
                SEDesktopProfileInvalidLacks,
            ),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            DesktopProfile.model_validate({**_full(), field: value})

        assert isinstance(raised.value, SEInvalidDesktopProfileException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            DesktopProfile.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        profile = DesktopProfile(mcp_file=".mcp.json", lacks=[_lack(AdapterCapability.NOTIFY)])

        assert DesktopProfile.model_validate(profile.model_dump()) == profile
        assert DesktopProfile.model_validate_json(profile.model_dump_json()) == profile

    def test_the_model_is_frozen(self) -> None:
        profile = DesktopProfile()

        with pytest.raises(ValidationError):
            profile.mcp_file = ".mcp.json"

    @pytest.mark.parametrize("capability", FIVE)
    def test_has_lists_the_capability_its_field_gives(self, capability: AdapterCapability) -> None:
        profile = DesktopProfile.model_validate(HAVING[capability])

        assert profile.has() == [capability]

    def test_lacking_lists_the_lacks_in_the_order_of_the_capabilities(self) -> None:
        lacks: List[Lack] = [_lack(capability) for capability in reversed(FIVE)]

        profile = DesktopProfile(lacks=lacks)

        assert profile.lacking() == FIVE
        assert profile.has() == []

    def test_a_lack_given_as_a_dict_is_validated(self) -> None:
        profile = DesktopProfile.model_validate(
            {"lacks": [{"capability": "notify", "replacement": "a rule", "message": "No."}]}
        )

        assert profile.lacking() == [AdapterCapability.NOTIFY]

    def test_a_lack_outside_the_five_capabilities_is_refused(self) -> None:
        with pytest.raises(SEDesktopProfileInvalidLacks):
            DesktopProfile(lacks=[_lack(AdapterCapability.HOOKS)])

    def test_a_capability_lacked_twice_is_refused(self) -> None:
        with pytest.raises(SEDesktopProfileCapabilityConflict):
            DesktopProfile(lacks=[_lack(AdapterCapability.NOTIFY), _lack(AdapterCapability.NOTIFY)])

    @pytest.mark.parametrize(
        "capability", [capability for capability in FIVE if capability is not AdapterCapability.SCHEDULED_RUN]
    )
    def test_a_capability_both_had_and_lacked_is_refused(self, capability: AdapterCapability) -> None:
        with pytest.raises(SEDesktopProfileCapabilityConflict):
            DesktopProfile.model_validate({**HAVING[capability], "lacks": [_lack(capability)]})

    @pytest.mark.parametrize(
        "data",
        [
            {"plugin_marketplace": ".claude-plugin/marketplace.json"},
            {"mcp_key": "mcpServers"},
            {"scheduler_steps": ["Save it."]},
        ],
    )
    def test_a_field_without_its_parent_is_refused(self, data: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEDesktopProfileMissingParent):
            DesktopProfile.model_validate(data)

    def test_a_scheduler_the_person_fills_in_may_lack_scheduled_run(self) -> None:
        profile = DesktopProfile.model_validate(
            {
                "scheduler": "Scheduled tasks",
                "scheduler_steps": ["Open the schedule.", "Save it."],
                "lacks": [_lack(AdapterCapability.SCHEDULED_RUN)],
            }
        )

        assert profile.scheduler == "Scheduled tasks"
        assert profile.scheduler_steps == ["Open the schedule.", "Save it."]
        assert AdapterCapability.SCHEDULED_RUN not in profile.has()
        assert profile.lacking() == [AdapterCapability.SCHEDULED_RUN]

    def test_a_scheduler_with_no_lack_has_scheduled_run(self) -> None:
        profile = DesktopProfile(scheduler="Scheduled tasks", scheduler_steps=["Save it."])

        assert profile.has() == [AdapterCapability.SCHEDULED_RUN]
        assert profile.lacking() == []

    def test_a_lack_of_scheduled_run_does_not_replace_the_scheduler_of_the_steps(self) -> None:
        with pytest.raises(SEDesktopProfileMissingParent):
            DesktopProfile(scheduler_steps=["Save it."], lacks=[_lack(AdapterCapability.SCHEDULED_RUN)])
