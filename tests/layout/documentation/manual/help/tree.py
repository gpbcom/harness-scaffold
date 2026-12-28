from __future__ import annotations

# Standard library imports
from typing import List, Union, cast

# Third-party imports
import typer
from typer.core import TyperCommand, TyperGroup, TyperOption
from typer.main import get_command

# First-party imports
from tests.layout.documentation.manual.help.entry import HelpEntry


class CommandTree:
    """List every visible command and group of a Typer application, as its help shows them.

    Notes:
        - Typer's own classes are walked, not Click's: the pinned Typer vendors its copy of Click, so its objects
          are no instance of ``click.Group`` or ``click.Option``.
        - Typer types those commands as its private Click ``Command``: they are cast to Typer's two public classes.
    """

    def __init__(self, application: typer.Typer, name: str) -> None:
        self.application = application
        self.name = name

    def _options(self, command: Union[TyperCommand, TyperGroup]) -> List[str]:
        names = {
            name
            for parameter in command.params
            if isinstance(parameter, TyperOption) and not parameter.hidden
            for name in [*parameter.opts, *parameter.secondary_opts]
            if name.startswith("--") and name != "--help"
        }
        return sorted(names)

    def _walk(self, command: Union[TyperCommand, TyperGroup], path: str) -> List[HelpEntry]:
        entries = [HelpEntry(path, self._options(command))]
        if isinstance(command, TyperGroup):
            for name, child in command.commands.items():
                if not child.hidden:
                    typed = cast(Union[TyperCommand, TyperGroup], child)
                    entries.extend(self._walk(typed, f"{path} {name}"))
        return entries

    def entries(self) -> List[HelpEntry]:
        root = cast(Union[TyperCommand, TyperGroup], get_command(self.application))
        return sorted(self._walk(root, self.name), key=lambda entry: entry.path)
