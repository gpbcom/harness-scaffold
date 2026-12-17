from __future__ import annotations

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEException, SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.contract.contract import RegistryContract
from hscaffold.model.extension.registry.contract.exception import (
    SEInvalidRegistryContractException,
    SERegistryContractInvalidInterfaceVersions,
    SERegistryContractInvalidKind,
    SERegistryContractInvalidOperations,
)
from hscaffold.model.extension.registry.enums import RegistryKind


class TestRegistryContract:
    def test_defaults(self) -> None:
        contract = RegistryContract(kind=RegistryKind.GIT_HOST)

        assert contract.kind is RegistryKind.GIT_HOST
        assert contract.interface_versions == ["1"]
        assert contract.operations == []

    def test_a_contract_without_a_kind_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            RegistryContract()  # type: ignore[call-arg]

    def test_full_valid_construction(self) -> None:
        contract = RegistryContract(
            kind="pm-tool",  # type: ignore[arg-type]
            interface_versions=[" 2 ", "1"],
            operations=[" create_issue ", "close_issue"],
        )

        assert contract.kind is RegistryKind.PM_TOOL
        assert contract.interface_versions == ["2", "1"]
        assert contract.operations == ["create_issue", "close_issue"]

    def test_none_becomes_the_default(self) -> None:
        contract = RegistryContract(kind=RegistryKind.AI_TOOL, interface_versions=None, operations=None)  # type: ignore[arg-type]

        assert contract.interface_versions == ["1"]
        assert contract.operations == []

    def test_a_kind_of_none_is_refused(self) -> None:
        with pytest.raises(SERegistryContractInvalidKind):
            RegistryContract(kind=None)  # type: ignore[arg-type]

    @pytest.mark.parametrize(
        ("values", "error"),
        [
            ({"interface_versions": "1"}, SERegistryContractInvalidInterfaceVersions),
            ({"interface_versions": []}, SERegistryContractInvalidInterfaceVersions),
            ({"interface_versions": ["1", "1"]}, SERegistryContractInvalidInterfaceVersions),
            ({"interface_versions": ["1", " 1 "]}, SERegistryContractInvalidInterfaceVersions),
            ({"interface_versions": ["  "]}, SERegistryContractInvalidInterfaceVersions),
            ({"interface_versions": [""]}, SERegistryContractInvalidInterfaceVersions),
            ({"interface_versions": [1]}, SERegistryContractInvalidInterfaceVersions),
            ({"interface_versions": [True]}, SERegistryContractInvalidInterfaceVersions),
            ({"operations": "clone"}, SERegistryContractInvalidOperations),
            ({"operations": ["clone", "clone"]}, SERegistryContractInvalidOperations),
            ({"operations": ["  "]}, SERegistryContractInvalidOperations),
            ({"operations": [""]}, SERegistryContractInvalidOperations),
            ({"operations": [3]}, SERegistryContractInvalidOperations),
            ({"operations": [False]}, SERegistryContractInvalidOperations),
            ({"operations": ["do it"]}, SERegistryContractInvalidOperations),
            ({"operations": ["1clone"]}, SERegistryContractInvalidOperations),
            ({"kind": "unknown-kind"}, SERegistryContractInvalidKind),
            ({"kind": 3}, SERegistryContractInvalidKind),
            ({"kind": True}, SERegistryContractInvalidKind),
            ({"kind": ""}, SERegistryContractInvalidKind),
        ],
    )
    def test_rejects_bad_values(self, values: dict, error: type) -> None:
        arguments = {"kind": RegistryKind.LANGUAGE_PACK, **values}

        with pytest.raises(error):
            RegistryContract(**arguments)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RegistryContract(kind=RegistryKind.GIT_HOST, colour="red")  # type: ignore[call-arg]

    def test_round_trip(self) -> None:
        contract = RegistryContract(
            kind=RegistryKind.LANGUAGE_PACK,
            interface_versions=["2", "1"],
            operations=["detect", "lint"],
        )

        dumped = contract.model_dump()

        assert dumped == {
            "kind": RegistryKind.LANGUAGE_PACK,
            "interface_versions": ["2", "1"],
            "operations": ["detect", "lint"],
        }
        assert RegistryContract(**dumped) == contract
        assert RegistryContract.model_validate_json(contract.model_dump_json()) == contract

    def test_a_contract_is_frozen(self) -> None:
        contract = RegistryContract(kind=RegistryKind.GIT_HOST)

        with pytest.raises(ValidationError):
            contract.operations = ["clone"]  # type: ignore[misc]

    @pytest.mark.parametrize(
        "error",
        [
            SERegistryContractInvalidInterfaceVersions,
            SERegistryContractInvalidKind,
            SERegistryContractInvalidOperations,
        ],
    )
    def test_each_exception_is_an_invalid_contract_exception_with_the_usage_exit_code(self, error: type) -> None:
        raised = error("Invalid field: 'x'.", "Must be valid.")

        assert issubclass(error, SEInvalidRegistryContractException)
        assert isinstance(raised, SEException)
        assert raised.exit_code == ExitCode.USAGE
        assert raised.cause == "Invalid field: 'x'."
        assert raised.action == "Must be valid."

    def test_the_base_exception_is_an_invalid_model_exception_with_the_usage_exit_code(self) -> None:
        raised = SEInvalidRegistryContractException("Invalid contract.", "Must be valid.")

        assert issubclass(SEInvalidRegistryContractException, SEInvalidModelException)
        assert raised.exit_code == ExitCode.USAGE

    @pytest.mark.parametrize(
        ("values", "error"),
        [
            ({"kind": "unknown-kind"}, SERegistryContractInvalidKind),
            ({"interface_versions": []}, SERegistryContractInvalidInterfaceVersions),
            ({"operations": ["do it"]}, SERegistryContractInvalidOperations),
        ],
    )
    def test_the_cause_names_the_field_and_the_action_starts_with_must_be(self, values: dict, error: type) -> None:
        arguments = {"kind": RegistryKind.LANGUAGE_PACK, **values}

        with pytest.raises(error) as caught:
            RegistryContract(**arguments)

        assert isinstance(caught.value, SEException)
        assert caught.value.cause.startswith("Invalid ")
        assert caught.value.action.startswith("Must be")
