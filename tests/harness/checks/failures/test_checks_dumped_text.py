"""A failed test that quotes a whole file's text sends its failure to that file only, never to the files it mentions.

In T0.11 a wiring test asserted that the README held a heading. pytest's explanation quoted the README's text on one
``E`` line, and that text names ``mkdocs.yml``, ``pyproject.toml`` and ``uv.lock``: each got a fixer, and the three
were blocked on the README (L-68, TKT-6).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import List

from bootstrap_harness.checks.failures.failing_files import FailingFiles
from bootstrap_harness.checks.kinds.python_packages import PythonPackages

README = """# Tool

The site is built from `mkdocs.yml` at the root, and the package is `pyproject.toml` with its `uv.lock`.

## Contributing
"""
WIRING_TEST = """
from pathlib import Path


class TestReadme:
    def test_the_readme_explains_how_to_run_tickets(self):
        text = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
        assert "## Working on tickets" in text
"""
MENTIONED = ["mkdocs.yml", "pyproject.toml", "uv.lock"]


def run_like_the_checks(tmp_path: Path) -> str:
    (tmp_path / "README.md").write_text(README, encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_readme.py").write_text(WIRING_TEST, encoding="utf-8")
    command = PythonPackages().pytest_command("tests", tmp_path)
    ran = subprocess.run(
        [sys.executable, "-m", "pytest", *command[3:], "-p", "no:cacheprovider"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert ran.returncode == 1, ran.stdout + ran.stderr
    return ran.stdout + ran.stderr


def failing(out: str, changed: List[str]) -> List[str]:
    return [name for name, _ in FailingFiles().failing_files(out, changed)]


class TestChecksDumpedText:
    def test_the_failure_quotes_the_readme_s_text_on_one_line(self, tmp_path: Path) -> None:
        out = run_like_the_checks(tmp_path)
        assert any(line.startswith("E ") and "mkdocs.yml" in line and "\\n" in line for line in out.splitlines())

    def test_a_failure_quoting_a_file_s_text_goes_to_that_file_only(self, tmp_path: Path) -> None:
        out = run_like_the_checks(tmp_path)
        assert failing(out, ["README.md", *MENTIONED]) == ["README.md"]

    def test_the_offenders_listed_beside_a_quoted_text_still_get_their_failure(self) -> None:
        out = "E       AssertionError: assert not ['src/a.py:3 bad', 'src/b.py:5 bad'] and 'x\\nuv.lock\\ny'\n"
        assert failing(out, ["src/a.py", "src/b.py", "uv.lock"]) == ["src/a.py", "src/b.py"]
