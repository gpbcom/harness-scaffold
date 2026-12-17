from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.engine.managed.override.enums import OverrideMode
from hscaffold.model.engine.managed.override.override import Override


class TestThreeWayOverride:
    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            ("a.md", "<!-- hscaffold-override: three-way -->"),
            ("a.json", "// hscaffold-override: three-way"),
            ("a.yaml", "# hscaffold-override: three-way"),
        ],
    )
    def test_the_three_way_header_is_in_the_comment_form_of_the_type(
        self, merge: OverrideFolder, path: str, expected: str
    ) -> None:
        assert merge.three_way_header(path) == expected

    @pytest.mark.parametrize(
        ("path", "header"),
        [
            ("a.md", "<!-- hscaffold-override: three-way -->"),
            ("a.py", "# hscaffold-override: three-way"),
            ("a.yaml", "# hscaffold-override: three-way"),
            ("a.json", "// hscaffold-override: three-way"),
        ],
    )
    def test_the_header_line_gives_three_way_without_the_header(
        self, merge: OverrideFolder, path: str, header: str
    ) -> None:
        override = merge.parse(path, f"{header}\nbody\nmore\n")
        assert override.mode == OverrideMode.THREE_WAY
        assert override.content == "body\nmore\n"
        assert override.path == path

    def test_a_bom_before_the_header_still_gives_three_way(self, merge: OverrideFolder) -> None:
        override = merge.parse("a.py", "﻿# hscaffold-override: three-way\nbody\n")
        assert override.mode == OverrideMode.THREE_WAY
        assert override.content == "body\n"

    def test_windows_line_ends_still_give_three_way(self, merge: OverrideFolder) -> None:
        override = merge.parse("a.py", "# hscaffold-override: three-way\r\nbody\r\nmore\r\n")
        assert override.mode == OverrideMode.THREE_WAY
        assert override.content == "body\nmore\n"

    def test_trailing_spaces_after_the_header_are_ignored(self, merge: OverrideFolder) -> None:
        override = merge.parse("a.py", "# hscaffold-override: three-way  \nbody\n")
        assert override.mode == OverrideMode.THREE_WAY
        assert override.content == "body\n"

    def test_a_header_alone_gives_an_empty_content(self, merge: OverrideFolder) -> None:
        override = merge.parse("a.py", "# hscaffold-override: three-way")
        assert override.mode == OverrideMode.THREE_WAY
        assert override.content == ""

    def test_the_extend_header_still_gives_extend(self, merge: OverrideFolder) -> None:
        override = merge.parse("a.py", "# hscaffold-override: extend\nbody\n")
        assert override.mode == OverrideMode.EXTEND
        assert override.content == "body\n"

    def test_another_first_line_still_gives_replace_with_the_whole_text(self, merge: OverrideFolder) -> None:
        text = "# something else\nbody\n"
        override = merge.parse("a.py", text)
        assert override.mode == OverrideMode.REPLACE
        assert override.content == text

    @pytest.mark.parametrize("generated", ["", "generated\n", "other text\nmore\n"])
    def test_merging_a_three_way_override_returns_its_content(self, merge: OverrideFolder, generated: str) -> None:
        override = Override(path="a.md", mode=OverrideMode.THREE_WAY, content="mine\n")
        assert merge.merge_override(generated, override) == "mine\n"

    def test_a_three_way_override_of_invalid_json_is_refused(self, merge: OverrideFolder) -> None:
        override = Override(path="a.json", mode=OverrideMode.THREE_WAY, content="{not json")
        with pytest.raises(SEOverrideInvalid):
            merge.merge_override("{}", override)
