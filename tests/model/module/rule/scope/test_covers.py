from __future__ import annotations

# Standard library imports
# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.scope.scope import RuleScope


class TestCovers:
    @pytest.mark.parametrize("path", ["a.py", "src/a.py", "src/a/b/c.txt", "README.md"])
    def test_a_double_star_covers_every_path(self, path: str) -> None:
        assert RuleScope(paths=["**"]).covers(path) is True

    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            ("src/a.py", True),
            ("src/a/b.py", True),
            ("src/a/b/c.py", True),
            ("tests/a.py", False),
            ("src/a.txt", False),
        ],
    )
    def test_a_double_star_between_segments_covers_any_depth(self, path: str, expected: bool) -> None:
        assert RuleScope(paths=["src/**/*.py"]).covers(path) is expected

    @pytest.mark.parametrize(("path", "expected"), [("a.py", True), ("src/a.py", False), ("a.txt", False)])
    def test_a_star_never_matches_a_slash(self, path: str, expected: bool) -> None:
        assert RuleScope(paths=["*.py"]).covers(path) is expected

    @pytest.mark.parametrize(
        ("path", "expected"),
        [("src/a.py", True), ("src/a/b/c.py", True), ("src", False), ("lib/a.py", False)],
    )
    def test_a_trailing_double_star_needs_one_segment_after_the_folder(self, path: str, expected: bool) -> None:
        assert RuleScope(paths=["src/**"]).covers(path) is expected

    @pytest.mark.parametrize(("path", "expected"), [("a.py", True), ("ab.py", False), (".py", False), ("/.py", False)])
    def test_a_question_mark_is_one_character_and_never_a_slash(self, path: str, expected: bool) -> None:
        assert RuleScope(paths=["?.py"]).covers(path) is expected

    def test_a_question_mark_does_not_match_a_slash_inside_a_name(self) -> None:
        assert RuleScope(paths=["a?b"]).covers("a/b") is False

    @pytest.mark.parametrize(("path", "expected"), [("a.py", True), ("axpy", False)])
    def test_a_dot_in_a_glob_is_a_plain_dot(self, path: str, expected: bool) -> None:
        assert RuleScope(paths=["a.py"]).covers(path) is expected

    @pytest.mark.parametrize(
        ("path", "expected"),
        [("src/a.py", True), ("docs/a.md", True), ("tests/a.py", False)],
    )
    def test_a_scope_with_two_globs_covers_the_paths_of_either(self, path: str, expected: bool) -> None:
        assert RuleScope(paths=["src/**", "docs/**"]).covers(path) is expected

    @pytest.mark.parametrize(("path", "expected"), [("src/a.py", True), ("SRC/a.py", False), ("src/A.PY", False)])
    def test_the_match_is_case_sensitive(self, path: str, expected: bool) -> None:
        assert RuleScope(paths=["src/*.py"]).covers(path) is expected

    @pytest.mark.parametrize(("path", "expected"), [("src/a.py", True), ("src/c.py", False)])
    def test_a_character_class_matches_one_listed_character(self, path: str, expected: bool) -> None:
        assert RuleScope(paths=["src/[ab].py"]).covers(path) is expected

    def test_languages_are_not_judged(self) -> None:
        assert RuleScope(paths=["**"], languages=["java"]).covers("a.py") is True
