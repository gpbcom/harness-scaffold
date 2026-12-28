from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from tests.layout.documentation.manual.page.page import ManualPage


class TestManualNavigation:
    SECTION: ClassVar[str] = "User manual"

    def _tagged(self, reader: yaml.SafeLoader, suffix: str, node: yaml.Node) -> JsonValue:
        return suffix

    def _loader(self) -> Type[yaml.SafeLoader]:
        loader: Type[yaml.SafeLoader] = type("NavigationLoader", (yaml.SafeLoader,), {})
        loader.add_multi_constructor("!", self._tagged)
        loader.add_multi_constructor("tag:yaml.org,2002:python/name:", self._tagged)
        return loader

    def _listed(self) -> List[str]:
        with open(ManualPage.ROOT / "mkdocs.yml", encoding="utf-8") as handle:
            configuration = yaml.load(handle, Loader=self._loader())
        sections = [entry[self.SECTION] for entry in configuration["nav"] if self.SECTION in entry]
        assert len(sections) == 1, f"mkdocs.yml: no single '{self.SECTION}' entry in nav"
        return sections[0]

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_each_page_of_the_manual_is_in_the_navigation(self, page: ManualPage) -> None:
        assert f"manual/{page.name}" in self._listed(), f"mkdocs.yml: {page.name} is not under '{self.SECTION}'"

    def test_the_navigation_lists_only_the_pages_of_the_manual(self) -> None:
        assert sorted(self._listed()) == sorted(f"manual/{page.name}" for page in ManualPage.every())
