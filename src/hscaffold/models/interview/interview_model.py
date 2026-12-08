from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict


class InterviewModel(BaseModel):
    """Base of every interview model, which reads and writes kebab-case keys and refuses unknown ones.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, and reads and writes the keys of the files
            in kebab-case (D38) while the fields keep their snake_case names.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )
