from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from tests.ci.release.probe.probe import UrlProbe


class StandInProbe(UrlProbe):
    """A probe that asks no network: every address answers but the silent ones, and each question is kept."""

    def __init__(self, silent: List[str]) -> None:
        super().__init__(wait_s=0.0)
        self.silent_urls = silent
        self.asked: List[str] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    def answers(self, url: str) -> bool:
        self.asked.append(url)
        return url not in self.silent_urls
