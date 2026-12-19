"""The derived files belong to no ticket: ``integrate`` writes them again, ``finish`` commits them from the ticket's
own files (TKT-16, TKT-29, D576).

``backend/models/importers.yaml`` changes with every import of ``erp_models``, and a container folder's graph with
every change below it. Held by the tickets, they would make every ticket of the shared checkout wait for one file;
committed from the shared checkout, they would carry another ticket's uncommitted work.
"""

from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path
from typing import Dict

# First-party imports
from tests.harness.ticket_tree.helpers import (
    OTHER,
    SHARED_BRANCH,
    TICKET,
    add_ticket,
    documents_problems,
    environment,
    git,
    make_repo,
    run,
    run_json,
    state_path,
    worker_writes,
)
from tests.harness.tidy_staged.helpers import with_fake_uvx

IMPORTERS = "backend/models/importers.yaml"
MINE = "backend/shared/mine/src/erp_mine/mine.py"
THEIRS = "backend/shared/theirs/src/erp_theirs/theirs.py"
# A stand-in for the writer of ``importers.yaml``: it lists the Python files of the packages, so that the map tells
# which tree it was written from.
WRITER = f"""#!{sys.executable}
import pathlib, sys
root = pathlib.Path(sys.argv[sys.argv.index("--root") + 1])
names = sorted(p.relative_to(root).as_posix() for p in (root / "backend" / "shared").rglob("*.py"))
(root / "{IMPORTERS}").write_text("modules:\\n" + "".join(f"  # {{name}}\\n" for name in names), encoding="utf-8")
"""


def write(root: Path, files: Dict[str, str]) -> None:
    for relative, text in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def two_tickets(tmp_path: Path) -> Path:
    """Return a checkout where the ticket integrated ``MINE`` and a stale map, and the other ticket holds ``THEIRS``."""
    main = make_repo(tmp_path)
    write(
        main,
        {
            ".github/scripts/models/importers.py": WRITER,
            "backend/models/src/erp_models/__init__.py": "",
            IMPORTERS: "modules:\n",
        },
    )
    git(main, "add", "-A", "--", ".github", "backend")
    git(main, "commit", "-q", "-m", "models")
    add_ticket(main, OTHER)
    assert run(main, "prepare").returncode == 0
    assert run(main, "prepare", ticket=OTHER).returncode == 0
    write(main, {THEIRS: "THEIRS = 1\n"})
    path = state_path(main, OTHER)
    state = json.loads(path.read_text(encoding="utf-8"))
    state["paths"] = sorted({*state.get("paths", []), THEIRS})
    path.write_text(json.dumps(state), encoding="utf-8")
    worker_writes(main, "w1", "K01", {MINE: "MINE = 1\n", IMPORTERS: "stale, hand-written\n"})
    return main


class TestTicketTreeDerived:
    def test_integrate_writes_the_map_again_from_the_shared_checkout_and_never_takes_it_as_the_ticket_s(
        self, tmp_path: Path
    ) -> None:
        main = two_tickets(tmp_path)
        result = run_json(main, "integrate", "--task", "K01")
        assert result["refused"] == []
        assert result["derived"] == [IMPORTERS]
        written = (main / IMPORTERS).read_text(encoding="utf-8")
        assert MINE in written
        assert THEIRS in written
        mine = run_json(main, "status")["paths"]
        assert isinstance(mine, list)
        assert MINE in mine
        assert IMPORTERS not in mine

    def test_integrate_leaves_the_graphs_to_the_checks_and_the_finish(self, tmp_path: Path) -> None:
        """L-130: a graph drawn at each wave is made stale by the next wave of any running ticket, and the graph of
        a large package took 20 minutes to draw, so integrations ran out of their time."""
        main = two_tickets(tmp_path)
        write(main, {"backend/shared/mine/README.md": "# Mine\n"})
        git(main, "add", "--", "backend/shared/mine/README.md")
        git(main, "commit", "-q", "-m", "readme")
        result = run(main, "integrate", "--task", "K01", env={**environment(), "PATH": with_fake_uvx(tmp_path)})
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout)["derived"] == [IMPORTERS]
        assert not (main / "backend/shared/mine/.graphify").exists()
        assert "graph" not in result.stderr

    def test_finish_commits_the_map_written_from_the_ticket_s_own_files(self, tmp_path: Path) -> None:
        main = two_tickets(tmp_path)
        run_json(main, "integrate", "--task", "K01")
        assert documents_problems(main, "", "") == ""
        result = run(main, "finish", "--no-pull-request")
        assert result.returncode == 0, result.stderr
        committed = git(main, "show", f"{SHARED_BRANCH}:{IMPORTERS}")
        assert MINE in committed
        assert THEIRS not in committed
        assert THEIRS in (main / IMPORTERS).read_text(encoding="utf-8")
        assert f"{TICKET}" in git(main, "log", "-1", "--format=%s", SHARED_BRANCH)

    def test_follow_develop_takes_develop_s_map_then_writes_it_again_never_a_conflict(self, tmp_path: Path) -> None:
        """L-130: it redraws no graph either, since ``finish`` redraws them from the ticket's own files."""
        main = two_tickets(tmp_path)
        run_json(main, "integrate", "--task", "K01")
        git(tmp_path, "init", "-q", "--bare", "-b", "develop", str(tmp_path / "remote.git"))
        git(main, "remote", "add", "origin", str(tmp_path / "remote.git"))
        git(main, "push", "-q", "origin", "HEAD:develop")
        other = tmp_path / "other"
        git(tmp_path, "clone", "-q", "-b", "develop", str(tmp_path / "remote.git"), str(other))
        write(other, {IMPORTERS: "modules:\n  # written on develop\n", "harness.txt": "fixed\n"})
        git(other, "add", "-A")
        git(other, "commit", "-q", "-m", "a harness fix on develop")
        git(other, "push", "-q", "origin", "develop")
        write(main, {"backend/shared/mine/README.md": "# Mine\n"})
        result = run(main, "follow-develop", env={**environment(), "PATH": with_fake_uvx(tmp_path)})
        assert result.returncode == 0, result.stderr
        moved = json.loads(result.stdout)
        assert moved["moved"] is True
        assert moved["derived"] == [IMPORTERS]
        assert not (main / "backend/shared/mine/.graphify").exists()
        written = (main / IMPORTERS).read_text(encoding="utf-8")
        assert MINE in written
        assert THEIRS in written
        assert (main / "harness.txt").read_text(encoding="utf-8") == "fixed\n"
