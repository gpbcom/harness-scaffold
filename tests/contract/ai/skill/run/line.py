from __future__ import annotations

# Standard library imports
import re
import shlex
from typing import ClassVar, List, Pattern


class SkillLine:
    """The shell line of a rendered skill, with the person's arguments in place of its placeholder.

    Attributes:
        PLACEHOLDER (ClassVar[str]): What the person's arguments replace.
        BLOCK_PATTERN (ClassVar[Pattern[str]]): A fenced ``shell`` block, its content as the first group.
        text (str): The rendered skill.
    """

    PLACEHOLDER: ClassVar[str] = "<arguments>"
    BLOCK_PATTERN: ClassVar[Pattern[str]] = re.compile(r"^```shell\n(.*?)^```$", re.MULTILINE | re.DOTALL)

    def __init__(self, text: str) -> None:
        self.text = text

    def shell_lines(self) -> List[str]:
        return [line for block in self.BLOCK_PATTERN.findall(self.text) for line in block.splitlines()]

    def arguments(self, given: str) -> List[str]:
        blocks = self.BLOCK_PATTERN.findall(self.text)
        assert len(blocks) == 1, f"the skill holds {len(blocks)} shell blocks, not one"
        lines = self.shell_lines()
        assert len(lines) == 1, f"the block holds more or less than one line: {lines}"
        assert lines[0].startswith("hscaffold "), f"the line does not run hscaffold: {lines[0]}"
        found: List[str] = []
        for token in lines[0].split():
            found.extend(shlex.split(given) if token == self.PLACEHOLDER else [token])
        return found
