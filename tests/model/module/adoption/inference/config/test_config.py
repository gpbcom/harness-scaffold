from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.inference.config.config import InferenceConfig
from hscaffold.model.module.adoption.inference.config.exception import (
    SEInferenceConfigInvalidAiTool,
    SEInferenceConfigInvalidEnabled,
    SEInferenceConfigInvalidTimeoutS,
    SEInvalidInferenceConfigException,
)

Raw = Union[str, int, float, bool, List[str], Dict[str, str], None]


class TestInferenceConfig:
    def test_defaults(self) -> None:
        config = InferenceConfig()

        assert config.enabled is True
        assert config.ai_tool is None
        assert config.timeout_s == 1800
        assert InferenceConfig.DEFAULT_TIMEOUT_S == 1800
        assert InferenceConfig.TIMEOUT_S_MIN == 1

    def test_full_valid_construction(self) -> None:
        config = InferenceConfig.model_validate({"enabled": False, "ai-tool": " claude-code ", "timeout-s": 60})

        assert config.enabled is False
        assert config.ai_tool == "claude-code"
        assert config.timeout_s == 60

    def test_the_python_names_are_accepted_too(self) -> None:
        config = InferenceConfig(enabled=False, ai_tool="codex", timeout_s=InferenceConfig.TIMEOUT_S_MIN)

        assert (config.ai_tool, config.timeout_s) == ("codex", 1)

    def test_none_becomes_the_default(self) -> None:
        config = InferenceConfig.model_validate({"enabled": None, "ai-tool": None, "timeout-s": None})

        assert config == InferenceConfig()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("enabled", "true", SEInferenceConfigInvalidEnabled),
            ("enabled", 1, SEInferenceConfigInvalidEnabled),
            ("enabled", 0, SEInferenceConfigInvalidEnabled),
            ("ai-tool", 3, SEInferenceConfigInvalidAiTool),
            ("ai-tool", True, SEInferenceConfigInvalidAiTool),
            ("ai-tool", ["codex"], SEInferenceConfigInvalidAiTool),
            ("ai-tool", "", SEInferenceConfigInvalidAiTool),
            ("ai-tool", "   ", SEInferenceConfigInvalidAiTool),
            ("ai-tool", "Claude Code", SEInferenceConfigInvalidAiTool),
            ("ai-tool", "claude_code", SEInferenceConfigInvalidAiTool),
            ("ai-tool", "-claude", SEInferenceConfigInvalidAiTool),
            ("ai-tool", "claude-", SEInferenceConfigInvalidAiTool),
            ("ai-tool", "claude--code", SEInferenceConfigInvalidAiTool),
            ("timeout-s", 0, SEInferenceConfigInvalidTimeoutS),
            ("timeout-s", -1, SEInferenceConfigInvalidTimeoutS),
            ("timeout-s", True, SEInferenceConfigInvalidTimeoutS),
            ("timeout-s", "60", SEInferenceConfigInvalidTimeoutS),
            ("timeout-s", 1.5, SEInferenceConfigInvalidTimeoutS),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Raw, exception: Type[SEInvalidInferenceConfigException]
    ) -> None:
        with pytest.raises(exception):
            InferenceConfig.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            InferenceConfig.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        config = InferenceConfig(enabled=False, ai_tool="claude-code", timeout_s=30)
        dumped = config.model_dump(by_alias=True)

        assert dumped == {"enabled": False, "ai-tool": "claude-code", "timeout-s": 30}
        assert InferenceConfig.model_validate(dumped) == config

    def test_it_cannot_be_changed(self) -> None:
        config = InferenceConfig()
        field = "enabled"

        with pytest.raises(ValidationError):
            setattr(config, field, False)

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidInferenceConfigException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [SEInferenceConfigInvalidAiTool, SEInferenceConfigInvalidEnabled, SEInferenceConfigInvalidTimeoutS],
    )
    def test_every_field_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidInferenceConfigException]
    ) -> None:
        assert isinstance(exception("Invalid field: 'x'.", "Must be valid."), SEInvalidInferenceConfigException)
