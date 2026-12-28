from __future__ import annotations

# Standard library imports
from typing import Annotated, Dict, List

# Third-party imports
import typer

# First-party imports
from tests.layout.documentation.manual.help.tree import CommandTree


class TestCommandTree:
    def _application(self) -> typer.Typer:
        application = typer.Typer(add_completion=False)
        specification = typer.Typer()
        screen = typer.Typer()

        def root(version: Annotated[bool, typer.Option("--version")] = False) -> None:
            pass

        def run(
            force: Annotated[bool, typer.Option("--force/--no-force", "-f")] = False,
            target: Annotated[str, typer.Option("--target", "-t")] = ".",
            secret: Annotated[str, typer.Option("--secret", hidden=True)] = "",
        ) -> None:
            pass

        def internal() -> None:
            pass

        def change(dry_run: Annotated[bool, typer.Option("--dry-run")] = False) -> None:
            pass

        def check(name: Annotated[str, typer.Argument()]) -> None:
            pass

        application.callback()(root)
        application.command("run")(run)
        application.command("internal", hidden=True)(internal)
        specification.command("change")(change)
        screen.command("check")(check)
        specification.add_typer(screen, name="gui")
        application.add_typer(specification, name="spec")
        return application

    def _options(self) -> Dict[str, List[str]]:
        return {entry.path: entry.options for entry in CommandTree(self._application(), "tool").entries()}

    def test_every_visible_command_and_group_is_an_entry_sorted_by_path(self) -> None:
        paths = [entry.path for entry in CommandTree(self._application(), "tool").entries()]
        assert paths == ["tool", "tool run", "tool spec", "tool spec change", "tool spec gui", "tool spec gui check"]

    def test_a_hidden_command_is_left_out(self) -> None:
        assert "tool internal" not in self._options()

    def test_the_root_entry_lists_the_options_of_the_root(self) -> None:
        assert self._options()["tool"] == ["--version"]

    def test_long_names_are_sorted_with_both_names_of_a_flag_and_no_hidden_option(self) -> None:
        assert self._options()["tool run"] == ["--force", "--no-force", "--target"]

    def test_a_command_of_a_sub_group_lists_no_argument(self) -> None:
        assert self._options()["tool spec gui check"] == []

    def test_the_help_option_is_never_listed(self) -> None:
        assert all("--help" not in options for options in self._options().values())
