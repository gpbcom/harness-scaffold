from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.benchmark.rule.link.link import PrivateLink


class TestPrivateLink:
    def _root(self, base: Path, git: bool = True) -> Path:
        root = base / "repository"
        (root / "docs" / "benchmark").mkdir(parents=True)
        (root / ".gitignore").write_text("secret.md\n", encoding="utf-8")
        for name in ("secret.md", "docs/kept.md", "docs/BENCHMARK.md", "docs/INTERVIEW.md", "docs/PAID-QUOTAS.md"):
            (root / name).write_text("page\n", encoding="utf-8")
        (base / "outside.md").write_text("page\n", encoding="utf-8")
        if git:
            subprocess.run(["git", "init", "--quiet"], cwd=root, check=True)
        return root

    def _page(self, root: Path) -> Path:
        return root / "docs" / "benchmark" / "index.md"

    @pytest.mark.parametrize(
        "target",
        [
            "../../secret.md",
            "missing.md",
            "../../../outside.md",
            "../BENCHMARK.md",
            "../INTERVIEW.md",
            "../PAID-QUOTAS.md",
        ],
    )
    def test_a_link_no_reader_could_follow_is_reported(self, tmp_path: Path, target: str) -> None:
        root = self._root(tmp_path)
        assert PrivateLink(root).private(self._page(root), f"See [it]({target}).\n") == [target]

    def test_an_image_that_does_not_exist_is_reported(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        assert PrivateLink(root).private(self._page(root), "![chart](chart/none.svg)\n") == ["chart/none.svg"]

    def test_each_target_is_reported_once_in_text_order(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        text = "[b](missing-b.md) [a](missing-a.md)\n\n[again](missing-b.md)\n"
        assert PrivateLink(root).private(self._page(root), text) == ["missing-b.md", "missing-a.md"]

    def test_a_link_to_a_private_page_that_also_names_it_is_reported_once(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        text = "[plan](docs/BENCHMARK.md)\n"
        assert PrivateLink(root).private(root / "README.md", text) == ["docs/BENCHMARK.md"]

    def test_a_private_page_named_in_plain_text_is_reported(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        text = "See docs/INTERVIEW.md for more.\n"
        assert PrivateLink(root).private(self._page(root), text) == ["docs/INTERVIEW.md"]

    @pytest.mark.parametrize(
        "text",
        [
            "[kept](../kept.md)",
            "[part](../kept.md#part)",
            "[web](http://example.com/missing.md)",
            "[web](https://example.com/missing.md)",
            "[mail](mailto:someone@example.com)",
            "[anchor](#part)",
            "```markdown\n[fenced](missing.md)\n```",
        ],
    )
    def test_a_link_a_reader_can_follow_or_in_code_passes(self, tmp_path: Path, text: str) -> None:
        root = self._root(tmp_path)
        assert PrivateLink(root).private(self._page(root), text + "\n") == []

    @pytest.mark.parametrize("git", [True, False])
    def test_a_path_of_the_gitignore_is_ignored_with_or_without_a_git_tree(self, tmp_path: Path, git: bool) -> None:
        root = self._root(tmp_path, git)
        links = PrivateLink(root)
        assert links.ignored(root / "secret.md")
        assert not links.ignored(root / "docs" / "kept.md")

    def test_in_a_git_tree_git_decides_what_is_ignored(self, tmp_path: Path) -> None:
        root = self._root(tmp_path)
        (root / ".git" / "info").mkdir(exist_ok=True)
        (root / ".git" / "info" / "exclude").write_text("docs/kept.md\n", encoding="utf-8")
        assert PrivateLink(root).ignored(root / "docs" / "kept.md")
