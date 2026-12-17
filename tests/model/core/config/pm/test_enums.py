from __future__ import annotations

# Standard library imports
from enum import StrEnum

# First-party imports
from hscaffold.model.core.config.pm.enums import ProjectManagementTool


class TestEnums:
    def test_project_management_tool_has_its_members_in_order(self) -> None:
        assert [(member.name, member.value) for member in ProjectManagementTool] == [
            ("GITHUB_PROJECTS", "github-projects"),
            ("JIRA", "jira"),
            ("GITLAB", "gitlab"),
            ("LINEAR", "linear"),
            ("NOTION", "notion"),
            ("SHORTCUT", "shortcut"),
            ("TRELLO", "trello"),
            ("NONE", "none"),
        ]

    def test_project_management_tool_is_a_string_enum(self) -> None:
        assert issubclass(ProjectManagementTool, StrEnum)

    def test_project_management_tool_values_are_unique(self) -> None:
        values = [member.value for member in ProjectManagementTool]
        assert len(values) == len(set(values))
