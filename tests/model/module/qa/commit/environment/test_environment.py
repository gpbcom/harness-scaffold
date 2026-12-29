from __future__ import annotations

# Standard library imports
from typing import Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.commit.environment.environment import BuildEnvironment
from hscaffold.model.module.qa.commit.environment.exception import (
    SEBuildEnvironmentInvalidAddress,
    SEBuildEnvironmentInvalidBuild,
    SEBuildEnvironmentInvalidContract,
    SEInvalidBuildEnvironmentException,
)
from hscaffold.model.module.qa.model import QaModel

ADDRESS = "http://127.0.0.1:8080"
BUILD = "build-42"
CONTRACT = "https://env.example.test/contract.json"


def an_environment(changes: Optional[Dict[str, JsonValue]] = None) -> BuildEnvironment:
    data: Dict[str, JsonValue] = {"address": ADDRESS, "build": BUILD}
    data.update(changes or {})
    return BuildEnvironment.model_validate(data)


class TestBuildEnvironment:
    def test_defaults(self) -> None:
        assert an_environment().contract is None

    def test_full_valid_construction(self) -> None:
        environment = BuildEnvironment(address=ADDRESS, build=BUILD, contract=CONTRACT)
        assert (environment.address, environment.build, environment.contract) == (ADDRESS, BUILD, CONTRACT)

    def test_none_becomes_the_default(self) -> None:
        assert an_environment({"contract": None}).contract is None

    def test_a_json_line_of_the_build_environment_command_is_read(self) -> None:
        line = '{"address": "http://127.0.0.1:8080", "build": "build-42"}'
        environment = BuildEnvironment.model_validate_json(line)
        assert (environment.address, environment.build, environment.contract) == (ADDRESS, BUILD, None)

    def test_the_address_and_the_build_are_stripped(self) -> None:
        environment = an_environment({"address": f"  {ADDRESS} ", "build": f" {BUILD}\n"})
        assert (environment.address, environment.build) == (ADDRESS, BUILD)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("address", None, SEBuildEnvironmentInvalidAddress),
            ("address", "", SEBuildEnvironmentInvalidAddress),
            ("address", 8080, SEBuildEnvironmentInvalidAddress),
            ("address", "127.0.0.1:8080", SEBuildEnvironmentInvalidAddress),
            ("address", "ftp://127.0.0.1", SEBuildEnvironmentInvalidAddress),
            ("address", "http://user:secret@127.0.0.1", SEBuildEnvironmentInvalidAddress),
            ("address", "http://127.0.0.1/a b", SEBuildEnvironmentInvalidAddress),
            ("build", None, SEBuildEnvironmentInvalidBuild),
            ("build", "", SEBuildEnvironmentInvalidBuild),
            ("build", "   ", SEBuildEnvironmentInvalidBuild),
            ("build", 42, SEBuildEnvironmentInvalidBuild),
            ("build", "build 42", SEBuildEnvironmentInvalidBuild),
            ("contract", "", SEBuildEnvironmentInvalidContract),
            ("contract", 3, SEBuildEnvironmentInvalidContract),
            ("contract", "contract.json", SEBuildEnvironmentInvalidContract),
            ("contract", "file:///etc/contract.json", SEBuildEnvironmentInvalidContract),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            an_environment({field: bad})

    @pytest.mark.parametrize("field", ["address", "build"])
    def test_a_missing_required_key_is_refused(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"address": ADDRESS, "build": BUILD}
        del data[field]
        with pytest.raises(ValidationError) as caught:
            BuildEnvironment.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            an_environment({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            an_environment().build = "build-43"

    def test_a_build_environment_is_a_qa_model(self) -> None:
        assert issubclass(BuildEnvironment, QaModel)

    @pytest.mark.parametrize(
        "exception",
        [SEBuildEnvironmentInvalidAddress, SEBuildEnvironmentInvalidBuild, SEBuildEnvironmentInvalidContract],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidBuildEnvironmentException)
        assert issubclass(SEInvalidBuildEnvironmentException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        environment = an_environment({"contract": CONTRACT})
        assert BuildEnvironment.model_validate(environment.model_dump(by_alias=True)) == environment
        assert BuildEnvironment.model_validate_json(environment.model_dump_json(by_alias=True)) == environment
