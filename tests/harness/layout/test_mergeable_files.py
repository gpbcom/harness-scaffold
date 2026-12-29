from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.layout.mergeable_files import MergeableFiles

BASE = b"a\nb\n"
APP = "src/hscaffold/conf/app.yaml"
SECTIONS = b"first:\n  enabled: true\n"
PARITY = "docs/technical/parity.md"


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
            ("docs/technical/parity.md", True),
            ("docs/technical/ci.md", False),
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

    def test_two_versions_that_change_different_rows_merge_with_both_changes(self) -> None:
        base = self._page(["failing", "failing", "failing"], ["TKT-1", "TKT-2", "TKT-3"])
        ours = self._page(["carried", "failing", "failing"], ["TKT-2", "TKT-3"])
        theirs = self._page(["failing", "failing", "carried"], ["TKT-1", "TKT-2"])
        expected = self._page(["carried", "failing", "carried"], ["TKT-2"])
        assert MergeableFiles().merge(PARITY, base, ours, theirs) == expected

    def test_two_versions_that_change_adjacent_rows_and_remove_adjacent_bullets_merge(self) -> None:
        base = self._page(["failing", "failing", "failing"], ["TKT-1", "TKT-2", "TKT-3"])
        ours = self._page(["carried", "failing", "failing"], ["TKT-2", "TKT-3"])
        theirs = self._page(["failing", "carried", "failing"], ["TKT-1", "TKT-3"])
        expected = self._page(["carried", "carried", "failing"], ["TKT-3"])
        assert MergeableFiles().merge(PARITY, base, ours, theirs) == expected
        assert MergeableFiles().merge(PARITY, base, theirs, ours) == expected

    def test_a_row_one_side_adds_is_kept_beside_the_row_the_other_changes(self) -> None:
        base = self._page(["failing"], [])
        ours = self._page(["failing", "carried"], [])
        theirs = self._page(["carried"], [])
        assert MergeableFiles().merge(PARITY, base, ours, theirs) == self._page(["carried", "carried"], [])

    def test_rows_both_add_at_the_same_place_are_both_kept_develop_first(self) -> None:
        base = b"| rule | `TKT-1` | a |\n"
        ours = base + b"| rule | `TKT-3` | a |\n"
        theirs = base + b"| rule | `TKT-2` | a |\n"
        merged = MergeableFiles().merge(PARITY, base, ours, theirs)
        assert merged == theirs + b"| rule | `TKT-3` | a |\n"

    @pytest.mark.parametrize(
        ("ours", "theirs"),
        [
            (b"| rule | `TKT-1` | mine |\n", b"| rule | `TKT-1` | theirs |\n"),
            (b"", b"| rule | `TKT-1` | theirs |\n"),
            (b"| rule | `TKT-1` | mine |\nprose\n", b"| rule | `TKT-1` | a |\nother prose\n"),
        ],
    )
    def test_a_row_both_changed_differently_is_left_to_a_person(self, ours: bytes, theirs: bytes) -> None:
        assert MergeableFiles().merge(PARITY, b"| rule | `TKT-1` | a |\n", ours, theirs) is None

    def test_a_line_outside_the_table_both_changed_is_left_to_a_person(self) -> None:
        base = self._page(["failing"], ["TKT-1"])
        ours = base.replace(b"Intro.", b"Mine.")
        theirs = base.replace(b"Intro.", b"Theirs.")
        assert MergeableFiles().merge(PARITY, base, ours, theirs) is None

    def test_the_same_new_row_added_at_two_places_is_left_to_a_person(self) -> None:
        base = b"| a | 1 |\n\ntext\n\n| b | 2 |\n"
        ours = base.replace(b"| a | 1 |\n", b"| a | 1 |\n| c | 3 |\n")
        theirs = base + b"| c | 3 |\n"
        assert MergeableFiles().merge(PARITY, base, ours, theirs) is None

    @staticmethod
    def _page(states: List[str], missing: List[str]) -> bytes:
        rows = "".join(f"| rule | `TKT-{number}` | {state} |\n" for number, state in enumerate(states, start=1))
        bullets = "".join(f"- `{name}`: The engine lacks it.\n" for name in missing)
        return f"Intro.\n\n| Source | Item | State |\n| --- | --- | --- |\n{rows}\n## Fail\n\n{bullets}".encode()
