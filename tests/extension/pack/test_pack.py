from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import Callable, Dict, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.scanner import CodeItemScanner
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.pack.enums import CodeItemKind
from hscaffold.model.extension.registry.contract.contract import RegistryContract
from hscaffold.model.extension.registry.entry.entry import RegistryEntry
from hscaffold.model.extension.registry.enums import RegistryKind

EXPECTED_OPERATIONS = (
    "describe",
    "recognise",
    "skeleton",
    "commands",
    "checks",
    "hook_commands",
    "ci_steps",
    "config_files",
    "read_settings",
    "rules",
    "agent_instructions",
    "scan",
)


class TestLanguagePack:
    def _namespace(self, left_out: Optional[str] = None) -> Dict[str, Callable[..., None]]:
        return {name: (lambda self, *args, **kwargs: None) for name in EXPECTED_OPERATIONS if name != left_out}

    def _subclass(self, left_out: Optional[str] = None) -> type:
        return type("FakePack", (LanguagePack,), self._namespace(left_out))

    def _entry(self) -> RegistryEntry:
        return RegistryEntry(
            kind=RegistryKind.LANGUAGE_PACK,
            name="fake",
            target="fake_pack:FakePack",
            package="fake-pack",
            package_version="0.0.1",
        )

    def test_the_interface_version_is_one(self) -> None:
        assert LanguagePack.INTERFACE_VERSION == "1"

    def test_the_operations_are_the_twelve_of_the_interface_in_order(self) -> None:
        assert LanguagePack.OPERATIONS == EXPECTED_OPERATIONS

    def test_the_command_names_are_the_five_commands(self) -> None:
        assert LanguagePack.COMMAND_NAMES == ("install", "format", "lint", "typecheck", "test")

    def test_the_contract_describes_the_language_pack_interface(self) -> None:
        assert isinstance(LanguagePack.CONTRACT, RegistryContract)
        assert LanguagePack.CONTRACT.kind == RegistryKind.LANGUAGE_PACK
        assert LanguagePack.CONTRACT.interface_versions == ["1"]
        assert LanguagePack.CONTRACT.operations == list(LanguagePack.OPERATIONS)

    @pytest.mark.parametrize("operation", EXPECTED_OPERATIONS)
    def test_every_operation_is_an_abstract_method(self, operation: str) -> None:
        assert operation in LanguagePack.__abstractmethods__

    def test_the_interface_itself_cannot_be_instantiated(self) -> None:
        with pytest.raises(TypeError):
            LanguagePack()  # type: ignore[abstract]

    @pytest.mark.parametrize("operation", EXPECTED_OPERATIONS)
    def test_a_subclass_leaving_one_operation_abstract_cannot_be_instantiated(self, operation: str) -> None:
        subclass = self._subclass(left_out=operation)

        with pytest.raises(TypeError):
            subclass()

    def test_a_subclass_implementing_every_operation_can_be_instantiated(self) -> None:
        pack = self._subclass()()

        assert isinstance(pack, LanguagePack)

    def test_the_logger_defaults_to_a_logger(self) -> None:
        pack = self._subclass()()

        assert isinstance(pack.logger, Logger)

    def test_the_verifier_accepts_a_full_subclass_and_returns_its_version(self) -> None:
        verified = Registry(contracts=[LanguagePack.CONTRACT]).verify(self._entry(), self._subclass())

        assert verified == "1"

    def test_a_pack_without_a_scanner_of_its_own_scans_no_kind(self) -> None:
        pack = self._subclass()()

        assert isinstance(pack.scanner, CodeItemScanner)
        assert pack.scanned_kinds() == []

    def test_a_pack_lists_the_kinds_its_scanner_declares_in_order(self) -> None:
        scanner_class = type(
            "FakeScanner", (CodeItemScanner,), {"KINDS": (CodeItemKind.ROUTE, CodeItemKind.CLASS, CodeItemKind.JOB)}
        )
        pack = self._subclass()()
        pack.scanner = scanner_class()

        assert pack.scanned_kinds() == [CodeItemKind.ROUTE, CodeItemKind.CLASS, CodeItemKind.JOB]

    def test_the_scanned_kinds_are_optional_so_not_an_operation(self) -> None:
        assert "scanned_kinds" not in LanguagePack.OPERATIONS
        assert len(LanguagePack.OPERATIONS) == 12
