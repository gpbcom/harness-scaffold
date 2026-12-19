from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from tests.layout.documentation.technical.page.page import TechnicalPage


class TestTechnicalPages:
    FOLDER: ClassVar[Path] = TechnicalPage.ROOT / "docs" / "technical"
    LAYERS: ClassVar[List[str]] = ["command", "module", "engine", "extension", "core", "model"]

    def _page(self, name: str) -> TechnicalPage:
        return TechnicalPage(self.FOLDER / name)

    def _named(self, page: TechnicalPage, names: List[str]) -> List[str]:
        codes = page.code_names()
        return [name for name in names if name not in codes]

    @pytest.mark.parametrize(
        ("name", "title"),
        [
            ("architecture.md", "Architecture"),
            ("layout.md", "Repository layout"),
            ("configuration.md", "Configuration"),
            ("coding-rules.md", "Coding rules"),
        ],
        ids=["architecture.md", "layout.md", "configuration.md", "coding-rules.md"],
    )
    def test_a_page_has_its_title(self, name: str, title: str) -> None:
        assert self._page(name).title() == title

    @pytest.mark.parametrize("name", ["architecture.md"])
    def test_the_architecture_has_a_diagram(self, name: str) -> None:
        assert self._page(name).blocks("mermaid")

    @pytest.mark.parametrize("name", ["architecture.md"])
    def test_the_architecture_names_its_concepts(self, name: str) -> None:
        text = (self.FOLDER / name).read_text(encoding="utf-8").lower()
        words = ["engine", "language pack", "adapter", "managed file", "orchestrator", "registry"]
        assert [word for word in words if word not in text] == []

    @pytest.mark.parametrize("name", ["architecture.md", "coding-rules.md"])
    def test_a_page_names_the_six_layers(self, name: str) -> None:
        assert self._named(self._page(name), self.LAYERS) == []

    @pytest.mark.parametrize("name", ["layout.md"])
    def test_the_layout_has_a_tree(self, name: str) -> None:
        assert self._page(name).blocks("text")

    @pytest.mark.parametrize("name", ["layout.md"])
    def test_the_layout_names_its_folders(self, name: str) -> None:
        folders = ["src/hscaffold/", "src/hscaffold/conf/", "tests/", "tests/contract/", "tests/convention/", "docs/"]
        assert self._named(self._page(name), folders) == []

    @pytest.mark.parametrize("name", ["configuration.md"])
    def test_the_configuration_names_harness_yaml(self, name: str) -> None:
        assert "harness.yaml" in self._page(name).code_names()

    @pytest.mark.parametrize("name", ["configuration.md"])
    def test_the_first_yaml_block_is_a_valid_harness_config(self, name: str) -> None:
        blocks = self._page(name).blocks("yaml")
        assert blocks
        HarnessConfig.model_validate(yaml.safe_load(blocks[0]))

    @pytest.mark.parametrize("name", ["configuration.md"])
    def test_every_top_level_key_of_the_example_is_explained(self, name: str) -> None:
        page = self._page(name)
        loaded = yaml.safe_load(page.blocks("yaml")[0])
        assert self._named(page, list(loaded)) == []

    @pytest.mark.parametrize("name", ["coding-rules.md"])
    def test_the_coding_rules_link_agent_md(self, name: str) -> None:
        assert TechnicalPage.REPOSITORY_URL + "blob/develop/AGENT.md" in self._page(name).links()

    @pytest.mark.parametrize("name", ["coding-rules.md"])
    def test_the_coding_rules_name_the_convention_tests(self, name: str) -> None:
        assert "tests/convention/" in self._page(name).code_names()
