from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Annotated, Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.module.qa.replay.replay import QaReplay


class QaReplayCommand(LifecycleCommand):
    """Command class of ``hscaffold qa replay``, which holds no logic and calls ``QaReplay``.

    Attributes:
        NAME (str): Name of the command.
        HELP (str): Help of the command.
        FINGERPRINT_HELP (str): Help of the fingerprint argument.
        ITEM_HELP (str): Help of the ``--item`` option.
        TARGET_HELP (str): Help of the ``--target`` option.
        BUILD_HELP (str): Help of the ``--build`` option.
        LOCAL_HELP (str): Help of the ``--local`` option.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "replay"
    HELP: ClassVar[str] = "Replay a reported bug from its fingerprint or its filed item."
    FINGERPRINT_HELP: ClassVar[str] = "Fingerprint of the reported bug. Give it or --item, not both."
    ITEM_HELP: ClassVar[str] = "Item of the project tool that filed the bug. Give it or a fingerprint, not both."
    TARGET_HELP: ClassVar[str] = "Test environment told to the script."
    BUILD_HELP: ClassVar[str] = "Name of the build replayed against."
    LOCAL_HELP: ClassVar[str] = "Run the script on this machine, outside the isolated runner. Needed for now."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for ``hscaffold qa replay``.

        Returns:
            Callable[..., None]: The bound ``replay`` method.
        """
        return self.replay

    def replay(
        self,
        ctx: typer.Context,
        fingerprint: Annotated[Optional[str], typer.Argument(help=QaReplayCommand.FINGERPRINT_HELP)] = None,
        item: Annotated[Optional[str], typer.Option("--item", help=QaReplayCommand.ITEM_HELP)] = None,
        target: Annotated[Optional[str], typer.Option("--target", help=QaReplayCommand.TARGET_HELP)] = None,
        build: Annotated[Optional[str], typer.Option("--build", help=QaReplayCommand.BUILD_HELP)] = None,
        local: Annotated[bool, typer.Option("--local", help=QaReplayCommand.LOCAL_HELP)] = False,
    ) -> None:
        """Replay a reported bug once and say whether this build still shows it.

        Args:
            ctx (typer.Context): Context of the invocation.
            fingerprint (Optional[str]): Fingerprint of the bug, ``None`` when an item is given.
            item (Optional[str]): Item that filed the bug, ``None`` when a fingerprint is given.
            target (Optional[str]): Test environment told to the script.
            build (Optional[str]): Name of the build replayed against.
            local (bool): Whether to run the script outside the isolated runner.

        Notes:
            - Usage: ``hscaffold qa replay <fingerprint> [--item <ref>] [--target <url>] [--build <name>] [--local]``.
            - Give exactly one of ``<fingerprint>`` and ``--item``.
            - **Without ``--local`` the replay is refused**, as it cannot run in the isolated runner yet.
            - Exit codes: 0 when not reproduced on this build, 1 when reproduced or for a replay failure (unknown
              fingerprint, missing script or scenario, aborted environment, unreadable item or script output), 2 for
              neither or both of a fingerprint and ``--item``, or a missing ``--local``.
        """
        self.logger.debug("Qa replay, fingerprint %s, item %s.", fingerprint, item)
        code = asyncio.run(QaReplay(self._roots().project, fingerprint, item, target, build, local=local).replay())
        self._leave(ctx, code)
