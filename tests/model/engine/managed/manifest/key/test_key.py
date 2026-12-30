from __future__ import annotations

from typing import Dict, Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.manifest.key.exception import (
    SEInvalidManagedKeyException,
    SEManagedKeyInvalidHash,
    SEManagedKeyInvalidKey,
)
from hscaffold.model.engine.managed.manifest.key.key import ManagedKey

Values = Dict[str, JsonValue]

HEX_16 = "0123456789abcdef"
GOOD_HASH = "sha256:" + HEX_16 * 4


class TestManagedKey:
    @pytest.fixture
    def values(self) -> Values:
        return {"key": "mcpServers.harness.command", "hash": GOOD_HASH}

    def test_defaults(self) -> None:
        assert ManagedKey.model_fields["key"].is_required()
        assert ManagedKey.model_fields["hash"].is_required()
        assert ManagedKey.HASH_PATTERN == r"^sha256:[0-9a-f]{64}$"

    @pytest.mark.parametrize(
        "key",
        ["sandbox_mode", "mcp_servers.harness.command", 'permissions.deny["Read(.env)"]', 'hooks.Stop[{"a":1}]'],
    )
    def test_full_valid_construction(self, values: Values, key: str) -> None:
        values["key"] = key
        managed = ManagedKey.model_validate(values)
        assert managed.key == key
        assert managed.hash == GOOD_HASH

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("key", SEManagedKeyInvalidKey), ("hash", SEManagedKeyInvalidHash)],
    )
    def test_none_becomes_the_default(
        self, values: Values, field: str, exception: Type[SEInvalidManagedKeyException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            ManagedKey.model_validate(values)

    @pytest.mark.parametrize("field", ["key", "hash"])
    def test_a_missing_field_is_refused(self, values: Values, field: str) -> None:
        del values[field]
        with pytest.raises(ValidationError):
            ManagedKey.model_validate(values)

    def test_the_strings_are_stripped(self) -> None:
        managed = ManagedKey.model_validate({"key": "  a.b ", "hash": f" {GOOD_HASH}  "})
        assert managed.key == "a.b"
        assert managed.hash == GOOD_HASH

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("key", "", SEManagedKeyInvalidKey),
            ("key", "   ", SEManagedKeyInvalidKey),
            ("key", True, SEManagedKeyInvalidKey),
            ("key", 7, SEManagedKeyInvalidKey),
            ("hash", HEX_16 * 4, SEManagedKeyInvalidHash),
            ("hash", "md5:" + HEX_16 * 4, SEManagedKeyInvalidHash),
            ("hash", "sha256:" + HEX_16 * 3, SEManagedKeyInvalidHash),
            ("hash", "sha256:" + HEX_16 * 4 + "0", SEManagedKeyInvalidHash),
            ("hash", "sha256:" + HEX_16.upper() * 4, SEManagedKeyInvalidHash),
            ("hash", "sha256:" + "g" * 64, SEManagedKeyInvalidHash),
            ("hash", "", SEManagedKeyInvalidHash),
            ("hash", True, SEManagedKeyInvalidHash),
            ("hash", 7, SEManagedKeyInvalidHash),
        ],
    )
    def test_rejects_bad_values(
        self, values: Values, field: str, value: JsonValue, exception: Type[SEInvalidManagedKeyException]
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            ManagedKey.model_validate(values)

    @pytest.mark.parametrize("exception", [SEManagedKeyInvalidHash, SEManagedKeyInvalidKey])
    def test_the_exceptions_are_invalid_model_exceptions(self, exception: Type[SEInvalidManagedKeyException]) -> None:
        assert issubclass(exception, SEInvalidManagedKeyException)
        assert issubclass(SEInvalidManagedKeyException, SEInvalidModelException)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            ManagedKey.model_validate(values)

    def test_a_managed_key_cannot_be_changed(self, values: Values) -> None:
        managed = ManagedKey.model_validate(values)
        with pytest.raises(ValidationError):
            managed.key = "other"

    def test_round_trip(self, values: Values) -> None:
        managed = ManagedKey.model_validate(values)
        assert ManagedKey.model_validate(managed.model_dump(mode="json")) == managed
