from __future__ import annotations

import re
from pathlib import Path
from typing import ClassVar, List

import yaml


class TestReadmeHeader:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[5]
    README: ClassVar[Path] = ROOT / "README.md"
    CENTRED: ClassVar[str] = '<div align="center">'
    LINKS: ClassVar[str] = (
        "[📖 User manual](docs/manual/index.md) · [🎬 Watch the demo](docs/demo/index.md)"
        " · [📊 Benchmark](docs/benchmark/index.md)"
    )
    DEMO_PAGE: ClassVar[str] = "https://gpbcom.github.io/harness-scaffold/demo/"
    GIF: ClassVar[str] = "assets/demo/hscaffold-demo.gif"
    MARK: ClassVar[str] = "coming with the 1.0.0 release"
    ALT_WORDS_MIN: ClassVar[int] = 6

    def _header(self) -> List[str]:
        header: List[str] = []
        fenced = False
        for line in self.README.read_text(encoding="utf-8").splitlines():
            if line.lstrip().startswith("```"):
                fenced = not fenced
            elif not fenced and line.startswith("## "):
                break
            header.append(line.strip())
        return header

    def _centred(self) -> List[str]:
        header = self._header()
        assert self.CENTRED in header, "The header has no centred block."
        start = header.index(self.CENTRED)
        assert "</div>" in header[start:], "The centred block of the header is not closed."
        return header[start : header.index("</div>", start)]

    def _pitch_line(self, lines: List[str]) -> int:
        settings = yaml.safe_load((self.ROOT / ".github" / "repository.yaml").read_text(encoding="utf-8"))
        description = " ".join(settings["description"].split())
        for end in range(len(lines)):
            text = " ".join(" ".join(lines[: end + 1]).replace("**", "").split())
            if description in text:
                return end
        raise AssertionError("The centred block does not hold the pitch.")

    def _gif_link(self) -> str:
        found = [line for line in self._centred() if f'src="{self.GIF}"' in line]
        assert len(found) == 1, "The centred block must show the GIF on one line."
        link = re.fullmatch(r"(<a\b[^>]*>)\s*<img\b[^>]*>\s*</a>", found[0])
        assert link, "The GIF is not inside a link."
        return found[0]

    def _attribute(self, line: str, tag: str, name: str) -> str:
        found = re.search(rf'<{tag}\b[^>]*?\s{name}="([^"]*)"', line)
        assert found, f"The <{tag}> of the GIF has no {name}."
        return found.group(1)

    def test_one_line_of_the_header_links_the_manual_the_demo_and_the_benchmark_in_order(self) -> None:
        targets = ("(docs/manual/index.md)", "(docs/demo/index.md)", "(docs/benchmark/index.md)")
        lines = [line for line in self._header() if any(target in line for target in targets)]
        assert lines == [self.LINKS]

    def test_the_line_of_links_follows_the_pitch_inside_the_centred_block(self) -> None:
        centred = self._centred()
        assert self.LINKS in centred
        assert centred.index(self.LINKS) > self._pitch_line(centred)

    def test_the_line_of_links_comes_before_the_status_note(self) -> None:
        header = self._header()
        assert self.LINKS in header
        assert header.index(self.LINKS) < header.index("> [!NOTE]")

    def test_the_gif_follows_the_line_of_links_inside_the_centred_block(self) -> None:
        gif = self._gif_link()
        centred = self._centred()
        assert self.LINKS in centred
        assert centred.index(gif) > centred.index(self.LINKS)

    def test_the_gif_links_the_page_of_the_video_on_the_site(self) -> None:
        assert self._attribute(self._gif_link(), "a", "href") == self.DEMO_PAGE

    def test_the_gif_has_a_text_alternative_of_at_least_six_words(self) -> None:
        assert len(self._attribute(self._gif_link(), "img", "alt").split()) >= self.ALT_WORDS_MIN

    def test_the_gif_file_of_the_assets_exists(self) -> None:
        self._gif_link()
        assert (self.ROOT / self.GIF).is_file()

    def test_the_title_of_the_gif_link_marks_the_page_as_coming(self) -> None:
        assert self.MARK in self._attribute(self._gif_link(), "a", "title")
