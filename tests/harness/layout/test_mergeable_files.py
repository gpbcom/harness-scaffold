from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.layout.mergeable_files import MergeableFiles

BASE = b"a\nb\n"


class TestMergeableFiles:
    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("pyproject.toml", True),
            ("mkdocs.yml", True),
            ("src/hscaffold/extension/adapter/pm/README.md", True),
            ("uv.lock", True),
            ("tests/contract/.graphify/graph.svg", True),
            ("package.json", False),
            ("pnpm-lock.yaml", False),
            ("src/hscaffold/extension/adapter/pm/jira/jira.py", False),
        ],
    )
    def test_only_lists_and_generated_files_are_mergeable(self, name: str, expected: bool) -> None:
        assert MergeableFiles().is_mergeable(name) is expected

    def test_lines_added_at_the_same_place_are_both_kept_develop_first(self) -> None:
        assert MergeableFiles().merge("README.md", BASE, b"a\nmine\nb\n", b"a\ntheirs\nb\n") == b"a\ntheirs\nmine\nb\n"

    def test_the_same_line_added_twice_is_kept_once(self) -> None:
        merged = MergeableFiles().merge("README.md", BASE, b"a\nsame\nmine\nb\n", b"a\nsame\ntheirs\nb\n")
        assert merged == b"a\nsame\ntheirs\nmine\nb\n"

    def test_a_line_both_changed_is_left_to_a_person(self) -> None:
        assert MergeableFiles().merge("README.md", BASE, b"mine\nb\n", b"theirs\nb\n") is None

    def test_a_generated_file_takes_the_version_of_develop(self) -> None:
        assert MergeableFiles().merge("uv.lock", BASE, b"mine\n", b"theirs\n") == b"theirs\n"

    def test_a_file_one_side_deleted_is_left_to_a_person(self) -> None:
        assert MergeableFiles().merge("README.md", BASE, None, b"theirs\n") is None
