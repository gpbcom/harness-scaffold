from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.models.config.git.enums import GitHost
from hscaffold.models.config.git.exceptions import (
    SEGitConfigInvalidDevelopmentBranch,
    SEGitConfigInvalidHost,
    SEGitConfigInvalidMainBranch,
    SEGitConfigSameBranches,
)
from hscaffold.models.config.harness_section import HarnessSection


class GitConfig(HarnessSection):
    """The ``git`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section.
        FORBIDDEN_CHARACTERS (ClassVar[str]): The characters a branch name never holds.
        FORBIDDEN_STARTS (ClassVar[Tuple[str, ...]]): The prefixes a branch name never has.
        FORBIDDEN_ENDS (ClassVar[Tuple[str, ...]]): The suffixes a branch name never has.
        host (GitHost): The Git host.
        main_branch (str): The branch that holds the releases.
        development_branch (str): The branch that integrates the work.
    """

    SECTION: ClassVar[str] = "git"
    FORBIDDEN_CHARACTERS: ClassVar[str] = "~^:?*[\\"
    FORBIDDEN_STARTS: ClassVar[Tuple[str, ...]] = ("-", "/")
    FORBIDDEN_ENDS: ClassVar[Tuple[str, ...]] = ("/", ".", ".lock")

    host: GitHost = Field(description="The Git host.")
    main_branch: str = Field(default="main", description="The branch that holds the releases.")
    development_branch: str = Field(default="develop", description="The branch that integrates the work.")

    @field_validator("host", mode="before")
    def validate_host(cls, value: JsonValue) -> GitHost:
        """Check the host.

        Args:
            value (JsonValue): A ``GitHost`` or its exact value.

        Returns:
            GitHost: The host.

        Raises:
            SEGitConfigInvalidHost: If the value is not a host.
        """
        if isinstance(value, GitHost):
            return value
        if isinstance(value, str) and value in {host.value for host in GitHost}:
            return GitHost(value)
        raise SEGitConfigInvalidHost(
            f"Invalid git.host: {value!r}.",
            f"Use one of: {', '.join(host.value for host in GitHost)}.",
        )

    @field_validator("main_branch", mode="before")
    def validate_main_branch(cls, value: JsonValue) -> str:
        """Check the main branch.

        Args:
            value (JsonValue): The raw branch name.

        Returns:
            str: The stripped branch name, or the default.

        Raises:
            SEGitConfigInvalidMainBranch: If it is not a valid branch name.
        """
        if value is None:
            return "main"
        if isinstance(value, str) and GitConfig._is_branch_name(value.strip()):
            return value.strip()
        raise SEGitConfigInvalidMainBranch(
            f"Invalid git.main-branch: {value!r}.",
            "Give a valid Git branch name, with no space and none of ~ ^ : ? * [ or a backslash.",
        )

    @field_validator("development_branch", mode="before")
    def validate_development_branch(cls, value: JsonValue) -> str:
        """Check the development branch.

        Args:
            value (JsonValue): The raw branch name.

        Returns:
            str: The stripped branch name, or the default.

        Raises:
            SEGitConfigInvalidDevelopmentBranch: If it is not a valid branch name.
        """
        if value is None:
            return "develop"
        if isinstance(value, str) and GitConfig._is_branch_name(value.strip()):
            return value.strip()
        raise SEGitConfigInvalidDevelopmentBranch(
            f"Invalid git.development-branch: {value!r}.",
            "Give a valid Git branch name, with no space and none of ~ ^ : ? * [ or a backslash.",
        )

    @model_validator(mode="after")
    def validate_branches(self) -> GitConfig:  # noqa: N804
        """Check that the two branches differ.

        Returns:
            GitConfig: The model.

        Raises:
            SEGitConfigSameBranches: If both branches are equal.
        """
        if self.main_branch == self.development_branch:
            raise SEGitConfigSameBranches(
                f"Invalid git.development-branch: {self.development_branch!r}.",
                "Give a development branch that differs from git.main-branch.",
            )
        return self

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _is_branch_name(name: str) -> bool:
        """Tell whether a stripped string is a valid branch name.

        Args:
            name (str): The stripped string.

        Returns:
            bool: ``True`` when it is a valid branch name.
        """
        if not name or ".." in name:
            return False
        if any(character.isspace() or character in GitConfig.FORBIDDEN_CHARACTERS for character in name):
            return False
        return not (name.startswith(GitConfig.FORBIDDEN_STARTS) or name.endswith(GitConfig.FORBIDDEN_ENDS))
