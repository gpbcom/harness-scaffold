from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, Optional

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class StandInCatalogToolAdapter(StandInAiToolAdapter):
    """A stand-in adapter that reads a catalogue given by the test.

    Attributes:
        provider_catalog (Optional[ProviderCatalog]): The catalogue ``catalog`` returns.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        catalog: Optional[ProviderCatalog],
        tier_models: Optional[Dict[AgentTier, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(tier_models=tier_models)
        self.logger = logger if logger else getLogger(__name__)
        self.provider_catalog = catalog

    def catalog(self) -> Optional[ProviderCatalog]:
        return self.provider_catalog
