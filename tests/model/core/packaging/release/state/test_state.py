from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.packaging.release.state.exception import (
    SEChannelStateInvalidChannel,
    SEChannelStateInvalidState,
    SEInvalidChannelStateException,
)
from hscaffold.model.core.packaging.release.state.state import ChannelState


class TestChannelState:
    DATA: Dict[str, str] = {"channel": "github-release", "state": "already-published"}
    EXCEPTIONS: Dict[str, Type[SEInvalidChannelStateException]] = {
        "channel": SEChannelStateInvalidChannel,
        "state": SEChannelStateInvalidState,
    }

    def test_defaults(self) -> None:
        assert all(field.is_required() for field in ChannelState.model_fields.values())
        with pytest.raises(ValidationError):
            ChannelState.model_validate({})

    def test_full_valid_construction(self) -> None:
        state = ChannelState.model_validate({"channel": "  install-shell ", "state": "\tnot-run\n"})

        assert state.channel == "install-shell"
        assert state.state == "not-run"

    @pytest.mark.parametrize("value", ["published", "already-published", "dry-run", "failed", "not-run", "pypi2"])
    def test_a_kebab_case_state_is_accepted(self, value: str) -> None:
        assert ChannelState.model_validate({**self.DATA, "state": value}).state == value

    @pytest.mark.parametrize("field", ["channel", "state"])
    def test_none_becomes_the_default(self, field: str) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            ChannelState.model_validate({**self.DATA, field: None})

    @pytest.mark.parametrize("field", ["channel", "state"])
    @pytest.mark.parametrize(
        "value",
        ["", "   ", "Published", "not_run", "not run", "-pypi", "pypi-", "dry--run", 1, True, ["pypi"]],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        with pytest.raises(self.EXCEPTIONS[field]):
            ChannelState.model_validate({**self.DATA, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            ChannelState.model_validate({**self.DATA, "colour": "red"})

    def test_round_trip(self) -> None:
        state = ChannelState.model_validate(self.DATA)

        dumped = yaml.safe_load(yaml.safe_dump(state.model_dump(mode="json"), sort_keys=False))

        assert dumped == self.DATA
        assert ChannelState.model_validate(dumped) == state

    def test_a_state_cannot_be_changed(self) -> None:
        state = ChannelState.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            state.state = "failed"
