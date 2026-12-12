from __future__ import annotations

# Standard library imports
import os
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.throttle.agent_slots import AgentSlots
from bootstrap_harness.throttle.models.throttle_config import ThrottleConfig
from bootstrap_harness.throttle.shared_settings.shared_settings_file import SharedSettingsFile
from bootstrap_harness.throttle.throttle_config_file import ThrottleConfigFile
from bootstrap_harness.throttle.throttle_state_file import ThrottleStateFile


class ThrottleReport:
    """The lines of the API throttle in the progress report and in ``throttle.py status`` (TKT-35, TKT-9).

    Attributes:
        SWITCH_ENV (str): The variable that turns the throttle off when it is ``0``.
        config (ThrottleConfig): This repository's own caps and back-off.
        state (ThrottleStateFile): The machine's shared state.
        slots (AgentSlots): The running slots.
        shared (SharedSettingsFile): The settings every repository of the machine publishes.
        logger (Logger): Logger instance.

    Notes:
        - The first line gives the agents running, the starts of the window and any hold after a rate-limit
          answer; then one ``⏳`` line per agent that waits, with since when and why.
        - The caps and the window shown are the strictest of every repository of the machine, and the agents shown
          are those of every repository.
        - It only reads: it takes no lock, so a report never holds an agent.
    """

    SWITCH_ENV: ClassVar[str] = "HS_THROTTLE"

    def __init__(
        self,
        config: Optional[ThrottleConfig] = None,
        state: Optional[ThrottleStateFile] = None,
        slots: Optional[AgentSlots] = None,
        shared: Optional[SharedSettingsFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the report.

        Args:
            config (Optional[ThrottleConfig]): This repository's own settings. Defaults to ``.claude/harness.json``'s.
            state (Optional[ThrottleStateFile]): The shared state. Defaults to a new one.
            slots (Optional[AgentSlots]): The running slots. Defaults to new ones.
            shared (Optional[SharedSettingsFile]): The published settings. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.config = config if config else ThrottleConfigFile().read()
        self.state = state if state else ThrottleStateFile()
        self.slots = slots if slots else AgentSlots()
        self.shared = shared if shared else SharedSettingsFile()

    ############################
    # Internal Helpers Methods #
    ############################

    def _cap(self, value: int) -> str:
        """Return a cap as it is shown: the number, or ``∞`` for none.

        Args:
            value (int): The cap, 0 for none.

        Returns:
            str: The cap.
        """
        return str(value) if value else "∞"

    def _span(self, seconds: float) -> str:
        """Return a duration in minutes and seconds.

        Args:
            seconds (float): The duration.

        Returns:
            str: Such as ``2m05s``.
        """
        whole = max(int(seconds), 0)
        return f"{whole // 60}m{whole % 60:02d}s"

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self, root: Path) -> List[str]:
        """Return the throttle's lines: its state, then each waiting agent.

        Args:
            root (Path): A checkout of the repository.

        Returns:
            List[str]: The lines.
        """
        if os.environ.get(self.SWITCH_ENV, "").strip() == "0":
            return [f"🚦 API throttle (TKT-35): off ({self.SWITCH_ENV}=0)"]
        folder = self.state.location(root, make=False)
        if folder is None:
            return ["🚦 API throttle (TKT-35): off, no git common directory here"]
        now = time.time()
        effective = self.shared.strictest(folder, self.config)
        current = self.state.read(folder)
        recent = [at for at in current.starts if now - at < effective.start_window_s]
        running = self.slots.running(folder) if effective.max_running else []
        shown = len(running) if effective.max_running else "?"
        head = (
            f"🚦 API throttle (TKT-35): 🤖 {shown}/{self._cap(effective.max_running)} agents running · "
            f"▶️ {len(recent)}/{self._cap(effective.max_starts_per_minute)} started in the last "
            f"{effective.start_window_s:.0f} s"
        )
        if current.cooldown_until > now:
            until = time.strftime("%H:%M:%S", time.localtime(current.cooldown_until))
            head += (
                f" · ⏸️ rate-limit hold until {until} ({self._span(current.cooldown_until - now)} left), "
                f"{current.signal_error} met by {current.signal_agent or 'an agent'}"
            )
        else:
            head += " · ✅ no rate-limit hold"
        out = [head]
        for waiting in self.state.waiting(folder):
            since = time.strftime("%H:%M:%S", time.localtime(waiting.since))
            out.append(
                f"⏳ {waiting.agent} waits for the API throttle since {since} ({self._span(now - waiting.since)}): "
                f"{waiting.reason}"
            )
        self.logger.debug("The API throttle: %d running, %d waiting.", len(running), len(out) - 1)
        return out
