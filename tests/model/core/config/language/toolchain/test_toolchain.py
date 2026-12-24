from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.language.toolchain.exception import (
    SEInvalidPackToolchainsException,
    SEPackToolchainsInvalidPackId,
    SEPackToolchainsInvalidToolchains,
)
from hscaffold.model.core.config.language.toolchain.toolchain import PackToolchains


def some_toolchains() -> Dict[str, JsonValue]:
    return {"pack_id": "python", "toolchains": ["uv", "poetry"]}


class TestPackToolchains:
    def test_defaults(self) -> None:
        toolchains = PackToolchains.model_validate(some_toolchains())

        assert toolchains.pack_id == "python"
        assert toolchains.toolchains == ["uv", "poetry"]

    def test_full_valid_construction(self) -> None:
        toolchains = PackToolchains.model_validate({"pack_id": " typescript ", "toolchains": (" pnpm ", "npm\n")})

        assert toolchains.pack_id == "typescript"
        assert toolchains.toolchains == ["pnpm", "npm"]

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("pack_id", SEPackToolchainsInvalidPackId),
            ("toolchains", SEPackToolchainsInvalidToolchains),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = some_toolchains()
        data[field] = None

        with pytest.raises(exception):
            PackToolchains.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pack_id", "", SEPackToolchainsInvalidPackId),
            ("pack_id", "   ", SEPackToolchainsInvalidPackId),
            ("pack_id", 5, SEPackToolchainsInvalidPackId),
            ("pack_id", True, SEPackToolchainsInvalidPackId),
            ("toolchains", [], SEPackToolchainsInvalidToolchains),
            ("toolchains", "uv", SEPackToolchainsInvalidToolchains),
            ("toolchains", 5, SEPackToolchainsInvalidToolchains),
            ("toolchains", {"uv": "uv"}, SEPackToolchainsInvalidToolchains),
            ("toolchains", [""], SEPackToolchainsInvalidToolchains),
            ("toolchains", ["uv", "  "], SEPackToolchainsInvalidToolchains),
            ("toolchains", ["uv", 5], SEPackToolchainsInvalidToolchains),
            ("toolchains", [True], SEPackToolchainsInvalidToolchains),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = some_toolchains()
        data[field] = value

        with pytest.raises(exception):
            PackToolchains.model_validate(data)

    @pytest.mark.parametrize("exception", [SEPackToolchainsInvalidPackId, SEPackToolchainsInvalidToolchains])
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPackToolchainsException)
        assert issubclass(SEInvalidPackToolchainsException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = some_toolchains()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PackToolchains.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        toolchains = PackToolchains.model_validate(some_toolchains())

        with pytest.raises(ValidationError):
            toolchains.pack_id = "go"

    def test_round_trip(self) -> None:
        toolchains = PackToolchains.model_validate(some_toolchains())

        assert PackToolchains.model_validate(toolchains.model_dump()) == toolchains
        assert PackToolchains.model_validate_json(toolchains.model_dump_json()) == toolchains
