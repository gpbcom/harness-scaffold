"""``checks.py`` writes the derived files again in its clean tree before the checks, as ``finish`` will commit them
(TKT-16, TKT-29, D576).

The clean tree holds ``HEAD`` with the ticket's own files only, and ``backend/models/importers.yaml`` belongs to no
ticket: without this step, the checks would judge the map of ``HEAD`` while the commit holds one written again.
"""

from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.checks.pre_push.helpers import copy_checks, git

TICKET = "T9.08"
CODE = "tests/test_sample.py"
PROGRESS = f"docs/tickets/{TICKET}/PROGRESS.md"
IMPORTERS = "backend/models/importers.yaml"
WRITER = """import pathlib, sys
root = pathlib.Path(sys.argv[sys.argv.index("--root") + 1])
with open({log!r}, "a", encoding="utf-8") as log:
    log.write(str(root) + "\\n")
(root / {importers!r}).write_text("modules:\\n  # written again\\n", encoding="utf-8")
"""


def a_ticket(tmp_path: Path) -> Tuple[Path, Path, Path]:
    """Return a checkout on ``feature/tickets`` whose ticket changed a test, its stand-in tools and the writer's log."""
    main = tmp_path / "main"
    main.mkdir()
    git(main, "init", "-q", "-b", "develop")
    log = tmp_path / "writer.log"
    copy_checks(
        main,
        {
            ".claude/scripts/tickets/ticket_refs.py": "import sys\n",
            ".github/scripts/models/importers.py": WRITER.format(log=str(log), importers=IMPORTERS),
            "backend/models/src/erp_models/__init__.py": "",
            IMPORTERS: "modules:\n",
            CODE: "VALUE = 1\n",
        },
    )
    git(main, "add", "-A")
    git(main, "commit", "-q", "-m", "base")
    git(main, "checkout", "-q", "-b", "feature/tickets")
    state = main / ".git" / "erp" / TICKET
    state.mkdir(parents=True)
    (state / "state.json").write_text(
        json.dumps({"ticket": TICKET, "paths": ["tests/", f"docs/tickets/{TICKET}/"]}), encoding="utf-8"
    )
    (main / PROGRESS).parent.mkdir(parents=True)
    (main / PROGRESS).write_text("# Progress\n", encoding="utf-8")
    tools = tmp_path / "bin"
    tools.mkdir()
    uv = tools / "uv"
    uv.write_text(f"#!{sys.executable}\nimport sys\nsys.exit(0)\n", encoding="utf-8")
    uv.chmod(0o755)
    return main, tools, log


def verify(main: Path, tools: Path) -> JsonTypes.Object:
    env: Dict[str, str] = {**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}
    script = main / ".claude" / "scripts" / "tickets" / "checks.py"
    result = subprocess.run(
        [sys.executable, str(script), "--ticket", TICKET],
        cwd=main,
        capture_output=True,
        text=True,
        check=False,
        env=env,
        timeout=120,
    )
    lines: List[str] = result.stdout.splitlines()
    assert lines, result.stderr
    verdict: JsonTypes.Object = json.loads(lines[-1])
    return verdict


class TestChecksDerived:
    def test_the_map_of_the_model_importers_is_written_again_in_the_clean_tree(self, tmp_path: Path) -> None:
        main, tools, log = a_ticket(tmp_path)
        (main / CODE).write_text("VALUE = 2\n", encoding="utf-8")
        verify(main, tools)
        roots = log.read_text(encoding="utf-8").splitlines() if log.is_file() else []
        assert len(roots) == 1, roots
        assert Path(roots[0]).resolve() != main.resolve()
        assert (main / IMPORTERS).read_text(encoding="utf-8") == "modules:\n"

    def test_a_change_without_python_leaves_the_map_alone(self, tmp_path: Path) -> None:
        main, tools, log = a_ticket(tmp_path)
        (main / "tests" / "notes.md").write_text("A note.\n", encoding="utf-8")
        verify(main, tools)
        assert not log.is_file()
