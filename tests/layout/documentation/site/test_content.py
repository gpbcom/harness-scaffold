from __future__ import annotations

# Standard library imports
import re
import subprocess
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest


class TestSiteContent:
    def _published(self, site: Path) -> List[Path]:
        return [*sorted(site.rglob("*.html")), site / "search" / "search_index.json"]

    def _read(self, page: Path) -> str:
        with open(page, encoding="utf-8") as handle:
            return handle.read()

    @pytest.mark.parametrize("folder", ["specs", "tickets", "harness"])
    def test_the_site_holds_no_internal_folder(
        self, built_site: Tuple[subprocess.CompletedProcess[str], Path], folder: str
    ) -> None:
        _, site = built_site
        assert (site / "index.html").is_file()
        assert not (site / folder).exists()

    @pytest.mark.parametrize(
        "pattern",
        [
            r"ghp_[A-Za-z0-9]{36}",
            r"github_pat_",
            r"glpat-",
            r"AKIA[A-Z0-9]{16}",
            r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----",
            r"xox[baprs]-",
            r"sk-ant-",
        ],
    )
    def test_no_published_page_holds_a_credential(
        self, built_site: Tuple[subprocess.CompletedProcess[str], Path], pattern: str
    ) -> None:
        _, site = built_site
        leaking = [page for page in self._published(site) if re.search(pattern, self._read(page))]
        assert leaking == []

    def test_no_page_fetches_a_font_from_google(
        self, built_site: Tuple[subprocess.CompletedProcess[str], Path]
    ) -> None:
        _, site = built_site
        pages = sorted(site.rglob("*.html"))
        assert pages
        fetching = [page for page in pages if "fonts.googleapis.com" in self._read(page)]
        assert fetching == []
