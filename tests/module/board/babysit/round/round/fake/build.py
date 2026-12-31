from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.module.board.babysit.build.build import FixBuild


class BuildRecorder(FixBuild):
    """A build that adds a set number of lines to ``src/app.py`` and its test, and ends with a set message."""

    def __init__(self, root: Path) -> None:
        super().__init__(root)
        self.calls: List[str] = []
        self.message: Optional[str] = None
        self.lines = 1
        self.test_lines = 0

    async def build(self, ticket_id: str) -> Optional[str]:
        self.calls.append(ticket_id)
        added = "".join(f"value_{index} = {index}\n" for index in range(self.lines))
        (self.root / "src" / "app.py").write_text("print('app')\n" + added, encoding="utf-8")
        if self.test_lines:
            test = self.root / "tests" / "test_app.py"
            test.parent.mkdir(exist_ok=True)
            test.write_text(
                "".join(f"checked_{index} = {index}\n" for index in range(self.test_lines)), encoding="utf-8"
            )
        return self.message
