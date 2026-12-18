from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.model.extension.registry.enums import RegistryKind


class PackTreeLanguages:
    """Asks every language pack of the registry for the languages whose syntax trees a rule can query.

    Attributes:
        registry (Registry): The registry that lists the language packs.
        logger (Logger): Logger instance.

    Notes:
        - The engine names no language: the packs say which ones there are.
    """

    def __init__(self, registry: Optional[Registry] = None, logger: Optional[Logger] = None) -> None:
        """Create the lookup.

        Args:
            registry (Optional[Registry]): The registry to ask, a new ``Registry`` by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.registry = registry if registry else Registry()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def languages(self) -> List[TreeLanguage]:
        """List the tree languages of every language pack the registry lists.

        Returns:
            List[TreeLanguage]: The languages, the packs in the order of the registry and each pack's own order.

        Notes:
            - A registered class that is no ``LanguagePack`` subclass is skipped, after a warning.
        """
        found: List[TreeLanguage] = []
        for name in self.registry.names(RegistryKind.LANGUAGE_PACK):
            implementation = self.registry.get(RegistryKind.LANGUAGE_PACK, name)
            if not (isinstance(implementation, type) and issubclass(implementation, LanguagePack)):
                self.logger.warning("The registered pack %s is no language pack, so it is skipped.", name)
                continue
            declared = implementation().tree_languages()
            self.logger.debug("The pack %s declares %d tree languages.", name, len(declared))
            found.extend(declared)
        return found
