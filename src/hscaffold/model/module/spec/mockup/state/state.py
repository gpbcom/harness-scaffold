from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.spec.mockup.state.exception import (
    SEScreenStateInvalidDevices,
    SEScreenStateInvalidEntities,
    SEScreenStateInvalidImages,
    SEScreenStateInvalidLine,
    SEScreenStateInvalidLinks,
    SEScreenStateInvalidOwner,
    SEScreenStateInvalidPage,
    SEScreenStateInvalidPersonas,
    SEScreenStateInvalidScreen,
    SEScreenStateInvalidState,
)


class ScreenState(BaseModel):
    """One row of the States section of a screen page.

    Attributes:
        LINE_MIN (ClassVar[int]): The smallest line number.
        SCREEN_PATTERN (ClassVar[str]): The pattern of a screen ID.
        OWNER_PATTERN (ClassVar[str]): The pattern of an owner capability folder.
        WORD_PATTERN (ClassVar[str]): The pattern of a state name or a device.
        PERSONA_PATTERN (ClassVar[str]): The pattern of a persona ID.
        ENTITY_PATTERN (ClassVar[str]): The pattern of an entity ID.
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter.
        GENERATED (ClassVar[str]): The value of ``images`` when the images are generated.
        NONE_PREFIX (ClassVar[str]): The start of the value of ``images`` when there are none.
        screen (str): The screen ID, such as ``S-F6-01``.
        owner (str): The owner capability folder, such as ``f06``.
        state (str): The name of the state.
        personas (List[str]): The personas that see the state, at least one.
        entities (List[str]): The entities the state shows.
        links (List[str]): The relative paths of the pages the state links to.
        devices (List[str]): The devices the state is drawn for, at least one.
        images (str): ``generated``, or ``none: <reason>``.
        page (str): The relative path of the screen page.
        line (int): The line of the row in the page.
    """

    LINE_MIN: ClassVar[int] = 1
    SCREEN_PATTERN: ClassVar[str] = r"^S-F[1-9][0-9]*-[0-9]{2,}$"
    OWNER_PATTERN: ClassVar[str] = r"^f[0-9]+$"
    WORD_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"
    PERSONA_PATTERN: ClassVar[str] = r"^U[0-9]+$"
    ENTITY_PATTERN: ClassVar[str] = r"^E-F[1-9][0-9]*-[0-9]{2,}$"
    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"
    GENERATED: ClassVar[str] = "generated"
    NONE_PREFIX: ClassVar[str] = "none"

    model_config = ConfigDict(extra="forbid", frozen=True)

    screen: str = Field(description="The screen ID.")
    owner: str = Field(description="The owner capability folder.")
    state: str = Field(description="The name of the state.")
    personas: List[str] = Field(description="The personas that see the state.")
    entities: List[str] = Field(default_factory=list, description="The entities the state shows.")
    links: List[str] = Field(default_factory=list, description="The relative paths of the pages it links to.")
    devices: List[str] = Field(description="The devices the state is drawn for.")
    images: str = Field(default="generated", description="Either generated, or none with its reason.")
    page: str = Field(description="The relative path of the screen page.")
    line: int = Field(description="The line of the row in the page.")

    ############################
    # Internal Helpers Methods #
    ############################

    def _matching(self, value: JsonValue, pattern: str) -> Optional[str]:
        """Strip a string and refuse one that does not match a pattern.

        Args:
            value (JsonValue): The raw input.
            pattern (str): The pattern the stripped string must match.

        Returns:
            Optional[str]: The stripped string, or ``None`` when it is no string or does not match.
        """
        if not isinstance(value, str):
            return None
        text = value.strip()
        return text if re.match(pattern, text) else None

    def _matching_all(self, value: JsonValue, pattern: str, minimum: int) -> Optional[List[str]]:
        """Strip every string of a list and refuse a list with one that does not match a pattern.

        Args:
            value (JsonValue): The raw input.
            pattern (str): The pattern every stripped string must match.
            minimum (int): The fewest strings the list may hold.

        Returns:
            Optional[List[str]]: The stripped strings, or ``None`` when the list is refused.
        """
        if not isinstance(value, list) or len(value) < minimum:
            return None
        items = [ScreenState._matching(self, item, pattern) for item in value]
        if any(item is None for item in items):
            return None
        return [item for item in items if item is not None]

    def _relative(self, value: JsonValue, suffix: str) -> Optional[str]:
        """Strip a relative path and refuse one that is absolute, has a backslash or a ``..`` segment.

        Args:
            value (JsonValue): The raw input.
            suffix (str): The end the path must have, empty for any.

        Returns:
            Optional[str]: The stripped path, or ``None`` when it is refused.
        """
        if not isinstance(value, str):
            return None
        text = value.strip()
        if not text or not text.endswith(suffix) or text.startswith("/") or "\\" in text:
            return None
        if re.match(self.DRIVE_PATTERN, text) or ".." in text.split("/"):
            return None
        return text

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("screen", mode="before")
    def validate_screen(cls, value: JsonValue) -> str:
        """Check that ``screen`` is a screen ID and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped screen ID.

        Raises:
            SEScreenStateInvalidScreen: If the value is no string or does not match ``SCREEN_PATTERN``.
        """
        text = cls._matching(cls, value, cls.SCREEN_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEScreenStateInvalidScreen(f"Invalid screen: {value!r}.", "Must be a screen ID such as S-F6-01.")
        return text

    @field_validator("owner", mode="before")
    def validate_owner(cls, value: JsonValue) -> str:
        """Check that ``owner`` is a capability folder and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped owner.

        Raises:
            SEScreenStateInvalidOwner: If the value is no string or does not match ``OWNER_PATTERN``.
        """
        text = cls._matching(cls, value, cls.OWNER_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEScreenStateInvalidOwner(
                f"Invalid owner: {value!r}.", "Must be a lower-case f followed by digits, such as f06."
            )
        return text

    @field_validator("state", mode="before")
    def validate_state(cls, value: JsonValue) -> str:
        """Check that ``state`` is a word and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped state.

        Raises:
            SEScreenStateInvalidState: If the value is no string or does not match ``WORD_PATTERN``.
        """
        text = cls._matching(cls, value, cls.WORD_PATTERN)  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEScreenStateInvalidState(f"Invalid state: {value!r}.", "Must be letters, digits and dashes only.")
        return text

    @field_validator("personas", mode="before")
    def validate_personas(cls, value: JsonValue) -> List[str]:
        """Check that ``personas`` holds at least one persona ID.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped persona IDs.

        Raises:
            SEScreenStateInvalidPersonas: If the value is no list, is empty or holds a bad ID.
        """
        items = cls._matching_all(cls, value, cls.PERSONA_PATTERN, 1)  # type: ignore[call-arg,arg-type]
        if items is None:
            raise SEScreenStateInvalidPersonas(
                f"Invalid personas: {value!r}.", "Must be a list of at least one persona ID such as U1."
            )
        return items

    @field_validator("entities", mode="before")
    def validate_entities(cls, value: JsonValue) -> List[str]:
        """Check that ``entities`` holds entity IDs.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped entity IDs, empty when the value is ``None``.

        Raises:
            SEScreenStateInvalidEntities: If the value is no list or holds a bad ID.
        """
        if value is None:
            return []
        items = cls._matching_all(cls, value, cls.ENTITY_PATTERN, 0)  # type: ignore[call-arg,arg-type]
        if items is None:
            raise SEScreenStateInvalidEntities(
                f"Invalid entities: {value!r}.", "Must be a list of entity IDs such as E-F6-01."
            )
        return items

    @field_validator("links", mode="before")
    def validate_links(cls, value: JsonValue) -> List[str]:
        """Check that ``links`` holds relative paths.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped paths, empty when the value is ``None``.

        Raises:
            SEScreenStateInvalidLinks: If the value is no list or holds a path that is not relative.
        """
        if value is None:
            return []
        if isinstance(value, list):
            items = [cls._relative(cls, item, "") for item in value]  # type: ignore[call-arg,arg-type]
            if all(item is not None for item in items):
                return [item for item in items if item is not None]
        raise SEScreenStateInvalidLinks(
            f"Invalid links: {value!r}.",
            "Must be a list of relative paths with slashes, with no leading slash, drive or .. segment.",
        )

    @field_validator("devices", mode="before")
    def validate_devices(cls, value: JsonValue) -> List[str]:
        """Check that ``devices`` holds at least one device name.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped device names.

        Raises:
            SEScreenStateInvalidDevices: If the value is no list, is empty or holds a bad name.
        """
        items = cls._matching_all(cls, value, cls.WORD_PATTERN, 1)  # type: ignore[call-arg,arg-type]
        if items is None:
            raise SEScreenStateInvalidDevices(
                f"Invalid devices: {value!r}.", "Must be a list of at least one name of letters, digits and dashes."
            )
        return items

    @field_validator("images", mode="before")
    def validate_images(cls, value: JsonValue) -> str:
        """Check that ``images`` is ``generated`` or ``none:`` with a reason, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped value, ``generated`` when the value is ``None``.

        Raises:
            SEScreenStateInvalidImages: If the value is no string, or neither of the two forms.
        """
        if value is None:
            return cls.GENERATED
        if isinstance(value, str):
            text = value.strip()
            reason = text.split(":", 1)[1].strip() if text.startswith(cls.NONE_PREFIX + ":") else ""
            if text == cls.GENERATED or reason:
                return text
        raise SEScreenStateInvalidImages(
            f"Invalid images: {value!r}.", "Must be generated, or none: followed by a reason."
        )

    @field_validator("page", mode="before")
    def validate_page(cls, value: JsonValue) -> str:
        """Check that ``page`` is a relative path of a Markdown file and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEScreenStateInvalidPage: If the value is not a relative path ending with ``.md``.
        """
        text = cls._relative(cls, value, ".md")  # type: ignore[call-arg,arg-type]
        if text is None:
            raise SEScreenStateInvalidPage(
                f"Invalid page: {value!r}.",
                "Must be a relative path ending with .md, with slashes, no leading slash, drive or .. segment.",
            )
        return text

    @field_validator("line", mode="before")
    def validate_line(cls, value: JsonValue) -> int:
        """Check that ``line`` is an integer of at least ``LINE_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The line.

        Raises:
            SEScreenStateInvalidLine: If the value is no integer, is a bool or is too small.
        """
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.LINE_MIN:
            raise SEScreenStateInvalidLine(
                f"Invalid line: {value!r}.", f"Must be an integer of at least {cls.LINE_MIN}."
            )
        return value

    @property
    def stem(self) -> str:
        """The file name of the page, without its extension.

        Returns:
            str: The last segment of ``page`` without ``.md``.
        """
        return self.page.rsplit("/", 1)[-1][: -len(".md")]

    @property
    def has_images(self) -> bool:
        """Whether the state has images.

        Returns:
            bool: ``False`` when ``images`` starts with ``none``.
        """
        return not self.images.startswith(self.NONE_PREFIX)
