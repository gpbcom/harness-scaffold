from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.description.exception import (
    SEPackDescriptionInvalidCommentStyles,
    SEPackDescriptionInvalidExtensions,
    SEPackDescriptionInvalidId,
    SEPackDescriptionInvalidInterfaceVersion,
    SEPackDescriptionInvalidName,
    SEPackDescriptionInvalidToolchains,
)
from hscaffold.model.extension.pack.description.style.exception import SEInvalidExtensionCommentStyleException
from hscaffold.model.extension.pack.description.style.style import ExtensionCommentStyle


class PackDescription(BaseModel):
    """What a language pack is, the files it owns and the interface version it implements.

    Attributes:
        ID_PATTERN (ClassVar[str]): The pattern of a kebab-case id.
        DEFAULT_TOOLCHAINS (ClassVar[List[str]]): The toolchains when none is given.
        id (str): The pack's id, in kebab-case.
        name (str): The display name of the language.
        extensions (List[str]): The file extensions of the language, each starting with a dot.
        interface_version (str): The version of the language pack interface the pack implements.
        toolchains (List[str]): The toolchains the pack supports, in kebab-case.
        comment_styles (List[ExtensionCommentStyle]): The comment style of each file type of the language, dumped as
            extension to style.

    Notes:
        - An extension with no comment style is read as one whose comments start with ``#``.
    """

    ID_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    DEFAULT_TOOLCHAINS: ClassVar[List[str]] = ["default"]

    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(description="The pack's id, in kebab-case.")
    name: str = Field(description="The display name of the language.")
    extensions: List[str] = Field(description="The file extensions of the language, each starting with a dot.")
    interface_version: str = Field(description="The version of the language pack interface the pack implements.")
    toolchains: List[str] = Field(default=["default"], description="The toolchains the pack supports, in kebab-case.")
    comment_styles: List[ExtensionCommentStyle] = Field(
        default=[], description="The comment style of each file type of the language, by extension."
    )

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check that the id is a kebab-case string.

        Args:
            value (JsonValue): The raw id.

        Returns:
            str: The stripped id.

        Raises:
            SEPackDescriptionInvalidId: If the value is not a kebab-case string.
        """
        if not isinstance(value, str) or not re.match(cls.ID_PATTERN, value.strip()):
            raise SEPackDescriptionInvalidId(
                f"Invalid id: {value!r}.",
                "Must be a kebab-case string such as 'my-language'.",
            )
        return value.strip()

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that the name is a non-empty string.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEPackDescriptionInvalidName: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPackDescriptionInvalidName(
                f"Invalid name: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("extensions", mode="before")
    def validate_extensions(cls, value: JsonValue) -> List[str]:
        """Check that the extensions are a non-empty list of distinct dotted strings.

        Args:
            value (JsonValue): The raw extensions.

        Returns:
            List[str]: The stripped extensions.

        Raises:
            SEPackDescriptionInvalidExtensions: If the value is not a non-empty list of distinct extensions.
        """
        if not isinstance(value, (list, tuple)) or not value:
            raise SEPackDescriptionInvalidExtensions(
                f"Invalid extensions: {value!r}.",
                "Must be a non-empty list of extensions.",
            )
        extensions: List[str] = []
        for item in value:
            if not isinstance(item, str) or not item.strip().startswith(".") or len(item.strip()) < 2:
                raise SEPackDescriptionInvalidExtensions(
                    f"Invalid extensions: {value!r}.",
                    "Must hold only strings starting with a dot, such as '.py'.",
                )
            if item.strip() in extensions:
                raise SEPackDescriptionInvalidExtensions(
                    f"Invalid extensions: {value!r}.",
                    "Must hold each extension once.",
                )
            extensions.append(item.strip())
        return extensions

    @field_validator("interface_version", mode="before")
    def validate_interface_version(cls, value: JsonValue) -> str:
        """Check that the interface version is a non-empty string.

        Args:
            value (JsonValue): The raw interface version.

        Returns:
            str: The stripped interface version.

        Raises:
            SEPackDescriptionInvalidInterfaceVersion: If the value is not a non-empty string.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEPackDescriptionInvalidInterfaceVersion(
                f"Invalid interface_version: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("toolchains", mode="before")
    def validate_toolchains(cls, value: JsonValue) -> List[str]:
        """Check that the toolchains are a non-empty list of distinct kebab-case strings.

        Args:
            value (JsonValue): The raw toolchains.

        Returns:
            List[str]: The stripped toolchains, the default ones if none is given.

        Raises:
            SEPackDescriptionInvalidToolchains: If the value is not a non-empty list of distinct toolchains.
        """
        if value is None:
            return list(cls.DEFAULT_TOOLCHAINS)
        if not isinstance(value, (list, tuple)) or not value:
            raise SEPackDescriptionInvalidToolchains(
                f"Invalid toolchains: {value!r}.",
                "Must be a non-empty list of toolchains.",
            )
        toolchains: List[str] = []
        for item in value:
            if not isinstance(item, str) or not re.match(cls.ID_PATTERN, item.strip()):
                raise SEPackDescriptionInvalidToolchains(
                    f"Invalid toolchains: {value!r}.",
                    "Must hold only kebab-case strings.",
                )
            if item.strip() in toolchains:
                raise SEPackDescriptionInvalidToolchains(
                    f"Invalid toolchains: {value!r}.",
                    "Must hold each toolchain once.",
                )
            toolchains.append(item.strip())
        return toolchains

    @field_validator("comment_styles", mode="before")
    def validate_comment_styles(
        cls, value: Union[JsonValue, List[ExtensionCommentStyle]]
    ) -> List[ExtensionCommentStyle]:
        """Read the comment styles from a mapping of extension to style or from a list of entries.

        Args:
            value (Union[JsonValue, List[ExtensionCommentStyle]]): The raw comment styles.

        Returns:
            List[ExtensionCommentStyle]: The styles with stripped extensions, empty if none is given.

        Raises:
            SEPackDescriptionInvalidCommentStyles: If the value is no mapping or list, an extension is no lower-case
                extension or is given twice, or a style is no comment style.
        """
        if value is None:
            return []
        items: List[Union[JsonValue, ExtensionCommentStyle]] = []
        if isinstance(value, dict):
            items.extend({"extension": extension, "style": style} for extension, style in value.items())
        elif isinstance(value, list):
            items.extend(value)
        else:
            raise SEPackDescriptionInvalidCommentStyles(
                f"Invalid comment_styles: {value!r}.",
                "Must be a mapping of extensions to comment styles.",
            )
        try:
            entries = [ExtensionCommentStyle.model_validate(item) for item in items]
        except (SEInvalidExtensionCommentStyleException, ValidationError) as error:
            raise SEPackDescriptionInvalidCommentStyles(
                f"Invalid comment_styles: {value!r}.",
                f"Must hold only extensions with these styles: {', '.join(CommentStyle)}.",
            ) from error
        styles: List[ExtensionCommentStyle] = []
        for entry in entries:
            name = entry.extension.strip()
            if not name.startswith(".") or len(name) < 2 or name != name.lower():
                raise SEPackDescriptionInvalidCommentStyles(
                    f"Invalid comment_styles: {value!r}.",
                    "Must hold only lower-case extensions starting with a dot, such as '.py'.",
                )
            if any(style.extension == name for style in styles):
                raise SEPackDescriptionInvalidCommentStyles(
                    f"Invalid comment_styles: {value!r}.",
                    "Must hold each extension once.",
                )
            styles.append(ExtensionCommentStyle(extension=name, style=entry.style))
        return styles

    @field_serializer("comment_styles")
    def serialize_comment_styles(self, comment_styles: List[ExtensionCommentStyle]) -> Dict[str, CommentStyle]:
        """Write the comment styles back as the mapping of extension to style.

        Args:
            comment_styles (List[ExtensionCommentStyle]): The comment styles of the pack.

        Returns:
            Dict[str, CommentStyle]: The style of each extension, in the list's order.
        """
        return {entry.extension: entry.style for entry in comment_styles}
