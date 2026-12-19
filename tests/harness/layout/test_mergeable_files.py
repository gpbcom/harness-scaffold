from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.layout.mergeable_files import MergeableFiles

BASE = b"a\nb\n"
APP = "src/hscaffold/conf/app.yaml"
SECTIONS = b"first:\n  enabled: true\n"


class TestMergeableFiles:
    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("pyproject.toml", True),
            ("mkdocs.yml", True),
            ("src/hscaffold/extension/adapter/pm/README.md", True),
            ("uv.lock", True),
            ("tests/contract/.graphify/graph.svg", True),
            ("src/hscaffold/conf/app.yaml", True),
            ("src/hscaffold/conf/logger.yaml", False),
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

    def test_two_new_sections_of_the_configuration_are_both_kept_whole_develop_first(self) -> None:
        ours = SECTIONS + b"mine:\n  enabled: true\n  limit: 3\n"
        theirs = SECTIONS + b"theirs:\n  enabled: true\n"
        merged = MergeableFiles().merge(APP, SECTIONS, ours, theirs)
        assert merged == SECTIONS + b"theirs:\n  enabled: true\nmine:\n  enabled: true\n  limit: 3\n"

    def test_the_same_section_added_by_both_is_kept_once(self) -> None:
        added = SECTIONS + b"same:\n  enabled: true\n"
        assert MergeableFiles().merge(APP, SECTIONS, added, added) == added

    def test_a_top_level_key_both_added_is_left_to_a_person(self) -> None:
        ours = SECTIONS + b"shared:\n  limit: 3\n"
        theirs = SECTIONS + b"shared:\n  limit: 4\n"
        assert MergeableFiles().merge(APP, SECTIONS, ours, theirs) is None

    def test_a_merge_that_does_not_read_as_yaml_is_left_to_a_person(self) -> None:
        ours = SECTIONS + b"mine:\n  enabled: true\n"
        theirs = SECTIONS + b"theirs: [unclosed\n"
        assert MergeableFiles().merge(APP, SECTIONS, ours, theirs) is None

    def test_a_section_line_both_changed_is_left_to_a_person(self) -> None:
        ours = b"first:\n  enabled: false\n"
        theirs = b"first:\n  enabled: no\n"
        assert MergeableFiles().merge(APP, SECTIONS, ours, theirs) is None
