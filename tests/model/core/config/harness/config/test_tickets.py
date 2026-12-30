from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.ticket.config import TicketsConfig


class TestHarnessConfigTickets:
    @staticmethod
    def minimal() -> Dict[str, JsonValue]:
        return {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }

    def test_a_config_without_a_tickets_key_has_no_tickets(self) -> None:
        config = HarnessConfig.model_validate(self.minimal())

        assert config.tickets is None

    def test_an_empty_tickets_key_has_no_tickets(self) -> None:
        config = HarnessConfig.model_validate({**self.minimal(), "tickets": None})

        assert config.tickets is None

    def test_a_tickets_mapping_becomes_a_tickets_config(self) -> None:
        tickets: Dict[str, JsonValue] = {"max-running": 2, "pilots": False}

        config = HarnessConfig.model_validate({**self.minimal(), "tickets": tickets})

        assert isinstance(config.tickets, TicketsConfig)
        assert config.tickets.max_running == 2
        assert config.tickets.pilots is False

    def test_an_unknown_key_under_tickets_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            HarnessConfig.model_validate({**self.minimal(), "tickets": {"colour": "red"}})

        assert "tickets.colour" in caught.value.cause
