from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Optional, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.core.config.interface.exception import (
    SEInterfaceConfigInvalidDesignTokens,
    SEInterfaceConfigInvalidDevices,
    SEInterfaceConfigInvalidEngine,
    SEInterfaceConfigInvalidKind,
    SEInterfaceConfigInvalidName,
    SEInterfaceConfigInvalidScreensOwner,
    SEInterfaceConfigInvalidThemes,
)


class InterfaceConfig(HarnessSection):
    """One graphical interface of the project, which has mock-ups and screenshots.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``gui.interfaces``.
        NAME_PATTERN (ClassVar[str]): The pattern of an interface name and of a theme name.
        OWNER_PATTERN (ClassVar[str]): The pattern of a screens owner, a capability or a phase-zero ticket.
        UNSAFE_PATH (ClassVar[re.Pattern[str]]): Matches an absolute path, a drive letter, a backslash or a ``..``
            segment.
        name (str): The name of the interface.
        kind (InterfaceKind): Whether it is a desktop, mobile or web interface.
        devices (List[DeviceConfig]): The devices its screens are drawn on.
        themes (List[str]): The themes its screens are drawn in.
        design_tokens (Optional[str]): The design tokens file, relative to the repository, under ``design-tokens``.
        screens_owner (Optional[str]): The capability or ticket that owns the screens, under ``screens-owner``.
        engine (Optional[InterfaceEngine]): The engine that shows its screens, absent unless written.

    Notes:
        - **The existence of the design tokens file is not checked**, since a model reads no file.
    """

    SECTION: ClassVar[str] = "gui.interfaces"
    NAME_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"
    OWNER_PATTERN: ClassVar[str] = r"^(F[1-9][0-9]*|T[0-9]{2})$"
    UNSAFE_PATH: ClassVar[re.Pattern[str]] = re.compile(r"^/|^[A-Za-z]:|\\|(^|/)\.\.(/|$)")

    name: str = Field(description="The name of the interface.")
    kind: InterfaceKind = Field(description="Whether it is a desktop, mobile or web interface.")
    devices: List[DeviceConfig] = Field(
        default_factory=lambda: [DeviceConfig.model_validate({"name": name}) for name in DeviceConfig.DEFAULTS_PX],
        description="The devices its screens are drawn on.",
    )
    themes: List[str] = Field(default_factory=lambda: ["light", "dark"], description="The themes of its screens.")
    design_tokens: Optional[str] = Field(
        default=None, description="The design tokens file, relative to the repository."
    )
    screens_owner: Optional[str] = Field(default=None, description="The capability or ticket that owns the screens.")
    engine: Optional[InterfaceEngine] = Field(default=None, description="The engine that shows its screens.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> JsonValue:
        """Check that the name is letters, digits and hyphens.

        Args:
            value (JsonValue): The raw name.

        Returns:
            JsonValue: The stripped name.

        Raises:
            SEInterfaceConfigInvalidName: If the value is not a valid interface name.
        """
        if isinstance(value, str) and re.match(cls.NAME_PATTERN, value.strip()) is not None:
            return value.strip()
        raise SEInterfaceConfigInvalidName(
            f"Invalid gui.interfaces.name: {value!r}.",
            "Give letters, digits and hyphens, such as backoffice.",
        )

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> JsonValue:
        """Check that the kind is one of the listed kinds.

        Args:
            value (JsonValue): The raw kind, or an ``InterfaceKind``.

        Returns:
            JsonValue: The kind as an ``InterfaceKind``.

        Raises:
            SEInterfaceConfigInvalidKind: If the value is not a listed kind.
        """
        if isinstance(value, InterfaceKind):
            return value
        if isinstance(value, str):
            try:
                return InterfaceKind(value.strip())
            except ValueError:
                pass
        raise SEInterfaceConfigInvalidKind(
            f"Invalid gui.interfaces.kind: {value!r}.",
            f"Use one of: {', '.join(kind.value for kind in InterfaceKind)}.",
        )

    @field_validator("devices", mode="before")
    def validate_devices(
        cls, value: Union[JsonValue, List[DeviceConfig]]
    ) -> Union[JsonValue, List[Union[JsonValue, DeviceConfig]]]:
        """Read each device of the list, and give ``None`` the default.

        Args:
            value (Union[JsonValue, List[DeviceConfig]]): The raw devices.

        Returns:
            Union[JsonValue, List[Union[JsonValue, DeviceConfig]]]: A new list of mappings and devices,
                or the default devices for ``None``.

        Raises:
            SEInterfaceConfigInvalidDevices: If the value is not a non-empty list, an item is neither a mapping, a
                device nor a name, or two devices share a name.

        Notes:
            - A bare name such as ``mobile`` is read as ``{name: mobile}``.
            - The given list is never changed.
        """
        if value is None:
            defaults: List[Union[JsonValue, DeviceConfig]] = [
                DeviceConfig.model_validate({"name": name}) for name in DeviceConfig.DEFAULTS_PX
            ]
            return defaults
        action = "Give a non-empty list of devices, each a mapping or a name, and each name once."
        if not isinstance(value, list) or not value:
            raise SEInterfaceConfigInvalidDevices(f"Invalid gui.interfaces.devices: {value!r}.", action)
        items: List[Union[JsonValue, DeviceConfig]] = []
        names: List[str] = []
        for item in value:
            if isinstance(item, str):
                items.append({"name": item})
                names.append(item.strip())
            elif isinstance(item, DeviceConfig):
                items.append(item)
                names.append(item.name)
            elif isinstance(item, dict):
                items.append(dict(item))
                names.append(str(item.get("name", "")).strip())
            else:
                raise SEInterfaceConfigInvalidDevices(f"Invalid gui.interfaces.devices: an item {item!r}.", action)
        if len(set(names)) != len(names):
            raise SEInterfaceConfigInvalidDevices("Invalid gui.interfaces.devices: a repeated name.", action)
        return items

    @field_validator("themes", mode="before")
    def validate_themes(cls, value: JsonValue) -> JsonValue:
        """Check that the themes are distinct names, and give ``None`` the default.

        Args:
            value (JsonValue): The raw themes.

        Returns:
            JsonValue: A new list of stripped themes, or the default for ``None``.

        Raises:
            SEInterfaceConfigInvalidThemes: If the value is not a non-empty list of distinct names.
        """
        if value is None:
            return ["light", "dark"]
        action = "Give a non-empty list of distinct theme names, in letters, digits and hyphens."
        if not isinstance(value, list) or not value:
            raise SEInterfaceConfigInvalidThemes(f"Invalid gui.interfaces.themes: {value!r}.", action)
        themes: List[JsonValue] = []
        for item in value:
            if not isinstance(item, str) or re.match(cls.NAME_PATTERN, item.strip()) is None:
                raise SEInterfaceConfigInvalidThemes(f"Invalid gui.interfaces.themes: an item {item!r}.", action)
            themes.append(item.strip())
        if len(set(themes)) != len(themes):
            raise SEInterfaceConfigInvalidThemes("Invalid gui.interfaces.themes: a repeated theme.", action)
        return themes

    @field_validator("design_tokens", mode="before")
    def validate_design_tokens(cls, value: JsonValue) -> JsonValue:
        """Check that the design tokens path is a safe relative path, and give ``None`` the default.

        Args:
            value (JsonValue): The raw path.

        Returns:
            JsonValue: The stripped path, or ``None``.

        Raises:
            SEInterfaceConfigInvalidDesignTokens: If the value is not a safe relative path.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip() and cls.UNSAFE_PATH.search(value.strip()) is None:
            return value.strip()
        raise SEInterfaceConfigInvalidDesignTokens(
            f"Invalid design-tokens: {value!r}.",
            "Give a relative path inside the repository, without '..' or backslashes.",
        )

    @field_validator("screens_owner", mode="before")
    def validate_screens_owner(cls, value: JsonValue) -> JsonValue:
        """Check that the screens owner is a capability or a phase-zero ticket, and give ``None`` the default.

        Args:
            value (JsonValue): The raw owner.

        Returns:
            JsonValue: The stripped owner, or ``None``.

        Raises:
            SEInterfaceConfigInvalidScreensOwner: If the value does not match ``OWNER_PATTERN``.
        """
        if value is None:
            return None
        if isinstance(value, str) and re.match(cls.OWNER_PATTERN, value.strip()) is not None:
            return value.strip()
        raise SEInterfaceConfigInvalidScreensOwner(
            f"Invalid screens-owner: {value!r}.",
            "Give a capability such as F6 or a ticket such as T01.",
        )

    @field_validator("engine", mode="before")
    def validate_engine(cls, value: JsonValue) -> JsonValue:
        """Check that the engine is one of the listed engines, and give ``None`` the default.

        Args:
            value (JsonValue): The raw engine, or an ``InterfaceEngine``.

        Returns:
            JsonValue: The engine as an ``InterfaceEngine``, or ``None``.

        Raises:
            SEInterfaceConfigInvalidEngine: If the value is not a listed engine.
        """
        if value is None:
            return None
        if isinstance(value, InterfaceEngine):
            return value
        if isinstance(value, str):
            try:
                return InterfaceEngine(value.strip())
            except ValueError:
                pass
        raise SEInterfaceConfigInvalidEngine(
            f"Invalid gui.interfaces.engine: {value!r}.",
            f"Use one of: {', '.join(engine.value for engine in InterfaceEngine)}.",
        )
