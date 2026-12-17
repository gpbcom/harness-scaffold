from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.registry.entry.entry import RegistryEntry
from hscaffold.model.extension.registry.entry.exception import (
    SEInvalidRegistryEntryException,
    SERegistryEntryInvalidInterfaceVersion,
    SERegistryEntryInvalidKind,
    SERegistryEntryInvalidName,
    SERegistryEntryInvalidPackage,
    SERegistryEntryInvalidPackageVersion,
    SERegistryEntryInvalidTarget,
)
from hscaffold.model.extension.registry.enums import RegistryKind


class TestRegistryEntry:
    @pytest.fixture
    def values(self) -> Dict[str, Union[str, int, bool, RegistryKind, None]]:
        return {
            "kind": RegistryKind.GIT_HOST,
            "name": "github",
            "target": "hscaffold_github.host:GithubHost",
            "package": "hscaffold-github",
            "package_version": "1.2.3",
        }

    def test_defaults(self, values: Dict[str, Union[str, int, bool, RegistryKind, None]]) -> None:
        entry = RegistryEntry.model_validate(values)
        assert entry.interface_version is None

    @pytest.mark.parametrize("missing", ["kind", "name", "target", "package", "package_version"])
    def test_a_missing_required_field_is_refused(
        self, values: Dict[str, Union[str, int, bool, RegistryKind, None]], missing: str
    ) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            RegistryEntry.model_validate(values)

    def test_full_valid_construction(self) -> None:
        entry = RegistryEntry.model_validate(
            {
                "kind": "pm-tool",
                "name": "  jira  ",
                "target": "  pkg.mod : JiraTool  ",
                "package": "  hscaffold-jira ",
                "package_version": " 2.0 ",
                "interface_version": " 1.0 ",
            }
        )
        assert entry.kind is RegistryKind.PM_TOOL
        assert entry.name == "jira"
        assert entry.target == "pkg.mod:JiraTool"
        assert entry.package == "hscaffold-jira"
        assert entry.package_version == "2.0"
        assert entry.interface_version == "1.0"

    def test_a_kind_given_as_an_enum_member_is_kept(
        self, values: Dict[str, Union[str, int, bool, RegistryKind, None]]
    ) -> None:
        assert RegistryEntry.model_validate(values).kind is RegistryKind.GIT_HOST

    def test_none_becomes_the_default(self, values: Dict[str, Union[str, int, bool, RegistryKind, None]]) -> None:
        values["interface_version"] = None
        assert RegistryEntry.model_validate(values).interface_version is None

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("kind", SERegistryEntryInvalidKind),
            ("name", SERegistryEntryInvalidName),
            ("target", SERegistryEntryInvalidTarget),
            ("package", SERegistryEntryInvalidPackage),
            ("package_version", SERegistryEntryInvalidPackageVersion),
        ],
    )
    def test_none_for_a_required_field_raises_its_own_exception(
        self,
        values: Dict[str, Union[str, int, bool, RegistryKind, None]],
        field: str,
        exception: Type[SEInvalidRegistryEntryException],
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            RegistryEntry.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "unknown-kind", SERegistryEntryInvalidKind),
            ("kind", "", SERegistryEntryInvalidKind),
            ("kind", 3, SERegistryEntryInvalidKind),
            ("kind", True, SERegistryEntryInvalidKind),
            ("name", True, SERegistryEntryInvalidName),
            ("name", 7, SERegistryEntryInvalidName),
            ("name", "", SERegistryEntryInvalidName),
            ("name", "   ", SERegistryEntryInvalidName),
            ("target", True, SERegistryEntryInvalidTarget),
            ("target", 7, SERegistryEntryInvalidTarget),
            ("target", "", SERegistryEntryInvalidTarget),
            ("target", "   ", SERegistryEntryInvalidTarget),
            ("target", "module.path", SERegistryEntryInvalidTarget),
            ("target", "a:b:c", SERegistryEntryInvalidTarget),
            ("target", ":ClassName", SERegistryEntryInvalidTarget),
            ("target", "module.path:", SERegistryEntryInvalidTarget),
            ("target", " : ", SERegistryEntryInvalidTarget),
            ("package", True, SERegistryEntryInvalidPackage),
            ("package", 7, SERegistryEntryInvalidPackage),
            ("package", "", SERegistryEntryInvalidPackage),
            ("package", "  ", SERegistryEntryInvalidPackage),
            ("package_version", True, SERegistryEntryInvalidPackageVersion),
            ("package_version", 7, SERegistryEntryInvalidPackageVersion),
            ("package_version", "", SERegistryEntryInvalidPackageVersion),
            ("package_version", "  ", SERegistryEntryInvalidPackageVersion),
            ("interface_version", True, SERegistryEntryInvalidInterfaceVersion),
            ("interface_version", 7, SERegistryEntryInvalidInterfaceVersion),
            ("interface_version", "", SERegistryEntryInvalidInterfaceVersion),
            ("interface_version", "  ", SERegistryEntryInvalidInterfaceVersion),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, Union[str, int, bool, RegistryKind, None]],
        field: str,
        value: Union[str, int, bool],
        exception: Type[SEInvalidRegistryEntryException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            RegistryEntry.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, Union[str, int, bool, RegistryKind, None]]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            RegistryEntry.model_validate(values)

    def test_round_trip(self, values: Dict[str, Union[str, int, bool, RegistryKind, None]]) -> None:
        values["interface_version"] = "1.0"
        entry = RegistryEntry.model_validate(values)
        assert RegistryEntry.model_validate(entry.model_dump()) == entry

    def test_the_model_is_frozen(self, values: Dict[str, Union[str, int, bool, RegistryKind, None]]) -> None:
        entry = RegistryEntry.model_validate(values)
        with pytest.raises(ValidationError):
            entry.name = "other"

    @pytest.mark.parametrize(
        "exception",
        [
            SERegistryEntryInvalidInterfaceVersion,
            SERegistryEntryInvalidKind,
            SERegistryEntryInvalidName,
            SERegistryEntryInvalidPackage,
            SERegistryEntryInvalidPackageVersion,
            SERegistryEntryInvalidTarget,
        ],
    )
    def test_every_field_exception_is_a_usage_error_of_the_model(
        self, exception: Type[SEInvalidRegistryEntryException]
    ) -> None:
        error = exception("Invalid field: 'x'.", "Must be valid.")
        assert isinstance(error, SEInvalidRegistryEntryException)
        assert error.exit_code == ExitCode.USAGE

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidRegistryEntryException, SEInvalidModelException)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SERegistryEntryInvalidName),
            ("target", "nocolon", SERegistryEntryInvalidTarget),
        ],
    )
    def test_a_field_error_names_the_value_and_what_is_required(
        self,
        values: Dict[str, Union[str, int, bool, RegistryKind, None]],
        field: str,
        value: str,
        exception: Type[SEInvalidRegistryEntryException],
    ) -> None:
        values[field] = value
        with pytest.raises(exception) as caught:
            RegistryEntry.model_validate(values)
        assert caught.value.cause == f"Invalid {field}: {value!r}."
        assert caught.value.action.startswith("Must be")
