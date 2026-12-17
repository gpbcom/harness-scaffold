from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolId
from hscaffold.module.setup.interview.interview import Interview


class InterviewCommand(LifecycleCommand):
    """Command class of ``hscaffold interview``, which holds no logic and calls the interview module.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        TOOL_HELP (str): Help of the ``--tool`` option.
        REPORT_HELP (str): Help of the ``--report`` option.
        RESUME_HELP (str): Help of the ``--resume`` option.
        REVIEW_HELP (str): Help of the ``--review`` option.
        TOPIC_HELP (str): Help of the ``--topic`` option.
        version (PackageVersion): Reader of the installed version.
        lookup (Optional[AdapterLookup]): Adapter lookup to use, ``None`` lets the interview build its own.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "interview"
    HELP: ClassVar[str] = (
        "Start the requirements interview: install its skill, create INTERVIEW.md and propose what the folder shows."
    )
    TOOL_HELP: ClassVar[str] = (
        "AI coding tool to interview with, one of the ai-tools of harness.yaml. Every one when omitted."
    )

    REPORT_HELP: ClassVar[str] = "Show the coverage report of INTERVIEW.md. It needs no terminal."
    RESUME_HELP: ClassVar[str] = "Resume the interrupted interview where it stopped."
    REVIEW_HELP: ClassVar[str] = "Review the interview record and confirm it."
    TOPIC_HELP: ClassVar[str] = "Revisit one topic of the interview after a change."

    def __init__(
        self,
        version: Optional[PackageVersion] = None,
        lookup: Optional[AdapterLookup] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            version (Optional[PackageVersion]): Reader of the version, a default one when ``None``.
            lookup (Optional[AdapterLookup]): Adapter lookup to use, kept as given.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.version = version or PackageVersion()
        self.lookup = lookup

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
        report: Annotated[bool, typer.Option("--report", help=InterviewCommand.REPORT_HELP)] = False,
        resume: Annotated[bool, typer.Option("--resume", help=InterviewCommand.RESUME_HELP)] = False,
        review: Annotated[bool, typer.Option("--review", help=InterviewCommand.REVIEW_HELP)] = False,
        topic: Annotated[Optional[str], typer.Option("--topic", help=InterviewCommand.TOPIC_HELP)] = None,
    ) -> None:
        """Start the requirements interview, or report on, resume, review or revisit it.

        Args:
            ctx (typer.Context): Context of the invocation.
            tool (Optional[AiToolId]): Tool to interview with, every configured one when ``None``.
            report (bool): Show the coverage report.
            resume (bool): Resume the interrupted interview.
            review (bool): Review and confirm the record.
            topic (Optional[str]): Topic to revisit, when given.
        """
        self.logger.debug(
            "Interview, tool %s, report %s, resume %s, review %s, topic %s.", tool, report, resume, review, topic
        )
        code = Interview(self._roots(), self.version.read(), tool, lookup=self.lookup).dispatch(
            report, resume, review, topic
        )
        self._leave(ctx, code)
