from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.config.git.enums import GitHost
from hscaffold.models.config.git.exceptions import (
    SEGitConfigInvalidDevelopmentBranch,
    SEGitConfigInvalidHost,
    SEGitConfigInvalidMainBranch,
    SEGitConfigSameBranches,
    SEInvalidGitConfigException,
)
from hscaffold.models.config.git.git_config import GitConfig
from hscaffold.models.config.harness_config.exceptions import (
    SEHarnessConfigInvalidSection,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)


class TestGitConfig:
    def test_defaults(self) -> None:
        config = GitConfig.model_validate({"host": "github"})
        assert config.host is GitHost.GITHUB
        assert config.main_branch == "main"
        assert config.development_branch == "develop"
        assert GitConfig.SECTION == "git"

    def test_full_valid_construction(self) -> None:
        config = GitConfig.model_validate(
            {"host": GitHost.GITLAB, "main-branch": " master ", "development-branch": "dev/next"}
        )
        assert config.host is GitHost.GITLAB
        assert config.main_branch == "master"
        assert config.development_branch == "dev/next"

    def test_none_becomes_the_default(self) -> None:
        config = GitConfig.model_validate({"host": "plain", "main-branch": None, "development-branch": None})
        assert config.main_branch == "main"
        assert config.development_branch == "develop"

    @pytest.mark.parametrize("host", ["github", "gitlab", "bitbucket", "plain", GitHost.BITBUCKET])
    def test_a_good_host_is_accepted(self, host: str) -> None:
        assert GitConfig.model_validate({"host": host}).host == GitHost(host)

    @pytest.mark.parametrize("host", ["svn", "GitHub", "", "  ", True, 5, None, ["github"]])
    def test_rejects_bad_values(self, host: JsonValue) -> None:
        with pytest.raises(SEGitConfigInvalidHost):
            GitConfig.model_validate({"host": host})

    def test_a_refused_host_names_the_field_the_value_and_the_hosts(self) -> None:
        with pytest.raises(SEGitConfigInvalidHost) as raised:
            GitConfig.model_validate({"host": "svn"})
        assert "git.host" in raised.value.cause
        assert "'svn'" in raised.value.cause
        assert "github, gitlab, bitbucket, plain" in raised.value.action

    @pytest.mark.parametrize("value", ["main", "master", "release/1.0", "feature/a-b_c", " trunk ", "v1.2"])
    def test_a_good_main_branch_is_accepted(self, value: str) -> None:
        assert GitConfig.model_validate({"host": "github", "main-branch": value}).main_branch == value.strip()

    @pytest.mark.parametrize("value", ["develop", "dev", "release/1.0", "feature/a-b_c", " next ", "v1.2"])
    def test_a_good_development_branch_is_accepted(self, value: str) -> None:
        assert (
            GitConfig.model_validate({"host": "github", "development-branch": value}).development_branch
            == value.strip()
        )

    @pytest.mark.parametrize(
        "value",
        [
            True,
            5,
            1.5,
            ["main"],
            "",
            "   ",
            "a b",
            "a\tb",
            "a~b",
            "a^b",
            "a:b",
            "a?b",
            "a*b",
            "a[b",
            "a\\b",
            "a..b",
            "-a",
            "/a",
            "a/",
            "a.",
            "a.lock",
        ],
    )
    @pytest.mark.parametrize(
        ("field", "error"),
        [
            ("main-branch", SEGitConfigInvalidMainBranch),
            ("development-branch", SEGitConfigInvalidDevelopmentBranch),
        ],
    )
    def test_rejects_bad_branches(self, field: str, error: Type[SEInvalidModelException], value: JsonValue) -> None:
        with pytest.raises(error) as raised:
            GitConfig.model_validate({"host": "github", field: value})
        assert f"git.{field}" in raised.value.cause

    def test_a_bad_value_is_an_invalid_git_config_exception(self) -> None:
        with pytest.raises(SEInvalidGitConfigException):
            GitConfig.model_validate({"host": "svn"})

    def test_equal_branches_are_refused(self) -> None:
        with pytest.raises(SEGitConfigSameBranches):
            GitConfig.model_validate({"host": "github", "main-branch": "trunk", "development-branch": "trunk"})

    def test_a_branch_equal_to_the_other_default_is_refused(self) -> None:
        with pytest.raises(SEGitConfigSameBranches):
            GitConfig.model_validate({"host": "github", "development-branch": "main"})

    def test_rejects_unknown_keys(self) -> None:
        data: Dict[str, JsonValue] = {"host": "github", "colour": "red"}
        with pytest.raises(SEHarnessConfigUnknownKey) as raised:
            GitConfig.model_validate(data)
        assert "git.colour" in raised.value.cause
        assert "host, main-branch, development-branch" in raised.value.action

    def test_a_missing_host_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey) as raised:
            GitConfig.model_validate({"main-branch": "main"})
        assert "git.host" in raised.value.cause

    def test_a_section_that_is_a_str_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigInvalidSection):
            GitConfig.model_validate("github")

    def test_round_trip(self) -> None:
        config = GitConfig.model_validate({"host": "bitbucket", "main-branch": "master", "development-branch": "dev"})
        assert GitConfig.model_validate(config.model_dump()) == config

    def test_a_snake_case_key_is_refused_as_unknown(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as raised:
            GitConfig.model_validate({"host": "github", "main_branch": "trunk"})
        assert "git.main_branch" in raised.value.cause
        assert "main-branch" in raised.value.action

    def test_a_dump_writes_kebab_case_keys(self) -> None:
        config = GitConfig.model_validate({"host": "github", "main-branch": "trunk"})
        assert list(config.model_dump(mode="json")) == ["host", "main-branch", "development-branch"]
