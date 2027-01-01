from __future__ import annotations

import sys
from typing import ClassVar, List, Optional, Sequence

from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.description.style.style import ExtensionCommentStyle
from hscaffold.model.extension.pack.toolchain.command.command import ToolchainCommand
from tests.contract.language.pack.fake.pack import FakeLanguagePack


class StandInPack(FakeLanguagePack):
    """A Python pack whose tools are small scripts: its lint fails on the words ``planted error``.

    Its commands run ``sys.executable -c <code>``. ``lint_program`` replaces the lint's program by another, such as
    one that is not installed.
    """

    LINT_CODE: ClassVar[str] = "\n".join(
        [
            "import pathlib",
            "failed = False",
            "for path in sorted(pathlib.Path('.').rglob('*.py')):",
            "    if any(part.startswith('.') for part in path.parts):",
            "        continue",
            "    lines = path.read_text(encoding='utf-8').splitlines()",
            "    for number, line in enumerate(lines, start=1):",
            "        if 'planted error' in line:",
            "            print(f'{path.as_posix()}:{number}:1: X001 planted error')",
            "            failed = True",
            "            break",
            "raise SystemExit(1 if failed else 0)",
        ]
    )
    QUIET_CODE: ClassVar[str] = "raise SystemExit(0)"

    def __init__(self, lint_program: Optional[str] = None) -> None:
        super().__init__()
        self.lint_program = lint_program

    def describe(self) -> PackDescription:
        """Describe the pack as ``python``, owner of the ``.py`` files."""
        base = super().describe()
        return PackDescription(
            id="python",
            name="Python",
            extensions=[".py"],
            interface_version=base.interface_version,
            comment_styles=[
                ExtensionCommentStyle(extension=".py", style=entry.style)
                for entry in base.comment_styles
                if entry.extension == ".fake"
            ],
        )

    def commands(self, toolchain: str) -> List[ToolchainCommand]:
        """Give the five commands, each a script run by the interpreter of the tests."""
        commands: List[ToolchainCommand] = []
        for name in self.COMMAND_NAMES:
            if name == "lint" and self.lint_program:
                commands.append(ToolchainCommand(name=name, arguments=[self.lint_program, "--check"]))
                continue
            code = self.LINT_CODE if name == "lint" else self.QUIET_CODE
            commands.append(ToolchainCommand(name=name, arguments=[sys.executable, "-c", code]))
        return commands

    def checks(self, changed_paths: Sequence[str]) -> List[ToolchainCommand]:
        """Give the lint, the type check and the tests when a ``.py`` file changed."""
        if not any(path.endswith(".py") for path in changed_paths):
            return []
        return [command for command in self.commands("default") if command.name in ("lint", "typecheck", "test")]
