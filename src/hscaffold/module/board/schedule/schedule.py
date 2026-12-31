from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.module.board.schedule.catalog.catalog import BoardScheduleCatalog
from hscaffold.model.module.board.schedule.guide.guide import ScheduleGuide
from hscaffold.module.board.schedule.catalog.catalog import BoardScheduleCatalogSection
from hscaffold.module.board.schedule.exception import SEScheduleCloudRefusedError, SEScheduleNoSchedulerError


class BoardSchedule:
    """Guide the person to create the scheduled babysit task in each app that has a scheduler (REQ-T13-12).

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        FOLDER_SENTENCE (ClassVar[str]): Says which folder the task runs in.
        SKILL (ClassVar[str]): The skill the person calls by hand when no task can be scheduled.
        root (Path): The project root.
        adapters (Optional[Sequence[AiToolAdapter]]): The chosen AI coding tools, read on first use when not given.
        catalog(Optional[BoardScheduleCatalog]): The data of the task, read on first use when not given.
        console (TerminalConsole): The console the guides are printed through.
        logger (Logger): The logger of the schedule.

    Notes:
        - **No file is written, no process is started and no network connection is opened**: the person creates the
          task in the app.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    FOLDER_SENTENCE: ClassVar[str] = (
        "Run it in the project's folder, not in an app worktree: the engine makes its own worktrees."
    )
    SKILL: ClassVar[str] = "board-babysit"

    def __init__(
        self,
        root: Path,
        adapters: Optional[Sequence[AiToolAdapter]] = None,
        catalog: Optional[BoardScheduleCatalog] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the schedule.

        Args:
            root (Path): The project root.
            adapters (Optional[Sequence[AiToolAdapter]]): The AI coding tools, those chosen at the project scope of
                the root's ``harness.yaml`` when ``None``.
            catalog(Optional[BoardScheduleCatalog]): The data of the task, the shipped section when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, the module's own when ``None``.
        """
        self.root = root
        self.adapters = adapters
        self.catalog = catalog
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _adapters(self) -> Sequence[AiToolAdapter]:
        """List the AI coding tools, reading ``harness.yaml`` on first use.

        Returns:
            Sequence[AiToolAdapter]: The adapters, in configuration order.

        Raises:
            SEHarnessFileError: When ``harness.yaml`` is missing, unreadable or unparsable.
            SEInvalidHarnessConfigException: When ``harness.yaml`` is invalid.
        """
        if self.adapters is None:
            self.logger.debug("Choosing the AI tools of %s.", self.CONFIG_FILE)
            config = HarnessConfigFile().load(self.root / self.CONFIG_FILE)
            self.adapters = AdapterLookup().ai_tools(config, AiToolScope.PROJECT, None)
        return self.adapters

    def _catalog(self) -> BoardScheduleCatalog:
        """Give the data of the task, reading the shipped section on first use.

        Returns:
            BoardScheduleCatalog: The data of the task.

        Raises:
            SEScheduleCatalogUnreadableError: When the shipped section cannot be read.
        """
        if self.catalog is None:
            self.logger.debug("Reading the data of the scheduled task.")
            self.catalog = BoardScheduleCatalogSection().read()
        return self.catalog

    ############################
    # Publicly Exposed Methods #
    ############################

    def guides(self, tool: Optional[str] = None) -> List[ScheduleGuide]:
        """Build one guide per AI coding tool that names a scheduler.

        Args:
            tool (Optional[str]): The id of the only tool to guide, every tool when ``None``.

        Returns:
            List[ScheduleGuide]: The guides, in adapter order.

        Raises:
            SEScheduleNoSchedulerError: When no guide is left.
            SEScheduleCatalogUnreadableError: When the shipped section cannot be read.
            SEHarnessFileError: When ``harness.yaml`` is missing, unreadable or unparsable.
            SEInvalidHarnessConfigException: When ``harness.yaml`` is invalid.
        """
        found: List[ScheduleGuide] = []
        for adapter in self._adapters():
            if tool is not None and tool != adapter.ID:
                continue
            profile = adapter.desktop_profile()
            if profile.scheduler is None:
                self.logger.debug("%s names no scheduler.", adapter.ID)
                continue
            catalog = self._catalog()
            found.append(
                ScheduleGuide.model_validate(
                    {
                        "tool": adapter.ID,
                        "display_name": adapter.DISPLAY_NAME,
                        "scheduler": profile.scheduler,
                        "steps": profile.scheduler_steps,
                        "task_name": catalog.task_name,
                        "prompt": catalog.prompt,
                        "folder": str(self.root.resolve()),
                        "schedule": catalog.schedule,
                        "permissions": catalog.permissions,
                        "always_allow": catalog.always_allow,
                    }
                )
            )
        if not found:
            self.logger.error("No chosen AI tool names a scheduler.")
            raise SEScheduleNoSchedulerError(
                f"No chosen AI tool names a scheduler, which is the lack {AdapterCapability.SCHEDULED_RUN.value}.",
                f"Call the {self.SKILL} skill by hand.",
            )
        self.logger.debug("Built %d guides.", len(found))
        return found

    def lines(self, guide: ScheduleGuide) -> List[str]:
        """Write the text shown for one guide.

        Args:
            guide (ScheduleGuide): The guide.

        Returns:
            List[str]: The task, the folder advice, the numbered steps, the permission prompts and the advice on
                what to always allow.
        """
        if guide.always_allow:
            advice = f"Choose always allow for these commands only: {', '.join(guide.always_allow)}."
        else:
            advice = "Do not choose always allow for any command."
        self.logger.debug("Writing the guide of %s.", guide.tool)
        return [
            f"{guide.display_name}: {guide.scheduler}",
            f"Task name: {guide.task_name}",
            f"Prompt: {guide.prompt}",
            f"Folder: {guide.folder}",
            f"Schedule: {guide.schedule}",
            self.FOLDER_SENTENCE,
            "Steps:",
            *[f"{number}. {step}" for number, step in enumerate(guide.steps, start=1)],
            "Permission prompts of the first run:",
            *[f"- {permission}" for permission in guide.permissions],
            advice,
        ]

    def refuse_cloud(self) -> None:
        """Refuse a task that would run in the cloud.

        Raises:
            SEScheduleCloudRefusedError: Always, with the reason of the catalogue.
            SEScheduleCatalogUnreadableError: When the shipped section cannot be read.
        """
        reason = self._catalog().cloud_reason
        self.logger.error("Refused a cloud scheduled task.")
        raise SEScheduleCloudRefusedError(
            reason,
            f"This is the lack {AdapterCapability.SCHEDULED_RUN.value}: call the {self.SKILL} skill by hand.",
        )

    def show(self, tool: Optional[str] = None, cloud: bool = False) -> int:
        """Print the guides, or refuse a cloud task.

        Args:
            tool (Optional[str]): The id of the only tool to guide, every tool when ``None``.
            cloud (bool): Whether the person asks for a cloud task.

        Returns:
            int: ``0`` once every guide is printed.

        Raises:
            SEScheduleCloudRefusedError: When ``cloud`` is set.
            SEScheduleNoSchedulerError: When no guide is left.
            SEScheduleCatalogUnreadableError: When the shipped section cannot be read.
            SEHarnessFileError: When ``harness.yaml`` is missing, unreadable or unparsable.
            SEInvalidHarnessConfigException: When ``harness.yaml`` is invalid.
        """
        if cloud:
            self.refuse_cloud()
        guides = self.guides(tool)
        for guide in guides:
            for line in self.lines(guide):
                self.console.text(line)
        self.logger.info("Showed %d guides of the scheduled task.", len(guides))
        return 0
