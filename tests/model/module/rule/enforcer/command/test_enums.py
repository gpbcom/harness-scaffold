from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.enforcer.command.enums import OutputFormat


class TestEnums:
    def test_the_output_formats_have_their_values(self) -> None:
        expected = {"EXIT_CODE": "exit-code", "JSON": "json", "LINE": "line", "SARIF": "sarif"}

        assert {member.name: member.value for member in OutputFormat} == expected

    def test_an_output_format_is_built_from_its_value(self) -> None:
        assert OutputFormat("exit-code") is OutputFormat.EXIT_CODE

    def test_an_unknown_output_format_is_refused(self) -> None:
        with pytest.raises(ValueError, match="not a valid OutputFormat"):
            OutputFormat("exit_code")
