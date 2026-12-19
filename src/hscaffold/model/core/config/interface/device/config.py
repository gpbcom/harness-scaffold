from __future__ import annotations

# Standard library imports
import math
import re
from typing import ClassVar, Dict, Tuple

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.interface.device.exception import (
    SEDeviceConfigInvalidHeightPx,
    SEDeviceConfigInvalidMobile,
    SEDeviceConfigInvalidName,
    SEDeviceConfigInvalidScaleFactor,
    SEDeviceConfigInvalidWidthPx,
    SEDeviceConfigNoSize,
)


class DeviceConfig(HarnessSection):
    """One device a graphical interface is drawn and photographed on.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``gui.interfaces.devices``.
        NAME_PATTERN (ClassVar[str]): The pattern of a device name.
        DEFAULTS_PX (ClassVar[Dict[str, Tuple[int, int]]]): The width and height in pixels of the default devices.
        WIDTH_PX_MIN (ClassVar[int]): The least value of ``width_px``.
        HEIGHT_PX_MIN (ClassVar[int]): The least value of ``height_px``.
        name (str): The name of the device, such as ``mobile``.
        width_px (int): The width of the screen in pixels.
        height_px (int): The height of the screen in pixels.
        scale_factor (float): The pixel ratio of the screen.
        mobile (bool): Whether the device is a touch device.

    Notes:
        - A device named like a default one gets its size when it gives none, any other device must give both.
    """

    SECTION: ClassVar[str] = "gui.interfaces.devices"
    NAME_PATTERN: ClassVar[str] = r"^[A-Za-z0-9-]+$"
    DEFAULTS_PX: ClassVar[Dict[str, Tuple[int, int]]] = {
        "mobile": (390, 844),
        "tablet": (768, 1024),
        "desktop": (1440, 900),
    }
    WIDTH_PX_MIN: ClassVar[int] = 1
    HEIGHT_PX_MIN: ClassVar[int] = 1

    name: str = Field(description="The name of the device.")
    width_px: int = Field(description="The width of the screen in pixels.")
    height_px: int = Field(description="The height of the screen in pixels.")
    scale_factor: float = Field(default=1.0, description="The pixel ratio of the screen.")
    mobile: bool = Field(default=False, description="Whether the device is a touch device.")

    @model_validator(mode="before")
    def validate_size(cls, value: JsonValue) -> JsonValue:
        """Fill the missing sizes of a default device, and refuse the missing sizes of any other.

        Args:
            value (JsonValue): The raw section, or an instance of the model.

        Returns:
            JsonValue: A copy of the section with the sizes filled, or the value unchanged when it is no mapping or
                holds no name.

        Raises:
            SEDeviceConfigInvalidName: If the name is not a valid device name.
            SEDeviceConfigNoSize: If a device that is not a default one gives no width or no height.

        Notes:
            - It runs before the key check of ``HarnessSection``, which would refuse the missing size without
              naming the device.
            - The given mapping is never changed.
        """
        if not isinstance(value, dict) or "name" not in value:
            return value
        name = value["name"]
        if not isinstance(name, str) or re.match(cls.NAME_PATTERN, name.strip()) is None:
            raise SEDeviceConfigInvalidName(
                f"Invalid gui.interfaces.devices.name: {name!r}.",
                "Give letters, digits and hyphens, such as mobile.",
            )
        defaults = cls.DEFAULTS_PX.get(name.strip())
        filled: Dict[str, JsonValue] = dict(value)
        for index, key in enumerate(("width-px", "height-px")):
            if filled.get(key) is not None:
                continue
            if defaults is None:
                raise SEDeviceConfigNoSize(
                    f"Invalid gui.interfaces.devices.{key}: the device {name.strip()!r} gives no size.",
                    "Give width-px and height-px, or name the device mobile, tablet or desktop.",
                )
            filled[key] = defaults[index]
        return filled

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> JsonValue:
        """Check that the name is letters, digits and hyphens.

        Args:
            value (JsonValue): The raw name.

        Returns:
            JsonValue: The stripped name.

        Raises:
            SEDeviceConfigInvalidName: If the value is not a valid device name.
        """
        if isinstance(value, str) and re.match(cls.NAME_PATTERN, value.strip()) is not None:
            return value.strip()
        raise SEDeviceConfigInvalidName(
            f"Invalid gui.interfaces.devices.name: {value!r}.",
            "Give letters, digits and hyphens, such as mobile.",
        )

    @field_validator("width_px", mode="before")
    def validate_width_px(cls, value: JsonValue) -> JsonValue:
        """Check that the width is a whole number of pixels, not a boolean.

        Args:
            value (JsonValue): The raw width.

        Returns:
            JsonValue: The width.

        Raises:
            SEDeviceConfigInvalidWidthPx: If the value is not a whole number of at least ``WIDTH_PX_MIN``.
        """
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.WIDTH_PX_MIN:
            return value
        raise SEDeviceConfigInvalidWidthPx(
            f"Invalid gui.interfaces.devices.width-px: {value!r}.",
            f"Give a whole number of pixels, at least {cls.WIDTH_PX_MIN}.",
        )

    @field_validator("height_px", mode="before")
    def validate_height_px(cls, value: JsonValue) -> JsonValue:
        """Check that the height is a whole number of pixels, not a boolean.

        Args:
            value (JsonValue): The raw height.

        Returns:
            JsonValue: The height.

        Raises:
            SEDeviceConfigInvalidHeightPx: If the value is not a whole number of at least ``HEIGHT_PX_MIN``.
        """
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.HEIGHT_PX_MIN:
            return value
        raise SEDeviceConfigInvalidHeightPx(
            f"Invalid gui.interfaces.devices.height-px: {value!r}.",
            f"Give a whole number of pixels, at least {cls.HEIGHT_PX_MIN}.",
        )

    @field_validator("scale_factor", mode="before")
    def validate_scale_factor(cls, value: JsonValue) -> JsonValue:
        """Check that the scale factor is a finite number greater than zero, and give ``None`` the default.

        Args:
            value (JsonValue): The raw scale factor.

        Returns:
            JsonValue: The scale factor, or the default for ``None``.

        Raises:
            SEDeviceConfigInvalidScaleFactor: If the value is not a finite number greater than zero.
        """
        if value is None:
            return cls.model_fields["scale_factor"].default
        if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0:
            return float(value)
        raise SEDeviceConfigInvalidScaleFactor(
            f"Invalid gui.interfaces.devices.scale-factor: {value!r}.",
            "Give a number greater than zero, such as 2.0.",
        )

    @field_validator("mobile", mode="before")
    def validate_mobile(cls, value: JsonValue) -> JsonValue:
        """Check that the mobile flag is a boolean, and give ``None`` the default.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            JsonValue: The flag, or the default for ``None``.

        Raises:
            SEDeviceConfigInvalidMobile: If the value is not a boolean.
        """
        if value is None:
            return cls.model_fields["mobile"].default
        if isinstance(value, bool):
            return value
        raise SEDeviceConfigInvalidMobile(
            f"Invalid gui.interfaces.devices.mobile: {value!r}.",
            "Give true or false.",
        )
