from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.ticket.plan.catalog.exception import (
    SEPlanQuestionCatalogInvalidPatterns,
    SEPlanQuestionCatalogInvalidRequirements,
)


class PlanQuestionCatalog(BaseModel):
    """The plan-questions section of ``app.yaml``: what the plan check looks for (BR-F5-14).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        REQUIREMENT_PATTERN (ClassVar[str]): The shape of a requirement prefix, capital letters only.
        compose (List[str]): The patterns of a Compose file.
        data_model (List[str]): The patterns of a data model page.
        image (List[str]): The patterns of an image or a chart.
        requirements (List[str]): The prefixes of the specification IDs that are requirements, as ``REQ``.
        storage (List[str]): The patterns of a migration or a storage model.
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

    REQUIREMENT_PATTERN: ClassVar[str] = r"[A-Z]+"

    compose: List[str] = Field(description="The patterns of a Compose file.")
    data_model: List[str] = Field(description="The patterns of a data model page.")
    image: List[str] = Field(description="The patterns of an image or a chart.")
    requirements: List[str] = Field(description="The prefixes of the specification IDs that are requirements.")
    storage: List[str] = Field(description="The patterns of a migration or a storage model.")

    @field_validator("compose", "data_model", "image", "storage", mode="before")
    def validate_patterns(cls, value: JsonValue) -> List[str]:
        """Check that a field is a non-empty list of distinct non-empty strings, and strip them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped items, in the order given.

        Raises:
            SEPlanQuestionCatalogInvalidPatterns: If the value is no such list.
        """
        if (
            not isinstance(value, list)
            or not value
            or any(not isinstance(item, str) or not item.strip() for item in value)
            or len({str(item).strip() for item in value}) != len(value)
        ):
            raise SEPlanQuestionCatalogInvalidPatterns(
                f"Invalid patterns: {value!r}.",
                "Must be a non-empty list of distinct non-empty strings.",
            )
        return [str(item).strip() for item in value]

    @field_validator("requirements", mode="before")
    def validate_requirements(cls, value: JsonValue) -> List[str]:
        """Check that ``requirements`` is a non-empty list of distinct prefixes of capital letters.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped prefixes, in the order given.

        Raises:
            SEPlanQuestionCatalogInvalidRequirements: If the value is no such list.
        """
        if (
            not isinstance(value, list)
            or not value
            or any(not isinstance(item, str) or not item.strip() for item in value)
            or len({str(item).strip() for item in value}) != len(value)
            or any(not re.fullmatch(cls.REQUIREMENT_PATTERN, str(item).strip()) for item in value)
        ):
            raise SEPlanQuestionCatalogInvalidRequirements(
                f"Invalid requirements: {value!r}.",
                "Must be a non-empty list of distinct prefixes made only of the capital letters A to Z.",
            )
        return [str(item).strip() for item in value]
