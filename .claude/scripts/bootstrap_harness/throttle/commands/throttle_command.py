from __future__ import annotations

# Standard library imports
import argparse
import json
import os
import sys
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.hooks.touched.worker_changes import WorkerChanges
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.throttle.agent_slots import AgentSlots
from bootstrap_harness.throttle.api_throttle import ApiThrottle
from bootstrap_harness.throttle.throttle_config_file import ThrottleConfigFile
from bootstrap_harness.throttle.throttle_report import ThrottleReport


class ThrottleCommand(HarnessCommand):
    """The hooks of the API throttle, ``.claude/hooks/throttle.py``, and its status for the person (TKT-35, D41).

    Attributes:
        DESCRIPTION (str): The description of the command line.
        SWITCH_ENV (str): The variable that turns the throttle off when it is ``0``.
        logger (Logger): Logger instance.

    Notes:
        Usage:

        - ``throttle.py start``: the SubagentStart hook. It reads Claude Code's payload on stdin (``agent_id``,
          ``agent_type``, ``cwd``) and returns once the agent may start, so that Claude Code starts the agent only
          then. It prints nothing: a SubagentStart hook's stdout would be added to the agent's context.
        - ``throttle.py stop``: the SubagentStop hook. It releases the agent's running slot.
        - ``throttle.py signal``: the StopFailure hook, which Claude Code runs when an API error ended an agent's turn
          (``error``: ``rate_limit``, ``overloaded``...). It releases the agent's slot, since no SubagentStop follows,
          and after a rate-limit answer holds every session's next agents. By hand,
          ``throttle.py signal --error manual --delay-s 120`` holds them for two minutes.
        - ``throttle.py status``: prints the throttle's lines of the progress report.
        - ``throttle.py hold ...``: the holder of one running slot, started by ``start``; never run by hand.

        - **A hook always exits 0**: whatever fails in the throttle lets the agent start, with a warning on stderr.
        - ``HS_THROTTLE=0`` turns the throttle off: every hook returns at once.
    """

    DESCRIPTION: ClassVar[str] = "The API throttle shared by every Claude Code session of the machine (TKT-35)."
    SWITCH_ENV: ClassVar[str] = "HS_THROTTLE"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the command.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parser(self) -> argparse.ArgumentParser:
        """Return the parser of the command line.

        Returns:
            argparse.ArgumentParser: The parser.
        """
        parser = argparse.ArgumentParser(prog="throttle.py", description=self.DESCRIPTION)
        commands = parser.add_subparsers(dest="command", required=True)
        commands.add_parser("start", help="the SubagentStart hook: wait until the agent may start")
        commands.add_parser("stop", help="the SubagentStop hook: release the agent's running slot")
        signal = commands.add_parser("signal", help="the StopFailure hook, or a hold set by hand")
        signal.add_argument("--error", help="the error, read from stdin when it is not given")
        signal.add_argument("--delay-s", type=float, help="the hold, read from the message when it is not given")
        signal.add_argument("--message", default="", help="the message of the answer")
        commands.add_parser("status", help="print the state of the throttle")
        hold = commands.add_parser("hold", help="hold one running slot for an agent (started by start)")
        hold.add_argument("--folder", required=True, type=Path)
        hold.add_argument("--slots", required=True, type=int)
        hold.add_argument("--agent", required=True)
        hold.add_argument("--session-pid", required=True, type=int)
        return parser

    def _payload(self) -> JsonTypes.Object:
        """Return the JSON payload Claude Code sends a hook on stdin, empty when there is none.

        Returns:
            JsonTypes.Object: The payload.
        """
        if sys.stdin is None or sys.stdin.isatty():
            return {}
        try:
            loaded = json.loads(sys.stdin.read() or "{}")
        except ValueError:
            self.logger.warning("The hook's payload on stdin is no JSON: it is ignored.")
            return {}
        return loaded if isinstance(loaded, dict) else {}

    def _root(self, payload: JsonTypes.Object) -> Path:
        """Return the checkout the session works in: the payload's ``cwd``, else this process's.

        Args:
            payload (JsonTypes.Object): The hook's payload.

        Returns:
            Path: The checkout.
        """
        cwd = payload.get("cwd")
        return Path(cwd) if isinstance(cwd, str) and cwd else Path.cwd()

    def _agent(self, payload: JsonTypes.Object) -> str:
        """Return the agent of a payload, as ``<agent type> <agent id>``.

        Args:
            payload (JsonTypes.Object): The hook's payload.

        Returns:
            str: The agent, empty when the payload names none.
        """
        agent_id = str(payload.get("agent_id") or "")
        return f"{payload.get('agent_type') or 'agent'} {agent_id}" if agent_id else ""

    def _ticket(self, root: Path) -> str:
        """Return the ticket of the worker worktree an agent starts in.

        Args:
            root (Path): The folder of the hook's payload.

        Returns:
            str: The ticket ID, or an empty string outside a ticket's worker worktree.
        """
        changes = WorkerChanges()
        info = changes.worktree_info(root) if root.is_dir() else None
        return changes.worker_ticket(info.git_dir) if info is not None else ""

    def _start(self) -> int:
        """Wait until the agent of the payload may start.

        Returns:
            int: 0, always.
        """
        payload = self._payload()
        agent = self._agent(payload) or f"agent of process {os.getppid()}"
        slots = AgentSlots()
        root = self._root(payload)
        ApiThrottle(slots=slots).wait_to_start(root, agent, slots.session_pid(), self._ticket(root))
        return 0

    def _stop(self) -> int:
        """Release the running slot of the agent of the payload.

        Returns:
            int: 0, always.
        """
        payload = self._payload()
        agent_id = str(payload.get("agent_id") or "")
        if agent_id:
            ApiThrottle().release(self._root(payload), agent_id)
        else:
            self.logger.debug("The SubagentStop payload names no agent: nothing to release.")
        return 0

    def _signal(self, error: Optional[str], delay_s: Optional[float], message: str) -> int:
        """Release the slot of the agent that failed, and hold the next agents after a rate-limit answer.

        Args:
            error (Optional[str]): The error given on the command line, None for a hook's payload.
            delay_s (Optional[float]): The hold given on the command line.
            message (str): The message given on the command line.

        Returns:
            int: 0, always.
        """
        payload = self._payload() if error is None else {}
        throttle = ApiThrottle()
        root = self._root(payload)
        agent_id = str(payload.get("agent_id") or "")
        if agent_id:
            throttle.release(root, agent_id)
        found = error if error is not None else str(payload.get("error") or "")
        if error is None and found not in throttle.SIGNALS:
            self.logger.info("The agent %s ended on %s, no rate-limit answer: no hold.", agent_id or "?", found)
            return 0
        text = (
            message
            or " ".join(str(payload.get(key) or "") for key in ("error_details", "last_assistant_message")).strip()
        )
        held_s = throttle.record_signal(root, found, text, self._agent(payload), delay_s)
        if error is not None:
            print(f"No agent starts for {held_s:.0f} s.")
        return 0

    def _hold(self, folder: Path, count: int, agent: str, session: int) -> int:
        """Hold one running slot for an agent, until it is released, its session ends or the longest hold passes.

        Args:
            folder (Path): The throttle's folder.
            count (int): The number of slots.
            agent (str): The agent, as ``<agent type> <agent id>``.
            session (int): The session process whose end releases the slot.

        Returns:
            int: 0 once the slot is released, 1 when every slot was held.
        """
        slots = AgentSlots()
        handle = slots.claim(folder, count, agent)
        print(slots.HELD if handle is not None else slots.FULL, flush=True)
        sys.stdout.close()
        if handle is None:
            return 1
        config = ThrottleConfigFile().read()
        slots.keep(handle, agent, session, config.max_hold_s, config.poll_s)
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run the hook or the command line of ``argv``.

        Args:
            argv (List[str]): The arguments, without the program name.

        Returns:
            int: The exit code: 0 for every hook, whatever fails.
        """
        options = self._parser().parse_args(argv)
        if options.command == "hold":
            return self._hold(options.folder, options.slots, options.agent, options.session_pid)
        if options.command == "status":
            print("\n".join(ThrottleReport().lines(Path.cwd())))
            return 0
        if os.environ.get(self.SWITCH_ENV, "").strip() == "0":
            self.logger.info("%s=0: the API throttle is off.", self.SWITCH_ENV)
            return 0
        try:
            if options.command == "start":
                return self._start()
            if options.command == "stop":
                return self._stop()
            return self._signal(options.error, options.delay_s, options.message)
        except OSError as error:
            self.logger.warning("The API throttle failed (%s): the agent goes on without it.", error)
            return 0
