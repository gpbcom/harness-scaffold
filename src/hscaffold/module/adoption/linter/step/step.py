from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.linter.outcome.outcome import LinterOutcome
from hscaffold.model.module.adoption.scan.enums import ScanPart
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.enums import AdoptStage
from hscaffold.module.adoption.linter.extraction.extraction import LinterExtraction
from hscaffold.module.adoption.linter.view.view import LinterView
from hscaffold.module.adoption.scan.plugin.plugin import PluginRoll
from hscaffold.module.adoption.step.step import AdoptStep


class LinterStep(AdoptStep):
    """Second step of ``adopt``: extract the rules of the linter and formatter configuration.

    Attributes:
        STAGE (ClassVar[AdoptStage]): The stage the step performs, ``AdoptStage.LINTER``.
        outcome (LinterOutcome): What the step extracted, empty until it has run.
        logger (Logger): Logger instance.

    Notes:
        - The new rules are numbered on from the highest id of the state, and appended to its rules.
        - Without a scan in the state the step changes nothing.
    """

    STAGE: ClassVar[AdoptStage] = AdoptStage.LINTER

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
        self.outcome = LinterOutcome()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _first_number(self) -> int:
        """Give the number the first new rule takes.

        Returns:
            int: One more than the highest number of the rules of the state, 1 without any.
        """
        numbers = [int(rule.id.split("-")[1]) for rule in self.state.rules]
        self.logger.debug("The state holds %d rules.", len(numbers))
        return max(numbers) + 1 if numbers else 1

    def _build(self, name: str, plugin: type) -> LanguagePack:
        """Build one pack.

        Args:
            name (str): The registered name.
            plugin (type): The class of the pack.

        Returns:
            LanguagePack: The pack.
        """
        self.logger.debug("Building the language pack %s.", name)
        return plugin()

    def _pack(self, name: str, pack: LanguagePack) -> LanguagePack:
        """Give a pack as it is.

        Args:
            name (str): The registered name.
            pack (LanguagePack): The pack.

        Returns:
            LanguagePack: The same pack.
        """
        self.logger.debug("Kept the language pack %s.", name)
        return pack

    def _packs(self, findings: List[LanguageFinding]) -> List[Tuple[LanguageFinding, LanguagePack]]:
        """Pair each finding with its pack.

        Args:
            findings (List[LanguageFinding]): The languages the scan found.

        Returns:
            List[Tuple[LanguageFinding, LanguagePack]]: The pairs, without the languages whose pack failed to load.
        """
        roll: PluginRoll[LanguagePack] = PluginRoll(
            self.registry, RegistryKind.LANGUAGE_PACK, ScanPart.LANGUAGE, self._build
        )
        packs = dict(roll.ask(self._pack))
        self.logger.debug("Loaded %d packs for %d languages.", len(packs), len(findings))
        return [(finding, packs[finding.id]) for finding in findings if finding.id in packs]

    ############################
    # Publicly Exposed Methods #
    ############################

    async def perform(self) -> None:
        """Extract the rules, keep them in the state and display them."""
        if self.state.scan is None:
            self.logger.warning("There is no scan in the state, so no rule is extracted.")
            return
        packs = self._packs(self.state.scan.languages)
        outcome = LinterExtraction(self.state.root).extract(packs, self._first_number())
        self.outcome = outcome
        self.state.rules = list(self.state.rules) + outcome.rules
        LinterView(self.console).display(outcome)
        self.logger.info("Extracted %d rules from the linter configuration.", len(outcome.rules))
