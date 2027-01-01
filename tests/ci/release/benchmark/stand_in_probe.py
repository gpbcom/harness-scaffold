from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from tests.ci.release.probe.probe import UrlProbe


class StandInProbe(UrlProbe):
    """A probe that asks no server: every address answers but the silent ones.

    Attributes:
        unanswered (List[str]): The urls that do not answer.
        asked (List[str]): The urls it was asked about, in order.
    """

    def __init__(self, silent: List[str]) -> None:
        """Create the probe.

        Args:
            silent (List[str]): The urls that do not answer.
        """
        super().__init__(wait_s=0.0)
        self.unanswered = silent
        self.asked: List[str] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    def answers(self, url: str) -> bool:
        """Record the url and say whether it answers.

        Args:
            url (str): The url asked about.

        Returns:
            bool: ``False`` for a silent url.
        """
        self.asked.append(url)
        return url not in self.unanswered
