from __future__ import annotations

# Standard library imports
from pathlib import Path
from textwrap import dedent
from typing import ClassVar

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.readme.check.check import ReadmeCheck


class TestReadmeCheck:
    CLEAN: ClassVar[str] = dedent("""\
    <div align="center">

    <img src="assets/logo.svg" alt="Logo">

    # 🧰 A tool

    ![Licence](https://img.shields.io/badge/Licence-Apache--2.0-blue)

    A pitch.

    </div>

    > [!NOTE]
    > Status.

    ## 🧭 Table of contents

    - [Overview](#-overview)
    - [Key features](#-key-features)
    - [Architecture](#-architecture)
    - [Quick start](#-quick-start)
    - [Roadmap](#-roadmap)
    - [How it is built](#-how-it-is-built)
    - [Project structure](#-project-structure)
    - [Testing and quality](#-testing-and-quality)
    - [Documentation](#-documentation)
    - [Contributing](#-contributing)
    - [Security](#-security)
    - [Licence](#-licence)

    ## 🔭 Overview

    Overview text.

    ## ✨ Key features

    Features.

    ## 🧱 Architecture

    ```mermaid
    flowchart LR
        A[Engine] --> B[Packs]
    ```

    ## 🚀 Quick start

    ### 📋 Prerequisites

    Python.

    ### 📦 Install

    Install it.

    ### 🎬 First run

    Run it.

    ## 📍 Roadmap

    Phases.

    ## 🔧 How it is built

    Tickets.

    ## 📁 Project structure

    Folders.

    ## 🧪 Testing and quality

    Tests.

    ## 📖 Documentation

    Pages.

    ## 🤝 Contributing

    Pull requests.

    ## 🔐 Security

    Report it.

    ## 📜 Licence

    Apache-2.0.

    <div align="center">

    [Back to the top](#-overview)

    </div>
    """)
    BADGE: ClassVar[str] = "![Licence](https://img.shields.io/badge/Licence-Apache--2.0-blue)"
    LOGO: ClassVar[str] = '<img src="assets/logo.svg" alt="Logo">'
    ANCHOR: ClassVar[str] = "Overview text."
    OTHER: ClassVar[str] = dedent("""\
    # Other page

    ## Real heading

    #### A deeper one, with `code` & snake_case!

    <a id="by-id"></a>
    <a name="by-name"></a>

    ```text
    ## Fenced heading
    ```
    """)

    def _check(self, tmp_path: Path, text: str) -> ReadmeCheck:
        (tmp_path / "assets").mkdir(exist_ok=True)
        (tmp_path / "assets" / "logo.svg").write_text("<svg/>\n", encoding="utf-8")
        (tmp_path / "other.md").write_text(self.OTHER, encoding="utf-8")
        path = tmp_path / "README.md"
        path.write_text(text, encoding="utf-8")
        return ReadmeCheck(path)

    def _replaced(self, text: str, old: str, new: str) -> str:
        assert old in text
        return text.replace(old, new, 1)

    def _without(self, text: str, *lines: str) -> str:
        for line in lines:
            text = self._replaced(text, f"{line}\n", "")
        return text

    def _swapped(self, text: str, first: str, second: str) -> str:
        text = self._replaced(text, f"{first}\n", "PLACEHOLDER\n")
        text = self._replaced(text, f"{second}\n", f"{first}\n")
        return self._replaced(text, "PLACEHOLDER\n", f"{second}\n")

    def _added(self, added: str) -> str:
        return self._replaced(self.CLEAN, self.ANCHOR, f"{self.ANCHOR}\n\n{added}")

    def _line_of(self, text: str, content: str) -> int:
        return next(number for number, line in enumerate(text.splitlines(), start=1) if content in line)

    def test_a_clean_readme_has_no_gap(self, tmp_path: Path) -> None:
        assert self._check(tmp_path, self.CLEAN).gaps() == []

    def test_the_path_is_kept(self, tmp_path: Path) -> None:
        assert self._check(tmp_path, self.CLEAN).path == tmp_path / "README.md"

    @pytest.mark.parametrize(
        ("old", "new", "gap"),
        [
            ('<div align="center">', "<div>", "Header: no centred block."),
            (LOGO, "", "Header: no logo."),
            (LOGO, '<img src="https://example.invalid/logo.svg">', "Header: no logo."),
            ("# 🧰 A tool", "A tool", "Header: no title."),
            ("# 🧰 A tool", "# 🧰 A tool\n# Another title", "Header: no title."),
            (BADGE, "", "Header: no badge."),
            ("> [!NOTE]", "> Note", "Header: no status note."),
        ],
    )
    def test_a_missing_header_part_is_reported(self, tmp_path: Path, old: str, new: str, gap: str) -> None:
        text = self._replaced(self.CLEAN, old, new)
        assert self._check(tmp_path, text).gaps() == [gap]

    def test_an_actions_badge_of_the_repository_counts_as_a_badge(self, tmp_path: Path) -> None:
        badge = "[CI](https://github.com/owner/repository/actions/workflows/ci.yml)"
        text = self._replaced(self.CLEAN, self.BADGE, badge)
        assert self._check(tmp_path, text).gaps() == []

    def test_every_header_gap_is_listed_in_order(self, tmp_path: Path) -> None:
        text = self.CLEAN[self.CLEAN.index("## 🧭 Table of contents") :]
        assert self._check(tmp_path, text).gaps() == [
            "Header: no centred block.",
            "Header: no logo.",
            "Header: no title.",
            "Header: no badge.",
            "Header: no status note.",
        ]

    def test_a_missing_section_is_reported(self, tmp_path: Path) -> None:
        text = self._without(self.CLEAN, "- [Security](#-security)", "## 🔐 Security")
        assert self._check(tmp_path, text).gaps() == ["Missing section: Security."]

    def test_missing_sections_are_listed_in_the_expected_order(self, tmp_path: Path) -> None:
        text = self._without(
            self.CLEAN,
            "- [Security](#-security)",
            "## 🔐 Security",
            "- [Key features](#-key-features)",
            "## ✨ Key features",
        )
        assert self._check(tmp_path, text).gaps() == [
            "Missing section: Key features.",
            "Missing section: Security.",
        ]

    def test_a_missing_quick_start_section_reports_no_step(self, tmp_path: Path) -> None:
        text = self._without(self.CLEAN, "- [Quick start](#-quick-start)", "## 🚀 Quick start")
        assert self._check(tmp_path, text).gaps() == ["Missing section: Quick start."]

    def test_unexpected_sections_are_listed_in_file_order(self, tmp_path: Path) -> None:
        text = self._replaced(self.CLEAN, "## 📍 Roadmap", "## 🎈 Zebra\n\n## 🎈 Extra\n\n## 📍 Roadmap")
        assert self._check(tmp_path, text).gaps() == ["Unexpected section: Zebra.", "Unexpected section: Extra."]

    def test_of_two_swapped_sections_only_one_is_out_of_order(self, tmp_path: Path) -> None:
        text = self._swapped(self.CLEAN, "## 📍 Roadmap", "## 🔧 How it is built")
        assert self._check(tmp_path, text).gaps() == ["Section out of order: Roadmap."]

    @pytest.mark.parametrize(
        ("heading", "step"),
        [
            ("### 📋 Prerequisites", "Prerequisites"),
            ("### 📦 Install", "Install"),
            ("### 🎬 First run", "First run"),
        ],
    )
    def test_a_missing_quick_start_step_is_reported(self, tmp_path: Path, heading: str, step: str) -> None:
        text = self._without(self.CLEAN, heading)
        assert self._check(tmp_path, text).gaps() == [f"Missing Quick start step: {step}."]

    def test_swapped_quick_start_steps_are_reported(self, tmp_path: Path) -> None:
        text = self._swapped(self.CLEAN, "### 📦 Install", "### 🎬 First run")
        assert self._check(tmp_path, text).gaps() == ["Quick start step out of order: Install."]

    def test_an_architecture_without_a_mermaid_fence_is_reported(self, tmp_path: Path) -> None:
        text = self._replaced(self.CLEAN, "```mermaid", "```text")
        assert self._check(tmp_path, text).gaps() == ["Architecture: no Mermaid diagram."]

    @pytest.mark.parametrize(
        ("old", "new"),
        [
            ("[Back to the top](#-overview)\n\n</div>\n", "[Back to the top](#-overview)\n"),
            ("[Back to the top](#-overview)\n\n</div>\n", "[Back to the top](#-overview)\n\n</div>\n\nMore.\n"),
            ('Apache-2.0.\n\n<div align="center">', "Apache-2.0.\n\n<div>"),
        ],
    )
    def test_a_missing_footer_is_reported(self, tmp_path: Path, old: str, new: str) -> None:
        text = self._replaced(self.CLEAN, old, new)
        assert self._check(tmp_path, text).gaps() == ["Footer: no centred block closing the file."]

    @pytest.mark.parametrize(
        ("markup", "target"),
        [
            ("[x](missing.md)", "missing.md"),
            ("[x](assets/none.png)", "assets/none.png"),
            ('<img src="assets/none.png">', "assets/none.png"),
            ('<a href="none/page.md">x</a>', "none/page.md"),
            ("[x](missing.md#real-heading)", "missing.md#real-heading"),
            ("[x](other.md#nope)", "other.md#nope"),
            ("[x](other.md#fenced-heading)", "other.md#fenced-heading"),
            ("[x](#nope)", "#nope"),
            ("[x](#overview)", "#overview"),
        ],
    )
    def test_a_broken_link_is_reported_with_its_line(self, tmp_path: Path, markup: str, target: str) -> None:
        text = self._added(markup)
        line = self._line_of(text, markup)
        assert self._check(tmp_path, text).gaps() == [f"Broken link at line {line}: {target}."]

    @pytest.mark.parametrize(
        "markup",
        [
            "[x](other.md)",
            "[x](other.md#other-page)",
            "[x](other.md#real-heading)",
            "[x](other.md#a-deeper-one-with-code--snake_case)",
            "[x](other.md#by-id)",
            "[x](other.md#by-name)",
            "[x](assets/logo.svg#layer)",
            "[x](http://example.invalid/nowhere.md#nope)",
            "[x](https://example.invalid/nowhere.md)",
            "[x](mailto:someone@example.invalid)",
            "```text\n[x](missing.md)\n```",
        ],
    )
    def test_a_sound_or_ignored_link_is_not_reported(self, tmp_path: Path, markup: str) -> None:
        assert self._check(tmp_path, self._added(markup)).gaps() == []

    def test_broken_links_come_in_line_order_then_target_order(self, tmp_path: Path) -> None:
        text = self._added("[b](b.md) [a](a.md)\n\n[c](c.md)")
        first = self._line_of(text, "b.md")
        assert self._check(tmp_path, text).gaps() == [
            f"Broken link at line {first}: b.md.",
            f"Broken link at line {first}: a.md.",
            f"Broken link at line {first + 2}: c.md.",
        ]

    def test_a_broken_mermaid_block_is_reported_with_the_line_of_its_fence(self, tmp_path: Path) -> None:
        text = self._replaced(self.CLEAN, "flowchart LR", "flowgraph TD")
        line = self._line_of(text, "```mermaid")
        assert self._check(tmp_path, text).gaps() == [
            f"Mermaid block at line {line}: unknown diagram type 'flowgraph'."
        ]

    def test_every_mermaid_block_of_the_file_is_checked(self, tmp_path: Path) -> None:
        text = self._added("```mermaid\nflowgraph TD\n```")
        line = self._line_of(text, "```mermaid")
        assert self._check(tmp_path, text).gaps() == [
            f"Mermaid block at line {line}: unknown diagram type 'flowgraph'."
        ]

    def test_the_gaps_of_every_kind_come_in_order(self, tmp_path: Path) -> None:
        text = self._added("[x](missing.md)\n\n```mermaid\nflowgraph TD\n```")
        text = self._without(text, self.BADGE, "- [Security](#-security)", "## 🔐 Security")
        text = self._replaced(text, "```mermaid\nflowchart LR", "```text\nflowchart LR")
        text = self._swapped(text, "## 📍 Roadmap", "## 🔧 How it is built")
        text = self._swapped(text, "### 📦 Install", "### 🎬 First run")
        text = self._without(text, "### 📋 Prerequisites")
        text = self._replaced(text, "## 📁 Project structure", "## 🎈 Extra\n\n## 📁 Project structure")
        text = self._replaced(text, "[Back to the top](#-overview)\n\n</div>\n", "[Back to the top](#-overview)\n")
        link = self._line_of(text, "missing.md")
        fence = self._line_of(text, "```mermaid")
        assert self._check(tmp_path, text).gaps() == [
            "Header: no badge.",
            "Missing section: Security.",
            "Unexpected section: Extra.",
            "Section out of order: Roadmap.",
            "Missing Quick start step: Prerequisites.",
            "Quick start step out of order: Install.",
            "Architecture: no Mermaid diagram.",
            "Footer: no centred block closing the file.",
            f"Broken link at line {link}: missing.md.",
            f"Mermaid block at line {fence}: unknown diagram type 'flowgraph'.",
        ]

    def test_sections_are_named_without_emoji_in_file_order(self, tmp_path: Path) -> None:
        text = self._swapped(self.CLEAN, "## 📍 Roadmap", "## 🔧 How it is built")
        text = self._replaced(text, self.ANCHOR, f"{self.ANCHOR}\n\n```text\n## Not a section\n```")
        assert self._check(tmp_path, text).sections() == [
            "Table of contents",
            "Overview",
            "Key features",
            "Architecture",
            "Quick start",
            "How it is built",
            "Roadmap",
            "Project structure",
            "Testing and quality",
            "Documentation",
            "Contributing",
            "Security",
            "Licence",
        ]

    def test_there_is_one_block_per_mermaid_fence_with_its_line(self, tmp_path: Path) -> None:
        text = self._added("```mermaid\npie\n```\n\n```text\nnot a diagram\n```")
        first = self._line_of(text, "```mermaid")
        second = self._line_of(text, "flowchart LR") - 1
        blocks = self._check(tmp_path, text).blocks()
        assert [(block.line, block.lines) for block in blocks] == [
            (first, ["pie"]),
            (second, ["flowchart LR", "    A[Engine] --> B[Packs]"]),
        ]
