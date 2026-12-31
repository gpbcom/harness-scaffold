from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / ".claude" / "scripts" / "tickets" / "planning" / "planner_facts.py"
GIT_ENV: Dict[str, str] = {
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}
TICKET = "T9.01"
MERGED = "T9.00"
NOT_MERGED = "T9.03"
OPEN = "T9.02"
AREA = "src/hscaffold/demo"
GRAPH = {
    "tickets": {
        MERGED: {"deps": [], "area": AREA},
        TICKET: {"deps": [MERGED, NOT_MERGED], "area": AREA},
        OPEN: {"deps": [], "area": "backend/sales"},
        NOT_MERGED: {"deps": [], "area": "frontend/packages/ui"},
    }
}
MODULE = """from __future__ import annotations

from typing import ClassVar


class Thing(Base):
    LIMIT: ClassVar[int] = 3
    name: str

    def validate_name(cls, value: str) -> str:
        return value

    def _hidden(self) -> None: ...

    def make(self, count: int) -> str:
        return self.name * count

    async def refresh(self) -> None: ...
"""
TYPESCRIPT = "export function greet(name: string): string {\n  return name\n}\nconst inner = 1\n"


class TestPlannerFacts:
    def git(self, cwd: Path, *args: str) -> str:
        result = subprocess.run(
            ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, env={**os.environ, **GIT_ENV}
        )
        return result.stdout.strip()

    def write(self, root: Path, name: str, text: str = "") -> None:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")

    def repository(self, tmp_path: Path) -> Path:
        main = tmp_path / "main"
        main.mkdir()
        self.git(main, "init", "-q", "-b", "develop")
        self.write(main, "uv.lock", "version = 1\n")
        self.write(main, "docs/technical/architecture.md", "# Architecture\n")
        for index in range(4):
            self.write(main, f"{AREA}/many/item_{index}.py", "from __future__ import annotations\n")
        for index in range(5):
            self.write(main, f"src/hscaffold/other/full/item_{index}.py", "")
        self.git(main, "add", "-A")
        self.git(main, "commit", "-q", "-m", "Layout")
        self.write(main, f"{AREA}/thing.py", MODULE)
        self.write(main, "tests/demo/test_thing.py", "def test_thing() -> None: ...\n")
        self.write(main, "frontend/packages/ui/src/greet.ts", TYPESCRIPT)
        self.git(main, "add", "-A")
        self.git(main, "commit", "-q", "-m", f"{MERGED}: Demo library")
        state = main / ".git" / "erp" / OPEN
        state.mkdir(parents=True)
        paths: List[str] = [f"docs/tickets/{OPEN}/", "uv.lock", "docs/technical/architecture.md"]
        (state / "state.json").write_text(json.dumps({"ticket": OPEN, "paths": paths}), encoding="utf-8")
        tasks = [{"id": "K01", "files": ["backend/sales/src/erp_sales/api/app.py"]}]
        self.write(main, f"docs/tickets/{OPEN}/PLAN.md", f"# Plan\n\n```json\n{json.dumps(tasks)}\n```\n")
        (tmp_path / "graph.json").write_text(json.dumps(GRAPH), encoding="utf-8")
        return main

    def run(self, main: Path, *args: str) -> subprocess.CompletedProcess[str]:
        env = {**os.environ, **GIT_ENV, "HS_TICKET_GRAPH": str(main.parent / "graph.json")}
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args], cwd=main, capture_output=True, text=True, check=False, env=env
        )

    @pytest.fixture
    def page(self, tmp_path: Path) -> str:
        main = self.repository(tmp_path)
        result = self.run(main, "--ticket", TICKET)
        assert result.returncode == 0, result.stderr
        written = main / "docs" / "tickets" / TICKET / "tests-evidences" / "planner-facts.md"
        assert result.stdout.startswith(f"docs/tickets/{TICKET}/tests-evidences/planner-facts.md (")
        return written.read_text(encoding="utf-8")

    def test_the_open_tickets_and_the_files_they_hold_are_listed(self, page: str) -> None:
        assert f"**{OPEN}** (open)" in page
        assert "`backend/sales/src/erp_sales/api/app.py`" in page

    def test_a_shared_file_names_the_ticket_that_holds_it(self, page: str) -> None:
        assert f"| `uv.lock` | {OPEN} |" in page
        assert f"| `docs/technical/architecture.md` | {OPEN} |" in page

    def test_the_folders_of_the_ticket_s_areas_near_the_limit_are_listed(self, page: str) -> None:
        assert f"| `{AREA}/many` | 4 of 5 | none |" in page
        assert "other/full" not in page

    def test_a_merged_prerequisite_gives_its_public_interface(self, page: str) -> None:
        assert "- `hscaffold.demo.thing`: class `Thing(Base)`" in page
        assert "  - `name: str`" in page
        assert "  - `def make(self, count: int) -> str`" in page
        assert "  - `async def refresh(self) -> None`" in page
        assert "  - `export function greet(name: string): string`" in page
        assert "validate_name" not in page
        assert "_hidden" not in page
        assert "test_thing" not in page

    def test_a_prerequisite_not_committed_yet_is_said_unknown(self, page: str) -> None:
        section = page.split(f"### {NOT_MERGED}", 1)[1]
        assert "its interface is not known" in section

    def test_stdout_prints_the_page_and_writes_nothing(self, tmp_path: Path) -> None:
        main = self.repository(tmp_path)
        result = self.run(main, "--ticket", TICKET, "--stdout")
        assert result.returncode == 0, result.stderr
        assert result.stdout.startswith(f"# 🧭 Planner facts: {TICKET}")
        assert not (main / "docs" / "tickets" / TICKET).exists()

    @pytest.mark.parametrize("args", [[], ["--ticket"], ["--ticket", "K01"], ["T9.01"]])
    def test_bad_arguments_are_refused(self, tmp_path: Path, args: List[str]) -> None:
        result = self.run(self.repository(tmp_path), *args)
        assert result.returncode == 2
        assert "usage" in result.stderr

    def test_the_importers_of_the_names_of_the_areas_are_listed(self, tmp_path: Path) -> None:
        main = self.repository(tmp_path)
        self.write(main, "tests/demo/test_thing.py", "from hscaffold.demo.thing import Thing\n")
        result = self.run(main, "--ticket", TICKET, "--stdout")
        assert result.returncode == 0, result.stderr
        assert "## 📥 Importers of the public names of the ticket's areas" in result.stdout
        assert f"- `hscaffold.demo.thing.Thing` (`{AREA}/thing.py`): `tests/demo/test_thing.py`" in result.stdout
