from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.module.adoption.inference.config.config import InferenceConfig
from hscaffold.model.module.adoption.scan.result.result import ScanResult


class InferenceToolChoice:
    """Choice of the AI coding tool that runs the inference, from the configuration or the scan (REQ-T06-02).

    Attributes:
        NONE_FOUND (ClassVar[str]): The reason when there is no candidate.
        UNREGISTERED (ClassVar[str]): The reason of a tool with no adapter, ``{name}`` standing for its id.
        MISSING (ClassVar[str]): The reason of a tool that is not installed, ``{name}`` standing for its display
            name and ``{executable}`` for its executable.
        NOT_HEADLESS (ClassVar[str]): The reason of a tool that needs a person, ``{name}`` standing for its
            display name.
        registry (Registry): The registry of the adapters.
        reason (Optional[str]): Why no tool was chosen, read after ``choose``.
        logger (Logger): The logger of the choice.
    """

    NONE_FOUND: ClassVar[str] = (
        "No AI coding tool was found for this project.\n"
        "Install one and sign in to it, then name it with the ai-tool setting."
    )
    UNREGISTERED: ClassVar[str] = (
        "The AI coding tool {name} has no installed adapter.\n"
        "Install its adapter, or name another tool with the ai-tool setting."
    )
    MISSING: ClassVar[str] = (
        "The AI coding tool {name} is not installed.\n"
        "Install it so that {executable} is on PATH, sign in to it, then run again."
    )
    NOT_HEADLESS: ClassVar[str] = (
        "The AI coding tool {name} cannot run without a person.\nName another tool with the ai-tool setting."
    )

    def __init__(self, registry: Registry, logger: Optional[Logger] = None) -> None:
        """Create the choice.

        Args:
            registry (Registry): The registry of the adapters.
            logger (Optional[Logger]): The logger of the choice.
        """
        self.registry = registry
        self.reason: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _candidates(self, config: InferenceConfig, scan: Optional[ScanResult]) -> List[str]:
        """List the ids of the tools that may run the inference.

        Args:
            config (InferenceConfig): The settings of the inference.
            scan (Optional[ScanResult]): The scan of the project, ``None`` when there is none.

        Returns:
            List[str]: The configured tool alone, else the registered tools of the scan in their order.
        """
        if config.ai_tool is not None:
            self.logger.debug("The configuration names the tool %s.", config.ai_tool)
            return [config.ai_tool]
        registered = self.registry.names(RegistryKind.AI_TOOL)
        found = [tool.id for tool in scan.ai_tools if tool.id in registered] if scan is not None else []
        self.logger.debug("The scan gives %d registered tools.", len(found))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    async def choose(self, config: InferenceConfig, scan: Optional[ScanResult]) -> Optional[AiToolAdapter]:
        """Choose the first candidate that is installed and runs without a person.

        Args:
            config (InferenceConfig): The settings of the inference.
            scan (Optional[ScanResult]): The scan of the project, ``None`` when there is none.

        Returns:
            Optional[AiToolAdapter]: The adapter of the tool, or ``None`` with ``reason`` set.
        """
        self.reason = None
        registered = self.registry.names(RegistryKind.AI_TOOL)
        reasons: List[str] = []
        for name in self._candidates(config, scan):
            if name not in registered:
                self.logger.warning("The tool %s has no adapter.", name)
                reasons.append(self.UNREGISTERED.format(name=name))
                continue
            adapter: AiToolAdapter = self.registry.get(RegistryKind.AI_TOOL, name)()
            availability = await adapter.check_available()
            if availability.installed and availability.headless:
                self.logger.info("Chose the tool %s for the inference.", name)
                return adapter
            template = self.NOT_HEADLESS if availability.installed else self.MISSING
            reasons.append(template.format(name=adapter.DISPLAY_NAME, executable=adapter.executable))
        self.reason = "\n".join(reasons) if reasons else self.NONE_FOUND
        self.logger.warning("No tool was chosen for the inference.")
        return None
