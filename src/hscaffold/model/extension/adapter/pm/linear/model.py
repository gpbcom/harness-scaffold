from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class LinearModel(BaseModel):
    """Base of every model of a Linear GraphQL answer, read and written with Linear's camelCase keys.

    Attributes:
        model_config (ConfigDict): Forbids unknown keys, freezes the model and aliases each field in camelCase.

    Notes:
        - The keys are Linear's wire keys, which Linear fixes in camelCase, so D38's kebab-case (``PmModel``) does not
          apply to them.
        - ``extra="forbid"`` is safe because a GraphQL answer holds exactly the fields its document selects, so every
          model mirrors one selection set exactly and a document changed without its model is refused loudly by the
          client.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        alias_generator=to_camel,
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )
