from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, ValidationInfo, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.module.exception import SEModulesConfigInvalidFlag


class ModulesConfig(HarnessSection):
    """The ``modules`` section of harness.yaml, which switches the modules of the engine on or off.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``modules``.
        tickets (bool): Whether the ticket module is on.
        specs (bool): Whether the specification module is on.
        board (bool): Whether the board module is on.
        rules (bool): Whether the rules module is on.
        qa (bool): Whether the QA module is on.
    """

    SECTION: ClassVar[str] = "modules"

    tickets: bool = Field(default=True, description="Whether the ticket module is on.")
    specs: bool = Field(default=True, description="Whether the specification module is on.")
    board: bool = Field(default=True, description="Whether the board module is on.")
    rules: bool = Field(default=True, description="Whether the rules module is on.")
    qa: bool = Field(default=False, description="Whether the QA module is on.")

    @field_validator("tickets", "specs", "board", "rules", "qa", mode="before")
    def validate_flags(cls, value: JsonValue, info: ValidationInfo) -> JsonValue:
        """Check that a flag is a boolean, and give ``None`` the default of its field.

        Args:
            value (JsonValue): The raw value of the flag.
            info (ValidationInfo): The field being validated.

        Returns:
            JsonValue: The boolean, or the default of the field for ``None``.

        Raises:
            SEModulesConfigInvalidFlag: If the value is not a boolean.
        """
        name = str(info.field_name)
        if value is None:
            return cls.model_fields[name].default
        if isinstance(value, bool):
            return value
        raise SEModulesConfigInvalidFlag(
            f"Invalid modules.{name}: {value!r}.",
            "Give true or false.",
        )
