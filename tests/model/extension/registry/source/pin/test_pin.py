from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.exception import (
    SEInvalidPackPinException,
    SEPackPinInvalidBase,
    SEPackPinInvalidEngine,
    SEPackPinInvalidHash,
    SEPackPinInvalidIndex,
    SEPackPinInvalidKind,
    SEPackPinInvalidLicence,
    SEPackPinInvalidName,
    SEPackPinInvalidPrevious,
    SEPackPinInvalidSignature,
    SEPackPinInvalidSource,
    SEPackPinInvalidVersion,
)
from hscaffold.model.extension.registry.source.pin.pin import PackPin

HASH = "sha256:" + "ab" * 32
INDEX = "https://example.org/index@2026.12"

Values = Dict[str, Union[str, int, bool, PackKind, None]]


class TestPackPin:
    @pytest.fixture
    def values(self) -> Values:
        return {
            "kind": "rule",
            "name": "strict-typing",
            "source": "https://example.com/team/packs.git",
            "version": "1.2.0",
            "engine": ">=0.4,<0.6",
            "signature": "unsigned",
            "hash": HASH,
        }

    def test_defaults(self, values: Values) -> None:
        pin = PackPin.model_validate(values)
        assert pin.previous is None

    @pytest.mark.parametrize("missing", ["kind", "name", "source", "version", "engine", "signature", "hash"])
    def test_a_missing_required_field_is_refused(self, values: Values, missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            PackPin.model_validate(values)

    def test_full_valid_construction(self) -> None:
        pin = PackPin.model_validate(
            {
                "kind": "workflow",
                "name": " ci-flow ",
                "source": " git@host:team/x.git ",
                "version": "v2.0",
                "engine": ">= 0.4 , < 0.6",
                "signature": "ssh:SHA256:abc",
                "hash": HASH,
                "previous": "1.9.0",
            }
        )
        assert pin.kind is PackKind.WORKFLOW
        assert pin.name == "ci-flow"
        assert pin.source == "git@host:team/x.git"
        assert pin.version == "v2.0"
        assert pin.engine == ">=0.4,<0.6"
        assert pin.signature == "ssh:SHA256:abc"
        assert pin.hash == HASH
        assert pin.previous == "1.9.0"

    def test_a_kind_given_as_an_enum_member_is_kept(self, values: Values) -> None:
        values["kind"] = PackKind.AGENT
        assert PackPin.model_validate(values).kind is PackKind.AGENT

    def test_none_becomes_the_default(self, values: Values) -> None:
        values["previous"] = None
        assert PackPin.model_validate(values).previous is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "unknown", SEPackPinInvalidKind),
            ("kind", "", SEPackPinInvalidKind),
            ("kind", 3, SEPackPinInvalidKind),
            ("kind", None, SEPackPinInvalidKind),
            ("name", "", SEPackPinInvalidName),
            ("name", "Upper", SEPackPinInvalidName),
            ("name", "snake_case", SEPackPinInvalidName),
            ("name", "-lead", SEPackPinInvalidName),
            ("name", "two--dashes", SEPackPinInvalidName),
            ("name", 7, SEPackPinInvalidName),
            ("name", True, SEPackPinInvalidName),
            ("source", "", SEPackPinInvalidSource),
            ("source", "   ", SEPackPinInvalidSource),
            ("source", "https://host/a b", SEPackPinInvalidSource),
            ("source", 7, SEPackPinInvalidSource),
            ("source", True, SEPackPinInvalidSource),
            ("source", None, SEPackPinInvalidSource),
            ("version", "latest", SEPackPinInvalidVersion),
            ("version", ">=1.0", SEPackPinInvalidVersion),
            ("version", "1.*", SEPackPinInvalidVersion),
            ("version", "^1.0", SEPackPinInvalidVersion),
            ("version", "", SEPackPinInvalidVersion),
            ("version", "1.0.", SEPackPinInvalidVersion),
            ("version", 1, SEPackPinInvalidVersion),
            ("version", None, SEPackPinInvalidVersion),
            ("engine", "", SEPackPinInvalidEngine),
            ("engine", "nonsense", SEPackPinInvalidEngine),
            ("engine", 7, SEPackPinInvalidEngine),
            ("engine", None, SEPackPinInvalidEngine),
            ("signature", "", SEPackPinInvalidSignature),
            ("signature", "ssh", SEPackPinInvalidSignature),
            ("signature", "ssh:", SEPackPinInvalidSignature),
            ("signature", "SSH:abc", SEPackPinInvalidSignature),
            ("signature", "ssh:a b", SEPackPinInvalidSignature),
            ("signature", 7, SEPackPinInvalidSignature),
            ("signature", None, SEPackPinInvalidSignature),
            ("hash", "", SEPackPinInvalidHash),
            ("hash", "ab" * 32, SEPackPinInvalidHash),
            ("hash", "sha256:abc", SEPackPinInvalidHash),
            ("hash", "sha256:" + "AB" * 32, SEPackPinInvalidHash),
            ("hash", "sha1:" + "ab" * 20, SEPackPinInvalidHash),
            ("hash", 7, SEPackPinInvalidHash),
            ("hash", None, SEPackPinInvalidHash),
            ("previous", "", SEPackPinInvalidPrevious),
            ("previous", "latest", SEPackPinInvalidPrevious),
            ("previous", ">=1.0", SEPackPinInvalidPrevious),
            ("previous", 1, SEPackPinInvalidPrevious),
            ("base", "", SEPackPinInvalidBase),
            ("base", "default", SEPackPinInvalidBase),
            ("base", "1.4.0", SEPackPinInvalidBase),
            ("base", "@1.4.0", SEPackPinInvalidBase),
            ("base", "default@", SEPackPinInvalidBase),
            ("base", "default@>=1,<2", SEPackPinInvalidBase),
            ("base", "default@^1.4", SEPackPinInvalidBase),
            ("base", "default@1.*", SEPackPinInvalidBase),
            ("base", "default@latest", SEPackPinInvalidBase),
            ("base", "Default@1.4.0", SEPackPinInvalidBase),
            ("base", "default @1.4.0", SEPackPinInvalidBase),
            ("base", "default@1.4.0@2.0.0", SEPackPinInvalidBase),
            ("base", 7, SEPackPinInvalidBase),
            ("base", True, SEPackPinInvalidBase),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Values,
        field: str,
        value: Union[str, int, bool, None],
        exception: Type[SEInvalidPackPinException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            PackPin.model_validate(values)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            PackPin.model_validate(values)

    def test_round_trip(self, values: Values) -> None:
        values["previous"] = "1.1.0"
        pin = PackPin.model_validate(values)
        assert PackPin.model_validate(pin.model_dump()) == pin

    def test_the_model_is_frozen(self, values: Values) -> None:
        pin = PackPin.model_validate(values)
        with pytest.raises(ValidationError):
            pin.name = "other"

    @pytest.mark.parametrize("version", ["1.2.0", "v2.0", "3", "1.0.0-rc.1", "1.0.0+build5"])
    def test_an_exact_version_is_accepted(self, values: Values, version: str) -> None:
        values["version"] = version
        assert PackPin.model_validate(values).version == version

    @pytest.mark.parametrize("version", ["latest", ">=1.0", "1.*", "~1.2", "main"])
    def test_a_range_or_latest_is_refused_as_a_version(self, values: Values, version: str) -> None:
        values["version"] = version
        with pytest.raises(SEPackPinInvalidVersion):
            PackPin.model_validate(values)

    @pytest.mark.parametrize(
        "source",
        [
            "https://user:token@host/x",
            "https://token@host/x",
            "http://user:pw@host/x",
            "ssh://git:pw@host/x",
        ],
    )
    def test_a_source_holding_a_credential_is_refused(self, values: Values, source: str) -> None:
        values["source"] = source
        with pytest.raises(SEPackPinInvalidSource):
            PackPin.model_validate(values)

    @pytest.mark.parametrize(
        ("source", "secrets"),
        [
            ("https://alice:token@host/x", ["alice", "token"]),
            ("https://sekrettoken@host/x", ["sekrettoken"]),
            ("ssh://gitman:hunter2@host/x", ["gitman", "hunter2"]),
        ],
    )
    def test_the_message_of_a_refused_credential_never_quotes_it(
        self, values: Values, source: str, secrets: list
    ) -> None:
        values["source"] = source
        with pytest.raises(SEPackPinInvalidSource) as caught:
            PackPin.model_validate(values)
        text = f"{caught.value.cause} {caught.value.action} {caught.value}"
        for secret in secrets:
            assert secret not in text
        assert caught.value.cause == "Invalid source: it holds a credential."
        assert caught.value.action.startswith("Must be a URL without a user name or a password")

    @pytest.mark.parametrize(
        "source",
        [
            "ssh://git@host/x",
            "git@host:team/x.git",
            "file:///srv/packs/x.git",
            "https://host/team/x.git",
        ],
    )
    def test_a_source_without_a_credential_is_accepted(self, values: Values, source: str) -> None:
        values["source"] = source
        assert PackPin.model_validate(values).source == source

    @pytest.mark.parametrize("signature", ["unsigned", "ssh:SHA256:abc", "gpg:0123ABCD"])
    def test_a_signature_is_unsigned_or_a_scheme_and_a_fingerprint(self, values: Values, signature: str) -> None:
        values["signature"] = signature
        assert PackPin.model_validate(values).signature == signature

    @pytest.mark.parametrize(("signature", "signed"), [("unsigned", False), ("ssh:SHA256:abc", True)])
    def test_signed_tells_whether_the_pin_carries_a_signature(
        self, values: Values, signature: str, signed: bool
    ) -> None:
        values["signature"] = signature
        assert PackPin.model_validate(values).signed is signed

    def test_the_unsigned_marker_is_the_word_unsigned(self) -> None:
        assert PackPin.UNSIGNED == "unsigned"

    def test_previous_keeps_an_exact_version(self, values: Values) -> None:
        values["previous"] = " v1.0 "
        assert PackPin.model_validate(values).previous == "v1.0"

    def test_an_engine_is_kept_as_the_range_normalises_it(self, values: Values) -> None:
        values["engine"] = " >=0.4 , <0.6 "
        assert PackPin.model_validate(values).engine == ">=0.4,<0.6"

    @pytest.mark.parametrize(
        "exception",
        [
            SEPackPinInvalidEngine,
            SEPackPinInvalidHash,
            SEPackPinInvalidKind,
            SEPackPinInvalidName,
            SEPackPinInvalidPrevious,
            SEPackPinInvalidSignature,
            SEPackPinInvalidSource,
            SEPackPinInvalidVersion,
        ],
    )
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidPackPinException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackPinException)
        assert error.exit_code == ExitCode.USAGE

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidPackPinException, SEInvalidModelException)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "Bad_Name", SEPackPinInvalidName),
            ("version", "latest", SEPackPinInvalidVersion),
            ("hash", "nope", SEPackPinInvalidHash),
        ],
    )
    def test_a_field_error_names_the_value_and_what_is_required(
        self, values: Values, field: str, value: str, exception: Type[SEInvalidPackPinException]
    ) -> None:
        values[field] = value
        with pytest.raises(exception) as caught:
            PackPin.model_validate(values)
        assert caught.value.cause == f"Invalid {field}: {value!r}."
        assert caught.value.action.startswith("Must be")

    def test_a_pin_without_a_licence_or_an_index_holds_none(self, values: Values) -> None:
        pin = PackPin.model_validate(values)
        assert pin.licence is None
        assert pin.index is None

    @pytest.mark.parametrize("field", ["licence", "index"])
    def test_none_for_the_licence_or_the_index_stays_none(self, values: Values, field: str) -> None:
        values[field] = None
        assert getattr(PackPin.model_validate(values), field) is None

    def test_a_pin_without_the_new_fields_dumps_as_before(self, values: Values) -> None:
        values["licence"] = None
        values["index"] = None
        dumped = PackPin.model_validate(values).model_dump(mode="json", exclude_none=True)
        assert "licence" not in dumped
        assert "index" not in dumped
        assert dumped == {key: value for key, value in values.items() if value is not None}

    @pytest.mark.parametrize(
        "licence", ["not stated", "MIT", "MIT OR Apache-2.0", "proprietary https://example.org/terms"]
    )
    def test_a_licence_is_not_stated_spdx_or_proprietary(self, values: Values, licence: str) -> None:
        values["licence"] = licence
        assert PackPin.model_validate(values).licence == licence

    def test_a_pin_with_a_licence_and_an_index_round_trips(self, values: Values) -> None:
        values["licence"] = "Apache-2.0"
        values["index"] = INDEX
        pin = PackPin.model_validate(values)
        dumped = pin.model_dump(mode="json", exclude_none=True)
        assert dumped["licence"] == "Apache-2.0"
        assert dumped["index"] == INDEX
        assert PackPin.model_validate(dumped) == pin

    def test_the_index_is_stripped(self, values: Values) -> None:
        values["index"] = f"  {INDEX} "
        assert PackPin.model_validate(values).index == INDEX

    @pytest.mark.parametrize("licence", ["", 7, True, "proprietary", "proprietary example.org", "see the file"])
    def test_a_bad_licence_is_refused(self, values: Values, licence: Union[str, int, bool]) -> None:
        values["licence"] = licence
        with pytest.raises(SEPackPinInvalidLicence):
            PackPin.model_validate(values)

    @pytest.mark.parametrize(
        "index",
        [
            "",
            "   ",
            7,
            True,
            "https://example.org/index",
            "https://example.org/my index@2026.12",
            "https://user:token@example.org/index@2026.12",
            "https://token@example.org/index@2026.12",
        ],
    )
    def test_a_bad_index_is_refused(self, values: Values, index: Union[str, int, bool]) -> None:
        values["index"] = index
        with pytest.raises(SEPackPinInvalidIndex):
            PackPin.model_validate(values)

    def test_the_message_of_an_index_with_a_credential_never_quotes_it(self, values: Values) -> None:
        values["index"] = "https://alice:hunter2@example.org/index@2026.12"
        with pytest.raises(SEPackPinInvalidIndex) as caught:
            PackPin.model_validate(values)
        text = f"{caught.value.cause} {caught.value.action} {caught.value}"
        assert "alice" not in text
        assert "hunter2" not in text

    @pytest.mark.parametrize("exception", [SEPackPinInvalidIndex, SEPackPinInvalidLicence])
    def test_the_licence_and_index_exceptions_are_usage_errors_of_the_model(
        self, exception: Type[SEInvalidPackPinException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackPinException)
        assert error.exit_code == ExitCode.USAGE

    def test_a_pin_without_a_base_holds_none(self, values: Values) -> None:
        assert PackPin.model_validate(values).base is None

    def test_none_for_the_base_stays_none(self, values: Values) -> None:
        values["base"] = None
        assert PackPin.model_validate(values).base is None

    @pytest.mark.parametrize(
        "base", ["default@1.4.0", "house-rules@v2.0", "default@3", "default@1.0.0-rc.1", "default@1.0.0+build5"]
    )
    def test_a_base_is_a_name_and_an_exact_version(self, values: Values, base: str) -> None:
        values["base"] = base
        assert PackPin.model_validate(values).base == base

    def test_the_base_is_stripped(self, values: Values) -> None:
        values["base"] = "  default@1.4.0 "
        assert PackPin.model_validate(values).base == "default@1.4.0"

    def test_the_base_pattern_is_a_name_and_an_exact_version(self) -> None:
        assert PackPin.BASE_PATTERN == r"^[a-z0-9]+(-[a-z0-9]+)*@v?[0-9]+([.][0-9]+)*([-+][0-9A-Za-z.-]+)?$"

    @pytest.mark.parametrize("given", [{}, {"base": None}])
    def test_a_pin_without_a_base_dumps_no_base_key(self, values: Values, given: Values) -> None:
        pin = PackPin.model_validate({**values, **given})
        assert "base" not in pin.model_dump()
        assert "base" not in pin.model_dump(mode="json")

    def test_a_pin_with_a_base_round_trips(self, values: Values) -> None:
        values["base"] = "default@1.4.0"
        pin = PackPin.model_validate(values)
        dumped = pin.model_dump(mode="json", exclude_none=True)
        assert dumped["base"] == "default@1.4.0"
        assert PackPin.model_validate(dumped) == pin

    def test_the_base_exception_is_a_usage_error_of_the_model(self) -> None:
        error = SEPackPinInvalidBase("Invalid base: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidPackPinException)
        assert error.exit_code == ExitCode.USAGE
