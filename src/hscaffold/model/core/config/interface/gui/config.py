from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional, Set, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.interface.adopt.config import AdoptConfig
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.gui.exception import (
    SEGuiConfigInvalidDefaultLanguage,
    SEGuiConfigInvalidInterfaces,
    SEGuiConfigInvalidStates,
)
from hscaffold.model.core.config.interface.picture.mockup.config import MockupConfig
from hscaffold.model.core.config.interface.picture.screenshot.config import ScreenshotConfig


class GuiConfig(HarnessSection):
    """The ``gui`` section of harness.yaml, which declares the graphical interfaces of the project.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``gui``.
        STATE_PATTERN (ClassVar[str]): The pattern of a state name.
        LANGUAGE_PATTERN (ClassVar[str]): The pattern of a language code, such as ``en`` or ``fr-CA``.
        DEFAULT_STATES (ClassVar[List[str]]): The states a screen is drawn in unless the file lists others.
        interfaces (List[InterfaceConfig]): The graphical interfaces, possibly none, each name once.
        states (List[str]): The states of a screen, at least one, each once.
        default_language (str): The language of the mock-ups, under ``default-language``.
        capture (Optional[CaptureConfig]): The capture settings, absent unless written.
        mockups (Optional[MockupConfig]): The mock-ups folder, absent unless written.
        screenshots (Optional[ScreenshotConfig]): The screenshots folder, absent unless written.
        adopt (Optional[AdoptConfig]): The adoption settings, absent unless written.
        is_declared (bool): Whether at least one interface is declared.
    """

    SECTION: ClassVar[str] = "gui"
    STATE_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"
    LANGUAGE_PATTERN: ClassVar[str] = r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$"
    DEFAULT_STATES: ClassVar[List[str]] = ["normal", "empty", "loading", "error", "read-only", "offline"]

    interfaces: List[InterfaceConfig] = Field(default_factory=list, description="The graphical interfaces.")
    states: List[str] = Field(
        default_factory=lambda: list(GuiConfig.DEFAULT_STATES), description="The states of a screen."
    )
    default_language: str = Field(default="en", description="The language of the mock-ups.")
    capture: Optional[CaptureConfig] = Field(default=None, description="The capture settings, absent unless written.")
    mockups: Optional[MockupConfig] = Field(default=None, description="The mock-ups folder, absent unless written.")
    screenshots: Optional[ScreenshotConfig] = Field(
        default=None, description="The screenshots folder, absent unless written."
    )
    adopt: Optional[AdoptConfig] = Field(default=None, description="The adoption settings, absent unless written.")

    @field_validator("interfaces", mode="before")
    def validate_interfaces(
        cls, value: Union[JsonValue, List[InterfaceConfig]]
    ) -> Union[JsonValue, List[Union[JsonValue, InterfaceConfig]]]:
        """Check that the interfaces are a list with distinct names, and give ``None`` the default.

        Args:
            value (Union[JsonValue, List[InterfaceConfig]]): The raw interfaces.

        Returns:
            Union[JsonValue, List[Union[JsonValue, InterfaceConfig]]]: A new list of the items, or an empty list for
                ``None``.

        Raises:
            SEGuiConfigInvalidInterfaces: If the value is not a list, or two interfaces share a name.
        """
        if value is None:
            return []
        action = "Give a list of interfaces, each a mapping with a name and a kind, and each name once."
        if not isinstance(value, list):
            raise SEGuiConfigInvalidInterfaces(f"Invalid gui.interfaces: {value!r}.", action)
        items: List[Union[JsonValue, InterfaceConfig]] = []
        seen: Set[str] = set()
        for item in value:
            name = item.name if isinstance(item, InterfaceConfig) else None
            if isinstance(item, dict) and isinstance(item.get("name"), str):
                name = str(item["name"]).strip()
            if name is not None and name in seen:
                raise SEGuiConfigInvalidInterfaces(
                    f"Invalid gui.interfaces: the name {name!r} is listed twice.", action
                )
            if name is not None:
                seen.add(name)
            items.append(item)
        return items

    @field_validator("states", mode="before")
    def validate_states(cls, value: JsonValue) -> JsonValue:
        """Check that the states are distinct names, and give ``None`` the default.

        Args:
            value (JsonValue): The raw states.

        Returns:
            JsonValue: A new list of stripped states, or the default for ``None``.

        Raises:
            SEGuiConfigInvalidStates: If the value is not a non-empty list of distinct names.
        """
        if value is None:
            return list(cls.DEFAULT_STATES)
        action = "Give a non-empty list of distinct state names, in letters, digits and hyphens."
        if not isinstance(value, list) or not value:
            raise SEGuiConfigInvalidStates(f"Invalid gui.states: {value!r}.", action)
        states: List[JsonValue] = []
        for item in value:
            if not isinstance(item, str) or re.match(cls.STATE_PATTERN, item.strip()) is None:
                raise SEGuiConfigInvalidStates(f"Invalid gui.states: an item {item!r}.", action)
            states.append(item.strip())
        if len(set(states)) != len(states):
            raise SEGuiConfigInvalidStates("Invalid gui.states: a repeated state.", action)
        return states

    @field_validator("default_language", mode="before")
    def validate_default_language(cls, value: JsonValue) -> JsonValue:
        """Check that the default language is a language code, and give ``None`` the default.

        Args:
            value (JsonValue): The raw language.

        Returns:
            JsonValue: The stripped language, or ``en`` for ``None``.

        Raises:
            SEGuiConfigInvalidDefaultLanguage: If the value is not a language code.
        """
        if value is None:
            return "en"
        if isinstance(value, str) and re.match(cls.LANGUAGE_PATTERN, value.strip()) is not None:
            return value.strip()
        raise SEGuiConfigInvalidDefaultLanguage(
            f"Invalid gui.default-language: {value!r}.",
            "Give a language code, such as en or fr-CA.",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def is_declared(self) -> bool:
        """Tell whether the project declares a graphical interface.

        Returns:
            bool: ``True`` when ``interfaces`` is not empty.
        """
        return bool(self.interfaces)
