from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.document.catalog.catalog import DocumentIconCatalog
from hscaffold.model.module.spec.id.id import SpecId
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.page.navigation.navigation import SpecPageNavigation


class TestSpecPageNavigationIcons:
    LINK = "[BR-F4-06 Z](br-f4-06-z.md)"
    NEXT_LINK = "[BR-F4-08 X](br-f4-08-x.md)"

    def _id(self) -> SpecId:
        return SpecId(prefix="BR", owner="F4", number=3)

    def test_the_footer_without_a_previous_page_takes_the_up_arrow_from_the_list(self) -> None:
        icons = DocumentIcons()

        assert SpecPageNavigation().footer(None) == f"{icons.icon('up')} [Up](README.md)"

    def test_the_footer_with_a_previous_page_takes_both_arrows_from_the_list(self) -> None:
        icons = DocumentIcons()

        assert SpecPageNavigation().footer(self.LINK) == (
            f"{icons.icon('previous')} {self.LINK} · {icons.icon('up')} [Up](README.md)"
        )

    def test_the_arrows_are_the_expected_ones(self) -> None:
        icons = DocumentIcons()

        assert (icons.icon("previous"), icons.icon("up"), icons.icon("next")) == ("⬅️", "⬆️", "➡️")

    @pytest.mark.parametrize(
        "footer",
        [
            "⬅️ [P](p.md) · ⬆️ [Up](README.md)",
            "⬆️ [Up](README.md)",
            "[P](p.md) · [Up](README.md)",
            "Back to [Up](README.md)",
        ],
    )
    def test_linked_appends_the_next_link_to_a_footer_with_or_without_icons(self, footer: str, tmp_path: Path) -> None:
        text = f"# T\n\nBody.\n\n---\n\n{footer}\n"

        result = SpecPageNavigation().linked(text, tmp_path / "p.md", self.NEXT_LINK)

        assert result == f"# T\n\nBody.\n\n---\n\n{footer} · ➡️ {self.NEXT_LINK}\n"

    @pytest.mark.parametrize("footer", ["⬆️ [Up](README.md)", "[Up](README.md)"])
    def test_linked_replaces_an_existing_next_part(self, footer: str, tmp_path: Path) -> None:
        text = f"# T\n\n---\n\n{footer} · ➡️ [Old](old.md)\n"

        result = SpecPageNavigation().linked(text, tmp_path / "p.md", "[New](new.md)")

        assert result == f"# T\n\n---\n\n{footer} · ➡️ [New](new.md)\n"

    def test_listed_writes_the_not_started_status_cell(self) -> None:
        text = "# T\n\n## Contents\n\n| | ID | Page | Status |\n|---|---|---|---|\n"

        result = SpecPageNavigation().listed(text, Path("README.md"), "📏", self._id(), "Three", "br-f4-03-three.md")

        assert result.endswith(
            f"| 📏 | BR-F4-03 | [Three](br-f4-03-three.md) | {DocumentIcons().icon('not-started')} |\n"
        )

    @pytest.mark.parametrize("heading", ["## 🗂️ Contents", "## Contents"])
    def test_the_contents_section_is_found_with_or_without_its_icon(self, heading: str) -> None:
        text = (
            f"# T\n\n{heading}\n\n| | ID | Page | Status |\n|---|---|---|---|\n| 📏 | BR-F4-01 | [One](o.md) | ⬜ |\n"
        )
        navigation = SpecPageNavigation()

        assert navigation.listed_ids(text, Path("README.md")) == ["BR-F4-01"]
        added = navigation.listed(text, Path("README.md"), "📏", self._id(), "Three", "br-f4-03-three.md")
        assert added.count("BR-F4-0") == 2
        assert added.index("BR-F4-03") > added.index("BR-F4-01")

    def test_a_changed_catalog_changes_the_arrows(self) -> None:
        catalog = DocumentIconCatalog.model_validate(
            {
                "icons": [
                    {"name": "previous", "group": "navigation", "icon": "◀", "words": ["previous"]},
                    {"name": "up", "group": "navigation", "icon": "▲", "words": ["up"]},
                    {"name": "next", "group": "navigation", "icon": "▶", "words": ["next"]},
                ]
            }
        )

        footer = SpecPageNavigation(DocumentIcons(catalog)).footer(self.LINK)

        assert footer == f"◀ {self.LINK} · ▲ [Up](README.md)"
