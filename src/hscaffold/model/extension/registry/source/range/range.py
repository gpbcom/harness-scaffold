from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.registry.source.range.exception import (
    SEEngineRangeInvalidText,
    SEEngineRangeInvalidVersion,
)


class EngineRange(BaseModel):
    """The range of engine versions a pack runs on.

    Attributes:
        OPERATORS (ClassVar[Tuple[str, ...]]): The comparison operators of a clause, the longer ones first.
        VERSION_PATTERN (ClassVar[str]): The pattern of a dotted numeric version.
        CLAUSE_SEPARATOR (ClassVar[str]): The character that joins the clauses of ``text``.
        text (str): One or more clauses joined by commas, each an operator followed by a dotted numeric version.
    """

    OPERATORS: ClassVar[Tuple[str, ...]] = (">=", "<=", "==", "!=", ">", "<")
    VERSION_PATTERN: ClassVar[str] = r"\d+(?:\.\d+)*"
    CLAUSE_SEPARATOR: ClassVar[str] = ","

    model_config = ConfigDict(extra="forbid", frozen=True)

    text: str = Field(description="The clauses of the range joined by commas, such as >=0.4,<0.6.")

    ############################
    # Internal Helpers Methods #
    ############################

    def _numbers(self, version: str) -> Tuple[int, ...]:
        """Split a dotted numeric version into integers.

        Args:
            version (str): The version, such as ``0.4.1``.

        Returns:
            Tuple[int, ...]: Its integers.
        """
        return tuple(int(part) for part in version.split("."))

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("text", mode="before")
    def validate_text(cls, value: JsonValue) -> str:
        """Check that ``text`` is a list of clauses and drop the spaces around them.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The clauses without spaces, joined by commas.

        Raises:
            SEEngineRangeInvalidText: If the value is no string, is empty, or holds an invalid clause.
        """
        error = SEEngineRangeInvalidText(
            f"Invalid text: {value!r}.",
            "Must be clauses joined by commas, each an operator and a dotted numeric version, as in >=0.4,<0.6.",
        )
        if not isinstance(value, str) or not value.strip():
            raise error
        operators = "|".join(re.escape(operator) for operator in cls.OPERATORS)
        pattern = re.compile(f"^({operators})\\s*({cls.VERSION_PATTERN})$")
        clauses: List[str] = []
        for raw in value.split(cls.CLAUSE_SEPARATOR):
            found = pattern.match(raw.strip())
            if found is None:
                raise error
            clauses.append(f"{found.group(1)}{found.group(2)}")
        return cls.CLAUSE_SEPARATOR.join(clauses)

    def contains(self, version: str) -> bool:
        """Check that a version meets every clause.

        Args:
            version (str): The engine version, whose leading dotted digits are compared.

        Returns:
            bool: ``True`` when the version meets every clause.

        Raises:
            SEEngineRangeInvalidVersion: If the version does not start with a digit.
        """
        found = re.match(self.VERSION_PATTERN, version.strip())
        if found is None:
            raise SEEngineRangeInvalidVersion(
                f"Invalid version: {version!r}.", "Must start with a dotted numeric version, as in 0.4.1."
            )
        operators = "|".join(re.escape(operator) for operator in self.OPERATORS)
        pattern = re.compile(f"^({operators})({self.VERSION_PATTERN})$")
        current = self._numbers(found.group(0))
        for clause in self.text.split(self.CLAUSE_SEPARATOR):
            parsed = pattern.match(clause)
            if parsed is None:
                return False
            bound = self._numbers(parsed.group(2))
            width = max(len(current), len(bound))
            left = current + (0,) * (width - len(current))
            right = bound + (0,) * (width - len(bound))
            operator = parsed.group(1)
            met = {
                ">=": left >= right,
                "<=": left <= right,
                "==": left == right,
                "!=": left != right,
                ">": left > right,
                "<": left < right,
            }[operator]
            if not met:
                return False
        return True
