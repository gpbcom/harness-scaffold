from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Type

# First-party imports
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.exception import SEAdoptionDuplicateStepError
from hscaffold.module.adoption.scan.step.step import ScanStep
from hscaffold.module.adoption.step.step import AdoptStep


class AdoptStepRegistry:
    """Registry of the steps of ``adopt``, one per stage.

    Attributes:
        STEPS (ClassVar[Tuple[Type[AdoptStep], ...]]): The steps of the flow, one per stage.
        by_stage (Dict[AdoptStage, Type[AdoptStep]]): The registered steps, by stage.
        logger (Logger): Logger instance.

    Notes:
        - **To add a step, a later ticket writes one class with its ``STAGE`` and adds one entry to ``STEPS``.** The
          scan and the other steps never change.
        - The steps run in the order of the members of ``AdoptStage``, whatever the order they were registered in.
    """

    STEPS: ClassVar[Tuple[Type[AdoptStep], ...]] = (ScanStep,)

    def __init__(self, steps: Optional[Sequence[Type[AdoptStep]]] = None, logger: Optional[Logger] = None) -> None:
        """Create the registry.

        Args:
            steps (Optional[Sequence[Type[AdoptStep]]]): The steps to register. ``STEPS`` when omitted.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.by_stage: Dict[AdoptStage, Type[AdoptStep]] = {}
        for step_class in self.STEPS if steps is None else steps:
            self.register(step_class)

    ############################
    # Publicly Exposed Methods #
    ############################

    def register(self, step_class: Type[AdoptStep]) -> None:
        """Register one step.

        Args:
            step_class (Type[AdoptStep]): The step to register.

        Raises:
            SEAdoptionDuplicateStepError: When its stage has a step already.
        """
        known = self.by_stage.get(step_class.STAGE)
        if known is not None:
            self.logger.error("Stage %s has the step %s already.", step_class.STAGE.value, known.__name__)
            raise SEAdoptionDuplicateStepError(
                f"The stage {step_class.STAGE.value} has the step {known.__name__} already.",
                f"Give {step_class.__name__} a stage of its own.",
            )
        self.by_stage[step_class.STAGE] = step_class
        self.logger.debug("Registered %s for the stage %s.", step_class.__name__, step_class.STAGE.value)

    def steps(self) -> List[Type[AdoptStep]]:
        """List the registered steps.

        Returns:
            List[Type[AdoptStep]]: The steps, in the order of the members of ``AdoptStage``.
        """
        return [self.by_stage[stage] for stage in AdoptStage if stage in self.by_stage]
