from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.inference.inference.inference import ConventionInference
from hscaffold.module.adoption.inference.rule.rule import InferredRuleMaker
from hscaffold.module.adoption.inference.tool.tool import InferenceToolChoice
from hscaffold.module.adoption.step.step import AdoptStep


class InferenceStep(AdoptStep):
    """Step of ``adopt`` that infers the code conventions with a read-only agent (UC-F2-05).

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.INFERENCE``.
        NOT_RUN_LINE (ClassVar[str]): The line written when the configuration switches the inference off.
        PROPOSED_LINE (ClassVar[str]): The sentence of the number of rules proposed, with ``count`` and ``label``.
        skip_reason (Optional[str]): Why no rule was inferred, read after the run.
        logger (Logger): Logger instance.

    Notes:
        - **No agent starts when the inference is switched off or no tool is available.**
        - The rules of the other sources in the state are always kept.
        - A skip leaves ``exit_code`` at success. An error of the inference that is no skip propagates.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.INFERENCE
    NOT_RUN_LINE: ClassVar[str] = "Inference not run, by configuration."
    PROPOSED_LINE: ClassVar[str] = "{count} rules inferred from the code {label}."

    def __init__(
        self,
        state: AdoptState,
        console: TerminalConsole,
        registry: Registry,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the step.

        Args:
            state (AdoptState): The state the steps of the flow share.
            console (TerminalConsole): The console the step talks to the person through.
            registry (Registry): The registry of packs and adapters.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__(state, console, registry)
        self.skip_reason: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _skip(self, reason: str) -> None:
        """Tell the person why no rule is inferred.

        Args:
            reason (str): Why the inference was skipped.
        """
        self.console.line(LineKind.SKIPPED, reason)
        self.logger.warning("Skipped the inference of the conventions: %s", reason)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        """Infer the conventions, add them to the rules of the state as proposed rules and say what was done.

        Raises:
            SEAgentWriteRefused: If the agent changed the project.
            SEScratchUnavailableError: If the throwaway area of the agent cannot be made.
            SEScratchFolderOutsideError: If the folder of the agent is not inside the project.
        """
        self.skip_reason = None
        if not self.state.inference.enabled:
            self.skip_reason = self.NOT_RUN_LINE
            self.console.line(LineKind.SKIPPED, self.NOT_RUN_LINE)
            self.logger.info("The inference of the conventions is switched off.")
            return
        choice = InferenceToolChoice(self.registry)
        adapter = await choice.choose(self.state.inference, self.state.scan)
        if adapter is None:
            self.skip_reason = choice.reason or InferenceToolChoice.NONE_FOUND
            self._skip(self.skip_reason)
            return
        inference = ConventionInference(self.state.root, adapter, self.state.inference)
        before = len(self.state.rules)
        self.state.rules = await inference.infer(self.state.scan, self.state.rules)
        self.skip_reason = inference.skip_reason
        if inference.skip_reason is not None:
            self._skip(inference.skip_reason)
            return
        count = len(self.state.rules) - before
        self.console.line(LineKind.DONE, self.PROPOSED_LINE.format(count=count, label=InferredRuleMaker.PROPOSED_LABEL))
        self.logger.info("Proposed %d rules inferred from the code.", count)
