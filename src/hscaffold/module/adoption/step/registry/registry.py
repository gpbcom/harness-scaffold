from __future__ import annotations

# Standard library imports
from importlib import import_module
from inspect import getmembers, isclass
from logging import Logger, getLogger
from types import ModuleType
from typing import ClassVar, Dict, List, Optional, Sequence, Type

# First-party imports
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.exception import SEAdoptionDuplicateStepError, SEAdoptionMissingStepError
from hscaffold.module.adoption.step.step import AdoptStep


class AdoptStepRegistry:
    """Registry of the steps of ``adopt``, one per stage.

    Attributes:
        MODULE (ClassVar[str]): The module of a stage's step, with ``{stage}`` for the stage's value.
        by_stage (Dict[AdoptStage, Type[AdoptStep]]): The registered steps, by stage.
        logger (Logger): Logger instance.

    Notes:
        - **To add a step, a later ticket writes one class with its ``STAGE`` in the module ``MODULE`` names for that
          stage (``hscaffold/module/adoption/<stage>/step/step.py``).** The registry finds it there, so the registry,
          the flow, the scan and the other steps never change, and tickets that add steps share no file.
        - A stage whose module does not exist has no step yet and is left out. A module that exists but holds no step
          of its stage is refused (``SEAdoptionMissingStepError``).
        - The steps run in the order of the members of ``AdoptStage``, whatever the order they were registered in.
    """

    MODULE: ClassVar[str] = "hscaffold.module.adoption.{stage}.step.step"

    def __init__(self, steps: Optional[Sequence[Type[AdoptStep]]] = None, logger: Optional[Logger] = None) -> None:
        """Create the registry.

        Args:
            steps (Optional[Sequence[Type[AdoptStep]]]): The steps to register. The steps found in the module of each
                stage when omitted.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.by_stage: Dict[AdoptStage, Type[AdoptStep]] = {}
        for step_class in self._found() if steps is None else steps:
            self.register(step_class)

    ############################
    # Internal Helpers Methods #
    ############################

    def _found(self) -> List[Type[AdoptStep]]:
        """Find the step of every stage that has one.

        Returns:
            List[Type[AdoptStep]]: The steps found, in the order of the members of ``AdoptStage``.
        """
        found: List[Type[AdoptStep]] = []
        for stage in AdoptStage:
            module = self._module(stage)
            if module is not None:
                found.append(self._step_of(stage, module))
        self.logger.debug("Found %d steps of the adoption.", len(found))
        return found

    def _module(self, stage: AdoptStage) -> Optional[ModuleType]:
        """Import the module of one stage's step.

        Args:
            stage (AdoptStage): The stage.

        Returns:
            Optional[ModuleType]: The module, or ``None`` when the stage has no module yet.

        Raises:
            ModuleNotFoundError: When the module exists but imports a module that does not.
        """
        name = self.MODULE.format(stage=stage.value)
        try:
            module = import_module(name)
        except ModuleNotFoundError as error:
            if error.name and name.startswith(error.name):
                self.logger.debug("The stage %s has no step yet.", stage.value)
                return None
            self.logger.error("The step of the stage %s imports a missing module.", stage.value)
            raise
        self.logger.debug("Imported %s for the stage %s.", name, stage.value)
        return module

    def _step_of(self, stage: AdoptStage, module: ModuleType) -> Type[AdoptStep]:
        """Return the step of one stage that its module defines.

        Args:
            stage (AdoptStage): The stage.
            module (ModuleType): The module of the stage's step.

        Returns:
            Type[AdoptStep]: The step of the stage.

        Raises:
            SEAdoptionMissingStepError: When the module defines no step of that stage.
        """
        for _, value in getmembers(module, isclass):
            if issubclass(value, AdoptStep) and value.__module__ == module.__name__ and stage == value.STAGE:
                self.logger.debug("The step of the stage %s is %s.", stage.value, value.__name__)
                return value
        self.logger.error("The module %s holds no step of the stage %s.", module.__name__, stage.value)
        raise SEAdoptionMissingStepError(
            f"The module {module.__name__} holds no step of the stage {stage.value}.",
            f"Write one class there that subclasses AdoptStep with the STAGE {stage.value}.",
        )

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
