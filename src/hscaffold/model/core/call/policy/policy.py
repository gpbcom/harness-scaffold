from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.call.policy.exception import (
    SERetryPolicyInvalidAttempts,
    SERetryPolicyInvalidFactor,
    SERetryPolicyInvalidRetried,
    SERetryPolicyInvalidWaitS,
    SERetryPolicyInvalidWaitSMax,
    SERetryPolicyWaitAboveMax,
)


class RetryPolicy(BaseModel):
    """How a call that fails is tried again: how often, after which waits and for which errors.

    Attributes:
        model_config (ConfigDict): Unknown keys refused, frozen, and read and written by the keys of the file.
        ATTEMPTS_MIN (ClassVar[int]): The fewest calls a policy makes.
        ATTEMPTS_MAX (ClassVar[int]): The most calls a policy makes.
        WAIT_S_MIN (ClassVar[float]): The shortest first wait, in seconds.
        WAIT_S_MAX (ClassVar[float]): The longest first wait, in seconds.
        FACTOR_MIN (ClassVar[float]): The smallest factor of a wait.
        FACTOR_MAX (ClassVar[float]): The largest factor of a wait.
        MAX_WAIT_S_MIN (ClassVar[float]): The lowest value of the longest wait, in seconds.
        MAX_WAIT_S_MAX (ClassVar[float]): The highest value of the longest wait, in seconds.
        ERROR_PATTERN (ClassVar[str]): The pattern of the class name of a retried error.
        attempts (int): The calls made at most, the first included.
        wait_s (float): The first wait, in seconds.
        factor (float): What each wait is multiplied by.
        max_wait_s (float): The longest wait, in seconds, under the key ``wait-s-max``.
        retried (List[str]): The class names of the errors that are retried.

    Notes:
        - ``max_wait_s`` sets ``validation_alias`` and ``serialization_alias``, never ``alias``:
          mypy would take an ``alias`` as the name of the constructor's parameter.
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

    ATTEMPTS_MIN: ClassVar[int] = 1
    ATTEMPTS_MAX: ClassVar[int] = 10
    WAIT_S_MIN: ClassVar[float] = 0.0
    WAIT_S_MAX: ClassVar[float] = 3600.0
    FACTOR_MIN: ClassVar[float] = 1.0
    FACTOR_MAX: ClassVar[float] = 10.0
    MAX_WAIT_S_MIN: ClassVar[float] = 0.0
    MAX_WAIT_S_MAX: ClassVar[float] = 3600.0
    ERROR_PATTERN: ClassVar[str] = r"SE[A-Za-z0-9]+"

    attempts: int = Field(default=1, description="The calls made at most, the first included.")
    wait_s: float = Field(default=0.0, description="The first wait, in seconds.")
    factor: float = Field(default=1.0, description="What each wait is multiplied by.")
    max_wait_s: float = Field(
        default=0.0,
        validation_alias="wait-s-max",
        serialization_alias="wait-s-max",
        description="The longest wait, in seconds.",
    )
    retried: List[str] = Field(default=[], description="The class names of the errors that are retried.")

    @field_validator("attempts", mode="before")
    def validate_attempts(cls, value: JsonValue) -> int:
        """Check the number of attempts.

        Args:
            value (JsonValue): The raw number, or None.

        Returns:
            int: The number, or the default.

        Raises:
            SERetryPolicyInvalidAttempts: If it is not an integer within its bounds.
        """
        if value is None:
            return 1
        if isinstance(value, int) and not isinstance(value, bool) and cls.ATTEMPTS_MIN <= value <= cls.ATTEMPTS_MAX:
            return value
        raise SERetryPolicyInvalidAttempts(
            f"Invalid attempts: {value!r}.",
            f"Must be an integer in [{cls.ATTEMPTS_MIN}, {cls.ATTEMPTS_MAX}].",
        )

    @field_validator("wait_s", mode="before")
    def validate_wait_s(cls, value: JsonValue) -> float:
        """Check the first wait.

        Args:
            value (JsonValue): The raw number of seconds, or None.

        Returns:
            float: The number of seconds, or the default.

        Raises:
            SERetryPolicyInvalidWaitS: If it is not a number within its bounds.
        """
        if value is None:
            return 0.0
        if (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and cls.WAIT_S_MIN <= value <= cls.WAIT_S_MAX
        ):
            return float(value)
        raise SERetryPolicyInvalidWaitS(
            f"Invalid wait-s: {value!r}.",
            f"Must be a number in [{cls.WAIT_S_MIN}, {cls.WAIT_S_MAX}].",
        )

    @field_validator("factor", mode="before")
    def validate_factor(cls, value: JsonValue) -> float:
        """Check the factor of the waits.

        Args:
            value (JsonValue): The raw factor, or None.

        Returns:
            float: The factor, or the default.

        Raises:
            SERetryPolicyInvalidFactor: If it is not a number within its bounds.
        """
        if value is None:
            return 1.0
        if (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and cls.FACTOR_MIN <= value <= cls.FACTOR_MAX
        ):
            return float(value)
        raise SERetryPolicyInvalidFactor(
            f"Invalid factor: {value!r}.",
            f"Must be a number in [{cls.FACTOR_MIN}, {cls.FACTOR_MAX}].",
        )

    @field_validator("max_wait_s", mode="before")
    def validate_max_wait_s(cls, value: JsonValue) -> float:
        """Check the longest wait.

        Args:
            value (JsonValue): The raw number of seconds, or None.

        Returns:
            float: The number of seconds, or the default.

        Raises:
            SERetryPolicyInvalidWaitSMax: If it is not a number within its bounds.
        """
        if value is None:
            return 0.0
        if (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and cls.MAX_WAIT_S_MIN <= value <= cls.MAX_WAIT_S_MAX
        ):
            return float(value)
        raise SERetryPolicyInvalidWaitSMax(
            f"Invalid wait-s-max: {value!r}.",
            f"Must be a number in [{cls.MAX_WAIT_S_MIN}, {cls.MAX_WAIT_S_MAX}].",
        )

    @field_validator("retried", mode="before")
    def validate_retried(cls, value: JsonValue) -> List[str]:
        """Check the class names of the retried errors.

        Args:
            value (JsonValue): The raw list, or None.

        Returns:
            List[str]: The stripped names, or an empty list.

        Raises:
            SERetryPolicyInvalidRetried: If it is not a list of distinct names that match ``ERROR_PATTERN``.
        """
        if value is None:
            return []
        if isinstance(value, list):
            names = [
                name.strip() for name in value if isinstance(name, str) and fullmatch(cls.ERROR_PATTERN, name.strip())
            ]
            if len(names) == len(value) == len(set(names)):
                return names
        raise SERetryPolicyInvalidRetried(
            f"Invalid retried: {value!r}.",
            "Must be a list of distinct class names of errors, each starting with SE.",
        )

    @model_validator(mode="after")
    def validate_waits(self) -> RetryPolicy:  # noqa: N804
        """Check that the first wait does not exceed the longest one.

        Returns:
            RetryPolicy: The policy itself.

        Raises:
            SERetryPolicyWaitAboveMax: If ``wait_s`` is above ``max_wait_s``.
        """
        if self.wait_s > self.max_wait_s:
            raise SERetryPolicyWaitAboveMax(
                f"Invalid wait-s: {self.wait_s!r}.",
                f"Must be at most wait-s-max, which is {self.max_wait_s}.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def retries(self, error: BaseException) -> bool:
        """Tell whether an error is one this policy retries.

        Args:
            error (BaseException): The error a call raised.

        Returns:
            bool: ``True`` when it is an ``Exception`` and its class, or a base class of it, is in ``retried``.
        """
        return isinstance(error, Exception) and any(kind.__name__ in self.retried for kind in type(error).__mro__)

    def wait_for(self, retries_made: int, asked_s: Optional[float] = None) -> float:
        """Return the wait before the next attempt.

        Args:
            retries_made (int): The retries already made, 0 before the first one.
            asked_s (Optional[float]): The wait the failed call asked for, if any.

        Returns:
            float: The asked wait when it is at least 0, else the grown first wait, both capped at ``max_wait_s``.
        """
        if asked_s is not None and asked_s >= 0:
            return min(float(asked_s), self.max_wait_s)
        return min(self.wait_s * self.factor**retries_made, self.max_wait_s)
