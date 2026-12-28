from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from tests.e2e.parity.checklist.checklist import ParityChecklist
from tests.e2e.parity.checklist.row import ChecklistRow


@pytest.fixture
def sample_root(tmp_path: Path) -> Path:
    root = tmp_path / "sample"
    script = ".claude/scripts/tickets/plan.py"
    test_file = "tests/e2e/parity/sample/test_sample.py"
    commands = {"commands": [{"skill": "tickets-approve"}]}
    files = {
        "docs/harness/rules/tkt-1.md": "# TKT-1\n",
        "docs/harness/rules/tkt-2.md": "# TKT-2\n",
        ".claude/rules/command-skills.json": json.dumps(commands),
        script: 'if __name__ == "__main__":\n    pass\n',
        test_file: "class TestSample:\n    def test_it(self) -> None:\n        pass\n",
    }
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


@pytest.fixture
def complete_rows() -> List[ChecklistRow]:
    items = [
        ("rule", "TKT-1"),
        ("rule", "TKT-2"),
        ("command", "tickets-approve"),
        ("script", ".claude/scripts/tickets/plan.py"),
    ]
    return [
        ChecklistRow(
            line=line,
            source=source,
            item=item,
            feature=f"the feature replacing {item}",
            test_file="tests/e2e/parity/sample/test_sample.py",
            test="TestSample.test_it",
            state="carried",
            why="",
            decision="",
        )
        for line, (source, item) in enumerate(items, start=5)
    ]


@pytest.fixture
def write_page(sample_root: Path) -> Callable[[List[ChecklistRow]], Path]:
    def write(rows: List[ChecklistRow]) -> Path:
        header = ParityChecklist.HEADER
        lines = ["# Parity", "", f"| {' | '.join(header)} |", f"|{'---|' * len(header)}"]
        for row in rows:
            cells = [f"`{cell}`" if cell else "" for cell in row[1:]]
            lines.append(f"| {' | '.join(cells)} |")
        page = sample_root / "docs" / "technical" / "parity.md"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return page

    return write
