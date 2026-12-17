from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Set

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.state.exception import (
    SESetupStateDuplicateId,
    SESetupStateDuplicateOrder,
    SESetupStateInvalidConfigHash,
    SESetupStateInvalidEngineVersion,
    SESetupStateInvalidSteps,
    SESetupStateUnknownStep,
)
from hscaffold.model.module.setup.step.step import SetupStep


class SetupState(BaseModel):
    """The state of one setup, kept so that an interrupted setup can resume.

    Attributes:
        CONFIG_HASH_PREFIX (ClassVar[str]): The prefix of ``config_hash``.
        CONFIG_HASH_HEX_LENGTH (ClassVar[int]): The number of hexadecimal characters after the prefix.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        config_hash (str): The hash of the configuration the setup ran with.
        engine_version (str): The version of the engine that wrote the state.
        steps (List[SetupStep]): The steps of the setup, each with its state.
    """

    CONFIG_HASH_PREFIX: ClassVar[str] = "sha256:"
    CONFIG_HASH_HEX_LENGTH: ClassVar[int] = 64

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=False,
        serialize_by_alias=True,
    )

    config_hash: str = Field(description="The hash of the configuration the setup ran with.")
    engine_version: str = Field(description="The version of the engine that wrote the state.")
    steps: List[SetupStep] = Field(description="The steps of the setup, each with its state.")

    @field_validator("config_hash", mode="before")
    def validate_config_hash(cls, value: JsonValue) -> str:
        """Check that ``config_hash`` is the prefix and lowercase hexadecimal characters.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The hash.

        Raises:
            SESetupStateInvalidConfigHash: If the value is no string or has a bad format.
        """
        prefix = cls.CONFIG_HASH_PREFIX
        digits = value[len(prefix) :] if isinstance(value, str) and value.startswith(prefix) else ""
        valid = len(digits) == cls.CONFIG_HASH_HEX_LENGTH and all(char in "0123456789abcdef" for char in digits)
        if not isinstance(value, str) or not valid:
            raise SESetupStateInvalidConfigHash(
                f"Invalid config-hash: {value!r}.",
                f"Must be {prefix!r} followed by {cls.CONFIG_HASH_HEX_LENGTH} lowercase hexadecimal characters.",
            )
        return value

    @field_validator("engine_version", mode="before")
    def validate_engine_version(cls, value: JsonValue) -> str:
        """Check that ``engine_version`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SESetupStateInvalidEngineVersion: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SESetupStateInvalidEngineVersion(f"Invalid engine-version: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("steps", mode="before")
    def validate_steps(cls, value: JsonValue) -> JsonValue:
        """Check that ``steps`` is a non-empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged.

        Raises:
            SESetupStateInvalidSteps: If the value is no list or is empty.
        """
        if not isinstance(value, list) or not value:
            raise SESetupStateInvalidSteps(f"Invalid steps: {value!r}.", "Must be a non-empty list of steps.")
        return value

    @model_validator(mode="after")
    def validate_unique_steps(self) -> SetupState:  # noqa: N804
        """Check that no two steps share one id or one order.

        Returns:
            SetupState: The state, unchanged.

        Raises:
            SESetupStateDuplicateId: If two steps have the same ``id``.
            SESetupStateDuplicateOrder: If two steps have the same ``order``.
        """
        ids: Set[str] = set()
        orders: Set[int] = set()
        for item in self.steps:
            if item.id in ids:
                raise SESetupStateDuplicateId(
                    f"Invalid steps[].id: {item.id!r} is listed twice.", "Must list each id once."
                )
            if item.order in orders:
                raise SESetupStateDuplicateOrder(
                    f"Invalid steps[].order: {item.order!r} is used twice.", "Must give each step its own order."
                )
            ids.add(item.id)
            orders.add(item.order)
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def ordered_steps(self) -> List[SetupStep]:
        """Give the steps sorted by order.

        Returns:
            List[SetupStep]: The steps, the lowest ``order`` first.
        """
        return sorted(self.steps, key=lambda item: item.order)

    def step(self, step_id: str) -> Optional[SetupStep]:
        """Find one step.

        Args:
            step_id (str): The id to look for.

        Returns:
            Optional[SetupStep]: The step with that id, or ``None``.
        """
        for item in self.steps:
            if item.id == step_id:
                return item
        return None

    def with_step(self, step: SetupStep) -> SetupState:
        """Replace one step.

        Args:
            step (SetupStep): The new step, which replaces the one with the same id.

        Returns:
            SetupState: A new state, this one being unchanged.

        Raises:
            SESetupStateUnknownStep: If no step has the id of ``step``.
        """
        if self.step(step.id) is None:
            raise SESetupStateUnknownStep(f"Invalid step: {step.id!r}.", "Must be the id of a step of the state.")
        steps = [step if item.id == step.id else item for item in self.steps]
        return SetupState.model_validate(
            {"config-hash": self.config_hash, "engine-version": self.engine_version, "steps": steps}
        )

    def steps_to_run(self) -> List[SetupStep]:
        """Give the steps that still have to run.

        Returns:
            List[SetupStep]: The steps that need a run, the lowest ``order`` first.
        """
        return [item for item in self.ordered_steps() if item.needs_run()]

    def first_to_run(self) -> Optional[SetupStep]:
        """Give the first step that still has to run.

        Returns:
            Optional[SetupStep]: The first of ``steps_to_run()``, or ``None``.
        """
        pending = self.steps_to_run()
        return pending[0] if pending else None

    def is_complete(self) -> bool:
        """Tell whether every step is finished.

        Returns:
            bool: ``True`` when every step is done or skipped.
        """
        return all(item.is_finished() for item in self.steps)
