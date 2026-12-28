from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from tests.layout.documentation.manual.transcript.command import TranscriptCommand
from tests.layout.documentation.manual.transcript.transcript import ManualTranscript


class TestManualTranscript:
    def _page(self, folder: Path, text: str) -> ManualTranscript:
        path = folder / "f05-tickets.md"
        path.write_text(text, encoding="utf-8", newline="\n")
        return ManualTranscript(path)

    def test_commands_and_their_outputs_come_in_page_order(self, tmp_path: Path) -> None:
        page = self._page(
            tmp_path,
            "# Page\n\n```console\n$ hscaffold --version\n0.1.0\n$ hscaffold init\nfirst\n\nsecond\n```\n\n"
            "Text.\n\n```console\n$ hscaffold doctor\nfine\n```\n",
        )
        assert page.commands() == [
            TranscriptCommand("f05-tickets.md", 4, "hscaffold --version", ["--version"], "0.1.0"),
            TranscriptCommand("f05-tickets.md", 6, "hscaffold init", ["init"], "first\n\nsecond"),
            TranscriptCommand("f05-tickets.md", 15, "hscaffold doctor", ["doctor"], "fine"),
        ]

    def test_a_command_without_output_expects_nothing(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "```console\n$ hscaffold init\n$ hscaffold doctor\n```\n")
        assert [command.expected for command in page.commands()] == ["", ""]

    def test_a_command_is_split_as_a_posix_shell_splits_it(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "```console\n$ hscaffold ticket new \"A long title\" --area 'src dir'\n```\n")
        assert page.commands()[0].arguments == ["ticket", "new", "A long title", "--area", "src dir"]

    def test_an_indented_block_loses_the_indentation_of_its_fence(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "- item\n\n  ```console\n  $ hscaffold init\n    indented\n  ```\n")
        assert [(command.line, command.expected) for command in page.commands()] == [(4, "  indented")]

    def test_a_shell_block_is_ignored(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "```shell\n$ hscaffold init\ngit status\n```\n")
        assert page.commands() == []
        assert page.foreign() == []

    def test_a_console_fence_inside_another_block_is_ignored(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "````markdown\n```console\n$ git status\n```\n````\n")
        assert page.commands() == []
        assert page.foreign() == []

    def test_another_program_in_a_console_block_is_reported(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "```console\n$ hscaffold init\ndone\n$ git status\nclean\n```\n")
        assert page.foreign() == ["f05-tickets.md:4: $ git status"]
        assert [command.expected for command in page.commands()] == ["done"]

    def test_a_console_block_that_opens_without_a_prompt_is_reported(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "```console\n\nhscaffold init\n$ hscaffold doctor\n```\n")
        assert page.foreign() == ["f05-tickets.md:3: hscaffold init"]

    def test_an_hscaffold_line_in_a_shell_block_is_reported(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "Text.\n\n```shell\nhscaffold ticket run T2.04\n```\n")
        assert page.shell_commands() == ["f05-tickets.md:4: hscaffold ticket run T2.04"]

    def test_an_hscaffold_line_in_a_powershell_block_is_reported(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "```powershell\n  hscaffold init\n```\n")
        assert page.shell_commands() == ["f05-tickets.md:2: hscaffold init"]

    def test_an_install_command_naming_hscaffold_passes(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "```shell\nbrew install gpbcom/tap/hscaffold\n```\n")
        assert page.shell_commands() == []

    def test_a_console_block_is_no_shell_block(self, tmp_path: Path) -> None:
        page = self._page(tmp_path, "```console\n$ hscaffold init\n```\n")
        assert page.shell_commands() == []

    def test_the_pages_of_the_manual_have_no_hscaffold_shell_line(self) -> None:
        pages = ManualTranscript.pages()
        assert [line for path in pages for line in ManualTranscript(path).shell_commands()] == []

    def test_the_pages_of_the_manual_are_sorted_and_leave_the_readme_out(self) -> None:
        names = [path.name for path in ManualTranscript.pages()]
        assert names == sorted(names)
        assert "index.md" in names
        assert "README.md" not in names
