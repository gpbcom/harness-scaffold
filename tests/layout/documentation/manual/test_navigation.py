from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
import pytest
import yaml

# First-party imports
from tests.layout.documentation.manual.page.page import ManualPage


class TestManualNavigation:
    SECTION: ClassVar[str] = "User manual"

    def _listed(self) -> List[str]:
        with open(ManualPage.ROOT / "mkdocs.yml", encoding="utf-8") as handle:
            configuration = yaml.safe_load(handle)
        sections = [entry[self.SECTION] for entry in configuration["nav"] if self.SECTION in entry]
        assert len(sections) == 1, f"mkdocs.yml: no single '{self.SECTION}' entry in nav"
        return sections[0]

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_each_page_of_the_manual_is_in_the_navigation(self, page: ManualPage) -> None:
        assert f"manual/{page.name}" in self._listed(), f"mkdocs.yml: {page.name} is not under '{self.SECTION}'"

    def test_the_navigation_lists_only_the_pages_of_the_manual(self) -> None:
        assert sorted(self._listed()) == sorted(f"manual/{page.name}" for page in ManualPage.every())
