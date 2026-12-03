"""The shared branch follows develop while tickets run, keeping their uncommitted work (TKT-5, TKT-16)."""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from tests.harness.ticket_tree.helpers import SHARED_BRANCH, TICKET_FOLDER, git, make_repo, run, run_json

ROUTER = "svc/api/http/router.py"
MOVED: Dict[str, str] = {ROUTER: "the router\n", "svc/api/http/health.py": "the health router\n"}
DELETED = "team/worker_record.py"
IGNORED = "__pycache__/\n"


def develop_moves(tmp_path: Path, main: Path, files: dict) -> str:
    """Commit ``files`` on develop in another clone, push it, and return the new develop commit."""
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", "-b", "develop", str(tmp_path / "remote.git"), str(other))
    for name, text in files.items():
        (other / name).parent.mkdir(parents=True, exist_ok=True)
        (other / name).write_text(text, encoding="utf-8")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", "a harness fix on develop")
    git(other, "push", "-q", "origin", "develop")
    return git(other, "rev-parse", "HEAD")


def develop_moves_away(tmp_path: Path, moves: Dict[str, str], deletions: List[str]) -> str:
    """Move and delete files on develop in another clone, as #942 and the harness conversion did, and push it."""
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", "-b", "develop", str(tmp_path / "remote.git"), str(other))
    for source, destination in moves.items():
        (other / destination).parent.mkdir(parents=True, exist_ok=True)
        git(other, "mv", source, destination)
    if deletions:
        git(other, "rm", "-q", *deletions)
    git(other, "commit", "-q", "-m", "develop moves and deletes files")
    git(other, "push", "-q", "origin", "develop")
    return git(other, "rev-parse", "HEAD")


def tickets_at_work(tmp_path: Path, tracked: Optional[Dict[str, str]] = None) -> Tuple[Path, str]:
    """Return a main checkout on the shared branch, from origin/develop, with the ticket's uncommitted work."""
    main = make_repo(tmp_path)
    for name, text in (tracked or {}).items():
        (main / name).parent.mkdir(parents=True, exist_ok=True)
        (main / name).write_text(text, encoding="utf-8")
        git(main, "add", name)
    if tracked:
        git(main, "commit", "-q", "-m", "the files develop moves later")
    git(tmp_path, "init", "-q", "--bare", "-b", "develop", str(tmp_path / "remote.git"))
    git(main, "remote", "add", "origin", str(tmp_path / "remote.git"))
    git(main, "push", "-q", "origin", "develop")
    assert run(main, "prepare").returncode == 0
    (main / "a.txt").write_text("A\nb\nc\n", encoding="utf-8")
    (main / "mine.txt").write_text("the ticket's new file\n", encoding="utf-8")
    return main, git(main, "rev-parse", "HEAD")


def leftovers(main: Path) -> List[str]:
    """Return every path of the checkout that git does not track, ignored ones included, the ticket's own left out."""
    status = git(main, "status", "--porcelain", "--untracked-files=all", "--ignored")
    names = [line[3:] for line in status.splitlines() if line[:2] in ("??", "!!")]
    return sorted(name for name in names if not name.startswith(TICKET_FOLDER) and name != "mine.txt")


