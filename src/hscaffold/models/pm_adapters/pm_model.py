from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict


class PmModel(BaseModel):
    """Base of every model of a project-management adapter, read and written in kebab-case.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads by field name or by kebab-case
            key (D38) and writes kebab-case keys.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )
