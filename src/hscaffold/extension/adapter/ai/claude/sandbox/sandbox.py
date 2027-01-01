from __future__ import annotations

# Standard library imports
import json
import shutil
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterHeadlessUnavailable
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest


class ClaudeCodeSandbox:
    """The Bash sandbox of Claude Code for one headless run, which writes no file.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The identifier of the adapter, ``claude-code``.
        SETTINGS_OPTION (ClassVar[str]): The option that gives settings to one run.
        WRITING_TOOLS (ClassVar[FrozenSet[AgentTool]]): The agent tools that make a run a writing one.
        LINUX_PROGRAMS (ClassVar[Tuple[str, ...]]): The programs the sandbox needs on Linux and WSL2.
        MACOS_PROGRAMS (ClassVar[Tuple[str, ...]]): The programs the sandbox needs on macOS.
        USER_SETTINGS (ClassVar[str]): The user's settings file, below the home folder.
        LOCAL_SETTINGS (ClassVar[str]): The local settings file, below the project root.
        LACK_REPLACEMENT (ClassVar[str]): What replaces the sandbox where it cannot run.
        LACK_MESSAGE (ClassVar[str]): What the person is told where the sandbox cannot run.
        REFUSAL_CAUSE (ClassVar[str]): The cause of a refused run.
        REFUSAL_ACTION (ClassVar[str]): What to do about a refused run.
        platform (str): The platform, as ``sys.platform`` names it.
        search_path (Optional[str]): The folders searched for the programs, or None for ``PATH``.
        logger (Logger): Logger instance.

    Notes:
        - The sandbox's default write access, the working folder and the tool's temporary folder, gives the write
          limit, so no filesystem setting is written.
        - No process is started: the programs are only looked up.
    """

    ADAPTER_ID: ClassVar[str] = "claude-code"
    SETTINGS_OPTION: ClassVar[str] = "--settings"
    WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]] = frozenset({AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL})
    LINUX_PROGRAMS: ClassVar[Tuple[str, ...]] = ("bwrap", "socat")
    MACOS_PROGRAMS: ClassVar[Tuple[str, ...]] = ("sandbox-exec",)
    USER_SETTINGS: ClassVar[str] = ".claude/settings.json"
    LOCAL_SETTINGS: ClassVar[str] = ".claude/settings.local.json"
    LACK_REPLACEMENT: ClassVar[str] = "The allowed tools, the deny list and the hooks, as before."
    LACK_MESSAGE: ClassVar[str] = "The Claude Code sandbox cannot run here, so writing runs go on without it."
    REFUSAL_CAUSE: ClassVar[str] = "The project requires the sandbox, which cannot run here."
    REFUSAL_ACTION: ClassVar[str] = "Install what the sandbox needs or stop requiring it."

    def __init__(
        self, platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the sandbox.

        Args:
            platform (Optional[str]): The platform, or None for ``sys.platform``.
            search_path (Optional[str]): The folders searched for the programs, or None for ``PATH``.
            logger (Optional[Logger]): The logger to use, or None for the module's own.
        """
        self.platform = platform if platform else sys.platform
        self.search_path = search_path
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _enabled_in(self, path: Path) -> Optional[JsonValue]:
        """Read what one settings file sets ``sandbox.enabled`` to.

        Args:
            path (Path): The settings file.

        Returns:
            Optional[JsonValue]: The value, or None when the file does not set it or cannot be read.
        """
        try:
            with path.open(encoding="utf-8") as file:
                settings = json.load(file)
        except FileNotFoundError:
            self.logger.debug("No settings file at %s.", path)
            return None
        except (OSError, ValueError) as error:
            self.logger.warning("Ignored the settings file %s, unreadable: %s.", path, type(error).__name__)
            return None
        sandbox = settings.get("sandbox") if isinstance(settings, dict) else None
        return sandbox.get("enabled") if isinstance(sandbox, dict) else None

    ############################
    # Publicly Exposed Methods #
    ############################

    def writes(self, request: AgentRequest) -> bool:
        """Tell whether a run may write.

        Args:
            request (AgentRequest): The run.

        Returns:
            bool: True when its tools hold edit, write or shell.
        """
        return not self.WRITING_TOOLS.isdisjoint(request.tools)

    def available(self) -> bool:
        """Tell whether the sandbox can run on this machine.

        Returns:
            bool: True when the platform has a sandbox and every program it needs is found.
        """
        if self.platform.startswith("linux"):
            programs = self.LINUX_PROGRAMS
        elif self.platform == "darwin":
            programs = self.MACOS_PROGRAMS
        else:
            self.logger.debug("The platform %s has no sandbox.", self.platform)
            return False
        missing = [name for name in programs if shutil.which(name, path=self.search_path) is None]
        self.logger.debug("Programs of the sandbox not found: %s.", missing)
        return not missing

    def settings(self, request: AgentRequest) -> str:
        """Build the settings that turn the sandbox on for one run.

        Args:
            request (AgentRequest): The run.

        Returns:
            str: The settings, as one JSON string.
        """
        return json.dumps(
            {
                "sandbox": {
                    "allowUnsandboxedCommands": False,
                    "enabled": True,
                    "network": {"allowedDomains": request.sandbox.hosts if request.sandbox else []},
                }
            },
            sort_keys=True,
            separators=(",", ":"),
        )

    def arguments(self, request: AgentRequest) -> List[str]:
        """Build the arguments that start a run in the sandbox.

        Args:
            request (AgentRequest): The run.

        Returns:
            List[str]: The settings option and the settings, or nothing for a run that does not write or cannot be
                sandboxed.
        """
        if not self.writes(request) or not self.available():
            self.logger.debug("The run of task %s is started without the sandbox.", request.task_id)
            return []
        self.logger.debug("The run of task %s is started in the sandbox.", request.task_id)
        return [self.SETTINGS_OPTION, self.settings(request)]

    def lack(self) -> Lack:
        """Describe what is lacking where the sandbox cannot run.

        Returns:
            Lack: The lack of tool limits.
        """
        return Lack(
            capability=AdapterCapability.TOOL_LIMITS, replacement=self.LACK_REPLACEMENT, message=self.LACK_MESSAGE
        )

    def lacks_for(self, request: AgentRequest) -> List[Lack]:
        """List what one run lacks.

        Args:
            request (AgentRequest): The run.

        Returns:
            List[Lack]: The lack of the sandbox for a writing run that cannot be sandboxed, or nothing.
        """
        if not self.writes(request) or self.available():
            self.logger.debug("The run of task %s lacks no sandbox.", request.task_id)
            return []
        self.logger.warning("The run of task %s goes on without the sandbox.", request.task_id)
        return [self.lack()]

    def check(self, request: AgentRequest) -> None:
        """Refuse a writing run that requires a sandbox which cannot run.

        Args:
            request (AgentRequest): The run.

        Raises:
            SEAdapterHeadlessUnavailable: If the run writes, requires the sandbox and the sandbox cannot run.
        """
        if self.writes(request) and request.sandbox and request.sandbox.required and not self.available():
            self.logger.error("Refused the run of task %s: the required sandbox cannot run.", request.task_id)
            raise SEAdapterHeadlessUnavailable(self.ADAPTER_ID, self.REFUSAL_CAUSE, self.REFUSAL_ACTION)
        self.logger.debug("The run of task %s is not refused by the sandbox.", request.task_id)

    def interactive_on(self, project_root: Path, home_root: Path) -> bool:
        """Tell whether the person's own sessions in the project run with the sandbox on.

        Args:
            project_root (Path): The root of the project.
            home_root (Path): The person's home folder.

        Returns:
            bool: True when the last settings file that sets ``sandbox.enabled`` sets it to true.
        """
        enabled: Optional[JsonValue] = None
        for path in (home_root / self.USER_SETTINGS, project_root / self.LOCAL_SETTINGS):
            value = self._enabled_in(path)
            if value is not None:
                enabled = value
        self.logger.debug("The sandbox of the person's sessions is %s.", "on" if enabled is True else "off")
        return enabled is True
