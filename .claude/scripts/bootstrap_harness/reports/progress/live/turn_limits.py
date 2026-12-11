from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional


class TurnLimits:
    """The turn limits of the agent types: the ``maxTurns`` of their definition files.

    Attributes:
        AGENTS_FOLDER (Path): The folder of the agent definitions, ``.claude/agents``.
        MAX_TURNS (re.Pattern[str]): A front-matter line ``maxTurns: <int>``.
        agents (Path): The folder read.
        logger (Logger): Logger instance.
    """

    AGENTS_FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[5] / "agents"
    MAX_TURNS: ClassVar[re.Pattern[str]] = re.compile(r"^maxTurns:\s*(\d+)\s*$")

    def __init__(self, agents: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            agents (Optional[Path]): The folder of the agent definitions, ``.claude/agents`` by default.
            logger (Optional[Logger]): Logger instance.
        """
        self.agents = agents or self.AGENTS_FOLDER
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def limit_of(self, agent_type: str) -> Optional[int]:
        """Return the turn limit of an agent type.

        Args:
            agent_type (str): The type of the agent.

        Returns:
            Optional[int]: The ``maxTurns`` of its front matter, ``None`` for an empty type, a missing or unreadable
                file, or a front matter without one.
        """
        if not agent_type:
            self.logger.debug("No agent type, so no turn limit.")
            return None
        try:
            lines = (self.agents / f"{agent_type}.md").read_text(encoding="utf-8").splitlines()
        except (OSError, ValueError) as error:
            self.logger.debug("No readable definition for %s: %s.", agent_type, type(error).__name__)
            return None
        if not lines or lines[0].strip() != "---":
            return None
        for line in lines[1:]:
            if line.strip() == "---":
                break
            found = self.MAX_TURNS.match(line)
            if found:
                return int(found.group(1))
        return None
