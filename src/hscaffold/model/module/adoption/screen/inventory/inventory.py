from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.adoption.screen.enums import ScreenOrigin
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.adoption.screen.inventory.exception import (
    SEScreenInventoryDuplicateScreen,
    SEScreenInventoryInvalidMisses,
    SEScreenInventoryInvalidNotCaptured,
    SEScreenInventoryInvalidScreens,
    SEScreenInventoryInvalidVersion,
)
from hscaffold.model.module.adoption.screen.miss.miss import ScreenMiss


class ScreenInventory(BaseModel):
    """The screens found in an existing application, and those not reached.

    Attributes:
        VERSION_MIN (int): The smallest version of the inventory.
        version (int): The version of the inventory.
        screens (List[FoundScreen]): The screens found, one per interface and route.
        misses (List[ScreenMiss]): The screens and states not reached.
        not_captured (List[str]): The names of the interfaces not captured, sorted and unique.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    VERSION_MIN: ClassVar[int] = 1

    version: int = Field(default=1, description="The version of the inventory.")
    screens: List[FoundScreen] = Field(default=[], description="The screens found.")
    misses: List[ScreenMiss] = Field(default=[], description="The screens and states not reached.")
    not_captured: List[str] = Field(default=[], description="The names of the interfaces not captured.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("version", mode="before")
    def validate_version(cls, value: JsonValue) -> int:
        """Check that ``version`` is at least ``VERSION_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The version, ``VERSION_MIN`` for ``None``.

        Raises:
            SEScreenInventoryInvalidVersion: If the value is not an integer of at least the minimum.
        """
        if value is None:
            return cls.VERSION_MIN
        if isinstance(value, bool) or not isinstance(value, int) or value < cls.VERSION_MIN:
            raise SEScreenInventoryInvalidVersion(
                f"Invalid version: {value!r}.", f"Must be an integer of at least {cls.VERSION_MIN}."
            )
        return value

    @field_validator("screens", mode="before")
    def validate_screens(cls, value: JsonValue) -> JsonValue:
        """Keep a list of found screens, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEScreenInventoryInvalidScreens: If the value is not a list of found screens.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (FoundScreen, dict)) for item in value):
            raise SEScreenInventoryInvalidScreens("Invalid screens.", "Must be a list of found screens.")
        return list(value)

    @field_validator("misses", mode="before")
    def validate_misses(cls, value: JsonValue) -> JsonValue:
        """Keep a list of screen misses, and turn ``None`` into an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SEScreenInventoryInvalidMisses: If the value is not a list of screen misses.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, (ScreenMiss, dict)) for item in value):
            raise SEScreenInventoryInvalidMisses("Invalid misses.", "Must be a list of screen misses.")
        return list(value)

    @field_validator("not_captured", mode="before")
    def validate_not_captured(cls, value: JsonValue) -> List[str]:
        """Check that ``not_captured`` is a list of strings, kept sorted and unique.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted names, empty for ``None``.

        Raises:
            SEScreenInventoryInvalidNotCaptured: If the value is not a list of strings.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) for item in value):
            raise SEScreenInventoryInvalidNotCaptured("Invalid not-captured.", "Must be a list of strings.")
        return sorted({str(item) for item in value})

    @model_validator(mode="after")
    def validate_unique_screens(self) -> ScreenInventory:  # noqa: N804
        """Check that no two screens have the same interface and route.

        Returns:
            ScreenInventory: The inventory.

        Raises:
            SEScreenInventoryDuplicateScreen: If two screens share an interface and a route.
        """
        keys = set()
        for screen in self.screens:
            key = (screen.interface, screen.route)
            if key in keys:
                raise SEScreenInventoryDuplicateScreen(
                    f"Two screens have the interface {screen.interface!r} and the route {screen.route!r}.",
                    "Must list each screen once.",
                )
            keys.add(key)
        return self

    def ordered(self) -> ScreenInventory:
        """Return a copy with the screens and the misses in a stable order.

        Returns:
            ScreenInventory: The copy, route screens first, then by interface and route.
        """
        screens = sorted(
            self.screens,
            key=lambda screen: (screen.origin is not ScreenOrigin.ROUTE, screen.interface, screen.route),
        )
        misses = sorted(
            self.misses,
            key=lambda miss: (miss.interface, miss.route, miss.state or "", miss.account or "", miss.cause),
        )
        return self.model_copy(update={"screens": screens, "misses": misses})

    def screen(self, interface: str, route: str) -> Optional[FoundScreen]:
        """Find one screen.

        Args:
            interface (str): The name of the interface.
            route (str): The route of the screen.

        Returns:
            Optional[FoundScreen]: The screen, or ``None`` when there is none.
        """
        return next((item for item in self.screens if (item.interface, item.route) == (interface, route)), None)

    def from_routes(self) -> List[FoundScreen]:
        """Return the screens found from a scanned route.

        Returns:
            List[FoundScreen]: Those screens, in order.
        """
        return [item for item in self.screens if item.origin is ScreenOrigin.ROUTE]

    def from_links(self) -> List[FoundScreen]:
        """Return the screens found by following a link.

        Returns:
            List[FoundScreen]: Those screens, in order.
        """
        return [item for item in self.screens if item.origin is ScreenOrigin.LINK]
