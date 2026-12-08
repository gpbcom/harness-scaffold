from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.models.language_packs.relative_paths.relative_path import RelativePath


class TestRelativePath:
    @pytest.mark.parametrize("value", ["src", "a/b.txt", " src ", "."])
    def test_a_relative_path_is_accepted(self, value: str) -> None:
        assert RelativePath().is_relative(value) is True

    @pytest.mark.parametrize("value", ["", "  ", "/abs", "~/x", "C:/x", "a\\b", "../x", "a/../b"])
    def test_an_unsafe_path_is_refused(self, value: str) -> None:
        assert RelativePath().is_relative(value) is False

    def test_the_root_is_accepted_when_allowed(self) -> None:
        assert RelativePath().is_relative(".", allow_root=True) is True

    def test_the_root_is_refused_when_not_allowed(self) -> None:
        assert RelativePath().is_relative(".", allow_root=False) is False

    @pytest.mark.parametrize("value", ["src", "/abs", "", "..", "C:"])
    def test_it_never_raises(self, value: str) -> None:
        assert isinstance(RelativePath().is_relative(value), bool)
