from __future__ import annotations

# Standard library imports
import re
import shlex
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.release.artefact.exception import (
    SEReleaseArtefactConfigInvalidCommand,
    SEReleaseArtefactConfigInvalidKind,
    SEReleaseArtefactConfigInvalidName,
    SEReleaseArtefactConfigInvalidPath,
    SEReleaseArtefactConfigInvalidPaths,
    SEReleaseArtefactConfigInvalidText,
    SEReleaseArtefactConfigKindMismatch,
)
from hscaffold.model.core.config.release.enums import ArtefactKind


class ReleaseArtefactConfig(HarnessSection):
    """One item of ``release.artefacts`` of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``release.artefacts``.
        NAME_PATTERN (ClassVar[str]): The pattern of a whole artefact name.
        PATH_PATTERN (ClassVar[str]): The pattern of a whole relative POSIX path that stays inside the project: no
            backslash, no ``..`` part, no leading ``/`` or ``~`` and no drive letter.
        RESERVED_NAMES (ClassVar[Tuple[str, ...]]): The names no artefact may take, since a release definition
            writes them for every artefact and for none.
        SHELL_OPERATORS (ClassVar[Tuple[str, ...]]): The shell operators a command may not hold as an argument.
        name (str): The name of the artefact.
        kind (ArtefactKind): What the artefact is.
        pack (Optional[str]): The id of the language pack that builds a package.
        folder (str): The relative POSIX folder the artefact is built in.
        publish_to (Optional[str]): The index or registry address, ``None`` when it is not published.
        credential_key (Optional[str]): The name of a secret of the host, never the secret itself.
        dockerfile (Optional[str]): The Dockerfile of an image, ``None`` for ``Dockerfile``.
        context (Optional[str]): The build context of an image, ``None`` for ``.``.
        image (Optional[str]): The name of an image.
        registry (Optional[str]): The registry of an image.
        command (Optional[str]): The command line that makes a binary.
        outputs (List[str]): The relative POSIX paths the command of a binary makes.
        paths (List[str]): The relative POSIX files, folders or glob patterns of an archive.

    Notes:
        - **A refusal of the command or of a text setting never quotes it**, since a person may have typed a
          credential in it.
    """

    SECTION: ClassVar[str] = "release.artefacts"
    NAME_PATTERN: ClassVar[str] = r"[A-Za-z0-9][A-Za-z0-9._-]*"
    PATH_PATTERN: ClassVar[str] = r"(?![/~])(?![A-Za-z]:)(?!(?:[^/]*/)*\.\.(?:/|$))[^\\]+"
    RESERVED_NAMES: ClassVar[Tuple[str, ...]] = ("all", "none")
    SHELL_OPERATORS: ClassVar[Tuple[str, ...]] = ("&&", "||", "|", ";", "&", ">", ">>", "<")

    name: str = Field(description="The name of the artefact.")
    kind: ArtefactKind = Field(description="What the artefact is.")
    pack: Optional[str] = Field(default=None, description="The id of the language pack that builds a package.")
    folder: str = Field(default=".", description="The relative POSIX folder the artefact is built in.")
    publish_to: Optional[str] = Field(default=None, description="The index or registry address it is published to.")
    credential_key: Optional[str] = Field(default=None, description="The name of a secret of the host.")
    dockerfile: Optional[str] = Field(default=None, description="The Dockerfile of an image.")
    context: Optional[str] = Field(default=None, description="The build context of an image.")
    image: Optional[str] = Field(default=None, description="The name of an image.")
    registry: Optional[str] = Field(default=None, description="The registry of an image.")
    command: Optional[str] = Field(default=None, description="The command line that makes a binary.")
    outputs: List[str] = Field(default_factory=list, description="The paths the command of a binary makes.")
    paths: List[str] = Field(default_factory=list, description="The files, folders or patterns of an archive.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a string that matches ``NAME_PATTERN`` and is not reserved.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEReleaseArtefactConfigInvalidName: If the value is not a string, is empty, does not match or is one of
                ``RESERVED_NAMES``.
        """
        if isinstance(value, str) and re.fullmatch(cls.NAME_PATTERN, value.strip()):
            if value.strip() not in cls.RESERVED_NAMES:
                return value.strip()
            raise SEReleaseArtefactConfigInvalidName(
                f"Invalid release.artefacts.name: {value!r}.",
                f"Must not be one of the reserved names {', '.join(cls.RESERVED_NAMES)}.",
            )
        raise SEReleaseArtefactConfigInvalidName(
            f"Invalid release.artefacts.name: {value!r}.",
            "Use letters, digits, dots, underscores and hyphens, starting with a letter or a digit.",
        )

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> ArtefactKind:
        """Check that the kind is one of ``ArtefactKind``.

        Args:
            value (JsonValue): The raw kind.

        Returns:
            ArtefactKind: The kind.

        Raises:
            SEReleaseArtefactConfigInvalidKind: If the value is not a kind.
        """
        kinds = [kind.value for kind in ArtefactKind]
        if isinstance(value, str) and value.strip() in kinds:
            return ArtefactKind(value.strip())
        raise SEReleaseArtefactConfigInvalidKind(
            f"Invalid release.artefacts.kind: {value!r}.", f"Must be one of {', '.join(kinds)}."
        )

    @field_validator("pack", "publish_to", "credential_key", "image", "registry", mode="before")
    def validate_text(cls, value: JsonValue, info: ValidationInfo) -> Optional[str]:
        """Check that an optional text setting is a non-empty string.

        Args:
            value (JsonValue): The raw setting, or ``None``.
            info (ValidationInfo): The field being validated.

        Returns:
            Optional[str]: ``None`` for ``None``, else the stripped text.

        Raises:
            SEReleaseArtefactConfigInvalidText: If the value is neither ``None`` nor a non-empty string.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        key = str(info.field_name).replace("_", "-")
        raise SEReleaseArtefactConfigInvalidText(
            f"Invalid release.artefacts.{key}: not a text.", "Give a non-empty string, or leave the key out."
        )

    @field_validator("folder", "dockerfile", "context", mode="before")
    def validate_path(cls, value: JsonValue, info: ValidationInfo) -> Optional[str]:
        """Check that a path setting is a relative POSIX path inside the project.

        Args:
            value (JsonValue): The raw path, or ``None``.
            info (ValidationInfo): The field being validated.

        Returns:
            Optional[str]: The default of the field for ``None``, else the stripped path.

        Raises:
            SEReleaseArtefactConfigInvalidPath: If the value is not a path that matches ``PATH_PATTERN``.
        """
        if value is None:
            return "." if info.field_name == "folder" else None
        if isinstance(value, str) and re.fullmatch(cls.PATH_PATTERN, value.strip()):
            return value.strip()
        raise SEReleaseArtefactConfigInvalidPath(
            f"Invalid release.artefacts.{info.field_name}: {value!r}.",
            "Give a relative path with forward slashes, inside the project.",
        )

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> Optional[str]:
        """Check that the command is one line, with closed quotes and no shell operator.

        Args:
            value (JsonValue): The raw command, or ``None``.

        Returns:
            Optional[str]: ``None`` for ``None``, else the stripped command.

        Raises:
            SEReleaseArtefactConfigInvalidCommand: If the value is not a string, is empty, holds a line break, has
                an unclosed quote or has a shell operator as an argument.
        """
        if value is None:
            return None
        action = "Give one command line, without a line break, an unclosed quote or a shell operator."
        if not isinstance(value, str) or not value.strip():
            raise SEReleaseArtefactConfigInvalidCommand(
                "Invalid release.artefacts.command: not a command line.", action
            )
        stripped = value.strip()
        if "\n" in stripped or "\r" in stripped:
            raise SEReleaseArtefactConfigInvalidCommand("Invalid release.artefacts.command: a line break.", action)
        try:
            tokens = shlex.split(stripped, posix=False)
            shlex.split(stripped, posix=True)
        except ValueError as error:
            raise SEReleaseArtefactConfigInvalidCommand(
                "Invalid release.artefacts.command: an unclosed quote or escape.", action
            ) from error
        if any(token in cls.SHELL_OPERATORS for token in tokens):
            raise SEReleaseArtefactConfigInvalidCommand("Invalid release.artefacts.command: a shell operator.", action)
        return stripped

    @field_validator("outputs", "paths", mode="before")
    def validate_paths(cls, value: JsonValue, info: ValidationInfo) -> List[str]:
        """Check that a list setting holds relative POSIX paths inside the project.

        Args:
            value (JsonValue): The raw list, or ``None``.
            info (ValidationInfo): The field being validated.

        Returns:
            List[str]: The stripped paths, none for ``None``.

        Raises:
            SEReleaseArtefactConfigInvalidPaths: If the value is not a list of paths that match ``PATH_PATTERN``.
        """
        if value is None:
            return []
        action = "Give a list of relative paths with forward slashes, inside the project."
        if not isinstance(value, list):
            raise SEReleaseArtefactConfigInvalidPaths(
                f"Invalid release.artefacts.{info.field_name}: {value!r}.", action
            )
        paths: List[str] = []
        for item in value:
            if not isinstance(item, str) or not re.fullmatch(cls.PATH_PATTERN, item.strip()):
                raise SEReleaseArtefactConfigInvalidPaths(
                    f"Invalid release.artefacts.{info.field_name}: {item!r}.", action
                )
            paths.append(item.strip())
        return paths

    @model_validator(mode="after")
    def validate_kind_settings(self) -> ReleaseArtefactConfig:  # noqa: N804
        """Check that the artefact has the settings its kind needs, and none of another kind.

        Returns:
            ReleaseArtefactConfig: The model.

        Raises:
            SEReleaseArtefactConfigKindMismatch: If a needed setting is missing or one of another kind is set.
        """
        owners: Dict[str, ArtefactKind] = {
            "pack": ArtefactKind.PACKAGE,
            "dockerfile": ArtefactKind.IMAGE,
            "context": ArtefactKind.IMAGE,
            "image": ArtefactKind.IMAGE,
            "registry": ArtefactKind.IMAGE,
            "command": ArtefactKind.BINARY,
            "outputs": ArtefactKind.BINARY,
            "paths": ArtefactKind.ARCHIVE,
        }
        match self.kind:
            case ArtefactKind.PACKAGE:
                needed: Tuple[str, ...] = ("pack",)
            case ArtefactKind.IMAGE:
                needed = ("image",)
            case ArtefactKind.BINARY:
                needed = ("command", "outputs")
            case ArtefactKind.ARCHIVE:
                needed = ("paths",)
        for key in needed:
            if not getattr(self, key):
                raise SEReleaseArtefactConfigKindMismatch(
                    f"Invalid release.artefacts: the {self.kind.value} {self.name!r} has no {key}.",
                    f"Add {key} to the artefact.",
                )
        for key, owner in owners.items():
            if owner is not self.kind and getattr(self, key):
                raise SEReleaseArtefactConfigKindMismatch(
                    f"Invalid release.artefacts: the {self.kind.value} {self.name!r} has {key}.",
                    f"Remove {key}, which only the kind {owner.value} takes.",
                )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def command_arguments(self) -> List[str]:
        """The command line split into its arguments.

        Returns:
            List[str]: The arguments, split in POSIX mode with the quotes removed, none without a command.
        """
        return shlex.split(self.command, posix=True) if self.command else []
