from __future__ import annotations

# Standard library imports
import re
import time
from dataclasses import replace
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, Optional, Pattern, Tuple

# First-party imports
from bootstrap_harness.record.wait_log import WaitLog
from bootstrap_harness.throttle.agent_slots import AgentSlots
from bootstrap_harness.throttle.models.throttle_config import ThrottleConfig
from bootstrap_harness.throttle.models.throttle_state import ThrottleState
from bootstrap_harness.throttle.shared_settings.shared_settings_file import SharedSettingsFile
from bootstrap_harness.throttle.throttle_config_file import ThrottleConfigFile
from bootstrap_harness.throttle.throttle_state_file import ThrottleStateFile


class ApiThrottle:
    """The API throttle shared by every Claude Code session of the machine, whatever its repository (TKT-35, D41).

    Attributes:
        SIGNALS (FrozenSet[str]): The errors of Claude Code's StopFailure hook that are a rate-limit answer.
        DELAY_PATTERNS (Tuple[Pattern[str], ...]): The ways a message gives the delay before a retry.
        UNITS_S (Dict[str, float]): The seconds of each unit of a delay.
        DELAY_MAX_S (float): The longest hold a delay read from a message sets.
        WAIT_LOG_S (float): How often a waiting hook says again that it waits.
        WAITS (str): The record of the waits, in the throttle's folder.
        config (ThrottleConfig): This repository's own caps and back-off.
        shared (SharedSettingsFile): The settings every repository of the machine publishes.
        state (ThrottleStateFile): The shared state.
        slots (AgentSlots): The running slots.
        logger (Logger): Logger instance.

    Notes:
        - **An agent starts only when three things allow it**: no hold after a rate-limit answer is running, fewer than
          ``max_starts_per_minute`` agents started in the last ``start_window_s``, and a running slot is free out of
          ``max_running``. Otherwise its SubagentStart hook waits, polling every ``poll_s``, and says why in its
          waiting file, which the progress report shows. A cap of 0 is no cap.
          The caps and the back-off are the strictest of every repository of the machine that ran lately
          (``shared``): the smaller non-zero cap, the longer window and back-off. ``wait_limit_s`` and ``poll_s``
          stay the repository's own, so no agent is held past its own hook's timeout.
        - **A running agent is never stopped**: the throttle only holds agents before they start.
        - **A rate-limit answer holds every session's next agents**: Claude Code's StopFailure hook reports
          ``rate_limit`` or ``overloaded`` once its own retries are spent. The hold lasts the delay the message gives,
          else a back-off that starts at ``backoff_first_s`` and doubles, up to ``backoff_max_s``, for each answer met
          within ``backoff_max_s`` after the previous hold ended; answers met during a hold do not lengthen it.
        - **It never holds an agent for ever**: after ``wait_limit_s`` the agent starts anyway, with a warning, before
          Claude Code's own timeout of the hook would start it without a word. A holder that cannot be started lets
          the agent start too: the throttle never blocks the work because of its own failure.
        - **Every wait is kept** (TKT-30): an agent that was held back appends its agent, ticket, repository and seconds
          to ``waits.jsonl`` in the throttle's folder, which the efficiency collector adds up.
    """

    SIGNALS: ClassVar[FrozenSet[str]] = frozenset({"rate_limit", "overloaded"})
    DELAY_PATTERNS: ClassVar[Tuple[Pattern[str], ...]] = (
        re.compile(r"retry[- _]after\W{0,3}(\d+(?:\.\d+)?)\s*(ms|s|secs?|seconds?|m|mins?|minutes?)?\b", re.IGNORECASE),
        re.compile(r"(?:try again|retry) in (\d+(?:\.\d+)?)\s*(ms|s|secs?|seconds?|m|mins?|minutes?)\b", re.IGNORECASE),
    )
    UNITS_S: ClassVar[Dict[str, float]] = {"ms": 0.001, "m": 60.0, "min": 60.0, "mins": 60.0}
    DELAY_MAX_S: ClassVar[float] = 3600.0
    WAIT_LOG_S: ClassVar[float] = 60.0
    WAITS: ClassVar[str] = "waits.jsonl"

    def __init__(
        self,
        config: Optional[ThrottleConfig] = None,
        state: Optional[ThrottleStateFile] = None,
        slots: Optional[AgentSlots] = None,
        shared: Optional[SharedSettingsFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the throttle.

        Args:
            config (Optional[ThrottleConfig]): This repository's own settings. Defaults to ``.claude/harness.json``'s.
            state (Optional[ThrottleStateFile]): The shared state. Defaults to a new one.
            slots (Optional[AgentSlots]): The running slots. Defaults to new ones.
            shared (Optional[SharedSettingsFile]): The published settings. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.config = config if config else ThrottleConfigFile().read()
        self.state = state if state else ThrottleStateFile()
        self.slots = slots if slots else AgentSlots()
        self.shared = shared if shared else SharedSettingsFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _delay_of(self, message: str) -> Optional[float]:
        """Return the delay before a retry that a rate-limit message gives, in seconds.

        Args:
            message (str): The message, such as ``Rate limited. Retry after 20 seconds.``.

        Returns:
            Optional[float]: The delay, at most ``DELAY_MAX_S``, or None when the message gives none.
        """
        for pattern in self.DELAY_PATTERNS:
            match = pattern.search(message)
            if match is None:
                continue
            unit = (match.group(2) or "s").lower()
            factor = self.UNITS_S.get(unit, 60.0 if unit.startswith("min") else 1.0)
            delay = min(float(match.group(1)) * factor, self.DELAY_MAX_S)
            self.logger.debug("The rate-limit message gives a delay of %.0f s.", delay)
            return delay
        self.logger.debug("The rate-limit message gives no delay: the back-off applies.")
        return None

    def _hold_reason(
        self, state: ThrottleState, recent: Tuple[float, ...], now: float, effective: ThrottleConfig
    ) -> str:
        """Return why no agent may start now, empty when one may.

        Args:
            state (ThrottleState): The shared state.
            recent (Tuple[float, ...]): The starts of the current window.
            now (float): The time, in seconds since the epoch.
            effective (ThrottleConfig): The strictest settings of the machine.

        Returns:
            str: The reason, empty when an agent may start.
        """
        if state.cooldown_until > now:
            until = time.strftime("%H:%M:%S", time.localtime(state.cooldown_until))
            met_by = state.signal_agent or "an agent"
            return f"rate-limit hold until {until} after {state.signal_error or 'a rate-limit answer'} met by {met_by}"
        cap = effective.max_starts_per_minute
        if cap and len(recent) >= cap:
            return f"{len(recent)} of {cap} agents started in the last {effective.start_window_s:.0f} s"
        return ""

    def _take(self, folder: Path, agent: str, session: int, effective: ThrottleConfig) -> bool:
        """Take a running slot for an agent, or tell that every slot is held.

        Args:
            folder (Path): The throttle's folder.
            agent (str): The agent, as ``<agent type> <agent id>``.
            session (int): The session process whose end releases the slot.
            effective (ThrottleConfig): The strictest settings of the machine.

        Returns:
            bool: True when the agent may start: it holds a slot, there is no cap, or its holder failed.
        """
        if not effective.max_running:
            self.logger.debug("No cap on the agents running at once: %s takes no slot.", agent)
            return True
        try:
            return self.slots.take(folder, effective.max_running, agent, session)
        except OSError as error:
            self.logger.warning("No holder for %s (%s): it starts without a running slot.", agent, error)
            return True

    def _publish(self, root: Path, folder: Path) -> None:
        """Publish this repository's own settings in the machine's folder, a failure only warned of.

        Args:
            root (Path): The checkout the session works in.
            folder (Path): The throttle's folder.
        """
        try:
            self.shared.publish(folder, self.state.repository_id(root), self.config)
        except OSError as error:
            self.logger.warning("The throttle settings are not published (%s): the own ones are used.", error)

    def _record_start(self, folder: Path, now: float, effective: ThrottleConfig) -> None:
        """Count one more start in the window, for an agent that starts without waiting for its turn.

        Args:
            folder (Path): The throttle's folder.
            now (float): The time, in seconds since the epoch.
            effective (ThrottleConfig): The strictest settings of the machine.
        """
        with self.state.locked(folder):
            current = self.state.read(folder)
            recent = tuple(at for at in current.starts if now - at < effective.start_window_s)
            self.state.write(folder, replace(current, starts=(*recent, now)))
        self.logger.debug("Counted a start outside its turn.")

    def _keep_wait(self, root: Path, folder: Path, agent: str, ticket: str, waited: float) -> None:
        """Add one wait to the record of the throttle's folder.

        Args:
            root (Path): The checkout the session works in.
            folder (Path): The throttle's folder.
            agent (str): The agent, as ``<agent type> <agent id>``.
            ticket (str): The agent's ticket, or an empty string when unknown.
            waited (float): How long it waited, in seconds.
        """
        WaitLog(folder / self.WAITS).append(
            {
                "at": time.time(),
                "agent": agent,
                "ticket": ticket,
                "repository": self.state.repository_id(root),
                "waited_s": round(waited, 1),
            }
        )
        self.logger.debug("Kept the wait of %s.", agent)

    ############################
    # Publicly Exposed Methods #
    ############################

    def wait_to_start(self, root: Path, agent: str, session: int, ticket: str = "") -> float:
        """Wait until an agent may start, take its running slot and count its start.

        Args:
            root (Path): The checkout the session works in, whose git common directory holds the throttle.
            agent (str): The agent, as ``<agent type> <agent id>``.
            session (int): The session process whose end releases the agent's slot.
            ticket (str): The agent's ticket, or an empty string when unknown.

        Returns:
            float: How many seconds the agent waited.
        """
        folder = self.state.location(root)
        if folder is None:
            return 0.0
        self._publish(root, folder)
        started, since = time.monotonic(), time.time()
        next_log_s = 0.0
        held_back = False
        try:
            while True:
                with self.state.locked(folder):
                    now = time.time()
                    effective = self.shared.strictest(folder, self.config)
                    current = self.state.read(folder)
                    recent = tuple(at for at in current.starts if now - at < effective.start_window_s)
                    reason = self._hold_reason(current, recent, now, effective)
                    if not reason and self._take(folder, agent, session, effective):
                        self.state.write(folder, replace(current, starts=(*recent, now)))
                        waited = time.monotonic() - started
                        self.logger.info("%s starts after waiting %.0f s for the API throttle.", agent, waited)
                        if held_back:
                            self._keep_wait(root, folder, agent, ticket, waited)
                        return waited
                    if not reason:
                        reason = f"{effective.max_running} of {effective.max_running} agents running"
                waited = time.monotonic() - started
                if waited >= self.config.wait_limit_s:
                    self.logger.warning(
                        "%s waited %.0f s for the API throttle (%s). "  # noqa: E501
                        "It starts anyway.",
                        agent,
                        waited,
                        reason,
                    )
                    self._record_start(folder, time.time(), self.shared.strictest(folder, self.config))
                    self._keep_wait(root, folder, agent, ticket, waited)
                    return waited
                self.state.mark_waiting(folder, agent, since, reason)
                held_back = True
                if waited >= next_log_s:
                    self.logger.warning("%s waits %.0f s for the API throttle: %s.", agent, waited, reason)
                    next_log_s = waited + self.WAIT_LOG_S
                time.sleep(self.config.poll_s)
        finally:
            self.state.clear_waiting(folder)

    def release(self, root: Path, agent_id: str) -> int:
        """Release the running slot of an agent that stopped.

        Args:
            root (Path): The checkout the session works in.
            agent_id (str): The agent's id.

        Returns:
            int: The number of slots released.
        """
        folder = self.state.location(root)
        released = self.slots.release(folder, agent_id) if folder is not None else 0
        self.logger.debug("The agent %s stopped: %d running slots released.", agent_id, released)
        return released

    def record_signal(
        self, root: Path, error: str, message: str, agent: str = "", delay_s: Optional[float] = None
    ) -> float:
        """Hold every session's next agents after a rate-limit answer, for its delay or the back-off.

        Args:
            root (Path): The checkout the session works in.
            error (str): What the answer was: ``rate_limit``, ``overloaded``, or ``manual`` from the command line.
            message (str): The message of the answer, which may give the delay.
            agent (str): The agent that met it, as ``<agent type> <agent id>``, empty when unknown (the main session):
                a running hold then keeps the agent that set it.
            delay_s (Optional[float]): The delay, when the caller knows it.

        Returns:
            float: How many seconds from now no agent starts.
        """
        folder = self.state.location(root)
        if folder is None:
            return 0.0
        effective = self.shared.strictest(folder, self.config)
        given = delay_s if delay_s is not None else self._delay_of(message)
        with self.state.locked(folder):
            now = time.time()
            current = self.state.read(folder)
            backoff = current.backoff_s
            if given is not None:
                hold = min(max(given, 0.0), self.DELAY_MAX_S)
            elif current.cooldown_until > now:
                hold = current.cooldown_until - now
            elif backoff and now - current.cooldown_until < effective.backoff_max_s:
                backoff = min(backoff * 2, effective.backoff_max_s)
                hold = backoff
            else:
                backoff = effective.backoff_first_s
                hold = backoff
            until = max(current.cooldown_until, now + hold)
            held = current.cooldown_until > now
            met_by = agent if agent or not held else current.signal_agent
            self.state.write(
                folder,
                replace(
                    current,
                    cooldown_until=until,
                    backoff_s=backoff,
                    signal_at=now,
                    signal_error=error,
                    signal_agent=met_by,
                    signal_delay_s=hold,
                ),
            )
        self.logger.warning(
            "%s met by %s: no agent starts for %.0f s, until %s.",
            error,
            met_by or "an agent",
            until - now,
            time.strftime("%H:%M:%S", time.localtime(until)),
        )
        return until - now
