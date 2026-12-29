from __future__ import annotations

# Standard library imports
import hashlib
import logging
import os
from pathlib import Path
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.worktree.scratch.digest.digest import FolderDigest
from hscaffold.model.module.adoption.inference.digest.digest import FileDigest


def write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


@pytest.fixture
def project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    write(root, "README.md", "# Shop\n")
    write(root, "src/shop/order/order.py", "class Order:\n    pass\n")
    write(root, ".git/config", "[core]\n")
    write(root, ".git/refs/heads/main", "abc\n")
    return root


class TestFolderDigest:
    def test_a_snapshot_lists_every_file_with_the_sha256_of_its_bytes(self, project: Path) -> None:
        snapshot = FolderDigest(project).snapshot()

        assert [file.path for file in snapshot] == [
            ".git/config",
            ".git/refs/heads/main",
            "README.md",
            "src/shop/order/order.py",
        ]
        assert snapshot[2] == FileDigest(path="README.md", sha256=hashlib.sha256(b"# Shop\n").hexdigest())

    def test_two_snapshots_of_an_untouched_folder_are_equal(self, project: Path) -> None:
        digest = FolderDigest(project)

        before = digest.snapshot()
        after = digest.snapshot()

        assert before == after
        assert digest.changed(before, after) == []

    @pytest.mark.parametrize(
        ("change", "expected"),
        [
            (lambda root: write(root, "src/shop/new.py", "x = 1\n"), ["src/shop/new.py"]),
            (lambda root: write(root, ".git/hooks/pre-commit", "exit 0\n"), [".git/hooks/pre-commit"]),
            (lambda root: (root / "README.md").unlink(), ["README.md"]),
            (lambda root: (root / ".git/refs/heads/main").unlink(), [".git/refs/heads/main"]),
            (
                lambda root: write(root, "src/shop/order/order.py", "class Order:\n    total = 0\n"),
                ["src/shop/order/order.py"],
            ),
            (lambda root: write(root, ".git/config", "[user]\n"), [".git/config"]),
        ],
    )
    def test_a_file_added_removed_or_changed_is_listed(
        self, project: Path, change: Callable[[Path], None], expected: List[str]
    ) -> None:
        digest = FolderDigest(project)
        before = digest.snapshot()

        change(project)

        assert digest.changed(before, digest.snapshot()) == expected

    def test_the_changed_files_are_listed_sorted(self, project: Path) -> None:
        digest = FolderDigest(project)
        before = digest.snapshot()

        write(project, "src/zeta.py", "z = 1\n")
        (project / "README.md").unlink()
        write(project, ".git/config", "[user]\n")

        assert digest.changed(before, digest.snapshot()) == [".git/config", "README.md", "src/zeta.py"]

    def test_a_changed_folder_is_logged_as_a_warning(self, project: Path, caplog: pytest.LogCaptureFixture) -> None:
        digest = FolderDigest(project)
        before = digest.snapshot()
        write(project, "README.md", "# Other\n")

        with caplog.at_level(logging.WARNING, logger="hscaffold"):
            digest.changed(before, digest.snapshot())

        assert [record.levelno for record in caplog.records] == [logging.WARNING]

    def test_a_symlink_to_a_file_is_hashed_by_its_target_text(self, project: Path, tmp_path: Path) -> None:
        outside = tmp_path / "outside.txt"
        outside.write_text("first\n", encoding="utf-8")
        (project / "link.txt").symlink_to(outside)
        digest = FolderDigest(project)
        before = digest.snapshot()

        outside.write_text("second\n", encoding="utf-8")

        target = hashlib.sha256(os.readlink(project / "link.txt").encode()).hexdigest()
        assert FileDigest(path="link.txt", sha256=target) in before
        assert digest.changed(before, digest.snapshot()) == []

    def test_a_symlink_to_a_folder_is_not_followed(self, project: Path, tmp_path: Path) -> None:
        write(tmp_path, "outside/secret.txt", "secret\n")
        (project / "linked").symlink_to(tmp_path / "outside", target_is_directory=True)

        paths = [file.path for file in FolderDigest(project).snapshot()]

        assert "linked" in paths
        assert not [path for path in paths if path.startswith("linked/")]

    def test_a_symlink_pointed_elsewhere_is_listed(self, project: Path) -> None:
        (project / "link.txt").symlink_to("README.md")
        digest = FolderDigest(project)
        before = digest.snapshot()

        (project / "link.txt").unlink()
        (project / "link.txt").symlink_to(".git/config")

        assert digest.changed(before, digest.snapshot()) == ["link.txt"]

    def test_a_path_with_spaces_and_non_ascii_letters_is_digested_and_reported(self, tmp_path: Path) -> None:
        root = tmp_path / "mon projet été"
        relative = "notes de réunion/café crème.md"
        write(root, relative, "first\n")
        digest = FolderDigest(root)
        before = digest.snapshot()

        write(root, relative, "second\n")

        assert before == [FileDigest(path=relative, sha256=hashlib.sha256(b"first\n").hexdigest())]
        assert digest.changed(before, digest.snapshot()) == [relative]
