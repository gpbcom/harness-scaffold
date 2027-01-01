from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.registry.source.hook.entry.entry import PackHookEntry
from hscaffold.model.extension.registry.source.hook.exception import (
    SEInvalidPackHooksException,
    SEPackHooksDuplicateName,
    SEPackHooksInvalidHooks,
)
from hscaffold.model.extension.registry.source.hook.hook import PackHooks


class TestPackHooks:
    @pytest.fixture
    def entry(self) -> Dict[str, JsonValue]:
        return {"name": "scan-secrets", "event": "before-tool", "command": "gitleaks protect", "timeout-s": 30}

    def test_defaults(self) -> None:
        assert PackHooks.FILE_NAME == "hooks.yaml"
        with pytest.raises(ValidationError):
            PackHooks.model_validate({})

    def test_full_valid_construction(self, entry: Dict[str, JsonValue]) -> None:
        other: Dict[str, JsonValue] = {**entry, "name": "format", "event": "after-edit", "matcher": ["edit"]}

        hooks = PackHooks.model_validate({"hooks": [entry, other]})

        assert [hook.name for hook in hooks.hooks] == ["scan-secrets", "format"]
        assert hooks.hooks[0].timeout_s == 30

    def test_none_becomes_the_default(self) -> None:
        """The field has no default, so None is refused."""
        with pytest.raises(SEPackHooksInvalidHooks):
            PackHooks.model_validate({"hooks": None})

    @pytest.mark.parametrize("value", [[], "scan-secrets", 3, {}])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEPackHooksInvalidHooks):
            PackHooks.model_validate({"hooks": value})

    def test_rejects_unknown_keys(self, entry: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            PackHooks.model_validate({"hooks": [entry], "shape": "flat"})

    def test_round_trip(self, entry: Dict[str, JsonValue]) -> None:
        hooks = PackHooks.model_validate({"hooks": [entry]})
        dumped = hooks.model_dump(mode="json", by_alias=True)

        assert dumped["hooks"][0]["timeout-s"] == 30
        assert PackHooks.model_validate(dumped) == hooks

    def test_two_hooks_with_one_name_are_refused(self, entry: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEPackHooksDuplicateName) as refusal:
            PackHooks.model_validate({"hooks": [entry, {**entry, "event": "agent-end"}]})

        assert isinstance(refusal.value, SEInvalidPackHooksException)

    def test_a_hook_is_found_by_its_name(self, entry: Dict[str, JsonValue]) -> None:
        hooks = PackHooks.model_validate({"hooks": [entry, {**entry, "name": "format"}]})

        assert hooks.find("format") == PackHookEntry.model_validate({**entry, "name": "format"})

    def test_an_unknown_hook_name_finds_nothing(self, entry: Dict[str, JsonValue]) -> None:
        assert PackHooks.model_validate({"hooks": [entry]}).find("format") is None
