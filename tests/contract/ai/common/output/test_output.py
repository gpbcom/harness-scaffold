from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.common.output.output import AgentsMdOutputReader
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable


class TestAgentsMdOutputReader:
    @pytest.mark.parametrize("exit_code", [0, 1])
    def test_the_output_is_always_unreadable(self, exit_code: int) -> None:
        with pytest.raises(SEAdapterOutputUnreadable):
            AgentsMdOutputReader().read("some output", "some error", exit_code)

    @pytest.mark.parametrize("exit_code", [0, 1])
    def test_the_error_quotes_nothing_of_the_output(self, exit_code: int) -> None:
        with pytest.raises(SEAdapterOutputUnreadable) as raised:
            AgentsMdOutputReader().read("secret-stdout-text", "secret-stderr-text", exit_code)

        assert "secret-stdout-text" not in str(raised.value)
        assert "secret-stderr-text" not in str(raised.value)
