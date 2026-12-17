from __future__ import annotations

# Standard library imports
from enum import StrEnum, unique


@unique
class ProjectManagementTool(StrEnum):
    """The project management tools harness.yaml can name.

    Attributes:
        GITHUB_PROJECTS: GitHub Projects.
        JIRA: Jira.
        GITLAB: GitLab.
        LINEAR: Linear.
        NOTION: Notion.
        SHORTCUT: Shortcut.
        TRELLO: Trello.
        NONE: No project management tool.
    """

    GITHUB_PROJECTS = "github-projects"
    JIRA = "jira"
    GITLAB = "gitlab"
    LINEAR = "linear"
    NOTION = "notion"
    SHORTCUT = "shortcut"
    TRELLO = "trello"
    NONE = "none"
