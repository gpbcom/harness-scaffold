from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.scope.spec.exception import (
    SEScopeSpecInvalidKinds,
    SEScopeSpecInvalidName,
    SEScopeSpecInvalidRoot,
    SEScopeSpecRepositoryOnlyKind,
)


class ScopeSpec(BaseModel):
    """One scope an AI tool is installed at: its root and the kinds of file it may hold.

    Attributes:
        REPOSITORY_ONLY_KINDS (ClassVar[FrozenSet[FileKind]]): The kinds that belong to one repository and never
            go to the global scope.
        name (AiToolScope): The scope.
        root (str): The root of the scope, with ``/`` on every system.
        kinds (List[FileKind]): The kinds of file the scope may hold.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    REPOSITORY_ONLY_KINDS: ClassVar[FrozenSet[FileKind]] = frozenset(
        {FileKind.RULE, FileKind.HOOK, FileKind.CI, FileKind.SKELETON}
    )

    name: AiToolScope = Field(description="The scope.")
    root: str = Field(description="The root of the scope, with / on every system.")
    kinds: List[FileKind] = Field(description="The kinds of file the scope may hold.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> AiToolScope:
        """Check that the name is an ``AiToolScope`` or its string value.

        Args:
            value (JsonValue): The raw name.

        Returns:
            AiToolScope: The scope.

        Raises:
            SEScopeSpecInvalidName: If the value is not a scope.
        """
        if isinstance(value, AiToolScope):
            return value
        if isinstance(value, str) and value in {scope.value for scope in AiToolScope}:
            return AiToolScope(value)
        raise SEScopeSpecInvalidName(
            f"Invalid name: {value!r}.",
            f"Must be one of {', '.join(scope.value for scope in AiToolScope)}.",
        )

    @field_validator("root", mode="before")
    def validate_root(cls, value: JsonValue) -> str:
        """Check that the root is a non-empty string without a backslash.

        Args:
            value (JsonValue): The raw root.

        Returns:
            str: The stripped root.

        Raises:
            SEScopeSpecInvalidRoot: If the value is not such a string.
        """
        if not isinstance(value, str) or not value.strip() or "\\" in value:
            raise SEScopeSpecInvalidRoot(
                f"Invalid root: {value!r}.",
                "Must be a non-empty string with / separators.",
            )
        return value.strip()

    @field_validator("kinds", mode="before")
    def validate_kinds(cls, value: JsonValue) -> List[FileKind]:
        """Check that the kinds are a non-empty list of distinct ``FileKind`` members or values.

        Args:
            value (JsonValue): The raw kinds.

        Returns:
            List[FileKind]: The kinds.

        Raises:
            SEScopeSpecInvalidKinds: If the value is not such a list.
        """
        valid = {kind.value for kind in FileKind}
        if not isinstance(value, list) or not value:
            raise SEScopeSpecInvalidKinds(
                f"Invalid kinds: {value!r}.",
                "Must be a non-empty list of file kinds.",
            )
        if any(not (isinstance(item, FileKind) or (isinstance(item, str) and item in valid)) for item in value):
            raise SEScopeSpecInvalidKinds(
                f"Invalid kinds: {value!r}.",
                f"Must hold only {', '.join(sorted(valid))}.",
            )
        kinds = [item if isinstance(item, FileKind) else FileKind(str(item)) for item in value]
        if len(set(kinds)) != len(kinds):
            raise SEScopeSpecInvalidKinds(
                f"Invalid kinds: {value!r}.",
                "Must be distinct.",
            )
        return kinds

    @model_validator(mode="after")
    def validate_global_kinds(self) -> ScopeSpec:  # noqa: N804
        """Check that a global scope holds no kind that belongs to one repository.

        Returns:
            ScopeSpec: This scope.

        Raises:
            SEScopeSpecRepositoryOnlyKind: If the scope is global and holds a repository-only kind.
        """
        if self.name is AiToolScope.GLOBAL:
            refused = [kind.value for kind in self.kinds if kind in self.REPOSITORY_ONLY_KINDS]
            if refused:
                raise SEScopeSpecRepositoryOnlyKind(
                    f"Invalid kinds: {', '.join(refused)}.",
                    "A kind that belongs to one repository never goes to the global scope.",
                )
        return self
