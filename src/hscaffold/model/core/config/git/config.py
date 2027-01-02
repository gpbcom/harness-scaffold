from __future__ import annotations

# Standard library imports
from typing import Callable, ClassVar, Dict, Optional, Tuple
from urllib.parse import urlsplit

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_serializer, model_validator

# First-party imports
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
)
from hscaffold.model.core.config.git.pipeline.config import PipelineConfig
from hscaffold.model.core.config.harness_section import HarnessSection


class GitConfig(HarnessSection):
    """The ``git`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section.
        FORBIDDEN_CHARACTERS (ClassVar[str]): The characters a branch name never holds.
        FORBIDDEN_STARTS (ClassVar[Tuple[str, ...]]): The prefixes a branch name never has.
        FORBIDDEN_ENDS (ClassVar[Tuple[str, ...]]): The suffixes a branch name never has.
        TEST_SHARDS_MIN (ClassVar[int]): The smallest number of test shards.
        host (GitHost): The Git host.
        main_branch (str): The branch that holds the releases.
        development_branch (str): The branch that integrates the work.
        site (Optional[str]): The address of a self-hosted instance of the Git host, if the project has one.
        repository (Optional[str]): The repository on the host, as ``owner/name`` or ``group/subgroup/name``.
        automerge_label (Optional[str]): The label that asks the host to merge a pull request once its checks pass.
        pipeline (Optional[PipelineConfig]): The safeguards of a project with images, an API or front ends.
        rebase_after_merge (bool): Whether the generated pipeline rebases every open pull request onto the
            development branch after a merge.
        test_shards (int): The number of parallel jobs the test step of each language pack runs in.

    Notes:
        - ``site``, ``repository`` and ``automerge_label`` default to None, so a harness.yaml written without them is
          loaded and written back unchanged.
        - ``rebase_after_merge`` defaults to False and is left out of a dump while False, so a harness.yaml written
          without it is written back unchanged.
        - ``test_shards`` defaults to 1, which splits nothing, has no upper bound and is left out of a dump while 1,
          so a harness.yaml written without it is written back unchanged.
    """

    SECTION: ClassVar[str] = "git"
    FORBIDDEN_CHARACTERS: ClassVar[str] = "~^:?*[\\"
    FORBIDDEN_STARTS: ClassVar[Tuple[str, ...]] = ("-", "/")
    FORBIDDEN_ENDS: ClassVar[Tuple[str, ...]] = ("/", ".", ".lock")
    TEST_SHARDS_MIN: ClassVar[int] = 1

    host: GitHost = Field(description="The Git host.")
    main_branch: str = Field(default="main", description="The branch that holds the releases.")
    development_branch: str = Field(default="develop", description="The branch that integrates the work.")
    site: Optional[str] = Field(
        default=None, description="The address of a self-hosted instance of the Git host, such as GitHub Enterprise."
    )
    repository: Optional[str] = Field(
        default=None, description="The repository on the host, as owner/name, or group/subgroup/name on GitLab."
    )
    automerge_label: Optional[str] = Field(
        default=None, description="The label that asks the host to merge a pull request once its checks pass."
    )

    pipeline: Optional[PipelineConfig] = Field(
        default=None, description="The safeguards of a project with images, an API or front ends."
    )
    rebase_after_merge: bool = Field(
        default=False,
        description=(
            "Whether the generated pipeline rebases every open pull request onto the development branch after a merge."
        ),
    )
    test_shards: int = Field(
        default=1, description="The number of parallel jobs the test step of each language pack runs in."
    )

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

    @field_validator("site", mode="before")
    def validate_site(cls, value: JsonValue) -> Optional[str]:
        """Check the address of the host's instance.

        Args:
            value (JsonValue): The raw address, or None.

        Returns:
            Optional[str]: The stripped address without its trailing slashes, or None.

        Raises:
            SEGitConfigInvalidSite: If it is not an http or https address that names a host.
        """
        if value is None:
            return None
        if isinstance(value, str):
            site = value.strip().rstrip("/")
            parts = urlsplit(site)
            if parts.scheme in ("http", "https") and parts.netloc and not any(c.isspace() for c in site):
                return site
        raise SEGitConfigInvalidSite(
            f"Invalid git.site: {value!r}.",
            "Give the address of the host's instance, such as https://gitlab.example.com.",
        )

    @field_validator("repository", mode="before")
    def validate_repository(cls, value: JsonValue) -> Optional[str]:
        """Check the repository on the host.

        Args:
            value (JsonValue): The raw repository, or None.

        Returns:
            Optional[str]: The stripped repository, or None.

        Raises:
            SEGitConfigInvalidRepository: If it is not two or more non-empty segments joined by a slash.
        """
        if value is None:
            return None
        if isinstance(value, str) and GitConfig._is_repository(value.strip()):
            return value.strip()
        raise SEGitConfigInvalidRepository(
            f"Invalid git.repository: {value!r}.",
            "Give the repository as owner/name, or group/subgroup/name on GitLab.",
        )

    @field_validator("automerge_label", mode="before")
    def validate_automerge_label(cls, value: JsonValue) -> Optional[str]:
        """Check the automerge label.

        Args:
            value (JsonValue): The raw label, or None.

        Returns:
            Optional[str]: The stripped label, or None.

        Raises:
            SEGitConfigInvalidAutomergeLabel: If it is empty or holds a comma.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip() and "," not in value:
            return value.strip()
        raise SEGitConfigInvalidAutomergeLabel(
            f"Invalid git.automerge-label: {value!r}.",
            "Give a label name that is not empty and holds no comma, such as automerge.",
        )

    @field_validator("pipeline", mode="before")
    def validate_pipeline(cls, value: JsonValue) -> Optional[PipelineConfig]:
        """Check the pipeline section.

        Args:
            value (JsonValue): A ``PipelineConfig``, a mapping, or None.

        Returns:
            Optional[PipelineConfig]: The pipeline section, or None.

        Raises:
            SEGitConfigInvalidPipeline: If it is neither None, a mapping nor a ``PipelineConfig``.
        """
        if value is None:
            return None
        if isinstance(value, PipelineConfig):
            return value
        if isinstance(value, dict):
            return PipelineConfig.model_validate(value)
        raise SEGitConfigInvalidPipeline(
            f"Invalid git.pipeline: {value!r}.",
            "Give a mapping with the keys images, sign-command, scan-command, api-documents, front-ends, "
            "stack-files and playwright-command.",
        )

    @field_validator("rebase_after_merge", mode="before")
    def validate_rebase_after_merge(cls, value: JsonValue) -> bool:
        """Check the switch that rebases open pull requests after a merge.

        Args:
            value (JsonValue): A boolean, or None.

        Returns:
            bool: The switch, False when the value is None.

        Raises:
            SEGitConfigInvalidRebaseAfterMerge: If it is neither None nor a boolean.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SEGitConfigInvalidRebaseAfterMerge(
            f"Invalid git.rebase-after-merge: {value!r}.",
            "Give true or false.",
        )

    @field_validator("test_shards", mode="before")
    def validate_test_shards(cls, value: JsonValue) -> int:
        """Check the number of jobs the test step is split into.

        Args:
            value (JsonValue): A whole number, or None.

        Returns:
            int: The number of shards, 1 when the value is None.

        Raises:
            SEGitConfigInvalidTestShards: If it is neither None nor a whole number of at least ``TEST_SHARDS_MIN``.
        """
        if value is None:
            return 1
        if isinstance(value, int) and not isinstance(value, bool) and value >= GitConfig.TEST_SHARDS_MIN:
            return value
        raise SEGitConfigInvalidTestShards(
            f"Invalid git.test-shards: {value!r}.",
            "Give a whole number of at least 1.",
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

    @model_serializer(mode="wrap")
    def serialize_without_absent_pipeline(
        self, handler: Callable[[GitConfig], Dict[str, JsonValue]]
    ) -> Dict[str, JsonValue]:
        """Leave out of a dump an absent pipeline, a rebase switch that is False and a single test shard.

        Args:
            handler (Callable[[GitConfig], Dict[str, JsonValue]]): Pydantic's own dump step.

        Returns:
            Dict[str, JsonValue]: The dump, with no pipeline key when there is no pipeline, no rebase-after-merge
            key when it is False and no test-shards key when it is 1.
        """
        data: Dict[str, JsonValue] = handler(self)
        if self.pipeline is None:
            data.pop("pipeline", None)
        if not self.rebase_after_merge:
            data.pop("rebase-after-merge", None)
            data.pop("rebase_after_merge", None)
        if self.test_shards == 1:
            data.pop("test-shards", None)
            data.pop("test_shards", None)
        return data

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _is_repository(name: str) -> bool:
        """Tell whether a stripped string is a repository path on a host.

        Args:
            name (str): The stripped string.

        Returns:
            bool: ``True`` when it is two or more segments joined by ``/``, none empty or ``..``, with no whitespace
            and no ``.git`` ending.
        """
        segments = name.split("/")
        if len(segments) < 2 or name.endswith(".git") or any(c.isspace() for c in name):
            return False
        return all(segment and segment != ".." for segment in segments)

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
