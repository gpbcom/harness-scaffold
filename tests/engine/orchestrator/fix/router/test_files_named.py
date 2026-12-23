from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.fix.router.router import FixRouter
from tests.engine.orchestrator.fix.router.stand_in_review import StandInReview


class TestFilesNamed:
    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("See `src/pkg/a.py` now", ["src/pkg/a.py"]),
            ('Edit "pyproject.toml".', ["pyproject.toml"]),
            ("Fails at src/pkg/a.py:12 and src/pkg/b.py:3:9.", ["src/pkg/a.py", "src/pkg/b.py"]),
            ("(see [docs/guide.md]), done", ["docs/guide.md"]),
            ("Fails in .github/workflows/ci.yml:3.", [".github/workflows/ci.yml"]),
            ("Add it to `.gitignore`.", [".gitignore"]),
            ("(./src/pkg/a.py) fails", ["src/pkg/a.py"]),
        ],
    )
    def test_decoration_is_removed(self, text: str, expected: List[str]) -> None:
        router = FixRouter(StandInReview().tasks())
        assert router.files_named(text) == expected

    def test_each_path_is_given_once_in_order(self) -> None:
        router = FixRouter(StandInReview().tasks())
        assert router.files_named("b/x.py then a/y.py then b/x.py") == ["b/x.py", "a/y.py"]

    def test_a_path_leaving_its_folder_is_left_out(self) -> None:
        router = FixRouter(StandInReview().tasks())
        assert router.files_named("See ../other/a.py and src/../b.py ...") == []

    def test_plain_words_are_left_out(self) -> None:
        router = FixRouter(StandInReview().tasks())
        assert router.files_named("The lint check fails badly") == []
