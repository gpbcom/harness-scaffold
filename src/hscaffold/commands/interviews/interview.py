from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.commands.lifecycle import LifecycleCommand
from hscaffold.models.config.ai_tools.enums import AiToolId
from hscaffold.modules.lifecycle.toolsets.toolset import Toolset
from hscaffold.modules.setup.interviews.interview import Interview
from hscaffold.terminal.package_version import PackageVersion


class InterviewCommand(LifecycleCommand):
    """Command class of ``hscaffold interview``, which holds no logic and calls the interview module.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        TOOL_HELP (str): Help of the ``--tool`` option.
        version (PackageVersion): Reader of the installed version.
        toolset (Optional[Toolset]): Toolset to use, ``None`` lets the interview build its own.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "interview"
    HELP: ClassVar[str] = (
        "Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows."
    )
    TOOL_HELP: ClassVar[str] = (
        "AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted."
    )

    def __init__(
        self,
        version: Optional[PackageVersion] = None,
        toolset: Optional[Toolset] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            version (Optional[PackageVersion]): Reader of the version, a default one when ``None``.
            toolset (Optional[Toolset]): Toolset to use, kept as given.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.version = version or PackageVersion()
        self.toolset = toolset

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for ``hscaffold interview``.

        Returns:
            Callable[..., None]: The bound ``interview`` method.
        """
        return self.interview

    def interview(
        self,
        ctx: typer.Context,
        tool: Annotated[Optional[AiToolId], typer.Option("--tool", help=InterviewCommand.TOOL_HELP)] = None,
    ) -> None:
        """Start the requirements interview.

        Args:
            ctx (typer.Context): Context of the invocation.
            tool (Optional[AiToolId]): Tool to interview with, every configured one when ``None``.
        """
        self.logger.debug("Interview, tool %s.", tool)
        code = Interview(self._roots(), self.version.read(), tool, toolset=self.toolset).interview()
        self._leave(ctx, code)
