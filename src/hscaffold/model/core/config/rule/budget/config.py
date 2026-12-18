from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.rule.budget.exception import (
    SERuleBudgetConfigInvalidIndexBytes,
    SERuleBudgetConfigInvalidReason,
    SERuleBudgetConfigInvalidSessionBytes,
)


class RuleBudgetConfig(HarnessSection):
    """The ``rules.budget`` section of harness.yaml, which says how many bytes the rules may load.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``rules.budget``.
        SESSION_BYTES_MIN (ClassVar[int]): The least value of ``session_bytes``.
        INDEX_BYTES_MIN (ClassVar[int]): The least value of ``index_bytes``.
        SESSION_BYTES_DEFAULT (ClassVar[int]): The default of ``session_bytes``.
        INDEX_BYTES_DEFAULT (ClassVar[int]): The default of ``index_bytes``.
        session_bytes (int): The most bytes every session loads of the rules, under the key ``session-bytes``.
        index_bytes (int): The most bytes of the rules index, under the key ``index-bytes``.
        reason (Optional[str]): Why a limit was raised, if it was.

    Notes:
        - **The defaults 48,500 and 12,000 are an assumption the owner confirms** (TKT-8).
        - The model refuses nothing across fields: a raised limit without a reason is valid here.
    """

    SECTION: ClassVar[str] = "rules.budget"
    SESSION_BYTES_MIN: ClassVar[int] = 1
    INDEX_BYTES_MIN: ClassVar[int] = 1
    SESSION_BYTES_DEFAULT: ClassVar[int] = 48500
    INDEX_BYTES_DEFAULT: ClassVar[int] = 12000

    session_bytes: int = Field(default=48500, description="The most bytes every session loads of the rules.")
    index_bytes: int = Field(default=12000, description="The most bytes of the rules index.")
    reason: Optional[str] = Field(default=None, description="Why a limit was raised.")

    def __init__(self, **data: JsonValue) -> None:
        """Build the section from its field names or its keys.

        Args:
            **data (JsonValue): The fields, by name (``session_bytes``) or by key (``session-bytes``).

        Notes:
            - A name with underscores is turned into its kebab-case key, which the section validates.
            - Pydantic is told this is a base ``__init__``, so ``model_validate`` still refuses a snake_case key.
        """
        super().__init__(**{key.replace("_", "-"): value for key, value in data.items()})

    __init__.__pydantic_base_init__ = True  # type: ignore[attr-defined]

    @field_validator("session_bytes", mode="before")
    def validate_session_bytes(cls, value: JsonValue) -> JsonValue:
        """Check that the session limit is an integer within its bound, and give ``None`` the default.

        Args:
            value (JsonValue): The raw limit.

        Returns:
            JsonValue: The integer, or the default for ``None``.

        Raises:
            SERuleBudgetConfigInvalidSessionBytes: If the value is not an integer within its bound.
        """
        if value is None:
            return cls.SESSION_BYTES_DEFAULT
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.SESSION_BYTES_MIN:
            return value
        raise SERuleBudgetConfigInvalidSessionBytes(
            f"Invalid session-bytes: {value!r}.",
            f"Give a whole number of at least {cls.SESSION_BYTES_MIN}.",
        )

    @field_validator("index_bytes", mode="before")
    def validate_index_bytes(cls, value: JsonValue) -> JsonValue:
        """Check that the index limit is an integer within its bound, and give ``None`` the default.

        Args:
            value (JsonValue): The raw limit.

        Returns:
            JsonValue: The integer, or the default for ``None``.

        Raises:
            SERuleBudgetConfigInvalidIndexBytes: If the value is not an integer within its bound.
        """
        if value is None:
            return cls.INDEX_BYTES_DEFAULT
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.INDEX_BYTES_MIN:
            return value
        raise SERuleBudgetConfigInvalidIndexBytes(
            f"Invalid index-bytes: {value!r}.",
            f"Give a whole number of at least {cls.INDEX_BYTES_MIN}.",
        )

    @field_validator("reason", mode="before")
    def validate_reason(cls, value: JsonValue) -> JsonValue:
        """Check that the reason is a non-blank text, and keep ``None``.

        Args:
            value (JsonValue): The raw reason.

        Returns:
            JsonValue: The stripped text, or ``None``.

        Raises:
            SERuleBudgetConfigInvalidReason: If the value is blank or not a text.
        """
        if value is None:
            return None
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SERuleBudgetConfigInvalidReason(f"Invalid reason: {value!r}.", "Give a text that says why.")

    @property
    def session_is_default(self) -> bool:
        """Say whether the session limit is the default.

        Returns:
            bool: The answer.
        """
        return self.session_bytes == self.SESSION_BYTES_DEFAULT

    @property
    def index_is_default(self) -> bool:
        """Say whether the index limit is the default.

        Returns:
            bool: The answer.
        """
        return self.index_bytes == self.INDEX_BYTES_DEFAULT

    @property
    def raised(self) -> bool:
        """Say whether a limit is above its default.

        Returns:
            bool: The answer.
        """
        return self.session_bytes > self.SESSION_BYTES_DEFAULT or self.index_bytes > self.INDEX_BYTES_DEFAULT
