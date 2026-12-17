from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.engine.managed.override.enums import OverrideMode
from hscaffold.model.engine.managed.override.override import Override


class TestOverrideFolderText:
    @pytest.mark.parametrize("content", ["", "new\n", "no end", "a\n\nb\n  \n", "café ✓\n"])
    def test_replace_returns_the_override_content_byte_for_byte(self, merge: OverrideFolder, content: str) -> None:
        override = Override(path="a.md", mode=OverrideMode.REPLACE, content=content)
        assert merge.merge_override("generated\n", override) == content

    def test_replace_is_the_default_mode(self, merge: OverrideFolder) -> None:
        assert merge.merge_override("generated\n", Override(path="a.md", content="mine\n")) == "mine\n"

    @pytest.mark.parametrize(
        ("generated", "extension", "expected"),
        [
            ("gen\n", "ext\n", "gen\next\n"),
            ("gen", "ext\n", "gen\next\n"),
            ("", "ext\n", "ext\n"),
            ("gen\n\n", "ext", "gen\n\next"),
        ],
    )
    def test_extend_appends_after_the_generated_text(
        self, merge: OverrideFolder, generated: str, extension: str, expected: str
    ) -> None:
        override = Override(path="a.md", mode=OverrideMode.EXTEND, content=extension)
        assert merge.merge_override(generated, override) == expected

    @pytest.mark.parametrize(
        ("generated", "expected"),
        [("gen\n", "gen\n"), ("gen", "gen\n"), ("", "")],
    )
    def test_an_empty_extend_leaves_the_generated_text(
        self, merge: OverrideFolder, generated: str, expected: str
    ) -> None:
        override = Override(path="a.md", mode=OverrideMode.EXTEND, content="")
        assert merge.merge_override(generated, override) == expected

    def test_the_same_inputs_give_the_same_output_twice(self, merge: OverrideFolder) -> None:
        override = Override(path="a.py", mode=OverrideMode.EXTEND, content="extra\n")
        first = merge.merge_override("gen\n", override)
        second = OverrideFolder(Path(".")).merge_override("gen\n", override)
        assert first == second

    def test_a_newer_generated_text_keeps_the_same_extension(self, merge: OverrideFolder) -> None:
        override = Override(path="a.md", mode=OverrideMode.EXTEND, content="mine\n")
        old = merge.merge_override("old\n", override)
        new = merge.merge_override("new\n", override)
        assert old == "old\nmine\n"
        assert new == "new\nmine\n"
