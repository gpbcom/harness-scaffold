from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.git.exception import (
    SEGitConfigInvalidAutomergeLabel,
    SEGitConfigInvalidDevelopmentBranch,
    SEGitConfigInvalidHost,
    SEGitConfigInvalidMainBranch,
    SEGitConfigInvalidPipeline,
    SEGitConfigInvalidRebaseAfterMerge,
    SEGitConfigInvalidRepository,
    SEGitConfigInvalidSite,
    SEGitConfigInvalidTestShards,
    SEGitConfigSameBranches,
    SEInvalidGitConfigException,
)
from hscaffold.model.core.config.git.pipeline.config import PipelineConfig
from hscaffold.model.core.config.harness.config.exception import (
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
        assert config.site is None
        assert config.repository is None
        assert config.automerge_label is None
        assert config.rebase_after_merge is False
        assert config.test_shards == 1
        assert GitConfig.TEST_SHARDS_MIN == 1
        assert GitConfig.SECTION == "git"

    def test_full_valid_construction(self) -> None:
        config = GitConfig.model_validate(
            {"host": GitHost.GITLAB, "main-branch": " master ", "development-branch": "dev/next", "test-shards": 5}
        )
        assert config.host is GitHost.GITLAB
        assert config.main_branch == "master"
        assert config.development_branch == "dev/next"
        assert config.test_shards == 5

    def test_none_becomes_the_default(self) -> None:
        config = GitConfig.model_validate(
            {
                "host": "plain",
                "main-branch": None,
                "development-branch": None,
                "rebase-after-merge": None,
                "test-shards": None,
            }
        )
        assert config.main_branch == "main"
        assert config.development_branch == "develop"
        assert config.rebase_after_merge is False
        assert config.test_shards == 1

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
        config = GitConfig.model_validate(
            {"host": "bitbucket", "main-branch": "master", "development-branch": "dev", "test-shards": 3}
        )
        assert GitConfig.model_validate(config.model_dump()) == config

    def test_a_snake_case_key_is_refused_as_unknown(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as raised:
            GitConfig.model_validate({"host": "github", "main_branch": "trunk"})
        assert "git.main_branch" in raised.value.cause
        assert "main-branch" in raised.value.action

    def test_a_dump_writes_kebab_case_keys(self) -> None:
        config = GitConfig.model_validate({"host": "github", "main-branch": "trunk"})
        assert list(config.model_dump(mode="json")) == [
            "host",
            "main-branch",
            "development-branch",
            "site",
            "repository",
            "automerge-label",
        ]

    def test_the_optional_keys_are_left_out_of_a_dump_without_none(self) -> None:
        config = GitConfig.model_validate({"host": "github"})
        assert list(config.model_dump(mode="json", exclude_none=True)) == ["host", "main-branch", "development-branch"]

    def test_the_optional_keys_are_read(self) -> None:
        config = GitConfig.model_validate(
            {
                "host": "github",
                "site": " https://github.example.com/ ",
                "repository": " octo/demo ",
                "automerge-label": " automerge ",
            }
        )
        assert config.site == "https://github.example.com"
        assert config.repository == "octo/demo"
        assert config.automerge_label == "automerge"

    @pytest.mark.parametrize("site", ["https://gitlab.example.com", "http://git.local:8080", "https://h.example.com/a"])
    def test_a_good_site_is_accepted(self, site: str) -> None:
        assert GitConfig.model_validate({"host": "gitlab", "site": site}).site == site

    @pytest.mark.parametrize("repository", ["octo/demo", "group/subgroup/name", "a-b/c.d"])
    def test_a_good_repository_is_accepted(self, repository: str) -> None:
        assert GitConfig.model_validate({"host": "gitlab", "repository": repository}).repository == repository

    @pytest.mark.parametrize(
        ("field", "error", "value"),
        [
            ("site", SEGitConfigInvalidSite, ""),
            ("site", SEGitConfigInvalidSite, "  "),
            ("site", SEGitConfigInvalidSite, "github.com"),
            ("site", SEGitConfigInvalidSite, "ftp://host"),
            ("site", SEGitConfigInvalidSite, "https://"),
            ("site", SEGitConfigInvalidSite, "https://a b.com"),
            ("site", SEGitConfigInvalidSite, True),
            ("site", SEGitConfigInvalidSite, 5),
            ("site", SEGitConfigInvalidSite, ["https://a.com"]),
            ("repository", SEGitConfigInvalidRepository, ""),
            ("repository", SEGitConfigInvalidRepository, "demo"),
            ("repository", SEGitConfigInvalidRepository, "/octo/demo"),
            ("repository", SEGitConfigInvalidRepository, "octo/demo/"),
            ("repository", SEGitConfigInvalidRepository, "octo//demo"),
            ("repository", SEGitConfigInvalidRepository, "octo/../demo"),
            ("repository", SEGitConfigInvalidRepository, "octo/demo.git"),
            ("repository", SEGitConfigInvalidRepository, "octo/my demo"),
            ("repository", SEGitConfigInvalidRepository, True),
            ("repository", SEGitConfigInvalidRepository, 5),
            ("automerge-label", SEGitConfigInvalidAutomergeLabel, ""),
            ("automerge-label", SEGitConfigInvalidAutomergeLabel, "  "),
            ("automerge-label", SEGitConfigInvalidAutomergeLabel, "a,b"),
            ("automerge-label", SEGitConfigInvalidAutomergeLabel, False),
            ("automerge-label", SEGitConfigInvalidAutomergeLabel, ["automerge"]),
        ],
    )
    def test_rejects_bad_optional_keys(
        self, field: str, error: Type[SEInvalidModelException], value: JsonValue
    ) -> None:
        with pytest.raises(error) as raised:
            GitConfig.model_validate({"host": "github", field: value})
        assert f"git.{field}" in raised.value.cause

    def test_the_pipeline_defaults_to_none(self) -> None:
        assert GitConfig.model_validate({"host": "github"}).pipeline is None

    def test_a_pipeline_of_none_stays_none(self) -> None:
        assert GitConfig.model_validate({"host": "github", "pipeline": None}).pipeline is None

    def test_a_pipeline_mapping_becomes_a_pipeline_config(self) -> None:
        config = GitConfig.model_validate({"host": "github", "pipeline": {"stack-files": ["compose.yaml"]}})
        assert isinstance(config.pipeline, PipelineConfig)
        assert config.pipeline.stack_files == ["compose.yaml"]

    @pytest.mark.parametrize("value", ["pipeline", ["images"], 5, True])
    def test_a_pipeline_that_is_not_a_mapping_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEGitConfigInvalidPipeline):
            GitConfig.model_validate({"host": "github", "pipeline": value})

    def test_a_dump_without_a_pipeline_holds_no_pipeline_key(self) -> None:
        config = GitConfig.model_validate({"host": "github"})
        assert "pipeline" not in config.model_dump(mode="json", exclude_none=True)

    @pytest.mark.parametrize("value", [True, False])
    def test_a_boolean_rebase_after_merge_is_read(self, value: bool) -> None:
        config = GitConfig.model_validate({"host": "gitlab", "rebase-after-merge": value})
        assert config.rebase_after_merge is value

    @pytest.mark.parametrize("value", ["true", "yes", 1, 0, "", [True], {}])
    def test_a_rebase_after_merge_that_is_not_a_boolean_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEGitConfigInvalidRebaseAfterMerge) as raised:
            GitConfig.model_validate({"host": "github", "rebase-after-merge": value})
        assert "git.rebase-after-merge" in raised.value.cause
        assert repr(value) in raised.value.cause
        assert "true or false" in raised.value.action

    def test_a_refused_rebase_after_merge_is_an_invalid_git_config_exception(self) -> None:
        assert issubclass(SEGitConfigInvalidRebaseAfterMerge, SEInvalidGitConfigException)

    def test_a_dump_of_a_config_without_rebase_after_merge_holds_no_such_key(self) -> None:
        config = GitConfig.model_validate({"host": "github"})
        assert "rebase-after-merge" not in config.model_dump()

    def test_a_true_rebase_after_merge_survives_a_round_trip(self) -> None:
        config = GitConfig.model_validate({"host": "github", "rebase-after-merge": True})
        data = config.model_dump()
        assert data["rebase-after-merge"] is True
        assert GitConfig.model_validate(data) == config

    @pytest.mark.parametrize("value", [1, 5, 1000])
    def test_a_whole_number_of_test_shards_is_accepted(self, value: int) -> None:
        assert GitConfig.model_validate({"host": "github", "test-shards": value}).test_shards == value

    @pytest.mark.parametrize("value", [0, -1, True, False, 2.5, "3", ""])
    def test_rejects_bad_test_shards(self, value: JsonValue) -> None:
        with pytest.raises(SEGitConfigInvalidTestShards) as raised:
            GitConfig.model_validate({"host": "github", "test-shards": value})
        assert "git.test-shards" in raised.value.cause
        assert repr(value) in raised.value.cause
        assert "at least 1" in raised.value.action

    def test_a_refused_test_shards_is_an_invalid_git_config_exception(self) -> None:
        assert issubclass(SEGitConfigInvalidTestShards, SEInvalidGitConfigException)

    def test_a_dump_with_one_test_shard_holds_no_test_shards_key(self) -> None:
        config = GitConfig.model_validate({"host": "github", "test-shards": 1})
        assert "test-shards" not in config.model_dump(mode="json", by_alias=True)
        assert "test_shards" not in config.model_dump(mode="json")

    def test_a_dump_with_several_test_shards_holds_the_test_shards_key(self) -> None:
        config = GitConfig.model_validate({"host": "github", "test-shards": 3})
        assert config.model_dump(mode="json", by_alias=True)["test-shards"] == 3

    def test_a_section_without_test_shards_is_dumped_back_unchanged(self) -> None:
        data: Dict[str, JsonValue] = {"host": "github", "main-branch": "trunk", "development-branch": "next"}
        config = GitConfig.model_validate(data)
        assert config.test_shards == 1
        assert config.model_dump(mode="json", by_alias=True, exclude_none=True) == data
