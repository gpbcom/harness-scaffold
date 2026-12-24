from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.module.adoption.inference.exception import SEInferenceFolderChangedError
from hscaffold.module.adoption.inference.inference.inference import ConventionInference
from tests.module.adoption.inference.fake.tool import StandInTool
from tests.module.adoption.inference.inference.helpers import (
    a_convention,
    a_snapshot,
    an_extracted_rule,
    an_inference,
    inferred,
)


class TestRefusal:
    def test_a_run_that_fails_after_its_write_is_refused_gives_no_inferred_rule(
        self, inference: ConventionInference, tool: StandInTool, project: Path
    ) -> None:
        tool.plan(tool.answer({"status": "failed", "conventions": [a_convention()]}))
        rule = an_extracted_rule()
        before = a_snapshot(project)

        rules = inferred(inference, [rule])

        assert rules == [rule]
        assert a_snapshot(project) == before
        assert inference.skip_reason

    @pytest.mark.parametrize("status", ["done", "failed"])
    def test_a_written_file_stops_the_run_and_is_named_and_kept(
        self, inference: ConventionInference, tool: StandInTool, project: Path, status: str
    ) -> None:
        result: Dict[str, JsonValue] = {"status": status, "conventions": [a_convention()]}
        tool.plan(tool.answer(result, write="src/app/added.py"))

        with pytest.raises(SEInferenceFolderChangedError) as raised:
            inferred(inference, [an_extracted_rule()])

        assert raised.value.changed == ["src/app/added.py"]
        assert (project / "src" / "app" / "added.py").is_file()

    def test_a_written_file_stops_the_run_even_when_the_answer_is_unreadable(
        self, inference: ConventionInference, tool: StandInTool
    ) -> None:
        tool.plan(tool.raw("not json", write="src/app/added.py"))

        with pytest.raises(SEInferenceFolderChangedError) as raised:
            inferred(inference)

        assert raised.value.changed == ["src/app/added.py"]

    def test_the_agent_gets_only_the_read_and_search_tools(
        self, inference: ConventionInference, tool: StandInTool
    ) -> None:
        tool.plan(tool.answer({"conventions": [a_convention()]}))

        inferred(inference)

        calls = tool.calls()
        assert len(calls) == 1
        allowed = calls[0][calls[0].index("--allowedTools") + 1]
        assert sorted(allowed.split(",")) == ["Glob", "Grep", "Read"]
        assert not [argument for argument in calls[0] if any(name in argument for name in ("Edit", "Write", "Bash"))]

    def test_a_missing_executable_skips_the_step_and_keeps_the_rules(
        self, project: Path, tool: StandInTool, tmp_path: Path
    ) -> None:
        inference = an_inference(project, tmp_path / "missing" / "claude")
        rule = an_extracted_rule()

        rules = inferred(inference, [rule])

        assert rules == [rule]
        assert inference.skip_reason is not None
        assert "Claude Code" in inference.skip_reason
        assert inference.incomplete is False
        assert tool.calls() == []
