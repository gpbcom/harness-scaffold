from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import pytest

from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.model.module.ticket.done.verdict.verdict import DoneVerdict
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.extension.pack.typescript.generated.project.project import GeneratedProject
from tests.module.ticket.plan.helpers import a_task

TICKET = "T1.01"
STEP_TIMEOUT_S = 1200
GITIGNORE = """\
.venv/
node_modules/
__pycache__/
.ruff_cache/
.mypy_cache/
.pytest_cache/
dist/
coverage/
test-results/
playwright-report/
"""
HARNESS_YAML = """\
project:
  name: demo
languages: [%s]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
modules:
  tickets: true
"""
PYTHON_SOURCE = '''\
from __future__ import annotations


class Shop:
    """A shop that shouts."""

    ############################
    # Publicly Exposed Methods #
    ############################

    def shout(self, text: str) -> str:
        """Return the text in capitals.

        Args:
            text (str): The text to change.

        Returns:
            str: The text in capitals.
        """
        return text.upper()
'''
PYTHON_TEST = """\
from __future__ import annotations

from demo.shop import Shop


class TestShop:
    def test_the_text_is_upper_cased(self) -> None:
        assert Shop().shout("a") == "A"
"""
PYTHON_PLANTED = PYTHON_SOURCE.replace("\n\n\nclass", "\n\nimport os\n\n\nclass", 1)
TYPESCRIPT_SOURCE = """\
export function shout(text: string): string {
  return text.toUpperCase();
}
"""
TYPESCRIPT_TEST = """\
import { describe, expect, it } from "vitest";
import { shout } from "./shop";

describe("shout", () => {
  it("upper-cases the text", () => {
    expect(shout("a")).toBe("A");
  });
});
"""
TYPESCRIPT_PLANTED = TYPESCRIPT_SOURCE.replace("  return", "  const unused = 1;\n  return", 1)


@dataclass(frozen=True)
class DoneProject:
    """A generated project, its own files and the line of the error planted in the source."""

    root: Path
    source: str
    language: str
    planted: str
    planted_line: int


def isolate(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove the variables that would leak the test run into the project's tools."""
    for name in list(os.environ):
        if name in ("VIRTUAL_ENV", "PYTHONPATH", "PYTHONHOME") or name.startswith("PYTEST_"):
            monkeypatch.delenv(name, raising=False)


def require_python_tools() -> None:
    """Skip when uv is missing, and fail instead when the variable CI is set."""
    if shutil.which("uv") is None:
        if os.environ.get("CI"):
            pytest.fail("The program uv is not installed.")
        pytest.skip("The program uv is not installed.")


def require_typescript_tools() -> None:
    """Skip unless HSCAFFOLD_NODE_PROJECTS is 1, and then fail when node or pnpm is missing."""
    if os.environ.get("HSCAFFOLD_NODE_PROJECTS") != "1":
        pytest.skip("Set HSCAFFOLD_NODE_PROJECTS=1 to run the generated TypeScript projects.")
    for tool in ("node", "pnpm"):
        if shutil.which(tool) is None:
            pytest.fail(f"The tool {tool} is not installed.")


def a_config(language: str) -> HarnessConfig:
    """Build the configuration of a project in one language."""
    return HarnessConfig.model_validate(
        {
            "project": {"name": "demo"},
            "languages": [language],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
    )


def run(arguments: Sequence[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    """Run a command to its end and fail the test with its output when it exits non-zero."""
    program = shutil.which(arguments[0]) or arguments[0]
    result = subprocess.run(
        [program, *arguments[1:]],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=STEP_TIMEOUT_S,
    )
    assert result.returncode == 0, (
        f"Command {list(arguments)} failed.\nstdout:\n{result.stdout[-4000:]}\nstderr:\n{result.stderr[-4000:]}"
    )
    return result


def git(root: Path, *arguments: str) -> None:
    """Run one git command in a folder."""
    run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *arguments], root)


def write_files(root: Path, files: Dict[str, str]) -> None:
    """Write text files below a folder, creating the folders."""
    for name, text in files.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)


def write_python(root: Path, config: HarnessConfig) -> None:
    """Write the Python pack's skeleton, with the commands read from the pack."""
    pack = PythonPack()
    for file in pack.toolchain_skeleton(config, ["."], "default"):
        template = Template(id=file.template, version="1", path=pack.template_path(file.template))
        target = root / file.target_path
        target.parent.mkdir(parents=True, exist_ok=True)
        TemplateRenderer([template]).write(file.template, config, target)


def pack_command(language: str, name: str) -> List[str]:
    """Return the arguments of one command of a pack's default toolchain."""
    if language == "python":
        commands = PythonPack().commands("default")
    else:
        return GeneratedProject(Path("."), "default").command(name)
    for command in commands:
        if command.name == name:
            return list(command.arguments)
    raise KeyError(name)


def a_done_project(parent: Path, language: str) -> DoneProject:
    """Generate a project in a folder holding a space, install and format it, and push it on a bare origin.

    The project is committed on develop, then its own source file and test are committed on feature/tickets, which
    holds the plan of ticket T1.01.
    """
    root = parent / "my project"
    root.mkdir()
    config = a_config(language)
    if language == "python":
        write_python(root, config)
        source, test = "src/demo/shop.py", "tests/test_shop.py"
        own = {source: PYTHON_SOURCE, test: PYTHON_TEST}
        planted, marker = PYTHON_PLANTED, "import os"
    else:
        GeneratedProject(root, "default").write(config)
        source, test = "src/shop.ts", "src/shop.test.ts"
        own = {source: TYPESCRIPT_SOURCE, test: TYPESCRIPT_TEST}
        planted, marker = TYPESCRIPT_PLANTED, "const unused"
    write_files(root, {"harness.yaml": HARNESS_YAML % language, ".gitignore": GITIGNORE})
    write_files(root, own)
    run(pack_command(language, "install"), root)
    run(pack_command(language, "format"), root)
    origin = parent / "origin.git"
    git(parent, "init", "--bare", str(origin))
    git(root, "init", "-b", "develop")
    git(root, "remote", "add", "origin", str(origin))
    git(root, "add", "--all", "--", ".", *(f":(exclude){name}" for name in own))
    git(root, "commit", "-m", "Project")
    git(root, "push", "-u", "origin", "develop")
    git(root, "switch", "-c", "feature/tickets")
    folder = root / "docs" / "tickets" / TICKET
    folder.mkdir(parents=True)
    plan = [
        a_task("K01", agent="test-writer", files=[test]),
        a_task("K02", agent="implementer", depends_on=["K01"], files=[source]),
    ]
    TicketPlanFile(folder).write("Shop", plan)
    git(root, "add", "--all")
    git(root, "commit", "-m", "Plan and own files")
    planted_line = next(n for n, text in enumerate(planted.splitlines(), start=1) if marker in text)
    return DoneProject(root=root, source=source, language=language, planted=planted, planted_line=planted_line)


def plant_error(project: DoneProject) -> None:
    """Replace the own source file with the one holding the planted lint error, and commit it."""
    write_files(project.root, {project.source: project.planted})
    git(project.root, "add", "--all")
    git(project.root, "commit", "-m", "Plant an error")


def verdict_named(report: DoneReport, name: str) -> Optional[DoneVerdict]:
    """Return the verdict of a check by its name, or None."""
    return next((verdict for verdict in report.verdicts if verdict.name == name), None)
