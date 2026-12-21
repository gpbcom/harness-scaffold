from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.runner.run.input.exception import (
    SEInvalidRunInputException,
    SERunInputInvalidBuild,
    SERunInputInvalidFleetVersion,
    SERunInputInvalidRelease,
    SERunInputInvalidSeed,
    SERunInputInvalidSpecChecksum,
)
from hscaffold.model.module.qa.runner.run.input.input import RunInput

CHECKSUM = "0123456789abcdef" * 4
EXCEPTIONS: Dict[str, Type[SEInvalidRunInputException]] = {
    "release": SERunInputInvalidRelease,
    "build": SERunInputInvalidBuild,
    "spec-checksum": SERunInputInvalidSpecChecksum,
    "fleet-version": SERunInputInvalidFleetVersion,
    "seed": SERunInputInvalidSeed,
}


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "release": "v1.4.0",
        "build": "build-77",
        "spec-checksum": CHECKSUM,
        "fleet-version": "0.3.0",
        "seed": "seed-42",
    }
    data.update(changes)
    return data


class TestRunInput:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            RunInput.model_validate({})

    @pytest.mark.parametrize("key", sorted(EXCEPTIONS))
    def test_a_missing_key_is_refused(self, key: str) -> None:
        data = a_data()
        del data[key]
        with pytest.raises(ValidationError):
            RunInput.model_validate(data)

    def test_full_valid_construction(self) -> None:
        run_input = RunInput.model_validate(a_data())
        assert run_input.release == "v1.4.0"
        assert run_input.build == "build-77"
        assert run_input.spec_checksum == CHECKSUM
        assert run_input.fleet_version == "0.3.0"
        assert run_input.seed == "seed-42"

    def test_the_fields_are_built_by_name(self) -> None:
        names = {"release": "v1", "build": "b", "spec_checksum": CHECKSUM, "fleet_version": "1", "seed": "s"}
        run_input = RunInput.model_validate(names)
        assert run_input.spec_checksum == CHECKSUM

    @pytest.mark.parametrize("key", sorted(EXCEPTIONS))
    def test_none_becomes_the_default(self, key: str) -> None:
        with pytest.raises(EXCEPTIONS[key]):
            RunInput.model_validate(a_data(**{key: None}))

    def test_a_value_is_stripped(self) -> None:
        assert RunInput.model_validate(a_data(release="  v2  ")).release == "v2"

    @pytest.mark.parametrize(
        ("key", "bad"),
        [
            ("release", 3),
            ("release", ""),
            ("release", "   "),
            ("release", "v 1"),
            ("build", 3),
            ("build", ""),
            ("build", "build 7"),
            ("fleet-version", True),
            ("fleet-version", ""),
            ("fleet-version", "0.3 0"),
            ("seed", 42),
            ("seed", ""),
            ("seed", "a b"),
            ("spec-checksum", 3),
            ("spec-checksum", ""),
            ("spec-checksum", "abc"),
            ("spec-checksum", "G" * 64),
            ("spec-checksum", "A" * 64),
            ("spec-checksum", "a" * 65),
        ],
    )
    def test_rejects_bad_values(self, key: str, bad: JsonValue) -> None:
        with pytest.raises(EXCEPTIONS[key]):
            RunInput.model_validate(a_data(**{key: bad}))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RunInput.model_validate(a_data(colour="red"))

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            RunInput.model_validate(a_data()).seed = "other"

    def test_the_checksum_pattern_is_declared(self) -> None:
        assert RunInput.CHECKSUM_PATTERN == r"^[0-9a-f]{64}$"

    @pytest.mark.parametrize("exception", sorted(set(EXCEPTIONS.values()), key=str))
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidRunInputException)
        assert issubclass(SEInvalidRunInputException, SEInvalidModelException)

    def test_an_exception_exposes_its_cause_and_action(self) -> None:
        with pytest.raises(SERunInputInvalidSeed) as caught:
            RunInput.model_validate(a_data(seed=""))
        assert caught.value.cause
        assert caught.value.action

    def test_round_trip(self) -> None:
        run_input = RunInput.model_validate(a_data())
        dumped = run_input.model_dump(by_alias=True)
        assert set(dumped) == set(EXCEPTIONS)
        assert RunInput.model_validate(dumped) == run_input
