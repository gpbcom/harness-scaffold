from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from tests.ci.release.link.check import PublishedLinks
from tests.ci.release.link.stand_in_probe import StandInProbe

SITE_URL = "https://gpbcom.github.io/harness-scaffold/"
RELEASES_URL = "https://github.com/gpbcom/harness-scaffold/releases/"


class TestPublishedLinks:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    MANUAL: ClassVar[str] = f"{SITE_URL}manual/"
    VIDEO: ClassVar[str] = f"{SITE_URL}video/"
    GIF: ClassVar[str] = f"{SITE_URL}assets/demo.gif"
    MP4: ClassVar[str] = f"{RELEASES_URL}latest/download/hscaffold-demo.mp4"
    BENCHMARK: ClassVar[str] = f"{SITE_URL}benchmark/"
    PAGE: ClassVar[str] = f"""<div align="center">

# Harness-Scaffold

[User manual]({MANUAL}) <a href="{VIDEO}">Watch the demo</a> <img src="{GIF}" alt="The demo">

</div>

## 📚 Documentation

- [The manual]({MANUAL})
- [The video]({MP4})
- [The benchmark]({BENCHMARK})
"""

    def readme(self, tmp_path: Path, text: str) -> Path:
        path = tmp_path / "README.md"
        path.write_text(text, encoding="utf-8")
        return path

    def links_of(self, tmp_path: Path, text: str) -> List[str]:
        return PublishedLinks(self.readme(tmp_path, text)).links()

    def test_the_links_of_the_header_and_the_documentation_section_come_once_each_in_first_seen_order(
        self, tmp_path: Path
    ) -> None:
        assert self.links_of(tmp_path, self.PAGE) == [self.MANUAL, self.VIDEO, self.GIF, self.MP4, self.BENCHMARK]

    @pytest.mark.parametrize(
        "line",
        [
            "[Manual](docs/manual/index.md)",
            '<img src="assets/logo.svg" alt="Logo">',
            "[![Licence](https://img.shields.io/badge/Licence-Apache--2.0-blue)](LICENSE)",
            "[CI](https://github.com/gpbcom/harness-scaffold/actions/workflows/ci.yml)",
            "[Releases page](https://github.com/gpbcom/harness-scaffold/releases)",
            '<a href="https://example.org/harness-scaffold/">Elsewhere</a>',
        ],
    )
    def test_relative_links_and_links_to_other_addresses_are_left_out(self, tmp_path: Path, line: str) -> None:
        text = f"# Title\n\n{line}\n\n## 📚 Documentation\n\n{line}\n\n[Manual]({self.MANUAL})\n"
        assert self.links_of(tmp_path, text) == [self.MANUAL]

    def test_the_links_of_other_sections_are_left_out(self, tmp_path: Path) -> None:
        text = (
            "# Title\n\n"
            f"## 🚀 Quick start\n\n[Video]({self.VIDEO})\n\n"
            f"## 📚 Documentation\n\n[Manual]({self.MANUAL})\n\n"
            f"## 🤝 Contributing\n\n[Benchmark]({self.BENCHMARK})\n"
        )
        assert self.links_of(tmp_path, text) == [self.MANUAL]

    def test_the_links_inside_fenced_blocks_are_left_out(self, tmp_path: Path) -> None:
        text = (
            "# Title\n\n"
            f"```markdown\n[Video]({self.VIDEO})\n```\n\n"
            "## 📚 Documentation\n\n"
            f"```bash\ncurl -fsSL {self.MP4}\n[Benchmark]({self.BENCHMARK})\n```\n\n"
            f"[Manual]({self.MANUAL})\n"
        )
        assert self.links_of(tmp_path, text) == [self.MANUAL]

    def test_a_heading_inside_a_fenced_block_ends_neither_the_header_nor_the_documentation_section(
        self, tmp_path: Path
    ) -> None:
        text = (
            "# Title\n\n"
            "```markdown\n## Not a section\n```\n\n"
            f"[Video]({self.VIDEO})\n\n"
            "## 📚 Documentation\n\n"
            "```markdown\n## Not a section either\n```\n\n"
            f"[Manual]({self.MANUAL})\n"
        )
        assert self.links_of(tmp_path, text) == [self.VIDEO, self.MANUAL]

    @pytest.mark.parametrize(
        "text",
        [
            f"# Title\n\n[Manual]({SITE_URL}manual/)\n",
            "# Title\n\n## 🚀 Quick start\n\nRun it.\n",
            "# Title\n\n```markdown\n## 📚 Documentation\n```\n",
        ],
    )
    def test_a_readme_without_a_documentation_section_is_refused(self, tmp_path: Path, text: str) -> None:
        with pytest.raises(ValueError, match="Documentation"):
            self.links_of(tmp_path, text)

    def test_each_silent_link_is_named_with_the_number_of_tries_in_the_order_of_the_readme(
        self, tmp_path: Path
    ) -> None:
        probe = StandInProbe(silent=[self.MP4, self.MANUAL])
        assert PublishedLinks(self.readme(tmp_path, self.PAGE)).failures(probe) == [
            f"link: {self.MANUAL} did not answer with a success status after 3 tries.",
            f"link: {self.MP4} did not answer with a success status after 3 tries.",
        ]

    def test_no_failure_is_reported_when_every_link_answers(self, tmp_path: Path) -> None:
        probe = StandInProbe(silent=[])
        assert PublishedLinks(self.readme(tmp_path, self.PAGE)).failures(probe) == []
        assert probe.asked == [self.MANUAL, self.VIDEO, self.GIF, self.MP4, self.BENCHMARK]

    def test_every_link_the_repository_readme_publishes_points_to_the_site_or_to_a_release(self) -> None:
        """Until 1.0.0 the README names these addresses as text (REQ-T11-08): the release commit links them."""
        links = PublishedLinks(self.ROOT / "README.md").links()
        assert [link for link in links if not link.startswith((SITE_URL, RELEASES_URL))] == []
