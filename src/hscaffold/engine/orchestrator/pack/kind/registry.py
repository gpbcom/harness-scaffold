from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackStepKindUnknown
from hscaffold.model.engine.orchestrator.pack.enums import StepKind


class StepKindRegistry:
    """The registry of the step kinds the engine's code knows (I-T06-01 ``step_kinds()``).

    Attributes:
        KINDS (ClassVar[Tuple[StepKind, ...]]): The step kinds, in their order.
        logger (Logger): The logger.
    """

    KINDS: ClassVar[Tuple[StepKind, ...]] = (
        StepKind.RUN_AGENT,
        StepKind.RUN_COMMAND,
        StepKind.INTEGRATE_HANDOFFS,
        StepKind.RUN_GATE,
        StepKind.STOP_FOR_PERSON,
        StepKind.COMMIT_AND_PUBLISH,
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the registry.

        Args:
            logger (Optional[Logger]): The logger, the module's by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def step_kinds(self) -> List[StepKind]:
        """List the step kinds the engine knows.

        Returns:
            List[StepKind]: A new list, in the order of ``KINDS``.
        """
        return list(self.KINDS)

    def require(self, name: str) -> StepKind:
        """Find the step kind of one name.

        Args:
            name (str): The kind's value, in kebab-case.

        Returns:
            StepKind: The member whose value is ``name``.

        Raises:
            SEWorkflowPackStepKindUnknown: If the registry has no kind of that name.
        """
        for kind in self.KINDS:
            if kind.value == name:
                self.logger.debug("Found the step kind %s.", kind.value)
                return kind
        self.logger.error("Unknown step kind %r.", name)
        known = ", ".join(kind.value for kind in self.KINDS)
        raise SEWorkflowPackStepKindUnknown(f"Unknown step kind: {name!r}.", f"Use one of {known}.")
