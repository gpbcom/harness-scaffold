from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.engine.managed.override.enums import OverrideMode


class TestOverrideFolderCommentStyle:
    @pytest.mark.parametrize(
        ("style", "header"),
        [
            (CommentStyle.HASH, "# hscaffold-override: extend"),
            (CommentStyle.MARKUP, "<!-- hscaffold-override: extend -->"),
            (CommentStyle.SLASH, "// hscaffold-override: extend"),
        ],
    )
    def test_the_header_follows_the_style_given_for_the_suffix(
        self, tmp_path: Path, style: CommentStyle, header: str
    ) -> None:
        folder = OverrideFolder(tmp_path, comment_styles={".cob": style})

        assert folder.header("src/App.COB") == header
        assert folder.parse("src/App.COB", f"{header}\nmine\n").mode == OverrideMode.EXTEND

    def test_the_general_formats_keep_their_style_beside_the_given_ones(self, tmp_path: Path) -> None:
        folder = OverrideFolder(tmp_path, comment_styles={".cob": CommentStyle.SLASH})

        assert folder.header("README.md") == "<!-- hscaffold-override: extend -->"

    def test_a_given_style_wins_over_the_general_one(self, tmp_path: Path) -> None:
        folder = OverrideFolder(tmp_path, comment_styles={".xml": CommentStyle.SLASH})

        assert folder.header("a.xml") == "// hscaffold-override: extend"
