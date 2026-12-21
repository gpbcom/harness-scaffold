from __future__ import annotations

import pytest

from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.model.module.document.icon.enums import DocumentIconGroup
from hscaffold.model.module.document.icon.icon import DocumentIcon
from hscaffold.module.document.exception import SEDocumentIconUnknown, SEDocumentIconWordUnknown
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.document.legend.legend import DocumentIconLegend


def small_icons() -> DocumentIcons:
    return DocumentIcons(
        catalog=DocumentIconCatalog(
            icons=[
                DocumentIcon(name="done", group=DocumentIconGroup.STATE, icon="✅", words=["done", "all passed"]),
                DocumentIcon(name="home", group=DocumentIconGroup.KIND, icon="🏠", words=["home"]),
            ]
        )
    )


class TestDocumentIconFill:
    def test_an_icon_placeholder_becomes_the_icon(self) -> None:
        assert small_icons().fill("Status {{icon:done}}.") == "Status ✅."

    def test_a_badge_placeholder_becomes_the_icon_and_the_first_word(self) -> None:
        assert small_icons().fill("{{badge:done}}") == "✅ done"

    def test_a_badge_placeholder_with_a_word_with_spaces_becomes_the_icon_and_that_word(self) -> None:
        assert small_icons().fill("{{badge:done:all passed}}") == "✅ all passed"

    def test_several_placeholders_of_one_text_are_all_replaced(self) -> None:
        assert small_icons().fill("{{icon:home}} {{badge:done}} {{icon:done}}") == "🏠 ✅ done ✅"

    def test_the_legend_placeholder_becomes_the_legend(self) -> None:
        icons = small_icons()

        filled = icons.fill("Before\n\n{{legend:icon}}\n\nAfter")

        assert filled == f"Before\n\n{DocumentIconLegend().render(icons.catalog())}\n\nAfter"

    @pytest.mark.parametrize("text", ["# {{ project.name }}", "Ticket {{ticket}}", "{{ name }} and {{ a.b }}"])
    def test_other_placeholders_stay_untouched(self, text: str) -> None:
        assert small_icons().fill(text) == text

    def test_a_text_without_placeholders_comes_back_unchanged(self) -> None:
        text = "## Summary\n\nNothing to fill.\n"

        assert small_icons().fill(text) == text

    @pytest.mark.parametrize("text", ["{{icon:nope}}", "{{badge:nope}}", "{{badge:nope:done}}"])
    def test_an_unknown_entry_is_refused(self, text: str) -> None:
        with pytest.raises(SEDocumentIconUnknown):
            small_icons().fill(text)

    def test_an_unknown_word_is_refused(self) -> None:
        with pytest.raises(SEDocumentIconWordUnknown):
            small_icons().fill("{{badge:done:late}}")
