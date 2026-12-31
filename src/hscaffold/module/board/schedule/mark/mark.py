from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from typing import ClassVar, Mapping, MutableMapping, Optional, Sequence


class ScheduledMark:
    """The mark of a scheduled run, which makes the run count as an agent's.

    Attributes:
        VARIABLE (str): Environment variable that marks a run as scheduled.
        AGENT_VARIABLE (str): Environment variable that marks a run as an agent's.
        AGENT_VALUE (str): Agent mark written for a scheduled run.
        SETTING (str): Leading setting that marks one command as scheduled.
        environment (Mapping[str, str]): The environment the mark is read from.
        logger (Logger): Logger of the mark.

    Notes:
        - **Any value that is not blank sets the mark, ``0`` and ``false`` included**, so that a doubtful run is
          refused the actions reserved to a person.
        - No value of the environment is logged.
    """

    VARIABLE: ClassVar[str] = "HSCAFFOLD_SCHEDULED"
    AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"
    AGENT_VALUE: ClassVar[str] = "scheduled"
    SETTING: ClassVar[str] = "HSCAFFOLD_SCHEDULED=1"

    def __init__(self, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None:
        """Initialise the mark.

        Args:
            environment (Optional[Mapping[str, str]]): The environment to read, ``os.environ`` by default.
            logger (Optional[Logger]): Logger of the mark, the module's one by default.
        """
        self.environment = environment if environment is not None else os.environ
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def is_set(self) -> bool:
        """Tell whether the run is scheduled.

        Returns:
            bool: ``True`` when ``VARIABLE`` holds a value that is not blank.
        """
        return bool(self.environment.get(self.VARIABLE, "").strip())

    def in_command(self, words: Sequence[str]) -> bool:
        """Tell whether the leading settings of a simple command mark it as scheduled.

        Args:
            words (Sequence[str]): The words of the command.

        Returns:
            bool: ``True`` when a leading ``NAME=value`` word sets ``VARIABLE`` to a value that is not blank.

        Notes:
            - The words from the first one that is no setting on are ignored.
        """
        for word in words:
            name, separator, value = word.partition("=")
            if not separator or not name.isidentifier():
                break
            if name == self.VARIABLE and value.strip():
                self.logger.debug("A leading setting of the command holds %s.", self.VARIABLE)
                return True
        self.logger.debug("No leading setting of the command holds %s.", self.VARIABLE)
        return False

    def apply(self, target: Optional[MutableMapping[str, str]] = None) -> bool:
        """Give a scheduled run the agent mark, keeping an agent mark already set.

        Args:
            target (Optional[MutableMapping[str, str]]): The environment to mark, ``os.environ`` by default.

        Returns:
            bool: ``True`` when the run is scheduled, ``False`` when nothing was changed.
        """
        if not self.is_set():
            self.logger.debug("The run is not scheduled, %s is left as it is.", self.AGENT_VARIABLE)
            return False
        marked = target if target is not None else os.environ
        if marked.get(self.AGENT_VARIABLE):
            self.logger.debug("%s already holds an agent mark, which is kept.", self.AGENT_VARIABLE)
        else:
            marked[self.AGENT_VARIABLE] = self.AGENT_VALUE
        self.logger.info("The run is scheduled, so it carries the agent mark in %s.", self.AGENT_VARIABLE)
        return True
