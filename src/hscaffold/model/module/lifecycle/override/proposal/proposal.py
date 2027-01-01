from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.lifecycle.override.enums import OverrideLevel
from hscaffold.model.module.lifecycle.override.figure.figure import ProposalFigures
from hscaffold.model.module.lifecycle.override.proposal.exception import (
    SEOverrideProposalInvalidBase,
    SEOverrideProposalInvalidBranch,
    SEOverrideProposalInvalidDifference,
    SEOverrideProposalInvalidFigures,
    SEOverrideProposalInvalidHash,
    SEOverrideProposalInvalidIssueUrl,
    SEOverrideProposalInvalidLevel,
    SEOverrideProposalInvalidRepository,
    SEOverrideProposalInvalidSource,
    SEOverrideProposalInvalidTarget,
    SEOverrideProposalInvalidText,
    SEOverrideProposalLevelMismatch,
)


class OverrideProposal(BaseModel):
    """One override proposed to the project, the company or the engine.

    Attributes:
        HASH_PATTERN (ClassVar[str]): The regular expression of a hash.
        BRANCH_PREFIX (ClassVar[str]): What every branch starts with.
        PATH_PATTERN (ClassVar[str]): The regular expression of a relative POSIX path, with no ``..`` segment,
            leading ``/`` or ``~``, drive or backslash.
        URL_PATTERN (ClassVar[str]): The regular expression of an https address.
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        level (OverrideLevel): The target level.
        source (str): The override's path below its overrides folder.
        target (str): The path at the target level, relative to the target repository root.
        hash (str): The hash of the content.
        text (str): The override's content.
        repository (str): The target repository as shown.
        base (Optional[str]): The target's development branch, None for the engine.
        branch (Optional[str]): The branch of the proposal, None for the engine.
        difference (str): The unified difference with what is at the target.
        figures (ProposalFigures): The measures of the tickets.
        issue_url (Optional[str]): The https address of the issue, set only for the engine.
    """

    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    BRANCH_PREFIX: ClassVar[str] = "feature/"
    PATH_PATTERN: ClassVar[str] = r"(?![/~]|[A-Za-z]:)(?!(?:.*/)?\.\.(?:/|$))[^\\\x00\r\n]+"
    URL_PATTERN: ClassVar[str] = r"https://[^\s/]+(?:/\S*)?"

    model_config = ConfigDict(extra="forbid", frozen=True)

    level: OverrideLevel = Field(description="The target level.")
    source: str = Field(description="The override's path below its overrides folder.")
    target: str = Field(description="The path relative to the target repository root.")
    hash: str = Field(description="The hash of the content.")
    text: str = Field(description="The override's content.")
    repository: str = Field(description="The target repository as shown.")
    base: Optional[str] = Field(default=None, description="The target's development branch, None for the engine.")
    branch: Optional[str] = Field(default=None, description="The branch of the proposal, None for the engine.")
    difference: str = Field(default="", description="The unified difference with what is at the target.")
    figures: ProposalFigures = Field(default=ProposalFigures(), description="The measures of the tickets.")
    issue_url: Optional[str] = Field(default=None, description="The https address of the issue, only for the engine.")

    @field_validator("level", mode="before")
    def validate_level(cls, value: Optional[JsonValue]) -> OverrideLevel:
        """Check that ``level`` is a known one.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            OverrideLevel: The level.

        Raises:
            SEOverrideProposalInvalidLevel: If the value names no level.
        """
        if not isinstance(value, str) or value not in [level.value for level in OverrideLevel]:
            raise SEOverrideProposalInvalidLevel(
                f"Invalid level: {value!r}.",
                f"Must be one of {', '.join(level.value for level in OverrideLevel)}.",
            )
        return OverrideLevel(value)

    @field_validator("source", mode="before")
    def validate_source(cls, value: Optional[JsonValue]) -> str:
        """Check that ``source`` is a relative path.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEOverrideProposalInvalidSource: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip() or not re.fullmatch(cls.PATH_PATTERN, value.strip()):
            raise SEOverrideProposalInvalidSource(f"Invalid source: {value!r}.", "Must be a relative POSIX path.")
        return value.strip()

    @field_validator("target", mode="before")
    def validate_target(cls, value: Optional[JsonValue]) -> str:
        """Check that ``target`` is a relative path without ``..``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEOverrideProposalInvalidTarget: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip() or not re.fullmatch(cls.PATH_PATTERN, value.strip()):
            raise SEOverrideProposalInvalidTarget(
                f"Invalid target: {value!r}.", "Must be a relative POSIX path without ..."
            )
        return value.strip()

    @field_validator("hash", mode="before")
    def validate_hash(cls, value: Optional[JsonValue]) -> str:
        """Check that ``hash`` is a SHA-256 hash with its prefix.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            str: The stripped hash.

        Raises:
            SEOverrideProposalInvalidHash: If the value is not valid.
        """
        if not isinstance(value, str) or not re.fullmatch(cls.HASH_PATTERN, value.strip()):
            raise SEOverrideProposalInvalidHash(
                f"Invalid hash: {value!r}.", "Must be sha256: followed by 64 lower-case hexadecimal digits."
            )
        return value.strip()

    @field_validator("text", mode="before")
    def validate_text(cls, value: Optional[JsonValue]) -> str:
        """Check that ``text`` is a string that is not blank, and keep it as it is.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            str: The content, unchanged so that it still matches its hash.

        Raises:
            SEOverrideProposalInvalidText: If the value is no string or is blank.

        Notes:
            The content is never quoted in the message.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEOverrideProposalInvalidText("Invalid text.", "Must be a string that is not blank.")
        return value

    @field_validator("repository", mode="before")
    def validate_repository(cls, value: Optional[JsonValue]) -> str:
        """Check that ``repository`` is a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEOverrideProposalInvalidRepository: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEOverrideProposalInvalidRepository(f"Invalid repository: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("base", mode="before")
    def validate_base(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``base`` is None or a non-empty string.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped text, or None.

        Raises:
            SEOverrideProposalInvalidBase: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEOverrideProposalInvalidBase(f"Invalid base: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("branch", mode="before")
    def validate_branch(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``branch`` is None or a branch below the prefix.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped text, or None.

        Raises:
            SEOverrideProposalInvalidBranch: If the value is not valid.
        """
        if value is None:
            return None
        if (
            not isinstance(value, str)
            or not value.strip()
            or not value.strip().removeprefix(cls.BRANCH_PREFIX)
            or not value.strip().startswith(cls.BRANCH_PREFIX)
        ):
            raise SEOverrideProposalInvalidBranch(
                f"Invalid branch: {value!r}.", "Must be a branch that starts with feature/."
            )
        return value.strip()

    @field_validator("difference", mode="before")
    def validate_difference(cls, value: Optional[JsonValue]) -> str:
        """Check that ``difference`` is a string, and keep it as it is.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            str: The difference, empty for ``None``.

        Raises:
            SEOverrideProposalInvalidDifference: If the value is no string.
        """
        if value is None:
            return ""
        if not isinstance(value, str):
            raise SEOverrideProposalInvalidDifference("Invalid difference.", "Must be a string.")
        return value

    @field_validator("figures", mode="before")
    def validate_figures(
        cls, value: Union[Optional[JsonValue], ProposalFigures]
    ) -> Union[Dict[str, JsonValue], ProposalFigures]:
        """Check that ``figures`` is the figures of a proposal or their mapping.

        Args:
            value (Union[Optional[JsonValue], ProposalFigures]): The raw input.

        Returns:
            Union[Dict[str, JsonValue], ProposalFigures]: The figures or their mapping, empty ones for ``None``.

        Raises:
            SEOverrideProposalInvalidFigures: If the value is neither.
        """
        if value is None:
            return ProposalFigures()
        if not isinstance(value, (dict, ProposalFigures)):
            raise SEOverrideProposalInvalidFigures(f"Invalid figures: {value!r}.", "Must be a mapping of figures.")
        return value

    @field_validator("issue_url", mode="before")
    def validate_issue_url(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that ``issue_url`` is None or an https address.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            Optional[str]: The stripped text, or None.

        Raises:
            SEOverrideProposalInvalidIssueUrl: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip() or not re.fullmatch(cls.URL_PATTERN, value.strip()):
            raise SEOverrideProposalInvalidIssueUrl(f"Invalid issue_url: {value!r}.", "Must be an https address.")
        return value.strip()

    @model_validator(mode="after")
    def validate_fields_of_level(self) -> OverrideProposal:  # noqa: N804
        """Check that the base, branch and issue address fit the level.

        Returns:
            OverrideProposal: This proposal.

        Raises:
            SEOverrideProposalLevelMismatch: If the engine level lacks an issue address or holds a base or branch,
                or another level lacks a base or branch or holds an issue address.
        """
        match self.level:
            case OverrideLevel.ENGINE:
                fits = self.issue_url is not None and self.base is None and self.branch is None
                action = "Give an issue address and no base or branch."
            case OverrideLevel.PROJECT | OverrideLevel.COMPANY:
                fits = self.issue_url is None and self.base is not None and self.branch is not None
                action = "Give a base and a branch and no issue address."
        if not fits:
            raise SEOverrideProposalLevelMismatch(f"The fields do not fit the level {self.level.value}.", action)
        return self
