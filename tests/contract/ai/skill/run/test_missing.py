from __future__ import annotations

# Standard library imports
from typing import Callable, ClassVar

# Third-party imports
import pytest

# First-party imports
from tests.contract.ai.skill.run import test_run
from tests.contract.ai.skill.run.line import SkillLine


class TestMissing:
    PARAGRAPH: ClassVar[str] = (
        "Before anything else, check that `hscaffold` is on the path (`command -v hscaffold`, or "
        "`Get-Command hscaffold` in PowerShell). If it is not, say so in the chat and run nothing: name the "
        "`hscaffold-setup` skill of the Harness-Scaffold plugin, which installs it, and the other install channels, "
        "the binaries of each GitHub release, the Homebrew tap, winget, Scoop, PyPI and the install scripts."
    )
    RUN_PREFIX: ClassVar[str] = "Run this command"

    @pytest.mark.parametrize("name", test_run.TestRun.COMMANDS)
    def test_the_skill_says_what_to_do_without_hscaffold_before_it_says_to_run_it(
        self, name: str, rendered_skill: Callable[[str], str]
    ) -> None:
        lines = rendered_skill(name).splitlines()

        assert lines.count(self.PARAGRAPH) == 1
        position = lines.index(self.PARAGRAPH)
        runs = [index for index, line in enumerate(lines) if line.startswith(self.RUN_PREFIX)]
        assert runs == [position + 2]

    @pytest.mark.parametrize("name", test_run.TestRun.COMMANDS)
    def test_the_paragraph_stands_alone_right_after_the_front_matter(
        self, name: str, rendered_skill: Callable[[str], str]
    ) -> None:
        lines = rendered_skill(name).splitlines()
        closing = lines.index("---", 1)

        assert lines[closing + 1 : closing + 4] == ["", self.PARAGRAPH, ""]

    @pytest.mark.parametrize("name", test_run.TestRun.WITH_ARGUMENTS)
    def test_the_paragraph_lies_outside_the_shell_block_and_leaves_its_command_line(
        self, name: str, rendered_skill: Callable[[str], str]
    ) -> None:
        text = rendered_skill(name)

        assert self.PARAGRAPH in SkillLine.BLOCK_PATTERN.sub("", text).splitlines()
        assert SkillLine(text).arguments("P2") == ["hscaffold", *test_run.TestRun.COMMANDS[name], "P2"]

    @pytest.mark.parametrize("name", test_run.TestRun.COMMANDS)
    def test_the_skill_still_reports_the_command_beside_the_paragraph(
        self, name: str, rendered_skill: Callable[[str], str]
    ) -> None:
        lines = rendered_skill(name).splitlines()

        assert self.PARAGRAPH in lines
        assert test_run.TestRun.REPORT in lines
