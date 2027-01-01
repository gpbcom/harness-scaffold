"""The layering of workflow packs, which keeps every control of the person (BR-F5-12)."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.engine.managed.layer.base import PackLayering
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError, SEPackLayerControlError
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.policy.policy import LayerPolicy
from hscaffold.model.engine.orchestrator.pack.enums import StepKind
from hscaffold.model.engine.orchestrator.pack.exception import SEWorkflowPackRemovesControl
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack


class WorkflowPackLayering(PackLayering[WorkflowPack]):
    """The layering of workflow packs: the items are the steps, by name.

    Attributes:
        OPERATIONS (ClassVar[Tuple[LayerOperation, ...]]): The operations an extension may use.
        SETTINGS (ClassVar[Tuple[str, ...]]): The settings of a step a ``change`` may set.
        CONTROL_KINDS (ClassVar[Tuple[StepKind, ...]]): The kinds of the steps that are controls of the person.
        logger (Logger): The logger of the layering.

    Notes:
        - A step of a control kind cannot be removed or replaced.
        - The resolved pack is validated whole, so that added or moved steps cannot lose a control.
    """

    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (
        LayerOperation.ADD,
        LayerOperation.REPLACE,
        LayerOperation.CHANGE,
        LayerOperation.REMOVE,
    )
    SETTINGS: ClassVar[Tuple[str, ...]] = (
        "agent-kind",
        "tier",
        "reasoning",
        "max-turns",
        "max-agents",
        "timeout-s",
        "lenses",
        "rounds",
    )
    CONTROL_KINDS: ClassVar[Tuple[StepKind, ...]] = (
        StepKind.STOP_FOR_PERSON,
        StepKind.RUN_GATE,
        StepKind.COMMIT_AND_PUBLISH,
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the layering of workflow packs.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def items(self, pack: WorkflowPack, origin: str) -> List[PackItem]:
        """Split a workflow pack into its steps.

        Args:
            pack (WorkflowPack): The pack.
            origin (str): The name of the pack.

        Returns:
            List[PackItem]: One item for each step, keyed by its name, in step order.
        """
        items = [
            PackItem.model_validate(
                {
                    "key": step.name,
                    "fields": step.model_dump(mode="json", by_alias=True, exclude_none=True),
                    "origin": origin,
                }
            )
            for step in pack.steps
        ]
        self.logger.debug("Split pack %s into %d steps.", origin, len(items))
        return items

    def policy(self, base: Sequence[PackItem]) -> LayerPolicy:
        """Say what an extension of these steps may change.

        Args:
            base (Sequence[PackItem]): The steps the extension applies to.

        Returns:
            LayerPolicy: The operations and settings of a workflow, the control steps protected.
        """
        controls = [kind.value for kind in self.CONTROL_KINDS]
        protected = [item.key for item in base if item.serialize_fields(item.fields).get("kind") in controls]
        self.logger.debug("Protected the control steps: %s.", ", ".join(protected))
        return LayerPolicy(operations=list(self.OPERATIONS), settings=list(self.SETTINGS), protected=protected)

    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> WorkflowPack:
        """Build the resolved workflow pack of an extension from its steps.

        Args:
            extension (PackExtension): The extension that names the pack.
            items (Sequence[PackItem]): The resolved steps.

        Returns:
            WorkflowPack: The pack, validated whole.

        Raises:
            SEPackLayerChangeError: If the steps make no valid pack.
            SEPackLayerControlError: If the steps remove a control of the person.
        """
        raw = {
            "name": extension.name,
            "version": extension.version,
            "engine": extension.engine,
            "steps": [item.serialize_fields(item.fields) for item in items],
        }
        try:
            resolved = WorkflowPack.model_validate(raw)
        except SEWorkflowPackRemovesControl as error:
            self.logger.error("Refused pack %s: it removes a control of the person.", extension.name)
            raise SEPackLayerControlError(
                f"The resolved pack {extension.name!r} removes a control of the person.",
                "Keep the stops, the gates and the commit where the base has them.",
            ) from error
        except (SEInvalidModelException, ValidationError) as error:
            self.logger.error("Refused pack %s: %s.", extension.name, type(error).__name__)
            raise SEPackLayerChangeError(
                f"The resolved pack {extension.name!r} is no valid workflow pack.",
                "Correct the settings and steps of its changes.",
            ) from error
        self.logger.debug("Built pack %s of %d steps.", extension.name, len(items))
        return resolved
