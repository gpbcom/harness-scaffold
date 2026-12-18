from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.module.rule.check.check import RuleCheck
from hscaffold.module.rule.draft.addition import RuleAddition
from hscaffold.module.rule.exception import SERuleEnforcerPathMissingError, SERuleError
from tests.module.rule.draft.addition.helpers import (
    BROKEN_PATH,
    CLEAN_PATH,
    TOOL,
    add,
    draft_file,
    flat,
    items,
    pattern_enforcer,
    project,
    snapshot,
    tool_line,
)


class TestRuleAdditionProof:
    def test_a_broken_example_that_passes_saves_nothing(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        draft = draft_file(tmp_path, broken={"name": "bad.py", "text": "value = 'fine'\n"})
        code, output = add(root, draft, assume_yes=True)
        assert code == ExitCode.FAILURE
        assert snapshot(root) == before
        assert FindingKind.BROKEN_EXAMPLE_PASSES.words in flat(output)
        assert BROKEN_PATH in output
        assert RuleAddition.NOT_PROVED in flat(output)

    def test_a_clean_example_that_is_flagged_saves_nothing(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        draft = draft_file(tmp_path, clean={"name": "good.py", "text": "value = 'forbidden'\n"})
        code, output = add(root, draft, assume_yes=True)
        assert code == ExitCode.FAILURE
        assert snapshot(root) == before
        assert FindingKind.CLEAN_EXAMPLE_FLAGGED.words in flat(output)
        assert CLEAN_PATH in output
        assert RuleAddition.NOT_PROVED in flat(output)

    def test_a_command_that_cannot_start_saves_nothing(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        enforcer: Dict[str, JsonValue] = {
            "kind": "command",
            "what": "Runs a tool that does not exist.",
            "command": {"line": "hscaffold-no-such-tool {file}"},
        }
        draft = draft_file(tmp_path, enforcers=items(enforcer))
        try:
            code, output = add(root, draft, assume_yes=True)
        except SERuleError:
            code, output = ExitCode.FAILURE, BROKEN_PATH
        assert code == ExitCode.FAILURE
        assert snapshot(root) == before
        assert BROKEN_PATH in output

    @pytest.mark.parametrize("kinds", [["agent"], ["review"], ["agent", "review"]])
    def test_a_draft_that_is_only_a_reading_saves_nothing(self, tmp_path: Path, kinds: List[str]) -> None:
        root = project(tmp_path, {"agents/reviewer.md": "Read it.\n", "docs/review.md": "Review it.\n"})
        before = snapshot(root)
        paths = {"agent": "agents/reviewer.md", "review": "docs/review.md"}
        entries: List[JsonValue] = [{"kind": kind, "path": paths[kind], "what": "Someone reads it."} for kind in kinds]
        enforcers = items(*entries)
        code, output = add(root, draft_file(tmp_path, enforcers=enforcers), assume_yes=True)
        assert code == ExitCode.FAILURE
        assert snapshot(root) == before
        assert FindingKind.READING_ONLY.words in flat(output)
        assert RuleAddition.NOT_PROVED in flat(output)

    def test_an_enforcer_whose_path_does_not_exist_is_refused(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = snapshot(root)
        enforcer: Dict[str, JsonValue] = {
            "kind": "test",
            "path": "tests/test_missing.py",
            "what": "Runs a test that is not there.",
            "command": {"line": "pytest tests/test_missing.py"},
        }
        draft = draft_file(tmp_path, enforcers=items(enforcer))
        with pytest.raises(SERuleEnforcerPathMissingError):
            add(root, draft, assume_yes=True)
        assert snapshot(root) == before

    def test_a_command_that_is_a_script_of_the_project_proves_itself(self, tmp_path: Path) -> None:
        root = project(tmp_path, {"tools/tool.py": TOOL})
        enforcer: Dict[str, JsonValue] = {
            "kind": "command",
            "what": "Runs the project's tool.",
            "command": {"line": tool_line()},
        }
        code, output = add(root, draft_file(tmp_path, enforcers=items(enforcer)), assume_yes=True)
        assert code == ExitCode.SUCCESS, output
        assert run(RuleCheck(root).check()) == ExitCode.SUCCESS

    def test_a_pattern_that_proves_itself_passes_the_proof(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        draft = draft_file(tmp_path, enforcers=items(pattern_enforcer()))
        code, output = add(root, draft, assume_yes=True)
        assert code == ExitCode.SUCCESS, output
        assert RuleAddition.NOT_PROVED not in flat(output)
