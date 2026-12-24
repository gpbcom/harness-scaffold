from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional, Type

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.step.step import AdoptStep


class AdoptStepFactory(RunnableFactory[AdoptStep]):
    """Factory that builds one step of ``adopt``.

    Attributes:
        step_class (Type[AdoptStep]): The concrete step to build.
        state (AdoptState): The state the steps of the flow share.
        console (TerminalConsole): The console the step talks to the person through.
        registry (Registry): The registry of packs and adapters.
        options (AdoptOptions): The options of the command, set on every step built.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        step_class: Type[AdoptStep],
        state: AdoptState,
        console: TerminalConsole,
        registry: Registry,
        options: Optional[AdoptOptions] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            step_class (Type[AdoptStep]): The concrete step to build.
            state (AdoptState): The state the steps of the flow share.
            console (TerminalConsole): The console the step talks to the person through.
            registry (Registry): The registry of packs and adapters.
            options (Optional[AdoptOptions]): The options of the command, the default ones when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.step_class = step_class
        self.state = state
        self.console = console
        self.registry = registry
        self.options = options if options else AdoptOptions()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> AdoptStep:
        """Build a new step.

        Returns:
            AdoptStep: A new step, not yet initialised.
        """
        self.logger.debug("Creating a step of class %s.", self.step_class.__name__)
        step = self.step_class(self.state, self.console, self.registry)
        step.options = self.options
        return step
