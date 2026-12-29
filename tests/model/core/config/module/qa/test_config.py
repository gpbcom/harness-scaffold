from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.module.qa.config import QaConfig
from hscaffold.model.core.config.module.qa.exception import SEQaConfigInvalidBuildEnvironment


class TestQaConfig:
    def test_defaults(self) -> None:
        config = QaConfig.model_validate({})

        assert config.build_environment is None
        assert QaConfig.SECTION == "qa"

    def test_full_valid_construction(self) -> None:
        config = QaConfig.model_validate({"build-environment": ["python", "env.py", "--port", "8080"]})

        assert config.build_environment == ["python", "env.py", "--port", "8080"]

    def test_none_becomes_the_default(self) -> None:
        config = QaConfig.model_validate({"build-environment": None})

        assert config.build_environment is None

    @pytest.mark.parametrize(
        "value",
        [
            "python env.py",
            [],
            [""],
            ["python", "   "],
            ["python", 8080],
            ["python", None],
            True,
            5,
            {"command": "python"},
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEQaConfigInvalidBuildEnvironment) as caught:
            QaConfig.model_validate({"build-environment": value})

        assert "qa.build-environment" in caught.value.cause

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            QaConfig.model_validate({"colour": "red"})

        assert "qa.colour" in caught.value.cause

    def test_round_trip(self) -> None:
        config = QaConfig.model_validate({"build-environment": ["python", "env.py"]})

        dumped = config.model_dump(by_alias=True)

        assert dumped == {"build-environment": ["python", "env.py"]}
        assert QaConfig.model_validate(dumped) == config

    def test_the_items_of_the_command_are_stripped(self) -> None:
        config = QaConfig.model_validate({"build-environment": ["  python ", "env.py\n"]})

        assert config.build_environment == ["python", "env.py"]
