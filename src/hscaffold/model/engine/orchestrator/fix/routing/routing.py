from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# Third-party imports
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    JsonValue,
    ValidationError,
    ValidationInfo,
    field_serializer,
    field_validator,
)

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.fix.blocker.blocker import FixBlocker
from hscaffold.model.engine.orchestrator.fix.routing.exception import (
    SEFixRoutingInvalidAssumptions,
    SEFixRoutingInvalidKept,
    SEFixRoutingInvalidRoutes,
)
from hscaffold.model.engine.orchestrator.fix.routing.route.route import FixRoute


class FixRouting(BaseModel):
    """Where the blockers of one fix round go (REQ-T06-10, BR-F5-03).

    Attributes:
        TASK_PATTERN (str): The pattern a task id matches.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        routes (List[FixRoute]): Each task id with the blockers it fixes now, dumped as a mapping.
        kept (List[FixRoute]): Each owner that has not run yet with the blockers kept for it, dumped as a mapping.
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

    routes: List[FixRoute] = Field(default=[], description="Each task id with the blockers it fixes now.")
    kept: List[FixRoute] = Field(
        default=[], description="Each owner that has not run yet with the blockers kept for it."
    )
    assumptions: List[str] = Field(default=[], description="One sentence per blocking path no task owns.")

    @field_validator("routes", "kept", mode="before")
    def validate_routes_and_kept(cls, value: Union[JsonValue, List[FixRoute]], info: ValidationInfo) -> List[FixRoute]:
        """Check that a field gives each task id a list of blockers with a file, and turn ``None`` into ``[]``.

        Args:
            value (Union[JsonValue, List[FixRoute]]): The mapping of task id to blockers, each a ``FixBlocker`` or a
                dictionary that is one, or a list of ``FixRoute`` or of their mappings.
            info (ValidationInfo): The field being validated, ``routes`` or ``kept``.

        Returns:
            List[FixRoute]: The blockers of each task, in the order given.

        Raises:
            SEFixRoutingInvalidRoutes: If ``routes`` is no such mapping or list, or names a task twice.
            SEFixRoutingInvalidKept: If ``kept`` is no such mapping or list, or names a task twice.
        """
        field = info.field_name
        exception = SEFixRoutingInvalidKept if field == "kept" else SEFixRoutingInvalidRoutes
        if value is None:
            return []
        message = "Must be a dictionary of task ids to lists of blockers."
        pairs: List[Tuple[str, Union[JsonValue, List[FixBlocker]]]] = []
        if isinstance(value, dict):
            pairs.extend(value.items())
        elif isinstance(value, list):
            try:
                routes = [FixRoute.model_validate(item) for item in value]
            except (SEInvalidModelException, ValidationError) as error:
                raise exception(f"Invalid {field}: {value!r}.", message) from error
            pairs.extend((route.task_id, route.blockers) for route in routes)
        else:
            raise exception(f"Invalid {field}: {value!r}.", message)
        owners: List[FixRoute] = []
        for task, items in pairs:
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
            owners.append(FixRoute(task_id=task, blockers=blockers))
        if len({owner.task_id for owner in owners}) != len(owners):
            raise exception(f"Invalid {field}: {value!r}.", "Must give each task once.")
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

    @field_serializer("routes")
    def serialize_routes(self, routes: List[FixRoute]) -> Dict[str, List[FixBlocker]]:
        """Write ``routes`` back as the mapping of task id to blockers.

        Args:
            routes (List[FixRoute]): The blockers each task fixes now.

        Returns:
            Dict[str, List[FixBlocker]]: The blockers of each task, in the list's order.
        """
        return {route.task_id: route.blockers for route in routes}

    @field_serializer("kept")
    def serialize_kept(self, kept: List[FixRoute]) -> Dict[str, List[FixBlocker]]:
        """Write ``kept`` back as the mapping of task id to blockers.

        Args:
            kept (List[FixRoute]): The blockers kept for each owner.

        Returns:
            Dict[str, List[FixBlocker]]: The blockers of each task, in the list's order.
        """
        return {route.task_id: route.blockers for route in kept}

    @property
    def empty(self) -> bool:
        """Tell whether there is no route, nothing kept and no assumption.

        Returns:
            bool: ``True`` when the routing holds nothing.
        """
        return not (self.routes or self.kept or self.assumptions)
