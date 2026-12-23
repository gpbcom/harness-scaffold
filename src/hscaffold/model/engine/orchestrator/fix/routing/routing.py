from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, ValidationInfo, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.fix.routing.exception import (
    SEFixRoutingInvalidAssumptions,
    SEFixRoutingInvalidKept,
    SEFixRoutingInvalidRoutes,
)


class FixRouting(BaseModel):
    """Where the blockers of one fix round go (REQ-T06-10, BR-F5-03).

    Attributes:
        TASK_PATTERN (str): The pattern a task id matches.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        routes (Dict[str, List[FixBlocker]]): Each task id with the blockers it fixes now.
        kept (Dict[str, List[FixBlocker]]): Each owner that has not run yet with the blockers kept for it.
        assumptions (List[str]): One sentence per blocking path no task owns.
    """

    TASK_PATTERN: ClassVar[str] = r"^[A-Za-z0-9][A-Za-z0-9._-]*$"

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    routes: Dict[str, List[FixBlocker]] = Field(default={}, description="Each task id with the blockers it fixes now.")
    kept: Dict[str, List[FixBlocker]] = Field(
        default={}, description="Each owner that has not run yet with the blockers kept for it."
    )
    assumptions: List[str] = Field(default=[], description="One sentence per blocking path no task owns.")

    @field_validator("routes", "kept", mode="before")
    def validate_routes_and_kept(cls, value: Optional[JsonValue], info: ValidationInfo) -> Dict[str, List[FixBlocker]]:
        """Check that a field maps task ids to lists of blockers with a file, and turn ``None`` into ``{}``.

        Args:
            value (Optional[JsonValue]): The raw input, each blocker a ``FixBlocker`` or a dictionary that is one.
            info (ValidationInfo): The field being validated, ``routes`` or ``kept``.

        Returns:
            Dict[str, List[FixBlocker]]: The blockers of each task.

        Raises:
            SEFixRoutingInvalidRoutes: If ``routes`` is no such mapping.
            SEFixRoutingInvalidKept: If ``kept`` is no such mapping.
        """
        field = info.field_name
        exception = SEFixRoutingInvalidKept if field == "kept" else SEFixRoutingInvalidRoutes
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise exception(f"Invalid {field}: {value!r}.", "Must be a dictionary of task ids to lists of blockers.")
        owners: Dict[str, List[FixBlocker]] = {}
        for task, items in value.items():
            if not re.match(cls.TASK_PATTERN, task):
                raise exception(f"Invalid {field}: task id {task!r}.", f"Must match {cls.TASK_PATTERN}.")
            if not isinstance(items, list):
                raise exception(f"Invalid {field}: task {task!r} holds {items!r}.", "Must hold a list of blockers.")
            blockers: List[FixBlocker] = []
            for position, item in enumerate(items, start=1):
                if isinstance(item, FixBlocker):
                    blocker = item
                elif isinstance(item, dict):
                    try:
                        blocker = FixBlocker.model_validate(item)
                    except ValidationError as error:
                        raise exception(
                            f"Invalid {field}: blocker {position} of task {task!r} is refused.",
                            "Fix that blocker's fields.",
                        ) from error
                    except SEInvalidModelException as error:
                        raise exception(
                            f"Invalid {field}: blocker {position} of task {task!r} is refused. {error.cause}",
                            "Fix that blocker's field.",
                        ) from error
                else:
                    raise exception(
                        f"Invalid {field}: blocker {position} of task {task!r} is {item!r}.",
                        "Each blocker must be a dictionary of the blocker's keys.",
                    )
                if blocker.file is None:
                    raise exception(
                        f"Invalid {field}: blocker {position} of task {task!r} has no file.",
                        "A routed blocker must name its file.",
                    )
                blockers.append(blocker)
            owners[task] = blockers
        return owners

    @field_validator("assumptions", mode="before")
    def validate_assumptions(cls, value: Optional[JsonValue]) -> List[str]:
        """Check that ``assumptions`` is a list of non-empty strings, strip them, and turn ``None`` into ``[]``.

        Args:
            value (Optional[JsonValue]): The raw input.

        Returns:
            List[str]: The stripped assumptions.

        Raises:
            SEFixRoutingInvalidAssumptions: If the value is no list of non-empty strings.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEFixRoutingInvalidAssumptions(
                f"Invalid assumptions: {value!r}.", "Must be a list of non-empty strings."
            )
        for item in value:
            if not isinstance(item, str) or not item.strip():
                raise SEFixRoutingInvalidAssumptions(
                    f"Invalid assumptions: item {item!r}.", "Each assumption must be a non-empty string."
                )
        return [item.strip() for item in value if isinstance(item, str)]

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def empty(self) -> bool:
        """Tell whether there is no route, nothing kept and no assumption.

        Returns:
            bool: ``True`` when the routing holds nothing.
        """
        return not (self.routes or self.kept or self.assumptions)
