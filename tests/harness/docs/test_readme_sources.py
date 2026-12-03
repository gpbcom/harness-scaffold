"""A README deleted or moved by uncommitted work is not listed nor reported missing (TKT-29)."""

from __future__ import annotations

import subprocess
from pathlib import Path

from tests.harness.docs.helpers import CODE, FOLDER, GOOD_README, checker, repository, sources


class TestReadmeSources:
    def commit(self, root: Path) -> None:
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t"]
        subprocess.run([*git, "add", "-A"], cwd=root, check=True)
        subprocess.run([*git, "commit", "-q", "-m", "x"], cwd=root, check=True)

    def test_a_readme_deleted_without_committing_is_not_listed_nor_missing(self, tmp_path: Path) -> None:
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": GOOD_README, "backend/shared/README.md": "x\n"})
        self.commit(root)
        (root / "backend/shared/README.md").unlink()
        (root / FOLDER / "README.md").unlink()
        assert sources(root).readme_folders() == []
        assert not any("README.md: missing" in line for line in checker(root).check(sources(root).readme_folders()))

    def test_a_moved_readme_is_found_at_its_new_path_only(self, tmp_path: Path) -> None:
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": GOOD_README})
        self.commit(root)
        (root / FOLDER / "README.md").rename(root / FOLDER / "src" / "README.md")
        assert sources(root).readme_folders() == [f"{FOLDER}/src"]
