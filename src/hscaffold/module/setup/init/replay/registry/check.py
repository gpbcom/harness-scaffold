from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.extension.registry.exception import SERegistryUnknownNameError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.language.exception import SELanguageConfigUnknownToolchain
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.init.replay.exception import SESetupReplayUnknownNameError
from hscaffold.module.setup.init.summary.summary import SummaryBuilder


class RegistryCheck:
    """Step 3 of the replay: every name of harness.yaml is installed and every toolchain is declared.

    Attributes:
        LANGUAGES_FIELD (ClassVar[str]): The name of the languages key, used in messages.
        AI_TOOLS_FIELD (ClassVar[str]): The name of the AI tools key, used in messages.
        registry (Registry): The registry the names are looked up in.
        packs (PackSet): The language packs of a configuration.
        builder (SummaryBuilder): The builder of the toolchains of the packs.
        logger (Logger): Logger instance.

    Notes:
        - The Git host and the project-management tool are not looked up: their adapters come in P4.
    """

    LANGUAGES_FIELD: ClassVar[str] = "languages"
    AI_TOOLS_FIELD: ClassVar[str] = "ai-tools"

    def __init__(
        self,
        registry: Optional[Registry] = None,
        packs: Optional[PackSet] = None,
        builder: Optional[SummaryBuilder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check.

        Args:
            registry (Optional[Registry]): The registry. ``None`` means a default registry.
            packs (Optional[PackSet]): The pack set. ``None`` means one built on the registry.
            builder (Optional[SummaryBuilder]): The summary builder. ``None`` means a default one.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when it is ``None``.
        """
        self.registry = registry if registry else Registry()
        self.packs = packs if packs else PackSet(self.registry)
        self.builder = builder if builder else SummaryBuilder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, field: str, name: str, error: SERegistryUnknownNameError) -> SESetupReplayUnknownNameError:
        """Log an unknown name and build the exception that reports it.

        Args:
            field (str): The key of harness.yaml that holds the name.
            name (str): The unknown name.
            error (SERegistryUnknownNameError): The error of the registry.

        Returns:
            SESetupReplayUnknownNameError: The exception to raise.
        """
        return SESetupReplayUnknownNameError(
            f"Invalid {field}: {name!r}. "  # noqa: E501
            f"{error.cause}",
            error.action,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def check_names(self, config: HarnessConfig) -> Dict[str, List[str]]:
        """Check the names and the toolchains of a configuration, reading and writing no file.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            Dict[str, List[str]]: Each pack id mapped to its declared toolchains, the default first.

        Raises:
            SESetupReplayUnknownNameError: When a language or an AI tool is not installed.
            SELanguageConfigUnknownToolchain: When a toolchain is not one the pack declares.
        """
        for pack_id, _ in self.packs.entries(config):
            try:
                self.registry.check(RegistryKind.LANGUAGE_PACK, pack_id)
            except SERegistryUnknownNameError as error:
                self.logger.error("The name %r of %s is not installed.", pack_id, self.LANGUAGES_FIELD)
                raise self._refuse(self.LANGUAGES_FIELD, pack_id, error) from error
        for tool in config.ai_tools:
            try:
                self.registry.check(RegistryKind.AI_TOOL, tool.id.value)
            except SERegistryUnknownNameError as error:
                self.logger.error("The name %r of %s is not installed.", tool.id.value, self.AI_TOOLS_FIELD)
                raise self._refuse(self.AI_TOOLS_FIELD, tool.id.value, error) from error
        toolchains = self.builder.toolchains(self.packs.packs(config))
        try:
            config.check_toolchains(toolchains)
        except SELanguageConfigUnknownToolchain as error:
            self.logger.error("A toolchain of harness.yaml is not declared: %s", type(error).__name__)
            raise
        self.logger.info("Checked %d languages and %d AI tools.", len(toolchains), len(config.ai_tools))
        return toolchains
