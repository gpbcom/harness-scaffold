from __future__ import annotations

# Standard library imports
import re
import shlex
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from tests.layout.documentation.manual.transcript.command import TranscriptCommand


class ManualTranscript:
    """The code blocks of one manual page that show commands: its transcripts and its shell blocks.

    Attributes:
        LANGUAGE (str): The info string of a transcript block.
        SHELLS (Tuple[str, ...]): The info strings of the blocks a reader copies, never run by the tests.
        PROMPT (str): What a command line starts with.
        PROGRAM (str): The only program a transcript runs, and a shell block never does.
        FOLDER (Path): The folder of the manual.
        FENCE (re.Pattern[str]): A fence line: its indentation, its marks and its info string.
    """

    LANGUAGE: ClassVar[str] = "console"
    SHELLS: ClassVar[Tuple[str, ...]] = ("shell", "powershell")
    PROMPT: ClassVar[str] = "$ "
    PROGRAM: ClassVar[str] = "hscaffold"
    FOLDER: ClassVar[Path] = Path(__file__).resolve().parents[5] / "docs" / "manual"
    FENCE: ClassVar[re.Pattern[str]] = re.compile(r"^([ \t]*)(`{3,}|~{3,})(.*)$")

    def __init__(self, path: Path) -> None:
        self.path = path
        self.name = path.name
        self.lines = path.read_text(encoding="utf-8").splitlines()

    ############################
    # Internal Helpers Methods #
    ############################

    def _blocks(self, languages: Tuple[str, ...]) -> List[Tuple[int, List[Tuple[int, str]]]]:
        """Return each block of those languages: its fence's line, and its numbered lines without the fence's indent."""
        blocks: List[Tuple[int, List[Tuple[int, str]]]] = []
        fence: Optional[str] = None
        indent = 0
        content: Optional[List[Tuple[int, str]]] = None
        for number, line in enumerate(self.lines, start=1):
            found = self.FENCE.match(line)
            if fence is None:
                if found:
                    indent, fence = len(found.group(1)), found.group(2)
                    content = [] if found.group(3).strip() in languages else None
                    if content is not None:
                        blocks.append((number, content))
            elif found and found.group(2).startswith(fence) and not found.group(3).strip():
                fence = None
            elif content is not None:
                content.append((number, line[min(indent, len(line) - len(line.lstrip())) :]))
        return blocks

    def _runs_the_program(self, line: str) -> bool:
        return line[len(self.PROMPT) :].split()[:1] == [self.PROGRAM]

    ############################
    # Publicly Exposed Methods #
    ############################

    def commands(self) -> List[TranscriptCommand]:
        """Return every ``hscaffold`` command of the page's console blocks, in page order."""
        commands: List[TranscriptCommand] = []
        for _, content in self._blocks((self.LANGUAGE,)):
            starts = [index for index, (_, line) in enumerate(content) if line.startswith(self.PROMPT)]
            for start, end in zip(starts, [*starts[1:], len(content)], strict=True):
                number, line = content[start]
                if not self._runs_the_program(line):
                    continue
                text = line[len(self.PROMPT) :].strip()
                expected = "\n".join(output for _, output in content[start + 1 : end])
                commands.append(TranscriptCommand(self.name, number, text, shlex.split(text)[1:], expected))
        return commands

    def foreign(self) -> List[str]:
        """Return the lines of the console blocks that are no ``hscaffold`` transcript."""
        found: List[str] = []
        for fence, content in self._blocks((self.LANGUAGE,)):
            first = next(((number, line) for number, line in content if line.strip()), (fence, self.lines[fence - 1]))
            if not first[1].startswith(self.PROMPT):
                found.append(f"{self.name}:{first[0]}: {first[1]}")
            found.extend(
                f"{self.name}:{number}: {line}"
                for number, line in content
                if line.startswith(self.PROMPT) and not self._runs_the_program(line)
            )
        return found

    def shell_commands(self) -> List[str]:
        """Return the lines of the shell blocks that start with the ``hscaffold`` program, as ``page:line: text``.

        Notes:
            - A command of the program is written as a ``console`` transcript, which the tests run, or as inline code
              in the prose, never in a shell block.
        """
        return [
            f"{self.name}:{number}: {line.strip()}"
            for _, content in self._blocks(self.SHELLS)
            for number, line in content
            if line.split()[:1] == [self.PROGRAM]
        ]

    @staticmethod
    def pages() -> List[Path]:
        """Return every page of the manual but its ``README.md``, sorted by name."""
        return sorted(
            (path for path in ManualTranscript.FOLDER.glob("*.md") if path.name != "README.md"),
            key=lambda path: path.name,
        )
