from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.spec.exception import SESpecNavigationUnparsable
from hscaffold.module.spec.page.navigation.navigation import SpecPageNavigation


class TestSpecPageNavigation:
    FOOTER = "⬅️ [BR-F4-06 Z](br-f4-06-z.md) · ⬆️ [Up](README.md)"

    def _tree(self, root: Path) -> Path:
        folder = root / "02-functional" / "f04-specifications" / "business-rules"
        folder.mkdir(parents=True)
        (root / "README.md").write_text("# 🏠 Harness-Scaffold specifications\n", encoding="utf-8")
        (root / "02-functional" / "README.md").write_text("# 🧩 Functional capabilities\n", encoding="utf-8")
        (root / "02-functional" / "f04-specifications" / "README.md").write_text(
            "# 📚 F4 Specifications\n", encoding="utf-8"
        )
        (folder / "README.md").write_text("# 📏 Business rules\n\nBody.\n", encoding="utf-8")
        return folder

    def test_the_breadcrumb_has_one_part_per_readme_then_the_page(self, tmp_path: Path) -> None:
        folder = self._tree(tmp_path)

        assert SpecPageNavigation().breadcrumb(tmp_path, folder, "📏 BR-F4-08 X") == (
            "🏠 [Harness-Scaffold specifications](../../../README.md) › "
            "🧩 [Functional capabilities](../../README.md) › "
            "📚 [F4 Specifications](../README.md) › "
            "📏 [Business rules](README.md) › "
            "📏 BR-F4-08 X"
        )

    def test_a_readme_with_no_heading_is_refused_and_named(self, tmp_path: Path) -> None:
        folder = self._tree(tmp_path)
        (folder / "README.md").write_text("No heading here.\n", encoding="utf-8")

        with pytest.raises(SESpecNavigationUnparsable) as caught:
            SpecPageNavigation().breadcrumb(tmp_path, folder, "📏 BR-F4-08 X")

        assert "business-rules" in caught.value.cause

    def test_a_missing_readme_is_refused(self, tmp_path: Path) -> None:
        folder = self._tree(tmp_path)
        (folder / "README.md").unlink()

        with pytest.raises(SESpecNavigationUnparsable):
            SpecPageNavigation().breadcrumb(tmp_path, folder, "📏 BR-F4-08 X")

    def test_link_gives_the_heading_without_its_icon_and_the_file_name(self, tmp_path: Path) -> None:
        page = tmp_path / "br-f4-07-every-use-case-has-its-flowchart.md"
        page.write_text("# 📏 BR-F4-07 Every use case has its flowchart\n\nBody.\n", encoding="utf-8")

        assert SpecPageNavigation().link(page) == (
            "[BR-F4-07 Every use case has its flowchart](br-f4-07-every-use-case-has-its-flowchart.md)"
        )

    def test_link_of_a_page_with_no_heading_is_refused(self, tmp_path: Path) -> None:
        page = tmp_path / "page.md"
        page.write_text("Body only.\n", encoding="utf-8")

        with pytest.raises(SESpecNavigationUnparsable):
            SpecPageNavigation().link(page)

    def test_footer_with_a_previous_page(self) -> None:
        assert SpecPageNavigation().footer("[BR-F4-06 Z](br-f4-06-z.md)") == self.FOOTER

    def test_footer_without_a_previous_page_is_only_up(self) -> None:
        assert SpecPageNavigation().footer(None) == "⬆️ [Up](README.md)"

    def test_linked_adds_the_next_link_to_a_footer_that_has_none(self, tmp_path: Path) -> None:
        text = f"# 📏 BR-F4-07 Y\n\nBody.\n\n---\n\n{self.FOOTER}\n"

        result = SpecPageNavigation().linked(text, tmp_path / "p.md", "[BR-F4-08 X](br-f4-08-x.md)")

        assert result == text.replace(self.FOOTER, f"{self.FOOTER} · ➡️ [BR-F4-08 X](br-f4-08-x.md)")

    def test_linked_replaces_a_next_link_it_already_has(self, tmp_path: Path) -> None:
        text = f"# 📏 BR-F4-07 Y\n\n---\n\n{self.FOOTER} · ➡️ [Old](old.md)\n"

        result = SpecPageNavigation().linked(text, tmp_path / "p.md", "[New](new.md)")

        assert result == f"# 📏 BR-F4-07 Y\n\n---\n\n{self.FOOTER} · ➡️ [New](new.md)\n"

    def test_linked_uses_the_footer_after_the_last_rule(self, tmp_path: Path) -> None:
        text = f"# T\n\n---\n\nmiddle\n\n---\n\n{self.FOOTER}\n"

        result = SpecPageNavigation().linked(text, tmp_path / "p.md", "[N](n.md)")

        assert result.endswith(f"{self.FOOTER} · ➡️ [N](n.md)\n")
        assert result.count("➡️") == 1

    def test_a_page_with_no_footer_is_refused_and_named(self, tmp_path: Path) -> None:
        path = tmp_path / "no-footer.md"

        with pytest.raises(SESpecNavigationUnparsable) as caught:
            SpecPageNavigation().linked("# T\n\nBody.\n", path, "[N](n.md)")

        assert "no-footer.md" in caught.value.cause
