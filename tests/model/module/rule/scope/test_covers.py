from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.scope.scope import RuleScope


class TestRuleScopeCovers:
    @pytest.mark.parametrize(
        ("paths", "relative", "expected"),
        [
            (["**"], "a.py", True),
            (["**"], "src/a.py", True),
            (["src/**"], "src/a.py", True),
            (["src/**"], "src/x/a.py", True),
            (["src/**"], "lib/a.py", False),
            (["**/*.java"], "A.java", True),
            (["**/*.java"], "src/x/A.java", True),
            (["**/*.java"], "A.kt", False),
            (["src/*.py"], "src/a.py", True),
            (["src/*.py"], "src/x/a.py", False),
            (["*.py"], "a.py", True),
            (["*.py"], "src/a.py", False),
            (["src/**/test_?.py"], "src/test_a.py", True),
            (["src/**/test_?.py"], "src/x/y/test_b.py", True),
            (["src/**/test_?.py"], "src/test_ab.py", False),
            (["src/**/test_?.py"], "src/x/test_/a.py", False),
            (["a/**", "b/**"], "a/x.py", True),
            (["a/**", "b/**"], "b/x.py", True),
            (["a/**", "b/**"], "c/x.py", False),
            (["src/[ab].py"], "src/a.py", True),
            (["src/[ab].py"], "src/c.py", False),
            (["src/[ab].py"], "src/x/b.py", False),
            (["*.PY"], "a.py", False),
            (["SRC/**"], "src/a.py", False),
            (["src/a.py"], "x/src/a.py", False),
            (["src/a"], "src/a.py", False),
            (["src/**"], "src\\x\\a.py", True),
        ],
    )
    def test_a_path_is_covered_by_the_matching_glob(self, paths: List[str], relative: str, expected: bool) -> None:
        assert RuleScope(paths=paths).covers(relative) is expected

    def test_the_default_scope_covers_every_file(self) -> None:
        assert RuleScope().covers("deep/er/file.txt") is True

    def test_languages_are_not_read(self) -> None:
        assert RuleScope(paths=["**"], languages=["java"]).covers("a.py") is True
