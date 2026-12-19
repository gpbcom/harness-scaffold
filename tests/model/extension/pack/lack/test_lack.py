from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.extension.pack.lack.exception import (
    SEPackLackInvalidCommand,
    SEPackLackInvalidMessage,
    SEPackLackInvalidPack,
    SEPackLackInvalidReplacement,
)
from hscaffold.model.extension.pack.lack.lack import PackLack


class TestPackLack:
    def valid(self) -> Dict[str, JsonValue]:
        return {
            "pack": "python",
            "command": "lint",
            "replacement": "the formatter check",
            "message": "The pack has no linter.",
        }

    def test_defaults(self) -> None:
        lack = PackLack.model_validate(self.valid())

        assert lack.pack == "python"
        assert lack.command == "lint"
        assert lack.replacement == "the formatter check"
        assert lack.message == "The pack has no linter."

    def test_full_valid_construction(self) -> None:
        lack = PackLack.model_validate(
            {"pack": "  generic ", "command": " typecheck ", "replacement": " none ", "message": " Nothing here. "}
        )

        assert lack.pack == "generic"
        assert lack.command == "typecheck"
        assert lack.replacement == "none"
        assert lack.message == "Nothing here."

    def test_none_becomes_the_default(self) -> None:
        for field in ("pack", "command", "replacement", "message"):
            data = self.valid()
            data[field] = None

            with pytest.raises(
                (
                    SEPackLackInvalidPack,
                    SEPackLackInvalidCommand,
                    SEPackLackInvalidReplacement,
                    SEPackLackInvalidMessage,
                )
            ):
                PackLack.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("pack", "", SEPackLackInvalidPack),
            ("pack", "   ", SEPackLackInvalidPack),
            ("pack", 5, SEPackLackInvalidPack),
            ("pack", True, SEPackLackInvalidPack),
            ("pack", None, SEPackLackInvalidPack),
            ("command", "", SEPackLackInvalidCommand),
            ("command", "  ", SEPackLackInvalidCommand),
            ("command", 5, SEPackLackInvalidCommand),
            ("command", True, SEPackLackInvalidCommand),
            ("command", None, SEPackLackInvalidCommand),
            ("replacement", "", SEPackLackInvalidReplacement),
            ("replacement", "  ", SEPackLackInvalidReplacement),
            ("replacement", 5, SEPackLackInvalidReplacement),
            ("replacement", True, SEPackLackInvalidReplacement),
            ("replacement", None, SEPackLackInvalidReplacement),
            ("message", "", SEPackLackInvalidMessage),
            ("message", "  ", SEPackLackInvalidMessage),
            ("message", 5, SEPackLackInvalidMessage),
            ("message", True, SEPackLackInvalidMessage),
            ("message", None, SEPackLackInvalidMessage),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = value

        with pytest.raises(exception):
            PackLack.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            PackLack.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        lack = PackLack.model_validate(self.valid())

        with pytest.raises(ValidationError):
            lack.pack = "other"

    def test_round_trip(self) -> None:
        lack = PackLack.model_validate(self.valid())

        assert PackLack.model_validate(lack.model_dump()) == lack
        assert PackLack.model_validate_json(lack.model_dump_json()) == lack
