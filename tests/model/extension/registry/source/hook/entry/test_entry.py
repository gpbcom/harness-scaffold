from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.registry.source.hook.entry.entry import PackHookEntry
from hscaffold.model.extension.registry.source.hook.entry.exception import (
    SEInvalidPackHookEntryException,
    SEPackHookEntryInvalidCommand,
    SEPackHookEntryInvalidEvent,
    SEPackHookEntryInvalidMatcher,
    SEPackHookEntryInvalidName,
    SEPackHookEntryInvalidTimeout,
)
from hscaffold.model.extension.registry.source.hook.enums import PackHookEvent


class TestPackHookEntry:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"name": "scan-secrets", "event": "before-tool", "command": "gitleaks protect", "timeout-s": 30}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        entry = PackHookEntry.model_validate(values)

        assert entry.matcher == []
        assert (PackHookEntry.TIMEOUT_S_MIN, PackHookEntry.TIMEOUT_S_MAX) == (1, 600)
        assert PackHookEntry.NAME_PATTERN == r"^[a-z0-9]+(-[a-z0-9]+)*$"

    def test_full_valid_construction(self) -> None:
        entry = PackHookEntry.model_validate(
            {
                "name": " scan-secrets ",
                "event": "after-edit",
                "matcher": ["edit", "write"],
                "command": "  gitleaks protect --staged  ",
                "timeout-s": 45,
            }
        )

        assert entry.name == "scan-secrets"
        assert entry.event is PackHookEvent.AFTER_EDIT
        assert entry.matcher == [AgentTool.EDIT, AgentTool.WRITE]
        assert entry.command == "gitleaks protect --staged"
        assert entry.timeout_s == 45

    def test_none_becomes_the_default(self, values: Dict[str, JsonValue]) -> None:
        entry = PackHookEntry.model_validate({**values, "matcher": None})

        assert entry.matcher == []

    @pytest.mark.parametrize(
        ("key", "value", "error"),
        [
            ("name", None, SEPackHookEntryInvalidName),
            ("name", "", SEPackHookEntryInvalidName),
            ("name", "Scan", SEPackHookEntryInvalidName),
            ("name", "scan_secrets", SEPackHookEntryInvalidName),
            ("name", "scan--secrets", SEPackHookEntryInvalidName),
            ("name", 3, SEPackHookEntryInvalidName),
            ("event", None, SEPackHookEntryInvalidEvent),
            ("event", "before-commit", SEPackHookEntryInvalidEvent),
            ("event", 1, SEPackHookEntryInvalidEvent),
            ("matcher", "edit", SEPackHookEntryInvalidMatcher),
            ("matcher", ["Bash"], SEPackHookEntryInvalidMatcher),
            ("matcher", [1], SEPackHookEntryInvalidMatcher),
            ("matcher", ["edit", "edit"], SEPackHookEntryInvalidMatcher),
            ("command", None, SEPackHookEntryInvalidCommand),
            ("command", "   ", SEPackHookEntryInvalidCommand),
            ("command", "gitleaks protect\nrm -rf build", SEPackHookEntryInvalidCommand),
            ("command", ["gitleaks"], SEPackHookEntryInvalidCommand),
            ("timeout-s", None, SEPackHookEntryInvalidTimeout),
            ("timeout-s", True, SEPackHookEntryInvalidTimeout),
            ("timeout-s", False, SEPackHookEntryInvalidTimeout),
            ("timeout-s", 0, SEPackHookEntryInvalidTimeout),
            ("timeout-s", 601, SEPackHookEntryInvalidTimeout),
            ("timeout-s", 1.5, SEPackHookEntryInvalidTimeout),
            ("timeout-s", "soon", SEPackHookEntryInvalidTimeout),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        key: str,
        value: JsonValue,
        error: Type[SEInvalidPackHookEntryException],
    ) -> None:
        with pytest.raises(error):
            PackHookEntry.model_validate({**values, key: value})

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            PackHookEntry.model_validate({**values, "shell": "bash"})

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        entry = PackHookEntry.model_validate({**values, "matcher": ["shell"]})
        dumped = entry.model_dump(mode="json", by_alias=True)

        assert dumped["timeout-s"] == 30
        assert PackHookEntry.model_validate(dumped) == entry

    def test_the_time_out_is_read_from_its_kebab_case_key_or_its_name(self) -> None:
        keys: Dict[str, JsonValue] = {"name": "scan", "event": "agent-end", "command": "scan"}

        assert PackHookEntry.model_validate({**keys, "timeout-s": 12}).timeout_s == 12
        assert PackHookEntry.model_validate({**keys, "timeout_s": 13}).timeout_s == 13

    @pytest.mark.parametrize("bound", [1, 600])
    def test_a_time_out_at_a_bound_is_accepted(self, values: Dict[str, JsonValue], bound: int) -> None:
        assert PackHookEntry.model_validate({**values, "timeout-s": bound}).timeout_s == bound

    def test_a_refusal_is_a_model_exception(self, values: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEPackHookEntryInvalidTimeout) as refusal:
            PackHookEntry.model_validate({**values, "timeout-s": True})

        assert isinstance(refusal.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        ("command", "executable"),
        [
            ("gitleaks", "gitleaks"),
            ("gitleaks protect --staged", "gitleaks"),
            ('"/opt/my tools/scan" --all', "/opt/my tools/scan"),
            ("'sentry cli' send", "sentry cli"),
        ],
    )
    def test_the_executable_is_the_first_word_a_shell_would_read(
        self, values: Dict[str, JsonValue], command: str, executable: str
    ) -> None:
        assert PackHookEntry.model_validate({**values, "command": command}).executable == executable
