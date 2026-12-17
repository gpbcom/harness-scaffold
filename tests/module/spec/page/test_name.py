from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.id.id import SpecId
from hscaffold.module.spec.exception import SESpecPageRequestInvalid
from hscaffold.module.spec.page.name import PageFileName


class TestPageFileName:
    @pytest.mark.parametrize(
        ("title", "expected"),
        [
            ("Copies are masked", "copies-are-masked"),
            ("A page keeps its template's sections", "a-page-keeps-its-template-s-sections"),
            ("Créer une page", "creer-une-page"),
            ("  --Hello,   World!--  ", "hello-world"),
            ("Version 2.0", "version-2-0"),
        ],
    )
    def test_a_title_becomes_a_slug(self, title: str, expected: str) -> None:
        assert PageFileName().slug(title) == expected

    def test_the_file_name_joins_the_id_and_the_slug(self) -> None:
        spec_id = SpecId(prefix="BR", owner="F4", number=8)

        assert PageFileName().file_name(spec_id, "Copies are masked") == "br-f4-08-copies-are-masked.md"

    def test_a_long_title_gives_a_name_within_the_limit(self) -> None:
        spec_id = SpecId(prefix="BR", owner="F4", number=8)
        title = " ".join(["word"] * 60)[:300]

        name = PageFileName().file_name(spec_id, title)

        assert len(name) <= PageFileName.NAME_CHARS_MAX
        assert name.endswith(".md")
        assert not name.removesuffix(".md").endswith("-")
        assert name.startswith("br-f4-08-word")

    def test_a_long_title_without_a_dash_is_cut_hard(self) -> None:
        spec_id = SpecId(prefix="BR", owner="F4", number=8)

        name = PageFileName().file_name(spec_id, "a" * 300)

        assert len(name) == PageFileName.NAME_CHARS_MAX

    @pytest.mark.parametrize("title", ["", "!!!", " - ", "日本語"])
    def test_a_title_without_letters_or_digits_is_refused(self, title: str) -> None:
        with pytest.raises(SESpecPageRequestInvalid):
            PageFileName().file_name(SpecId(prefix="D", number=1, digits=1), title)
