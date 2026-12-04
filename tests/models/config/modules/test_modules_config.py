from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.models.config.harness_config.exceptions import SEHarnessConfigUnknownKey
from hscaffold.models.config.modules.exceptions import SEModulesConfigInvalidFlag
from hscaffold.models.config.modules.modules_config import ModulesConfig


class TestModulesConfig:
    def test_defaults(self) -> None:
        config = ModulesConfig()
        assert (config.tickets, config.specs, config.board, config.rules, config.qa) == (True, True, True, True, False)
        assert ModulesConfig.SECTION == "modules"

    def test_full_valid_construction(self) -> None:
        config = ModulesConfig.model_validate(
            {"tickets": False, "specs": False, "board": False, "rules": False, "qa": True}
        )
        assert (config.tickets, config.specs, config.board, config.rules, config.qa) == (
            False,
            False,
            False,
            False,
            True,
        )

    @pytest.mark.parametrize(
        ("field", "default"),
        [("tickets", True), ("specs", True), ("board", True), ("rules", True), ("qa", False)],
    )
    def test_none_becomes_the_default(self, field: str, default: bool) -> None:
        values: Dict[str, JsonValue] = {field: None}
        assert getattr(ModulesConfig.model_validate(values), field) is default

    @pytest.mark.parametrize("field", ["tickets", "specs", "board", "rules", "qa"])
    @pytest.mark.parametrize("value", ["yes", 1, 0, "true"])
    def test_rejects_bad_values(self, field: str, value: JsonValue) -> None:
        values: Dict[str, JsonValue] = {field: value}
        with pytest.raises(SEModulesConfigInvalidFlag) as error:
            ModulesConfig.model_validate(values)
        assert f"modules.{field}" in error.value.cause
        assert "Give true or false." in error.value.action

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as error:
            ModulesConfig.model_validate({"colour": True})
        assert "modules.colour" in error.value.cause
        assert "tickets, specs, board, rules, qa" in error.value.action

    def test_the_fields_are_in_order(self) -> None:
        assert list(ModulesConfig.model_fields) == ["tickets", "specs", "board", "rules", "qa"]

    def test_round_trip(self) -> None:
        config = ModulesConfig.model_validate({"tickets": False, "qa": True})
        assert ModulesConfig.model_validate(config.model_dump()) == config
