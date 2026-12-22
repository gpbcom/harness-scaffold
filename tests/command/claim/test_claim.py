from __future__ import annotations

import ast
import inspect
import re
import textwrap
from typing import List

import pytest
import typer
from typer.testing import CliRunner, Result

from hscaffold.command.claim import ClaimCommand
from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from tests.command.claim.conftest import ENVIRONMENT, TOOL_ID
from tests.command.claim.stand_in_tool import StandInTool


class TestClaimCommand:
    def _nothing(self) -> None:
        return None

    def _invoke(self, lookup: AdapterLookup, arguments: List[str]) -> Result:
        app = typer.Typer(add_completion=False)
        app.callback()(self._nothing)
        ClaimCommand(lookup=lookup).register(app)
        return CliRunner().invoke(app, ["claim", *arguments], prog_name="hscaffold", env=ENVIRONMENT)

    def test_the_command_is_a_lifecycle_command_named_claim(self) -> None:
        command = ClaimCommand()
        assert isinstance(command, LifecycleCommand)
        assert ClaimCommand.NAME == "claim"
        assert command.callback() == command.take

    def test_the_command_is_registered_in_the_application(self) -> None:
        result = CliRunner().invoke(
            HscaffoldCommand().application(), ["--help"], prog_name="hscaffold", env=ENVIRONMENT
        )
        assert result.exit_code == 0
        assert ClaimCommand.NAME in result.output

    def test_the_help_lists_take_handover_release_and_idle(self) -> None:
        result = CliRunner().invoke(
            HscaffoldCommand().application(), ["claim", "--help"], prog_name="hscaffold", env=ENVIRONMENT
        )
        assert result.exit_code == 0
        for name in ("take", "handover", "release", "idle"):
            assert name in result.output

    def test_take_claims_the_ticket_for_the_person(self, lookup: AdapterLookup, tool: StandInTool) -> None:
        result = self._invoke(lookup, ["take", "T9.99"])
        assert result.exit_code == 0
        assert "ana" in result.output.lower()
        holder = tool.holder_of(TOOL_ID)
        assert holder is not None
        assert holder.handle == "ana"

    def test_a_ticket_held_by_another_person_is_refused_with_its_holder(
        self, lookup: AdapterLookup, tool: StandInTool
    ) -> None:
        tool.add_item(TOOL_ID, "T9.99", tool.accounts["ben"])
        result = self._invoke(lookup, ["take", "T9.99"])
        assert result.exit_code != 0
        assert "ben" in result.output.lower()
        assert re.match(r"(\[\w+\]\s+)?refused", result.output.strip().lower())
        holder = tool.holder_of(TOOL_ID)
        assert holder is not None
        assert holder.handle == "ben"

    def test_handover_gives_the_ticket_to_the_other_person(self, lookup: AdapterLookup, tool: StandInTool) -> None:
        tool.add_item(TOOL_ID, "T9.99", tool.accounts["ana"])
        result = self._invoke(lookup, ["handover", "T9.99", "--to", "ben"])
        assert result.exit_code == 0
        holder = tool.holder_of(TOOL_ID)
        assert holder is not None
        assert holder.handle == "ben"

    def test_release_frees_the_ticket(self, lookup: AdapterLookup, tool: StandInTool) -> None:
        tool.add_item(TOOL_ID, "T9.99", tool.accounts["ana"])
        result = self._invoke(lookup, ["release", "T9.99"])
        assert result.exit_code == 0
        assert tool.holder_of(TOOL_ID) is None

    def test_idle_succeeds_when_no_claim_is_idle(self, lookup: AdapterLookup) -> None:
        assert self._invoke(lookup, ["idle"]).exit_code == 0

    @pytest.mark.parametrize("method", ["take", "handover", "release", "idle", "register", "callback"])
    def test_the_command_class_holds_no_logic(self, method: str) -> None:
        source = textwrap.dedent(inspect.getsource(getattr(ClaimCommand, method)))
        forbidden = (ast.If, ast.For, ast.While, ast.Try, ast.With, ast.ListComp, ast.DictComp, ast.SetComp)
        assert not [node for node in ast.walk(ast.parse(source)) if isinstance(node, forbidden)]

    @pytest.mark.parametrize("method", ["take", "handover", "release", "idle"])
    def test_each_method_calls_the_module_once_then_leaves(self, method: str) -> None:
        source = textwrap.dedent(inspect.getsource(getattr(ClaimCommand, method)))
        calls = [node for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Call)]
        leaves = [call for call in calls if getattr(call.func, "attr", "") == "_leave"]
        assert len(leaves) == 1
