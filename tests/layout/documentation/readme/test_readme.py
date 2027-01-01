from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import ClassVar, List, Tuple
from urllib.parse import unquote

import pytest
import yaml

from tests.layout.documentation.readme.check.check import ReadmeCheck


class TestRootReadme:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    README: ClassVar[Path] = ROOT / "README.md"
    PHASES: ClassVar[str] = "docs/specs/00-vision/roadmap/phases"
    SITE_URL: ClassVar[str] = "https://gpbcom.github.io/harness-scaffold/"
    BADGE_PREFIXES: ClassVar[Tuple[str, ...]] = (
        "https://img.shields.io/",
        "https://github.com/gpbcom/harness-scaffold/actions/",
    )

    def _lines(self) -> List[str]:
        return self.README.read_text(encoding="utf-8").splitlines()

    def _headings(self) -> List[Tuple[int, str]]:
        found: List[Tuple[int, str]] = []
        inside = False
        for index, line in enumerate(self._lines()):
            if line.lstrip().startswith("```"):
                inside = not inside
            elif not inside and line.startswith("## "):
                letter = re.search(r"[A-Za-z]", line[3:])
                found.append((index, line[3 + letter.start() :].strip() if letter else ""))
        return found

    def _header(self) -> str:
        headings = self._headings()
        end = headings[0][0] if headings else len(self._lines())
        return "\n".join(self._lines()[:end])

    def _bounds(self, name: str) -> Tuple[int, int]:
        headings = self._headings()
        for position, (index, title) in enumerate(headings):
            if title == name:
                end = headings[position + 1][0] if position + 1 < len(headings) else len(self._lines())
                return index, end
        raise AssertionError(f"No section named {name!r}.")

    def _section(self, name: str) -> str:
        start, end = self._bounds(name)
        return "\n".join(self._lines()[start:end])

    def _collapsed(self, text: str) -> str:
        return " ".join(text.split())

    def _targets(self, text: str) -> List[str]:
        return re.findall(r"\]\(([^)\s]+)", text) + re.findall(r'href="([^"]+)"', text)

    def test_the_readme_check_finds_no_gap(self) -> None:
        assert ReadmeCheck(self.README).gaps() == []

    def test_the_header_names_the_project_and_closes_after_its_title(self) -> None:
        lines = [line.strip() for line in self._header().splitlines()]
        titles = [line for line in lines if line.startswith("# ")]
        assert len(titles) == 1
        assert "Harness-Scaffold" in titles[0]
        assert "</div>" in lines[lines.index(titles[0]) :]

    def test_the_header_holds_a_badge_of_the_project(self) -> None:
        assert any(prefix in self._header() for prefix in self.BADGE_PREFIXES)

    def test_the_header_shows_the_logo_of_the_assets_with_a_text_alternative(self) -> None:
        images = re.findall(r"<img\b[^>]*>", self._header())
        logos = [image for image in images if 'src="assets/logo.svg"' in image]
        assert len(logos) == 1
        assert re.search(r'\balt="[^"]*\S[^"]*"', logos[0])
        assert (self.ROOT / "assets" / "logo.svg").is_file()

    def test_the_pitch_is_the_description_of_the_repository_with_bold_key_words(self) -> None:
        settings = yaml.safe_load((self.ROOT / ".github" / "repository.yaml").read_text(encoding="utf-8"))
        description = self._collapsed(settings["description"])
        header = self._header()
        assert description in self._collapsed(header.replace("**", ""))
        pitches = [
            paragraph
            for paragraph in re.split(r"\n\s*\n", header)
            if description in self._collapsed(paragraph.replace("**", ""))
        ]
        assert len(pitches) == 1
        assert len(re.findall(r"\*\*[^*]+\*\*", pitches[0])) >= 3

    def test_the_overview_links_simpleerp(self) -> None:
        texts = re.findall(r"\[([^\]]*)\]\([^)\s]+\)", self._collapsed(self._section("Overview")))
        assert any("SimpleERP" in text for text in texts)

    def test_the_architecture_diagram_names_the_engine_the_packs_and_the_adapters(self) -> None:
        start, end = self._bounds("Architecture")
        blocks = [block for block in ReadmeCheck(self.README).blocks() if start < block.line <= end]
        diagram = "\n".join(line for block in blocks for line in block.lines).lower()
        assert [word for word in ("engine", "pack", "adapter") if word not in diagram] == []

    def test_the_documentation_section_names_the_documentation_site(self) -> None:
        settings = (self.ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        configured = re.search(r"^site_url:[ \t]*[\"']?([^\"'\s#]+)", settings, re.MULTILINE)
        site = configured.group(1) if configured else self.SITE_URL
        named = re.findall(r"`([^`\s]+)`", self._section("Documentation"))
        assert site.rstrip("/") in [address.rstrip("/") for address in named]

    def test_the_roadmap_table_has_one_row_linking_each_phase_page(self) -> None:
        pages = sorted(f"{self.PHASES}/{page.name}" for page in (self.ROOT / self.PHASES).glob("[0-9][0-9]-p*-*.md"))
        table = [line for line in self._section("Roadmap").splitlines() if line.lstrip().startswith("|")]
        linked = [[target for target in self._targets(row) if target in pages] for row in table[2:]]
        assert pages != []
        assert [len(targets) for targets in linked] == [1] * len(pages)
        assert sorted(target for targets in linked for target in targets) == pages

    def test_the_python_badge_names_the_lowest_python_of_the_project(self) -> None:
        project = tomllib.loads((self.ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        bound = re.search(r">=\s*(\d+(?:\.\d+)*)", project["requires-python"])
        assert bound
        badges = re.findall(r"!\[Python\b[^\]]*\]\((https://img\.shields\.io/[^)\s]+)\)", self._header())
        assert len(badges) == 1
        assert re.search(rf"(?<![\d.]){re.escape(bound.group(1))}(?![\d.])", unquote(badges[0]))

    @pytest.mark.parametrize("library", ["typer", "pydantic"])
    def test_a_library_badge_names_only_a_dependency_of_the_project(self, library: str) -> None:
        project = tomllib.loads((self.ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        names = [re.split(r"[^A-Za-z0-9_.-]", requirement)[0].lower() for requirement in project["dependencies"]]
        badges = re.findall(r"!\[([^\]]*)\]\((https://img\.shields\.io/[^)\s]+)\)", self._header())
        shown = any(library in f"{text} {address}".lower() for text, address in badges)
        assert not shown or library in names

    def test_the_readme_holds_no_em_dash(self) -> None:
        assert chr(0x2014) not in self.README.read_text(encoding="utf-8")
