from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.module.adoption.inference.exception import SEInferenceToolRefusedError
from hscaffold.module.adoption.inference.request.request import InferenceRequest


class TestInferenceRequest:
    def a_request(self, root: Path, tools: List[AgentTool]) -> AgentRequest:
        return AgentRequest(
            task_id="adoption-inference",
            tier=AgentTier.MID,
            prompt="Describe the conventions.",
            tools=tools,
            worktree=root.as_posix(),
            timeout_s=60,
        )

    def test_a_built_request_has_only_the_read_and_search_tools(self, tmp_path: Path) -> None:
        request = InferenceRequest().build(tmp_path, "Describe the conventions.", 60)
        assert request.tools == [AgentTool.READ, AgentTool.SEARCH]

    def test_a_built_request_holds_the_task_the_tier_and_the_folder(self, tmp_path: Path) -> None:
        request = InferenceRequest().build(tmp_path, "Describe the conventions.", 60)
        assert request.task_id == "adoption-inference"
        assert request.tier == AgentTier.MID
        assert request.prompt == "Describe the conventions."
        assert request.worktree == tmp_path.as_posix()
        assert request.timeout_s == 60

    @pytest.mark.parametrize("tools", [[AgentTool.READ], [AgentTool.SEARCH], [AgentTool.READ, AgentTool.SEARCH]])
    def test_a_read_only_request_is_accepted(self, tmp_path: Path, tools: List[AgentTool]) -> None:
        InferenceRequest().check(self.a_request(tmp_path, tools))

    @pytest.mark.parametrize("tool", [AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL])
    def test_a_request_with_a_writing_or_shell_tool_is_refused(
        self, tmp_path: Path, tool: AgentTool, caplog: pytest.LogCaptureFixture
    ) -> None:
        request = self.a_request(tmp_path, [AgentTool.READ, tool])
        with pytest.raises(SEInferenceToolRefusedError):
            InferenceRequest().check(request)
        assert any(record.levelno == logging.ERROR for record in caplog.records)
