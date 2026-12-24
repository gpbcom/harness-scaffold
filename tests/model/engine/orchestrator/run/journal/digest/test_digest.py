from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.journal.digest.digest import TaskDigest
from hscaffold.model.engine.orchestrator.run.journal.digest.exception import (
    SEInvalidTaskDigestException,
    SETaskDigestInvalidDigest,
    SETaskDigestInvalidId,
)


class TestTaskDigest:
    DIGEST: ClassVar[str] = "sha256:" + "0123456789abcdef" * 4

    def base_data(self) -> Dict[str, JsonValue]:
        return {"id": "K01", "digest": self.DIGEST}

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("id", SETaskDigestInvalidId), ("digest", SETaskDigestInvalidDigest)],
    )
    def test_defaults(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        data = self.base_data()
        del data[field]

        # Both fields are required: pydantic or the field's own validator may refuse the absence.
        with pytest.raises((ValidationError, exception)):
            TaskDigest.model_validate(data)

    def test_full_valid_construction(self) -> None:
        entry = TaskDigest.model_validate({"id": "  K01 ", "digest": self.DIGEST})

        assert entry.id == "K01"
        assert entry.digest == self.DIGEST

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("id", SETaskDigestInvalidId), ("digest", SETaskDigestInvalidDigest)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            TaskDigest.model_validate({**self.base_data(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SETaskDigestInvalidId),
            ("id", "   ", SETaskDigestInvalidId),
            ("id", 5, SETaskDigestInvalidId),
            ("id", True, SETaskDigestInvalidId),
            ("id", ["K01"], SETaskDigestInvalidId),
            ("digest", "", SETaskDigestInvalidDigest),
            ("digest", "a" * 64, SETaskDigestInvalidDigest),
            ("digest", "sha256:" + "A" * 64, SETaskDigestInvalidDigest),
            ("digest", "sha256:" + "g" * 64, SETaskDigestInvalidDigest),
            ("digest", "sha256:" + "a" * 63, SETaskDigestInvalidDigest),
            ("digest", "sha256:" + "a" * 65, SETaskDigestInvalidDigest),
            ("digest", "sha1:" + "a" * 64, SETaskDigestInvalidDigest),
            ("digest", 5, SETaskDigestInvalidDigest),
            ("digest", True, SETaskDigestInvalidDigest),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            TaskDigest.model_validate({**self.base_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TaskDigest.model_validate({**self.base_data(), "state": "pending"})

    def test_round_trip(self) -> None:
        entry = TaskDigest.model_validate(self.base_data())

        assert TaskDigest.model_validate(entry.model_dump()) == entry
        assert TaskDigest.model_validate_json(entry.model_dump_json()) == entry

    def test_a_task_digest_is_frozen(self) -> None:
        entry = TaskDigest.model_validate(self.base_data())

        with pytest.raises(ValidationError):
            entry.id = "K02"  # type: ignore[misc]

    @pytest.mark.parametrize("exception", [SETaskDigestInvalidDigest, SETaskDigestInvalidId])
    def test_every_refusal_is_an_invalid_task_digest_exception(
        self, exception: Type[SEInvalidTaskDigestException]
    ) -> None:
        assert issubclass(exception, SEInvalidTaskDigestException)
        assert issubclass(SEInvalidTaskDigestException, SEInvalidModelException)
