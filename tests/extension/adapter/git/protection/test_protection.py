from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostError,
    SEGitHostRateLimitedError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from tests.extension.adapter.git.protection.stand_in_adapter import ScriptedGitLabAdapter
from tests.extension.adapter.git.protection.stand_in_reader import FixedJobsReader


class TestProtectionReader:
    def test_claims_matches_the_ci_paths_and_nothing_else(self) -> None:
        reader = FixedJobsReader()
        assert reader.claims("ci/build.yml")
        assert not reader.claims("ci/build.yaml")
        assert not reader.claims("other/ci/build.yml")
        assert not reader.claims("README.md")

    def test_resource_names_the_host_and_the_branch(self) -> None:
        assert FixedJobsReader().resource("main") == "stand-in:branch-protection/main"

    def test_mask_replaces_an_environment_value_by_its_variable_name(self) -> None:
        token = "ghp_" + "a1B2c3D4e5F6"
        masked = FixedJobsReader().mask(f"deploy --token {token}", {"DEPLOY_TOKEN": token, "MODE": "fast"})
        assert masked == "deploy --token ${DEPLOY_TOKEN}"

    def test_mask_replaces_a_token_with_no_variable_by_the_placeholder(self) -> None:
        token = "glpat-" + "x9Y8z7W6v5U4"
        masked = FixedJobsReader().mask(f"curl -H {token} https://example.test", {})
        assert masked == "curl -H ${SECRET} https://example.test"
        assert token not in masked

    def test_mask_leaves_a_command_with_no_secret_unchanged(self) -> None:
        assert FixedJobsReader().mask("make build", {"MODE": "fast"}) == "make build"

    def test_read_protection_returns_a_protection_as_is(self) -> None:
        protection = BranchProtection(branch="main", required_approvals=2)
        assert asyncio.run(FixedJobsReader().read_protection(ScriptedGitLabAdapter(protection), "main")) == protection

    def test_read_protection_returns_a_degradation_as_is(self) -> None:
        degradation = Degradation(operation="read_branch_protection", reason="Not supported.", instead="Skip it.")
        assert asyncio.run(FixedJobsReader().read_protection(ScriptedGitLabAdapter(degradation), "main")) == degradation

    @pytest.mark.parametrize(
        "error_type",
        [
            SEGitHostUnreachableError,
            SEGitHostUnauthorizedError,
            SEGitHostRefusedError,
            SEGitHostRateLimitedError,
        ],
    )
    def test_a_host_error_becomes_a_degradation_naming_the_token_hint(self, error_type: Type[SEGitHostError]) -> None:
        error = error_type("gitlab", "read_branch_protection", "The host said no.", "Try again later.")
        result = asyncio.run(FixedJobsReader().read_protection(ScriptedGitLabAdapter(error), "main"))
        assert isinstance(result, Degradation)
        assert result.operation == "read_branch_protection"
        assert result.reason == error.cause
        assert result.instead == f"Give {FixedJobsReader.TOKEN_HINT}."

    def test_a_host_error_is_logged_at_warning_without_the_token(self, caplog: pytest.LogCaptureFixture) -> None:
        token = "ghp_" + "a1B2c3D4e5F6"
        error = SEGitHostUnauthorizedError(
            "gitlab", "read_branch_protection", "The credential is refused.", "Renew it."
        )
        with caplog.at_level(logging.DEBUG):
            asyncio.run(FixedJobsReader().read_protection(ScriptedGitLabAdapter(error), "main"))
        assert any(record.levelno == logging.WARNING for record in caplog.records)
        assert token not in caplog.text
