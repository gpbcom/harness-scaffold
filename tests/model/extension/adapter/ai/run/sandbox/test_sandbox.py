from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.run.sandbox.exception import (
    SEInvalidSandboxPolicyException,
    SESandboxPolicyInvalidHosts,
    SESandboxPolicyInvalidRequired,
)
from hscaffold.model.extension.adapter.ai.run.sandbox.sandbox import SandboxPolicy


class TestSandboxPolicy:
    def test_defaults(self) -> None:
        policy = SandboxPolicy()

        assert policy.hosts == []
        assert policy.required is False

    def test_full_valid_construction(self) -> None:
        policy = SandboxPolicy(hosts=["pypi.org", "github.com"], required=True)

        assert policy.hosts == ["github.com", "pypi.org"]
        assert policy.required is True

    def test_none_becomes_the_default(self) -> None:
        policy = SandboxPolicy.model_validate({"hosts": None, "required": None})

        assert policy.hosts == []
        assert policy.required is False

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("hosts", ["https://pypi.org"], SESandboxPolicyInvalidHosts),
            ("hosts", ["ssh://github.com"], SESandboxPolicyInvalidHosts),
            ("hosts", ["pypi.org/simple"], SESandboxPolicyInvalidHosts),
            ("hosts", ["pypi.org/"], SESandboxPolicyInvalidHosts),
            ("hosts", ["py pi.org"], SESandboxPolicyInvalidHosts),
            ("hosts", ["pypi\t.org"], SESandboxPolicyInvalidHosts),
            ("hosts", ["pypi.org\ngithub.com"], SESandboxPolicyInvalidHosts),
            ("hosts", [""], SESandboxPolicyInvalidHosts),
            ("hosts", ["   "], SESandboxPolicyInvalidHosts),
            ("hosts", ["pypi.org", ""], SESandboxPolicyInvalidHosts),
            ("hosts", [1], SESandboxPolicyInvalidHosts),
            ("hosts", [None], SESandboxPolicyInvalidHosts),
            ("hosts", "pypi.org", SESandboxPolicyInvalidHosts),
            ("hosts", 5, SESandboxPolicyInvalidHosts),
            ("hosts", True, SESandboxPolicyInvalidHosts),
            ("hosts", {"host": "pypi.org"}, SESandboxPolicyInvalidHosts),
            ("required", 1, SESandboxPolicyInvalidRequired),
            ("required", 0, SESandboxPolicyInvalidRequired),
            ("required", 1.0, SESandboxPolicyInvalidRequired),
            ("required", "true", SESandboxPolicyInvalidRequired),
            ("required", "", SESandboxPolicyInvalidRequired),
            ("required", [], SESandboxPolicyInvalidRequired),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception, match=f"Invalid {field}"):
            SandboxPolicy.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            SandboxPolicy.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        policy = SandboxPolicy(hosts=["pypi.org", "github.com"], required=True)

        assert SandboxPolicy.model_validate(policy.model_dump()) == policy
        assert SandboxPolicy.model_validate_json(policy.model_dump_json()) == policy

    @pytest.mark.parametrize(
        ("hosts", "expected"),
        [
            (["  pypi.org \n"], ["pypi.org"]),
            (["PyPI.ORG"], ["pypi.org"]),
            (["pypi.org", "github.com", "crates.io"], ["crates.io", "github.com", "pypi.org"]),
            (["pypi.org", "pypi.org"], ["pypi.org"]),
            (["PyPI.org", " pypi.org ", "GitHub.com"], ["github.com", "pypi.org"]),
            ([], []),
        ],
    )
    def test_hosts_are_normalised(self, hosts: JsonValue, expected: JsonValue) -> None:
        assert SandboxPolicy.model_validate({"hosts": hosts}).hosts == expected

    @pytest.mark.parametrize("required", [True, False])
    def test_a_bool_is_kept_for_required(self, required: bool) -> None:
        assert SandboxPolicy.model_validate({"required": required}).required is required

    def test_the_model_is_frozen(self) -> None:
        policy = SandboxPolicy()

        with pytest.raises(ValidationError):
            policy.required = True

    @pytest.mark.parametrize("exception", [SESandboxPolicyInvalidHosts, SESandboxPolicyInvalidRequired])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidSandboxPolicyException)
        assert issubclass(SEInvalidSandboxPolicyException, SEInvalidModelException)
