from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, List, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.contract import ContractVerifier
from hscaffold.extension.registry.exception import SERegistryContractError
from hscaffold.model.extension.registry.contract.contract import RegistryContract
from hscaffold.model.extension.registry.entry.entry import RegistryEntry
from hscaffold.model.extension.registry.enums import RegistryKind


class TestContractVerifier:
    def _entry(self) -> RegistryEntry:
        return RegistryEntry(
            kind=RegistryKind.LANGUAGE_PACK,
            name="python",
            target="hscaffold_python:PythonPack",
            package="hscaffold-python",
            package_version="1.2.3",
        )

    def _contract(self, versions: List[str], operations: List[str]) -> RegistryContract:
        return RegistryContract(
            kind=RegistryKind.LANGUAGE_PACK,
            interface_versions=versions,
            operations=operations,
        )

    def _implementation(self, namespace: Dict[str, Union[str, int, Callable[..., None], None]]) -> type:
        return type("Pack", (), namespace)

    def test_the_version_attribute_is_interface_version(self) -> None:
        assert ContractVerifier.VERSION_ATTRIBUTE == "INTERFACE_VERSION"

    def test_a_supported_version_is_returned(self) -> None:
        implementation = self._implementation({"INTERFACE_VERSION": "1", "run": lambda self: None})
        contract = self._contract(["1"], ["run"])

        assert ContractVerifier().verify(self._entry(), implementation, contract) == "1"

    def test_the_previous_version_is_accepted(self) -> None:
        implementation = self._implementation({"INTERFACE_VERSION": "1", "run": lambda self: None})
        contract = self._contract(["2", "1"], ["run"])

        assert ContractVerifier().verify(self._entry(), implementation, contract) == "1"

    def test_an_unsupported_version_is_refused_with_both_sides(self) -> None:
        implementation = self._implementation({"INTERFACE_VERSION": "9", "run": lambda self: None})
        contract = self._contract(["2", "1"], ["run"])

        with pytest.raises(SERegistryContractError) as raised:
            ContractVerifier().verify(self._entry(), implementation, contract)

        cause = raised.value.cause
        for expected in ("9", "2", "1", "python", "hscaffold-python"):
            assert expected in cause

    @pytest.mark.parametrize(
        "namespace",
        [
            {"run": lambda self: None},
            {"INTERFACE_VERSION": 1, "run": lambda self: None},
            {"INTERFACE_VERSION": None, "run": lambda self: None},
        ],
        ids=["missing", "int", "none"],
    )
    def test_a_missing_or_non_str_version_is_refused_with_the_supported_ones(
        self, namespace: Dict[str, Union[str, int, Callable[..., None], None]]
    ) -> None:
        implementation = self._implementation(namespace)
        contract = self._contract(["2", "1"], ["run"])

        with pytest.raises(SERegistryContractError) as raised:
            ContractVerifier().verify(self._entry(), implementation, contract)

        cause = raised.value.cause
        for expected in ("2", "1", "python", "hscaffold-python"):
            assert expected in cause

    @pytest.mark.parametrize(
        "namespace",
        [{"INTERFACE_VERSION": "1"}, {"INTERFACE_VERSION": "1", "run": 3}],
        ids=["missing", "not-callable"],
    )
    def test_a_missing_or_non_callable_operation_is_named(
        self, namespace: Dict[str, Union[str, int, Callable[..., None], None]]
    ) -> None:
        implementation = self._implementation(namespace)
        contract = self._contract(["1"], ["run"])

        with pytest.raises(SERegistryContractError) as raised:
            ContractVerifier().verify(self._entry(), implementation, contract)

        cause = raised.value.cause
        for expected in ("run", "python", "hscaffold-python"):
            assert expected in cause

    def test_the_first_failing_operation_in_contract_order_is_named(self) -> None:
        implementation = self._implementation({"INTERFACE_VERSION": "1", "run": lambda self: None})
        contract = self._contract(["1"], ["run", "stop", "start"])

        with pytest.raises(SERegistryContractError) as raised:
            ContractVerifier().verify(self._entry(), implementation, contract)

        assert "stop" in raised.value.cause
        assert "start" not in raised.value.cause