class TestTicketTreeFollowDevelop:
    def test_the_shared_branch_moves_to_develop_and_keeps_the_tickets_work(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        target = develop_moves(tmp_path, main, {"a.txt": "a\nb\nC\n", "harness.txt": "fixed\n"})
        result = run_json(main, "follow-develop")
        assert result["moved"] is True
        assert git(main, "rev-parse", "HEAD") == target
        assert git(main, "branch", "--show-current") == SHARED_BRANCH
        assert (main / "a.txt").read_text(encoding="utf-8") == "A\nb\nC\n"
        assert (main / "harness.txt").read_text(encoding="utf-8") == "fixed\n"
        assert (main / "mine.txt").is_file()
        assert (main / TICKET_FOLDER / "TICKET.md").is_file()
        assert git(main, "diff", "--name-only", "HEAD", "--", "a.txt") == "a.txt"

    def test_a_conflict_changes_nothing(self, tmp_path: Path) -> None:
        main, before = tickets_at_work(tmp_path)
        develop_moves(tmp_path, main, {"a.txt": "X\nb\nc\n", "harness.txt": "fixed\n"})
        result = run(main, "follow-develop")
        assert result.returncode == 1
        assert "a.txt" in result.stderr
        assert git(main, "rev-parse", "HEAD") == before
        assert (main / "a.txt").read_text(encoding="utf-8") == "A\nb\nc\n"
        assert not (main / "harness.txt").exists()

    def test_a_conflicting_file_named_resolved_keeps_its_working_copy(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        target = develop_moves(tmp_path, main, {"a.txt": "X\nb\nc\n", "harness.txt": "fixed\n"})
        (main / "a.txt").write_text("X with the ticket's A\nb\nc\n", encoding="utf-8")
        result = run_json(main, "follow-develop", "--resolved", "a.txt", "--resolved", "harness.txt")
        assert result["moved"] is True
        assert result["kept"] == ["a.txt"]
        assert git(main, "rev-parse", "HEAD") == target
        assert (main / "a.txt").read_text(encoding="utf-8") == "X with the ticket's A\nb\nc\n"
        assert (main / "harness.txt").read_text(encoding="utf-8") == "fixed\n"
        assert (main / "mine.txt").is_file()

    def test_a_file_named_resolved_with_conflict_markers_changes_nothing(self, tmp_path: Path) -> None:
        main, before = tickets_at_work(tmp_path)
        develop_moves(tmp_path, main, {"a.txt": "X\nb\nc\n", "harness.txt": "fixed\n"})
        half_merged = "<<<<<<< ours\nA\n=======\nX\n>>>>>>> theirs\nb\nc\n"
        (main / "a.txt").write_text(half_merged, encoding="utf-8")
        result = run(main, "follow-develop", "--resolved", "a.txt")
        assert result.returncode == 1
        assert "conflict markers" in result.stderr
        assert git(main, "rev-parse", "HEAD") == before
        assert (main / "a.txt").read_text(encoding="utf-8") == half_merged
        assert not (main / "harness.txt").exists()

    def test_a_shared_branch_with_its_own_commits_is_left_alone(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        (main / "committed.txt").write_text("finished ticket\n", encoding="utf-8")
        git(main, "add", "committed.txt")
        git(main, "commit", "-q", "-m", "T9.01: a finished ticket not merged yet")
        before = git(main, "rev-parse", "HEAD")
        develop_moves(tmp_path, main, {"harness.txt": "fixed\n"})
        result = run(main, "follow-develop")
        assert result.returncode == 1
        assert "develop" in result.stderr
        assert git(main, "rev-parse", "HEAD") == before

    def test_run_again_when_up_to_date_does_nothing(self, tmp_path: Path) -> None:
        main, before = tickets_at_work(tmp_path)
        assert run_json(main, "follow-develop")["moved"] is False
        assert git(main, "rev-parse", "HEAD") == before
        assert (main / "a.txt").read_text(encoding="utf-8") == "A\nb\nc\n"

    def test_what_develop_moved_or_deleted_leaves_nothing_behind(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path, {**MOVED, DELETED: "the old worker record\n", ".gitignore": IGNORED})
        cache = main / "svc" / "api" / "http" / "__pycache__"
        cache.mkdir()
        (cache / "router.cpython-313.pyc").write_bytes(b"stale bytecode")
        target = develop_moves_away(tmp_path, {"svc/api/http": "svc/api/v1"}, [DELETED])
        result = run_json(main, "follow-develop")
        assert git(main, "rev-parse", "HEAD") == target
        assert result["removed"] == sorted([*MOVED, DELETED])
        assert not (main / "svc" / "api" / "http").exists()
        assert not (main / "team").exists()
        assert (main / "svc" / "api" / "v1" / "router.py").read_text(encoding="utf-8") == MOVED[ROUTER]
        assert leftovers(main) == []
        assert (main / "mine.txt").is_file()
        assert (main / "a.txt").read_text(encoding="utf-8") == "A\nb\nc\n"

    def test_a_ticket_s_own_file_in_a_folder_develop_moved_stays(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path, MOVED)
        (main / "svc" / "api" / "http" / "extra.py").write_text("the ticket's router\n", encoding="utf-8")
        develop_moves_away(tmp_path, {"svc/api/http": "svc/api/v1"}, [])
        result = run_json(main, "follow-develop")
        assert result["removed"] == sorted(MOVED)
        assert (main / "svc" / "api" / "http" / "extra.py").read_text(encoding="utf-8") == "the ticket's router\n"
        assert leftovers(main) == ["svc/api/http/extra.py"]

    def test_a_file_develop_moved_that_a_ticket_changed_changes_nothing(self, tmp_path: Path) -> None:
        main, before = tickets_at_work(tmp_path, MOVED)
        (main / ROUTER).write_text("the ticket's change\n", encoding="utf-8")
        develop_moves_away(tmp_path, {"svc/api/http": "svc/api/v1"}, [])
        result = run(main, "follow-develop")
        assert result.returncode == 1
        assert ROUTER in result.stderr
        assert git(main, "rev-parse", "HEAD") == before
        assert (main / ROUTER).read_text(encoding="utf-8") == "the ticket's change\n"
        assert not (main / "svc" / "api" / "v1").exists()

    def test_a_file_a_ticket_moved_is_never_brought_back(self, tmp_path: Path) -> None:
        main, before = tickets_at_work(tmp_path, {"z.txt": "z\ny\nx\n"})
        (main / "z.txt").rename(main / "moved.txt")
        develop_moves(tmp_path, main, {"z.txt": "z\ny\nX\n"})
        result = run(main, "follow-develop")
        assert result.returncode == 1
        assert "z.txt" in result.stderr
        assert git(main, "rev-parse", "HEAD") == before
        assert not (main / "z.txt").exists()
