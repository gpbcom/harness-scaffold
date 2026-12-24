from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.engine.orchestrator.pack.check.exception import SEWorkflowPackCheckHeadlessMissing
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack


class PackCapabilityCheck:
    """The lacks a workflow pack meets on one AI coding tool (REQ-T05-07, REQ-T05-09).

    Attributes:
        REPLACEMENT (ClassVar[str]): The replacement of a lack the adapter does not list itself.
        MESSAGE (ClassVar[str]): The message of a lack the adapter does not list itself.
        adapter (AiToolAdapter): The adapter of the AI coding tool.
        logger (Logger): Logger of the check.
    """

    REPLACEMENT: ClassVar[str] = "Nothing replaces it, so the steps that need it run without it."
    MESSAGE: ClassVar[str] = "{name} lacks {capability}, which the workflow pack {pack} needs."

    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            adapter (AiToolAdapter): The adapter of the AI coding tool.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.adapter = adapter
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def needs(self, pack: WorkflowPack) -> List[AdapterCapability]:
        """List the capabilities the steps of a pack need.

        Args:
            pack (WorkflowPack): The workflow pack.

        Returns:
            List[AdapterCapability]: Each capability once, in order of first appearance.
        """
        found = list(dict.fromkeys(capability for step in pack.steps for capability in step.capabilities))
        self.logger.debug("The workflow pack %s needs %d capabilities.", pack.name, len(found))
        return found

    def lacks(self, pack: WorkflowPack) -> List[Lack]:
        """List what a pack needs and the tool lacks.

        Args:
            pack (WorkflowPack): The workflow pack.

        Returns:
            List[Lack]: One lack per needed capability the tool lacks, in the order of ``needs``. It is the
                adapter's own lack when it lists one.
        """
        listed: Dict[AdapterCapability, Lack] = {lack.capability: lack for lack in self.adapter.lacks()}
        found: List[Lack] = []
        for capability in self.needs(pack):
            if capability in self.adapter.CAPABILITIES:
                continue
            lack = listed.get(capability) or Lack(
                capability=capability,
                replacement=self.REPLACEMENT,
                message=self.MESSAGE.format(
                    name=self.adapter.DISPLAY_NAME, capability=capability.value, pack=pack.name
                ),
            )
            self.logger.warning(
                "%s lacks %s, which the workflow pack %s needs.", self.adapter.ID, capability.value, pack.name
            )
            found.append(lack)
        return found

    def ensure_startable(self, pack: WorkflowPack) -> List[Lack]:
        """Give the lacks of a run that may start.

        Args:
            pack (WorkflowPack): The workflow pack.

        Returns:
            List[Lack]: The lacks of ``lacks``.

        Raises:
            SEWorkflowPackCheckHeadlessMissing: If the pack needs a headless mode that the tool lacks.
        """
        found = self.lacks(pack)
        if any(lack.capability is AdapterCapability.HEADLESS for lack in found):
            self.logger.error("%s cannot run the workflow pack %s headless.", self.adapter.ID, pack.name)
            raise SEWorkflowPackCheckHeadlessMissing(
                f"{self.adapter.DISPLAY_NAME} has no headless mode, which the workflow pack {pack.name} needs.",
                "Choose an AI coding tool with a headless mode, or a workflow pack that needs none.",
            )
        self.logger.info("The workflow pack %s may start on %s.", pack.name, self.adapter.ID)
        return found
