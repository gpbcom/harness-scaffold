from __future__ import annotations

# Standard library imports
import json
import re
import subprocess
from pathlib import Path
from typing import ClassVar, List, Tuple

# Third-party imports
import pytest


class TestSiteRender:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    EXCLUDED_FOLDERS: ClassVar[Tuple[str, ...]] = ("specs", "tickets", "harness", "head-to-head")
    EXCLUDED_FILES: ClassVar[Tuple[str, ...]] = ("README.md", "INTERVIEW.md", "BENCHMARK.md", "PAID-QUOTAS.md")

    def _mermaid_pages(self) -> List[Path]:
        docs = self.ROOT / "docs"
        pages: List[Path] = []
        for source in sorted(docs.rglob("*.md")):
            relative = source.relative_to(docs)
            if relative.parts[0] in self.EXCLUDED_FOLDERS or source.name in self.EXCLUDED_FILES:
                continue
            with open(source, encoding="utf-8") as handle:
                if not any(line.lstrip().startswith("```mermaid") for line in handle):
                    continue
            folder = relative.parent if relative.stem == "index" else relative.with_suffix("")
            pages.append(folder / "index.html")
        return pages

    def _read(self, page: Path) -> str:
        with open(page, encoding="utf-8") as handle:
            return handle.read()

    def test_every_page_with_a_mermaid_fence_holds_a_mermaid_diagram(
        self, built_site: Tuple[subprocess.CompletedProcess[str], Path]
    ) -> None:
        _, site = built_site
        pages = self._mermaid_pages()
        assert Path("technical/architecture/index.html") in pages
        for page in pages:
            html = self._read(site / page)
            assert '<pre class="mermaid">' in html, page
            assert "language-mermaid" not in html, page
            assert "```mermaid" not in html, page

    @pytest.mark.parametrize("page", ["index.html", "manual/index.html"])
    def test_the_footer_shows_the_version_of_the_release(
        self, versioned_site: Tuple[subprocess.CompletedProcess[str], Path], page: str
    ) -> None:
        result, site = versioned_site
        assert result.returncode == 0, result.stderr
        assert "Harness-Scaffold 9.8.7" in self._read(site / page)

    @pytest.mark.parametrize("page", ["index.html", "manual/index.html"])
    def test_the_footer_of_a_build_without_a_release_says_development_version(
        self, built_site: Tuple[subprocess.CompletedProcess[str], Path], page: str
    ) -> None:
        _, site = built_site
        assert "development version" in self._read(site / page)

    def test_the_search_index_lists_the_manual_pages(
        self, built_site: Tuple[subprocess.CompletedProcess[str], Path]
    ) -> None:
        _, site = built_site
        index = json.loads(self._read(site / "search" / "search_index.json"))
        locations = {entry["location"].split("#")[0] for entry in index["docs"]}
        expected = {"manual/"}
        for source in (self.ROOT / "docs" / "manual").glob("*.md"):
            if source.name not in ("index.md", "README.md"):
                expected.add(f"manual/{source.stem}/")
        assert expected - locations == set()

    def test_every_image_of_the_home_page_has_a_text_alternative(
        self, built_site: Tuple[subprocess.CompletedProcess[str], Path]
    ) -> None:
        _, site = built_site
        images = re.findall(r"<img\b[^>]*>", self._read(site / "index.html"))
        assert images
        for image in images:
            assert re.search(r'\balt="[^"]*[^"\s][^"]*"', image), image
