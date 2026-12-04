from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.models.config.harness_config.exceptions import (
    SEHarnessConfigCredential,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.models.config.project_management.enums import ProjectManagementTool
from hscaffold.models.config.project_management.exceptions import (
    SEProjectManagementConfigInvalidProject,
    SEProjectManagementConfigInvalidSite,
    SEProjectManagementConfigInvalidTool,
)
from hscaffold.models.config.project_management.project_management_config import ProjectManagementConfig


class TestProjectManagementConfig:
    def test_defaults(self) -> None:
        config = ProjectManagementConfig.model_validate({"tool": "jira"})
        assert config.tool is ProjectManagementTool.JIRA
        assert config.site is None
        assert config.project is None
        assert ProjectManagementConfig.SECTION == "project-management"

    def test_a_missing_tool_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey) as error:
            ProjectManagementConfig.model_validate({})
        assert "project-management.tool" in error.value.cause

    def test_full_valid_construction(self) -> None:
        config = ProjectManagementConfig(
            tool=ProjectManagementTool.GITHUB_PROJECTS,
            site="  https://example.atlassian.net  ",
            project="  PROJ  ",
        )
        assert config.tool is ProjectManagementTool.GITHUB_PROJECTS
        assert config.site == "https://example.atlassian.net"
        assert config.project == "PROJ"

    @pytest.mark.parametrize("tool", ["github-projects", "jira", "gitlab", "none"])
    def test_every_listed_tool_is_accepted(self, tool: str) -> None:
        assert ProjectManagementConfig.model_validate({"tool": tool}).tool.value == tool

    @pytest.mark.parametrize("site", ["http://example.com", "https://example.com/path"])
    def test_a_http_or_https_site_is_accepted(self, site: str) -> None:
        assert ProjectManagementConfig.model_validate({"tool": "jira", "site": site}).site == site

    def test_none_becomes_the_default(self) -> None:
        config = ProjectManagementConfig.model_validate({"tool": "jira", "site": None, "project": None})
        assert config.site is None
        assert config.project is None

    def test_a_none_tool_is_refused(self) -> None:
        with pytest.raises(SEProjectManagementConfigInvalidTool):
            ProjectManagementConfig.model_validate({"tool": None})

    @pytest.mark.parametrize(
        ("values", "exception"),
        [
            ({"tool": "svn"}, SEProjectManagementConfigInvalidTool),
            ({"tool": True}, SEProjectManagementConfigInvalidTool),
            ({"tool": 1}, SEProjectManagementConfigInvalidTool),
            ({"tool": "jira", "site": "not a url"}, SEProjectManagementConfigInvalidSite),
            ({"tool": "jira", "site": "ftp://example.com"}, SEProjectManagementConfigInvalidSite),
            ({"tool": "jira", "site": "https://"}, SEProjectManagementConfigInvalidSite),
            ({"tool": "jira", "site": "example.com"}, SEProjectManagementConfigInvalidSite),
            ({"tool": "jira", "site": True}, SEProjectManagementConfigInvalidSite),
            ({"tool": "jira", "site": 12}, SEProjectManagementConfigInvalidSite),
            ({"tool": "jira", "project": ""}, SEProjectManagementConfigInvalidProject),
            ({"tool": "jira", "project": "   "}, SEProjectManagementConfigInvalidProject),
            ({"tool": "jira", "project": "two\nlines"}, SEProjectManagementConfigInvalidProject),
            ({"tool": "jira", "project": True}, SEProjectManagementConfigInvalidProject),
            ({"tool": "jira", "project": 7}, SEProjectManagementConfigInvalidProject),
        ],
    )
    def test_rejects_bad_values(self, values: Dict[str, JsonValue], exception: type) -> None:
        with pytest.raises(exception):
            ProjectManagementConfig.model_validate(values)

    def test_a_tool_outside_its_list_names_the_field_and_the_values(self) -> None:
        with pytest.raises(SEProjectManagementConfigInvalidTool) as error:
            ProjectManagementConfig.model_validate({"tool": "svn"})
        assert "project-management.tool" in error.value.cause
        assert "github-projects, jira, gitlab, none" in error.value.action

    def test_a_refused_site_is_never_echoed(self) -> None:
        with pytest.raises(SEProjectManagementConfigInvalidSite) as error:
            ProjectManagementConfig.model_validate({"tool": "jira", "site": "ghp_s3cr3t-value"})
        assert "project-management.site" in error.value.cause
        assert "ghp_s3cr3t-value" not in str(error.value)

    def test_a_token_is_refused_and_never_echoed(self) -> None:
        with pytest.raises(SEHarnessConfigCredential) as error:
            ProjectManagementConfig.model_validate({"tool": "jira", "token": "s3cr3t-value"})
        assert "project-management.token" in error.value.cause
        assert "s3cr3t-value" not in str(error.value)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as error:
            ProjectManagementConfig.model_validate({"tool": "jira", "colour": "red"})
        assert "project-management.colour" in error.value.cause
        assert "tool, site, project" in error.value.action

    def test_round_trip(self) -> None:
        config = ProjectManagementConfig.model_validate(
            {"tool": "gitlab", "site": "https://gitlab.example.com", "project": "group/app"}
        )
        assert ProjectManagementConfig.model_validate(config.model_dump()) == config

    def test_the_fields_are_in_order(self) -> None:
        names: List[str] = list(ProjectManagementConfig.model_fields)
        assert names == ["tool", "site", "project"]
