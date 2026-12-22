"""The view of a ticket's ``PLAN.md`` is drawn by the renderer its ``plan view`` check uses (TKT-6).

On 2026-12-22 T8.05, T9.05 and T5.09 stopped after their last verify round: ``checks.py`` judged the view in its clean
tree, with develop's renderer, while the scribe sent to fix it ran ``plan.py render`` in the main checkout, whose
renderer carried T5.31's uncommitted change, so every round failed again on "the readable view is out of date". Here
the main checkout holds another ticket's uncommitted renderer, and ``plan.py`` is a stand-in that draws a view naming
its renderer, and checks it.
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
from tests.harness.checks.pre_push.helpers import copy_checks, git, stand_in

TICKET = "T9.08"
PLAN = f"docs/tickets/{TICKET}/PLAN.md"
PLAN_SCRIPT = ".claude/scripts/tickets/plan.py"
GRAPH = '```json\n{"tasks": [{"id": "K01", "files": ["src/a.py"]}]}\n```\n'
STALE_PLAN = f"# Plan\n\n## Task graph\n\n{GRAPH}\n## View\n\nAn old view.\n"
RENDERER = (
    "import pathlib, sys\n"
    "action, ticket = sys.argv[1], sys.argv[sys.argv.index('--ticket') + 1]\n"
    "plan = pathlib.Path('docs/tickets') / ticket / 'PLAN.md'\n"
    "text = plan.read_text(encoding='utf-8')\n"
    "graph_end = text.index('```\\n', text.index('```json')) + 4\n"
    "drawn = {head} + '\\n## View\\n\\nDrawn by renderer {name}.\\n'\n"
    "if action == 'render':\n"
    "    plan.write_text(drawn, encoding='utf-8')\n"
    "elif drawn != text:\n"
    "    print(f'{{plan}}: the readable view is out of date. Run plan.py render --ticket {{ticket}}.')\n"
    "    sys.exit(1)\n"
)


def renderer(name: str, head: str = "text[:graph_end]") -> str:
    return RENDERER.format(name=name, head=head)


def a_ticket_with_a_stale_view(tmp_path: Path, develop_renderer: str) -> Tuple[Path, Path]:
    """Return a clone on ``feature/tickets``, behind ``origin/develop``, whose ticket holds a stale view of its plan
    and whose ``plan.py`` carries another ticket's uncommitted renderer, and the stand-in tools folder."""
    upstream = tmp_path / "origin"
    upstream.mkdir()
    git(upstream, "init", "-q", "-b", "develop")
    copy_checks(upstream, {".claude/scripts/tickets/ticket_refs.py": "import sys\n", PLAN_SCRIPT: develop_renderer})
    git(upstream, "add", "-A")
    git(upstream, "commit", "-q", "-m", "base")
    main = tmp_path / "main"
    git(tmp_path, "clone", "-q", "-b", "develop", str(upstream), str(main))
    git(main, "checkout", "-q", "-b", "feature/tickets")
    (upstream / "docs").mkdir()
    (upstream / "docs" / "develop.md").write_text("develop moved on\n", encoding="utf-8")
    git(upstream, "add", "-A")
    git(upstream, "commit", "-q", "-m", "develop moves on")
    state = main / ".git" / "erp" / TICKET
    state.mkdir(parents=True)
    (state / "state.json").write_text(
        json.dumps({"ticket": TICKET, "paths": [f"docs/tickets/{TICKET}/"]}), encoding="utf-8"
    )
    (main / PLAN).parent.mkdir(parents=True)
    (main / PLAN).write_text(STALE_PLAN, encoding="utf-8")
    (main / PLAN_SCRIPT).write_text(renderer("of another ticket"), encoding="utf-8")
    tools = tmp_path / "bin"
    tools.mkdir()
    stand_in(tools, "uv", tmp_path / "tools.log")
    return main, tools


def checks(repo: Path, tools: Path, *args: str) -> Tuple[int, str, str]:
    env: Dict[str, str] = {**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}
    result = subprocess.run(
        [sys.executable, str(repo / ".claude" / "scripts" / "tickets" / "checks.py"), "--ticket", TICKET, *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
        env=env,
        timeout=120,
    )
    return result.returncode, result.stdout, result.stderr


def verdict_of(stdout: str) -> JsonTypes.Object:
    verdict: JsonTypes.Object = json.loads(stdout.splitlines()[-1])
    return verdict


def plan_view_failures(verdict: JsonTypes.Object) -> List[str]:
    listed = verdict["failures"]
    assert isinstance(listed, list)
    return [str(failure["detail"]) for failure in listed if failure["check"] == "plan view"]


def leftover_trees(tmp_path: Path) -> List[str]:
    folder = tmp_path / ".main-erp-checks"
    return sorted(path.name for path in folder.glob("erp-checks-*")) if folder.is_dir() else []


class TestChecksRenderPlan:
    def test_render_plan_draws_the_view_with_the_renderer_of_the_check_s_tree(self, tmp_path: Path) -> None:
        main, tools = a_ticket_with_a_stale_view(tmp_path, renderer("of develop"))
        code, out, err = checks(main, tools, "--render-plan")
        assert code == 0, err
        assert f"{PLAN}: the readable view is drawn" in out
        drawn = (main / PLAN).read_text(encoding="utf-8")
        assert drawn.endswith("Drawn by renderer of develop.\n")
        assert GRAPH in drawn
        assert (main / PLAN_SCRIPT).read_text(encoding="utf-8") == renderer("of another ticket")
        assert leftover_trees(tmp_path) == []

    def test_a_failed_plan_view_names_render_plan_and_the_view_it_draws_passes_every_later_round(
        self, tmp_path: Path
    ) -> None:
        main, tools = a_ticket_with_a_stale_view(tmp_path, renderer("of develop"))
        code, out, _ = checks(main, tools)
        details = plan_view_failures(verdict_of(out))
        assert code == 1
        assert len(details) == 1
        assert f"checks.py --ticket {TICKET} --render-plan" in details[0]
        assert checks(main, tools, "--render-plan")[0] == 0
        code, out, _ = checks(main, tools)
        first = verdict_of(out)
        assert code == 0, first
        assert "plan view" in first["passed_checks"]  # type: ignore[operator]
        code, out, _ = checks(main, tools)
        reused = verdict_of(out)
        assert code == 0, reused
        assert "reused" in reused
        assert plan_view_failures(reused) == []
        assert leftover_trees(tmp_path) == []

    def test_a_renderer_that_changes_the_json_block_writes_nothing_back(self, tmp_path: Path) -> None:
        rewriting = renderer("of develop", head="text[:graph_end].replace('K01', 'K02')")
        main, tools = a_ticket_with_a_stale_view(tmp_path, rewriting)
        code, _, err = checks(main, tools, "--render-plan")
        assert code == 1
        assert "changed the json block" in err
        assert (main / PLAN).read_text(encoding="utf-8") == STALE_PLAN
        assert leftover_trees(tmp_path) == []
