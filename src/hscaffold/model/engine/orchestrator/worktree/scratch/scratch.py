from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.worktree.scratch.enums import ScratchKind
from hscaffold.model.engine.orchestrator.worktree.scratch.exception import (
    SEScratchAreaBaseTreeMismatch,
    SEScratchAreaInvalidBaseTree,
    SEScratchAreaInvalidKind,
    SEScratchAreaInvalidRoot,
    SEScratchAreaInvalidWorkdir,
    SEScratchAreaWorkdirOutsideRoot,
)


class ScratchArea(BaseModel):
    """The one throwaway area of a read-only agent call.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads and writes kebab-case keys.
        OBJECT_ID_PATTERN (ClassVar[str]): The pattern of a lower-cased Git object id, of 40 or 64 characters.
        kind (ScratchKind): The kind of area.
        root (Path): The throwaway worktree, the empty folder, or the project folder in place.
        workdir (Path): The folder the agent works in, the root or a folder below it.
        base_tree (Optional[str]): The Git tree the worktree was made with.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    OBJECT_ID_PATTERN: ClassVar[str] = r"[0-9a-f]{40}|[0-9a-f]{64}"

    kind: ScratchKind = Field(description="The kind of area.")
    root: Path = Field(description="The throwaway worktree, the empty folder, or the project folder in place.")
    workdir: Path = Field(description="The folder the agent works in, the root or a folder below it.")
    base_tree: Optional[str] = Field(default=None, description="The Git tree the worktree was made with.")

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: Union[ScratchKind, JsonValue]) -> ScratchKind:
        """Check that the kind is a scratch kind.

        Args:
            value (Union[ScratchKind, JsonValue]): The raw kind, a ScratchKind or its value.

        Returns:
            ScratchKind: The kind.

        Raises:
            SEScratchAreaInvalidKind: If the value is not a scratch kind.
        """
        if isinstance(value, str) and value.strip() in [kind.value for kind in ScratchKind]:
            return ScratchKind(value.strip())
        raise SEScratchAreaInvalidKind(
            f"Invalid kind: {value!r}.",
            "Must be empty, in-place or worktree.",
        )

    @field_validator("root", mode="before")
    def validate_root(cls, value: Union[Path, JsonValue]) -> str:
        """Check that the root is absolute.

        Args:
            value (Union[Path, JsonValue]): The raw root, a string or a Path.

        Returns:
            str: The absolute path, which Pydantic turns into a Path in both modes.

        Raises:
            SEScratchAreaInvalidRoot: If the value is not an absolute path.
        """
        if isinstance(value, (str, Path)) and str(value).strip():
            path = Path(str(value).strip())
            if path.is_absolute():
                return str(path)
        raise SEScratchAreaInvalidRoot(
            f"Invalid root: {value!r}.",
            "Must be an absolute path.",
        )

    @field_validator("workdir", mode="before")
    def validate_workdir(cls, value: Union[Path, JsonValue]) -> str:
        """Check that the working folder is absolute.

        Args:
            value (Union[Path, JsonValue]): The raw working folder, a string or a Path.

        Returns:
            str: The absolute path, which Pydantic turns into a Path in both modes.

        Raises:
            SEScratchAreaInvalidWorkdir: If the value is not an absolute path.
        """
        if isinstance(value, (str, Path)) and str(value).strip():
            path = Path(str(value).strip())
            if path.is_absolute():
                return str(path)
        raise SEScratchAreaInvalidWorkdir(
            f"Invalid workdir: {value!r}.",
            "Must be an absolute path.",
        )

    @field_validator("base_tree", mode="before")
    def validate_base_tree(cls, value: Optional[JsonValue]) -> Optional[str]:
        """Check that the base tree, when set, is a Git object id.

        Args:
            value (Optional[JsonValue]): The raw tree.

        Returns:
            Optional[str]: The lower-cased object id, or None.

        Raises:
            SEScratchAreaInvalidBaseTree: If the value is neither None nor a Git object id.
        """
        if value is None:
            return None
        if isinstance(value, str) and re.fullmatch(cls.OBJECT_ID_PATTERN, value.strip().lower()):
            return value.strip().lower()
        raise SEScratchAreaInvalidBaseTree(
            f"Invalid base-tree: {value!r}.",
            "Must be a Git object id of 40 or 64 hexadecimal characters.",
        )

    @model_validator(mode="after")
    def validate_area(self) -> ScratchArea:  # noqa: N804
        """Check the working folder against the root and the base tree against the kind.

        Returns:
            ScratchArea: The area itself.

        Raises:
            SEScratchAreaWorkdirOutsideRoot: If the working folder is neither the root nor below it.
            SEScratchAreaBaseTreeMismatch: If a base tree is set for another kind than a worktree, or missing for one.
        """
        if not self.workdir.is_relative_to(self.root):
            raise SEScratchAreaWorkdirOutsideRoot(
                f"Invalid workdir: {str(self.workdir)!r} is outside the root {str(self.root)!r}.",
                "Must be the root or a folder below it.",
            )
        if (self.base_tree is None) == (self.kind is ScratchKind.WORKTREE):
            raise SEScratchAreaBaseTreeMismatch(
                f"Invalid base-tree: {self.base_tree!r} for the kind {self.kind.value}.",
                "Must be set for a worktree area only.",
            )
        return self
