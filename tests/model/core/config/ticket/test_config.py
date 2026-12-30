from __future__ import annotations

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.ticket.config import TicketsConfig
from hscaffold.model.core.config.ticket.exception import (
    SETicketsConfigInvalidMaxRunning,
    SETicketsConfigInvalidPilots,
)


class TestTicketsConfig:
    def test_defaults(self) -> None:
        config = TicketsConfig.model_validate({})

        assert TicketsConfig.SECTION == "tickets"
        assert TicketsConfig.MAX_RUNNING_MIN == 1
        assert config.max_running is None
        assert config.pilots is True
        assert config.model_dump(mode="json") == {"pilots": True}

    def test_full_valid_construction(self) -> None:
        config = TicketsConfig.model_validate({"max-running": 1, "pilots": False})

        assert config.max_running == 1
        assert config.pilots is False

    def test_none_becomes_the_default(self) -> None:
        config = TicketsConfig.model_validate({"max-running": None, "pilots": None})

        assert config.max_running is None
        assert config.pilots is True

    @pytest.mark.parametrize("value", [0, -1, True, "2"])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SETicketsConfigInvalidMaxRunning):
            TicketsConfig.model_validate({"max-running": value})

    @pytest.mark.parametrize("value", ["yes", 1])
    def test_a_pilot_switch_that_is_not_a_boolean_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SETicketsConfigInvalidPilots):
            TicketsConfig.model_validate({"pilots": value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            TicketsConfig.model_validate({"colour": "red"})

        assert "tickets.colour" in caught.value.cause

    @pytest.mark.parametrize(
        "section",
        [{"max-running": 3, "pilots": False}, {"pilots": True}],
    )
    def test_round_trip(self, section: JsonValue) -> None:
        config = TicketsConfig.model_validate(section)

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False))

        assert dumped == section
        assert TicketsConfig.model_validate(dumped) == config
