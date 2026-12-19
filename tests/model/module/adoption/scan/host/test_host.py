from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.scan.host.exception import (
    SEHostFindingInvalidAdapterId,
    SEHostFindingInvalidAdapterName,
    SEHostFindingInvalidAddress,
    SEHostFindingInvalidRemote,
    SEInvalidHostFindingException,
)
from hscaffold.model.module.adoption.scan.host.host import HostFinding


def a_host(**changes: JsonValue) -> HostFinding:
    data: Dict[str, JsonValue] = {}
    data.update(changes)
    return HostFinding.model_validate(data)


class TestHostFinding:
    def test_defaults(self) -> None:
        finding = HostFinding()
        assert finding.adapter_id is None
        assert finding.adapter_name is None
        assert finding.remote is None
        assert finding.address is None

    def test_no_argument_means_plain_git_with_no_remote(self) -> None:
        assert HostFinding() == a_host()
        assert HostFinding().remote is None
        assert HostFinding().address is None

    def test_full_valid_construction(self) -> None:
        finding = HostFinding(
            adapter_id="github",
            adapter_name="GitHub",
            remote="origin",
            address="github.com/acme/repo",
        )
        assert finding.adapter_id == "github"
        assert finding.adapter_name == "GitHub"
        assert finding.remote == "origin"
        assert finding.address == "github.com/acme/repo"

    def test_an_address_with_no_adapter_is_a_remote_no_adapter_claims(self) -> None:
        finding = a_host(address="git.example.test/acme/repo")
        assert finding.adapter_id is None
        assert finding.address == "git.example.test/acme/repo"

    def test_a_field_is_read_by_its_kebab_case_alias_and_its_python_name(self) -> None:
        assert a_host(**{"adapter-id": "github"}).adapter_id == "github"
        assert a_host(adapter_name="GitHub").adapter_name == "GitHub"

    @pytest.mark.parametrize("field", ["adapter-id", "adapter-name", "remote", "address"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(a_host(**{field: None}), field.replace("-", "_")) is None

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("adapter-id", "", SEHostFindingInvalidAdapterId),
            ("adapter-id", 3, SEHostFindingInvalidAdapterId),
            ("adapter-name", "  ", SEHostFindingInvalidAdapterName),
            ("adapter-name", 3, SEHostFindingInvalidAdapterName),
            ("remote", "", SEHostFindingInvalidRemote),
            ("remote", 3, SEHostFindingInvalidRemote),
            ("address", "", SEHostFindingInvalidAddress),
            ("address", 3, SEHostFindingInvalidAddress),
            ("address", "https://github.com/acme/repo", SEHostFindingInvalidAddress),
            ("address", "ssh://github.com/acme/repo", SEHostFindingInvalidAddress),
            ("address", "git@github.com/acme/repo", SEHostFindingInvalidAddress),
            ("address", "user:s3cret@github.com/acme/repo", SEHostFindingInvalidAddress),
            ("address", "github.com:2222/acme/repo", SEHostFindingInvalidAddress),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_host(**{field: bad})

    @pytest.mark.parametrize(
        "address",
        [
            "https://deploy:s3cret-token@github.com/acme/repo",
            "deploy:s3cret-token@github.com/acme/repo",
            "s3cret-token@github.com/acme/repo",
        ],
    )
    def test_the_message_never_quotes_the_address(self, address: str) -> None:
        with pytest.raises(SEHostFindingInvalidAddress) as caught:
            a_host(address=address)
        assert "s3cret-token" not in str(caught.value)
        assert "deploy" not in str(caught.value)
        assert "s3cret-token" not in caught.value.cause
        assert "s3cret-token" not in caught.value.action

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEHostFindingInvalidAdapterId, match="Invalid adapter-id"):
            a_host(**{"adapter-id": ""})

    def test_a_text_is_stripped(self) -> None:
        finding = a_host(address=" github.com/acme/repo ", remote=" origin ")
        assert finding.address == "github.com/acme/repo"
        assert finding.remote == "origin"

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_host().remote = "origin"

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_host(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        for exception in (SEHostFindingInvalidAdapterId, SEHostFindingInvalidAddress, SEHostFindingInvalidRemote):
            assert issubclass(exception, SEInvalidHostFindingException)
        assert issubclass(SEInvalidHostFindingException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        finding = HostFinding(adapter_id="github", adapter_name="GitHub", remote="origin", address="github.com/a/b")
        dumped = finding.model_dump(by_alias=True)
        assert dumped["adapter-id"] == "github"
        assert HostFinding.model_validate(dumped) == finding
        assert HostFinding.model_validate_json(finding.model_dump_json(by_alias=True)) == finding
