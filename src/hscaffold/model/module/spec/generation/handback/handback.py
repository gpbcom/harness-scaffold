from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict


class GenerationHandback(BaseModel):
    """The answer of the spec writer, once the call has removed its ``status`` key: it holds no field.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )
