from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding


class StandInWritingFixer:
    """A fixer that writes a given content to a given own file of the checkout.

    Attributes:
        path (Path): The file it writes.
        content (str): What it writes.
        calls (List[List[ReviewFinding]]): The findings of each call, in order.
        logger (Logger): Logger instance.
    """

    def __init__(self, root: Path, own_file: str, content: str, logger: Optional[Logger] = None) -> None:
        self.logger = logger if logger else getLogger(__name__)
        self.path = root / own_file
        self.content = content
        self.calls: List[List[ReviewFinding]] = []

    async def fix(self, findings: List[ReviewFinding]) -> List[str]:
        self.calls.append(list(findings))
        self.path.write_text(self.content, encoding="utf-8")
        self.logger.debug("Fixed %d findings.", len(findings))
        return [finding.text for finding in findings]
