from __future__ import annotations

from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.model.module.document.icon.enums import DocumentIconGroup
from hscaffold.model.module.document.icon.icon import DocumentIcon
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.document.legend.legend import DocumentIconLegend


class TestDocumentIconLegend:
    def test_render_writes_each_group_in_order_with_its_rows(self) -> None:
        catalog = DocumentIconCatalog(
            icons=[
                DocumentIcon(name="home", group=DocumentIconGroup.KIND, icon="🏠", words=["home"]),
                DocumentIcon(name="next", group=DocumentIconGroup.NAVIGATION, icon="➡️", words=["next"]),
                DocumentIcon(name="done", group=DocumentIconGroup.STATE, icon="✅", words=["done", "passed"]),
                DocumentIcon(name="ticket", group=DocumentIconGroup.KIND, icon="🎫", words=["ticket"]),
                DocumentIcon(name="summary", group=DocumentIconGroup.SECTION, icon="📑", words=["summary"]),
            ]
        )

        expected = "\n".join(
            [
                "**States**",
                "",
                "| Icon | Meaning |",
                "|---|---|",
                "| ✅ | done, passed |",
                "",
                "**Kinds of item**",
                "",
                "| Icon | Meaning |",
                "|---|---|",
                "| 🏠 | home |",
                "| 🎫 | ticket |",
                "",
                "**Sections**",
                "",
                "| Icon | Meaning |",
                "|---|---|",
                "| 📑 | summary |",
                "",
                "**Navigation**",
                "",
                "| Icon | Meaning |",
                "|---|---|",
                "| ➡️ | next |",
            ]
        )
        assert DocumentIconLegend().render(catalog) == expected

    def test_render_leaves_out_empty_groups_and_has_no_trailing_line_end(self) -> None:
        catalog = DocumentIconCatalog(
            icons=[DocumentIcon(name="done", group=DocumentIconGroup.STATE, icon="✅", words=["done"])]
        )

        rendered = DocumentIconLegend().render(catalog)

        assert rendered == "**States**\n\n| Icon | Meaning |\n|---|---|\n| ✅ | done |"
        assert "Kinds of item" not in rendered
        assert not rendered.endswith("\n")

    def test_the_group_titles_name_every_group(self) -> None:
        assert set(DocumentIconLegend.GROUP_TITLES) == set(DocumentIconGroup)

    def test_the_shipped_legend_holds_every_icon_with_its_words(self) -> None:
        icons = DocumentIcons()
        rendered = DocumentIconLegend().render(icons.catalog())

        for entry in icons.catalog().icons:
            assert f"| {entry.icon} | {', '.join(entry.words)} |" in rendered
