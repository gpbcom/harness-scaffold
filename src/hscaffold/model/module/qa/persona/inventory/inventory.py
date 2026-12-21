from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.persona.inventory.exception import (
    SEPersonaInventoryInvalidChecksum,
    SEPersonaInventoryInvalidPersonas,
)


class PersonaInventory(QaModel):
    """The inventory of the personas drawn from the specifications, the content of ``index.yaml``.

    Attributes:
        CHECKSUM_PATTERN (ClassVar[str]): The pattern of a SHA-256 checksum in lower-case hexadecimal.
        checksum (str): The SHA-256 checksum of the specification bundle the personas were drawn from.
        personas (List[str]): The ids of the personas of the inventory, sorted.
    """

    CHECKSUM_PATTERN: ClassVar[str] = r"^[0-9a-f]{64}$"

    checksum: str = Field(
        description="The SHA-256 checksum, in lower-case hexadecimal, of the specification bundle the personas were drawn from."  # noqa: E501
    )
    personas: List[str] = Field(default_factory=list, description="The ids of the personas of the inventory, sorted.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("checksum", mode="before")
    def validate_checksum(cls, value: JsonValue) -> str:
        """Check that ``checksum`` is a SHA-256 checksum in lower-case hexadecimal.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped checksum.

        Raises:
            SEPersonaInventoryInvalidChecksum: If the value is not such a checksum.
        """
        text = cls._matching(value, cls.CHECKSUM_PATTERN)
        if text is None:
            raise SEPersonaInventoryInvalidChecksum(
                f"Invalid checksum: {value!r}.", "Must be a SHA-256 checksum in lower-case hexadecimal."
            )
        return text

    @field_validator("personas", mode="before")
    def validate_personas(cls, value: JsonValue) -> List[str]:
        """Check that ``personas`` lists distinct persona ids, or is ``None``, and sort them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The sorted ids, empty for the default.

        Raises:
            SEPersonaInventoryInvalidPersonas: If the value is not a list of distinct persona ids.
        """
        if value is None:
            return []
        texts = cls._texts(value, 0)
        if (
            texts is None
            or len(set(texts)) != len(texts)
            or any(re.fullmatch(cls.SLUG_PATTERN, text) is None for text in texts)
        ):
            raise SEPersonaInventoryInvalidPersonas(
                f"Invalid personas: {value!r}.", "Must be a list of distinct persona ids."
            )
        return sorted(texts)
