"""A fixture repository after T1.06 and T1.37, and the plans of T1.12 read against it (TKT-3).

T1.06 built the devops service's ``AppFactory`` in ``backend/devops/src/erp_devops/api/app_factory.py``, and T1.37
moved the services from ``backend/services/<service>/`` to ``backend/<service>/``. T1.12's plan, approved before both
merged, still read ``T1.06's backend/devops/src/erp_devops/api/http/app_builder.py`` (task K25) and gave task K26 the
README and the graph of ``backend/services/``: each worker stopped mid-run. ``T7_11_LAYOUT`` and ``T5_12_CASES`` are
the texts of T7.11's K08 and T5.12's K08 the gate refused on 2026-12-22 (a project's layout, a test's inputs).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

from pydantic import JsonValue

TICKET = "T9.99"
SCRIPT = Path(__file__).resolve().parents[3] / ".claude" / "skills" / "ticket" / "scripts" / "check_plan_paths.py"
GIT_ENV: Dict[str, str] = {
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}
TREE: Dict[str, str] = {
    "backend/README.md": "# Back end\n",
    "backend/devops/README.md": "# Devops\n",
    "backend/devops/pyproject.toml": "[project]\nname = 'devops'\n",
    "backend/devops/src/erp_devops/api/app_factory.py": "class AppFactory: ...\n",
    "backend/devops/src/erp_devops/api/v1/health/health_router.py": "router = None\n",
    "backend/devops/tests/api/test_openapi.py": "def test_openapi() -> None: ...\n",
    "backend/devops/tests/api/test_app_factory.py": "def test_build() -> None: ...\n",
    ".claude/scripts/docs/readmes.py": "\n",
    ".github/workflows/ci.yml": "name: ci\n",
    ".claude/skills/ticket/scripts/check_plan.py": "\n",
    "docs/specs/02-functional/f25-devops-agents/business-rules/br-f25-11-agents-metered-and-audited.md": "# BR\n",
    "docs/tickets/T9.99/TICKET.md": "# T9.99\n",
    "tests/harness/plan_paths/test_x.py": "\n",
    ".gitignore": "dist/\nlogs/\n",
}
APP_BUILDER = "backend/devops/src/erp_devops/api/http/app_builder.py"
K25_STALE: Dict[str, JsonValue] = {
    "id": "K25",
    "title": "API: wire the three routers into T1.06's AppBuilder under /v1",
    "agent": "implementer",
    "depends_on": ["K01"],
    "files": [APP_BUILDER, "backend/devops/tests/api/http/test_app_builder.py"],
    "brief": (
        f"In T1.06's {APP_BUILDER}, build `AgentServices(store)` and include the routers of K22, K23 and K24 "
        "under /v1, beside T1.06's own routes. Specifications: BR-F25-11 "
        "(docs/specs/02-functional/f25-devops-agents/business-rules/br-f25-11-agents-metered-and-audited.md)."
    ),
    "done_when": "`uv run --package devops pytest backend/devops/tests -n 2` passes.",
    "wave": 2,
}
K26_STALE: Dict[str, JsonValue] = {
    "id": "K26",
    "title": "READMEs: devops service, backend/services and backend, with their graphify graphs",
    "agent": "doc-writer",
    "depends_on": ["K25"],
    "files": [
        "backend/devops/README.md",
        "backend/devops/.graphify/",
        "backend/services/README.md",
        "backend/services/.graphify/",
    ],
    "brief": "Update backend/devops/README.md, then backend/services/README.md, with the `readme` skill.",
    "done_when": (
        "`python3 .claude/scripts/docs/readmes.py check --folder backend/devops` and "
        "`python3 .claude/scripts/docs/readmes.py check --folder backend/services` print nothing."
    ),
    "wave": 3,
}
K25_FIXED: Dict[str, JsonValue] = {
    **K25_STALE,
    "files": [
        "backend/devops/src/erp_devops/api/app_factory.py",
        "backend/devops/src/erp_devops/api/v1/runs/",
        "backend/devops/tests/api/test_app_factory.py",
    ],
    "brief": (
        "Move the routers from backend/devops/src/erp_devops/api/http/{runs,rights,audit}/ to "
        "backend/devops/src/erp_devops/api/v1/runs/ (plan change approved by the person: T1.06 built no AppBuilder, "
        "its builder is AppFactory). In backend/devops/src/erp_devops/api/app_factory.py, AppFactory.build() "
        "includes the routers, so tests/api/test_openapi.py passes. Then delete "
        "backend/devops/src/erp_devops/api/http/ entirely."
    ),
}
K26_FIXED: Dict[str, JsonValue] = {
    **K26_STALE,
    "files": ["backend/devops/README.md", "backend/devops/.graphify/", "backend/README.md", "backend/.graphify/"],
    "brief": (
        "Update backend/devops/README.md, then backend/README.md. (Plan change approved by the person on "
        "2026-12-01: backend/services/ no longer exists since T1.37, services live at backend/<service>/.)"
    ),
    "done_when": (
        "`python3 .claude/scripts/docs/readmes.py check --folder backend/devops` and "
        "`python3 .claude/scripts/docs/readmes.py check --folder backend` print nothing."
    ),
}
T7_01_PLACES = (
    "Module hscaffold.module.adoption.scan.place.place\n"
    "  class PlaceFinder\n"
    '    SPECIFICATION_FOLDERS: ClassVar[Tuple[str, ...]] = ("docs/specs", "docs/specifications", "specs", '
    '"specifications")\n'
    '    HOOK_PLACES: ClassVar[Tuple[str, ...]] = (\n        ".githooks",\n        "docs/hooks",\n    )\n'
)
T7_02_INCLUDES = (
    "`includes(text)` gives one `InstructionInclude(line, target)` per `@target`. Examples:\n"
    "  - `See @docs/rules.md.` gives `docs/rules.md`;\n"
    "  - `@./docs/style.md` gives `./docs/style.md`;\n"
    "  - `@~/.claude/mine.md` gives `~/.claude/mine.md`.\n"
)
T7_11_LAYOUT = (
    "hscaffold.module.adoption.importer.source.bmad.bmad\n"
    "  class BmadReader(ImportSourceReader): SOURCE = ImportSource.BMAD; "
    'FOLDER = "docs"; marker: docs/prd.md is a file\n'
    "    read(root) returns ImportReading(source=BMAD, changes=[]) with, in this order:\n"
    '    - each line of docs/prd.md of the form "FR<n>: <text>" -> ImportItem(source_id="FR<n>", kind="br")\n'
    '    - docs/project-brief.md or docs/brief.md, when present -> source_id "brief", kind None\n'
    '    - docs/architecture.md, when present -> source_id "architecture", kind None\n'
)
T5_12_CASES = (
    "In `test_graph.py`, `TestCodeGraphPath`, with parametrized cases:\n"
    "- these are graphs: `.graphify/graph.svg`, `src/a/.graphify/graph.svg`, `.graphify`, and a Windows path "
    "`src\\\\a\\\\.graphify\\\\graph.svg`;\n"
    "- these are not: `graphify.py`, `src/graphify/x.py`, `docs/.graphify-notes.md`;\n"
    "- `graph_paths` keeps the order."
)
K01: Dict[str, JsonValue] = {
    "id": "K01",
    "title": "Tests",
    "agent": "test-writer",
    "depends_on": [],
    "files": ["backend/devops/tests/api/v1/runs/"],
    "brief": "Write the tests of the runs router in backend/devops/tests/api/v1/runs/.",
    "done_when": "They load.",
    "wave": 1,
}


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, text=True, env={**os.environ, **GIT_ENV}
    )
    return result.stdout.strip()


def make_tree(root: Path, with_git: bool = True) -> Path:
    for name, text in TREE.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    if with_git:
        git(root, "init", "-q", "-b", "develop")
    return root


def a_task(task_id: str, brief: str, files: Optional[List[str]] = None, done_when: str = "It works.") -> JsonValue:
    return {
        "id": task_id,
        "title": f"Task {task_id}",
        "agent": "implementer",
        "depends_on": [],
        "files": files if files is not None else [f"backend/devops/src/erp_devops/{task_id.lower()}.py"],
        "brief": brief,
        "done_when": done_when,
        "wave": 1,
    }


def write_plan(root: Path, tasks: List[JsonValue], ticket: str = TICKET) -> Path:
    path = root / "docs" / "tickets" / ticket / "PLAN.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    block = json.dumps(tasks, indent=2)
    path.write_text(f"# Plan\n\n**Plan:** 🟢 Approved\n\n```json\n{block}\n```\n", encoding="utf-8")
    return path


def run_check(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *(args if args else (TICKET, "--root", str(root)))],
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
