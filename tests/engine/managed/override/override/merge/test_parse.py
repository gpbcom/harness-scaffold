from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.engine.managed.override.enums import OverrideFormat, OverrideMode


class TestOverrideFolderParse:
    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            ("a.md", OverrideFormat.TEXT),
            ("a.json", OverrideFormat.JSON),
            ("a.yaml", OverrideFormat.YAML),
            ("a.yml", OverrideFormat.YAML),
            ("a.py", OverrideFormat.TEXT),
            ("Makefile", OverrideFormat.TEXT),
            ("A.JSON", OverrideFormat.JSON),
            ("dir/A.YML", OverrideFormat.YAML),
        ],
    )
    def test_the_target_format_follows_the_lower_cased_suffix(
        self, merge: OverrideFolder, path: str, expected: OverrideFormat
    ) -> None:
        assert merge.target_format(path) == expected

    @pytest.mark.parametrize(
        ("path", "expected"),
        [
            ("a.md", "<!-- hscaffold-override: extend -->"),
            ("a.html", "<!-- hscaffold-override: extend -->"),
            ("a.json", "// hscaffold-override: extend"),
            ("a.ts", "# hscaffold-override: extend"),
            ("a.yaml", "# hscaffold-override: extend"),
            ("a.yml", "# hscaffold-override: extend"),
            ("a.py", "# hscaffold-override: extend"),
            ("Makefile", "# hscaffold-override: extend"),
            ("A.MD", "<!-- hscaffold-override: extend -->"),
        ],
    )
    def test_the_header_is_in_the_comment_form_of_the_type(
        self, merge: OverrideFolder, path: str, expected: str
    ) -> None:
        assert merge.header(path) == expected

    @pytest.mark.parametrize(
        ("path", "header"),
        [
            ("a.md", "<!-- hscaffold-override: extend -->"),
            ("a.py", "# hscaffold-override: extend"),
            ("a.yaml", "# hscaffold-override: extend"),
            ("a.json", "// hscaffold-override: extend"),
        ],
    )
    def test_the_header_line_gives_extend_without_the_header(
        self, merge: OverrideFolder, path: str, header: str
    ) -> None:
        override = merge.parse(path, f"{header}\nbody\nmore\n")
        assert override.mode == OverrideMode.EXTEND
        assert override.content == "body\nmore\n"
        assert override.path == path

    def test_a_bom_before_the_header_still_gives_extend(self, merge: OverrideFolder) -> None:
        override = merge.parse("a.py", "\ufeff# hscaffold-override: extend\nbody\n")
        assert override.mode == OverrideMode.EXTEND
        assert override.content == "body\n"

    def test_a_bom_is_removed_from_a_replace_override(self, merge: OverrideFolder) -> None:
        override = merge.parse("a.json", '\ufeff{"a": 1}\n')
        assert override.mode == OverrideMode.REPLACE
        assert override.content == '{"a": 1}\n'

    def test_trailing_whitespace_after_the_header_is_ignored(self, merge: OverrideFolder) -> None:
        override = merge.parse("a.py", "# hscaffold-override: extend  \nbody\n")
        assert override.mode == OverrideMode.EXTEND
        assert override.content == "body\n"

    def test_a_header_alone_gives_an_empty_extension(self, merge: OverrideFolder) -> None:
        override = merge.parse("a.py", "# hscaffold-override: extend")
        assert override.mode == OverrideMode.EXTEND
        assert override.content == ""

    @pytest.mark.parametrize(
        ("path", "text"),
        [
            ("a.md", "# hscaffold-override: extend\nbody\n"),
            ("a.py", "<!-- hscaffold-override: extend -->\nbody\n"),
            ("a.yaml", "// hscaffold-override: extend\nbody\n"),
            ("a.py", "body\n# hscaffold-override: extend\n"),
            ("a.md", "plain text\n"),
            ("a.md", ""),
        ],
    )
    def test_another_header_or_none_gives_replace_with_the_whole_text(
        self, merge: OverrideFolder, path: str, text: str
    ) -> None:
        override = merge.parse(path, text)
        assert override.mode == OverrideMode.REPLACE
        assert override.content == text

    @pytest.mark.parametrize(
        ("text", "expected"),
        [
            ("a\r\nb\r\n", "a\nb\n"),
            ("a\rb\r", "a\nb\n"),
            ("a\r\nb\rc\n", "a\nb\nc\n"),
        ],
    )
    def test_line_endings_become_line_feeds(self, merge: OverrideFolder, text: str, expected: str) -> None:
        assert merge.parse("a.md", text).content == expected

    def test_line_endings_are_normalised_before_the_header_is_read(self, merge: OverrideFolder) -> None:
        override = merge.parse("a.py", "# hscaffold-override: extend\r\nbody\r\n")
        assert override.mode == OverrideMode.EXTEND
        assert override.content == "body\n"

    @pytest.mark.parametrize("path", ["../x.md", "/abs/x.md", "a/../x.md"])
    def test_an_invalid_path_is_refused_naming_the_path(self, merge: OverrideFolder, path: str) -> None:
        with pytest.raises(SEOverrideInvalid) as raised:
            merge.parse(path, "text")
        assert path in raised.value.cause
        assert "is not a valid override" in raised.value.cause
