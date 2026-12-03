"""``finish`` commits lock files rebuilt from the ticket's own files, never the shared checkout's (TKT-5, TKT-16).

In P0, the main checkout's ``uv.lock`` held every running ticket's packages at once: T0.03, T0.05, T0.09, T0.10 and
T0.12 stopped on review findings about a lock that carried another ticket's half-built package or missed their own,
and the coordinator rebuilt it by hand.
"""

from __future__ import annotations

# Standard library imports
import json
import shutil
import subprocess
from pathlib import Path
from typing import Callable, Dict, List

# Third-party imports
import pytest

# First-party imports
from tests.harness.ticket_tree.helpers import (
    OTHER,
    PATH_KEY,
    SHARED_BRANCH,
    TICKET,
    add_ticket,
    documents_problems,
    environment,
    git,
    make_repo,
    run,
    state_path,
)

UV_LOCK = "uv.lock"
PNPM_LOCK = "pnpm-lock.yaml"
UV_COMMAND = ["uv", "lock"]
PNPM_COMMAND = ["pnpm", "install", "--lockfile-only", "--prefer-offline"]
UV_ROOT = (
    '[project]\nname = "root"\nversion = "0.1.0"\nrequires-python = ">=3.13"\ndependencies = []\n\n'
    '[tool.uv]\npackage = false\n\n[tool.uv.workspace]\nmembers = ["pkgs/*"]\n'
)
PNPM_ROOT = '{"name": "root", "private": true}\n'
PNPM_WORKSPACE = "packages:\n  - pkgs/*\n"


def uv_member(name: str) -> str:
    return f'[project]\nname = "{name}"\nversion = "0.1.0"\nrequires-python = ">=3.13"\ndependencies = []\n'


def pnpm_member(name: str) -> str:
    """Return the manifest of a package that depends on ``a``: pnpm locks a package only once it has a dependency."""
    dependencies = {} if name == "a" else {"dependencies": {"a": "workspace:*"}}
    return json.dumps({"name": name, "version": "0.0.0", **dependencies}) + "\n"


def offline() -> Dict[str, str]:
    return {**environment(), "UV_OFFLINE": "1"}


def write(root: Path, files: Dict[str, str]) -> None:
    for relative, text in files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def own(main: Path, ticket: str, paths: List[str]) -> None:
    """Record ``paths`` as the ticket's own files, as ``integrate`` does."""
    path = state_path(main, ticket)
    state = json.loads(path.read_text(encoding="utf-8"))
    state["paths"] = sorted({*state.get("paths", []), *paths})
    path.write_text(json.dumps(state), encoding="utf-8")


def two_tickets_on_one_lock(
    tmp_path: Path, base: Dict[str, str], manifest: str, member: Callable[[str], str], lock: str, command: List[str]
) -> Path:
    """Return a checkout where the ticket adds ``pkgs/b``, the other ticket ``pkgs/c``, and ``lock`` holds both.

    ``base`` is the committed workspace and ``manifest`` the file of a package, written by ``member``. The ticket owns
    the lock, as the task that wrote it last would.
    """
    main = make_repo(tmp_path)
    write(main, base)
    subprocess.run(command, cwd=main, check=True, capture_output=True, env=offline())
    git(main, "add", "--", *base, lock)
    git(main, "commit", "-q", "-m", "workspace")
    add_ticket(main, OTHER)
    assert run(main, "prepare").returncode == 0
    assert run(main, "prepare", ticket=OTHER).returncode == 0
    write(main, {f"pkgs/b/{manifest}": member("b"), f"pkgs/c/{manifest}": member("c")})
    subprocess.run(command, cwd=main, check=True, capture_output=True, env=offline())
    own(main, TICKET, ["pkgs/b/", lock])
    own(main, OTHER, ["pkgs/c/"])
    assert documents_problems(main, "", "") == ""
    return main


def uv_checkout(tmp_path: Path) -> Path:
    base = {"pyproject.toml": UV_ROOT, "pkgs/a/pyproject.toml": uv_member("a")}
    return two_tickets_on_one_lock(tmp_path, base, "pyproject.toml", uv_member, UV_LOCK, UV_COMMAND)


class TestTicketTreeFinishLocks:
    @pytest.mark.skipif(shutil.which("uv") is None, reason="uv is not installed")
    def test_the_committed_uv_lock_holds_the_ticket_s_package_and_not_the_other_ticket_s(self, tmp_path: Path) -> None:
        main = uv_checkout(tmp_path)
        assert 'name = "c"' in (main / UV_LOCK).read_text(encoding="utf-8")
        result = run(main, "finish", "--no-pull-request", env=offline())
        assert result.returncode == 0, result.stderr
        committed = git(main, "show", f"{SHARED_BRANCH}:{UV_LOCK}")
        assert 'name = "b"' in committed
        assert 'name = "c"' not in committed
        assert 'name = "c"' in (main / UV_LOCK).read_text(encoding="utf-8")

    @pytest.mark.skipif(shutil.which("pnpm") is None, reason="pnpm is not installed")
    def test_the_committed_pnpm_lock_holds_the_ticket_s_package_and_not_the_other_ticket_s(
        self, tmp_path: Path
    ) -> None:
        base = {
            "package.json": PNPM_ROOT,
            "pnpm-workspace.yaml": PNPM_WORKSPACE,
            "pkgs/a/package.json": pnpm_member("a"),
        }
        main = two_tickets_on_one_lock(tmp_path, base, "package.json", pnpm_member, PNPM_LOCK, PNPM_COMMAND)
        assert "pkgs/c" in (main / PNPM_LOCK).read_text(encoding="utf-8")
        result = run(main, "finish", "--no-pull-request", env=offline())
        assert result.returncode == 0, result.stderr
        committed = git(main, "show", f"{SHARED_BRANCH}:{PNPM_LOCK}")
        assert "pkgs/b" in committed
        assert "pkgs/c" not in committed

    @pytest.mark.skipif(shutil.which("uv") is None, reason="uv is not installed")
    def test_without_uv_the_lock_is_committed_as_it_is_with_a_note(self, tmp_path: Path) -> None:
        main = uv_checkout(tmp_path)
        tools = tmp_path / "tools"
        tools.mkdir()
        git_path = shutil.which("git")
        assert git_path
        (tools / "git").symlink_to(git_path)
        result = run(main, "finish", "--no-pull-request", env={**offline(), PATH_KEY: str(tools)})
        assert result.returncode == 0, result.stderr
        assert f"{UV_LOCK} is not rebuilt: uv is not installed" in result.stderr
        assert 'name = "c"' in git(main, "show", f"{SHARED_BRANCH}:{UV_LOCK}")
