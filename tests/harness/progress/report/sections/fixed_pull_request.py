from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from bootstrap_harness.tickets.group.group_report import GroupReport


class FixedPullRequest(GroupReport):
    """A group report whose pull request line is a fixed text."""

    def __init__(self, text: str) -> None:
        super().__init__()
        self.text = text

    def pull_request_line(self, main: Path, ticket: str) -> str:
        return self.text
