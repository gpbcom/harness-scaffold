from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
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
    def test_a_run_that_is_not_done_is_skipped_and_gives_no_inferred_rule(
        self, inference: ConventionInference, tool: StandInTool, project: Path
    ) -> None:
        tool.plan(tool.answer({"status": "failed", "conventions": [a_convention()]}))
        rule = an_extracted_rule()
        before = a_snapshot(project)

        rules = inferred(inference, [rule])

        assert rules == [rule]
        assert a_snapshot(project) == before
        assert inference.skip_reason == "The run of Claude Code failed, so its output was discarded."
        assert inference.incomplete is False
        assert len(tool.calls()) == 2

    @pytest.mark.parametrize("status", ["done", "failed"])
    def test_a_written_file_stops_the_run_and_is_named_and_kept(
        self, inference: ConventionInference, tool: StandInTool, project: Path, status: str
    ) -> None:
        result: Dict[str, JsonValue] = {"status": status, "conventions": [a_convention()]}
        tool.plan(tool.answer(result, write="src/app/added.py"))

        with pytest.raises(SEAgentWriteRefused) as raised:
            inferred(inference, [an_extracted_rule()])

        assert raised.value.paths == ["src/app/added.py"]
        assert (project / "src" / "app" / "added.py").is_file()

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
        inference = an_inference(project, tmp_path / "missing" / "claude", tmp_path / "state")
        rule = an_extracted_rule()

        rules = inferred(inference, [rule])

        assert rules == [rule]
        assert inference.skip_reason == "Claude Code is not available. Install Claude Code and sign in."
        assert inference.incomplete is False
        assert tool.calls() == []

    def test_a_run_that_times_out_skips_the_step_as_incomplete(
        self, inference: ConventionInference, tool: StandInTool, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(AgentRunRequestBuilder, "timeout_for", lambda builder, kind: 2)
        tool.plan(tool.raw("too late", wait_s=60))
        rule = an_extracted_rule()

        rules = inferred(inference, [rule])

        assert rules == [rule]
        assert inference.skip_reason == "The run of Claude Code timed out."
        assert inference.incomplete is True

    def test_neither_the_prompt_nor_the_answer_is_logged(
        self, inference: ConventionInference, tool: StandInTool, caplog: pytest.LogCaptureFixture
    ) -> None:
        tool.plan(tool.answer({"conventions": [a_convention(statement="ANSWER-MARKER-6612")]}))

        with caplog.at_level(logging.DEBUG):
            rules = inferred(inference, [an_extracted_rule(statement="PROMPT-MARKER-4821")])

        assert len(rules) == 2
        assert "PROMPT-MARKER" not in caplog.text
        assert "ANSWER-MARKER" not in caplog.text
