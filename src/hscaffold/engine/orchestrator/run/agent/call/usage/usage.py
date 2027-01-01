from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional

# First-party imports
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.engine.orchestrator.run.journal.call.usage.usage import CallUsage
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog


class CallUsageMeter:
    """The tokens and the cost of one call over its attempts.

    Attributes:
        catalog(Optional[ProviderCatalog]): The provider's catalogue, whose prices stand in for costs not reported.
        outputs (List[AgentOutput]): The output of each attempt added so far.
        logger (Logger): The logger of the meter.

    Notes:
        - A cost is the one the tool reported, else one computed from the catalogue's prices, else not known.
        - **A cost is never estimated.** An output gives one token count per model, so a catalogue price applies only
          when the input and output prices of the model are both known and equal.
    """

    def __init__(self, catalog: Optional[ProviderCatalog] = None, logger: Optional[Logger] = None) -> None:
        """Create the meter of one call.

        Args:
            catalog(Optional[ProviderCatalog]): The provider's catalogue, or ``None`` without one.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.catalog = catalog
        self.outputs: List[AgentOutput] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _tokens(self) -> Optional[List[CountEntry]]:
        """Sum the tokens per model of the outputs that report tokens.

        Returns:
            Optional[List[CountEntry]]: One entry per model name, in the order of first appearance, or ``None`` when no
                output reports any.
        """
        reported = [output.tokens for output in self.outputs if output.tokens is not None]
        if not reported:
            self.logger.debug("No attempt reports tokens, so they are not known.")
            return None
        totals: Dict[str, int] = {}
        for tokens in reported:
            for entry in tokens:
                totals[entry.key] = totals.get(entry.key, 0) + entry.count
        self.logger.debug("Summed the tokens of %d of %d attempts.", len(reported), len(self.outputs))
        return [CountEntry(key=model, count=count) for model, count in totals.items()]

    def _prices(self) -> Dict[str, float]:
        """Find the models of the catalogue that have one price for every token.

        Returns:
            Dict[str, float]: The price of a token in US dollars, per model whose two prices are known and equal.
        """
        models = self.catalog.models if self.catalog else []
        prices = {
            model.name: model.input_usd_per_token
            for model in models
            if model.input_usd_per_token is not None and model.input_usd_per_token == model.output_usd_per_token
        }
        self.logger.debug("The catalogue gives one price per token for %d models.", len(prices))
        return prices

    def _cost(self, tokens: Optional[List[CountEntry]]) -> Optional[float]:
        """Give the reported cost, else the one the catalogue's prices give.

        Args:
            tokens (Optional[List[CountEntry]]): The summed tokens per model, or ``None`` when not known.

        Returns:
            Optional[float]: The cost in US dollars, or ``None`` when not known.
        """
        reported = [output.cost_usd for output in self.outputs if output.cost_usd is not None]
        if self.outputs and len(reported) == len(self.outputs):
            self.logger.debug("Took the cost every attempt reports.")
            return sum(reported)
        if tokens is None:
            self.logger.debug("The cost is not known: it is not reported and there are no tokens to price.")
            return None
        prices = self._prices()
        if any(entry.key not in prices for entry in tokens):
            self.logger.debug("The cost is not known: a model has no price that applies to all its tokens.")
            return None
        self.logger.debug("Computed the cost from the catalogue's prices.")
        return sum(entry.count * prices[entry.key] for entry in tokens)

    ############################
    # Publicly Exposed Methods #
    ############################

    def add(self, output: AgentOutput) -> None:
        """Keep the output of one attempt.

        Args:
            output (AgentOutput): The output of the attempt, added once.
        """
        self.outputs.append(output)

    def usage(self) -> CallUsage:
        """Give the tokens and the cost of the attempts added so far.

        Returns:
            CallUsage: The tokens per model and the cost in US dollars, each ``None`` when not known.
        """
        tokens = self._tokens()
        usage = CallUsage(tokens=tokens, cost=self._cost(tokens))
        self.logger.debug("Measured the usage of the call over %d attempts.", len(self.outputs))
        return usage
