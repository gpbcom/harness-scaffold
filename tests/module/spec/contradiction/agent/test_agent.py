from __future__ import annotations

# Standard library imports
import asyncio
import contextlib
import logging
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentAnswerInvalid, SEAgentUnavailable
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.spec.contradiction.candidate.candidate import ContradictionCandidate
from hscaffold.model.module.spec.contradiction.enums import ContradictionStatus
from hscaffold.model.module.spec.contradiction.statement.statement import ContradictionStatement
from hscaffold.module.spec.contradiction.agent.agent import ContradictionAgent
from hscaffold.module.spec.contradiction.exception import SEContradictionAgentFailed
from tests.engine.orchestrator.run.agent.call.call.conftest import RecordingAiToolAdapter
from tests.module.spec.contradiction.contradiction.helpers import ContradictionProject


class TestContradictionAgent:
    def _candidate(self) -> ContradictionCandidate:
        return ContradictionCandidate(
            first=ContradictionStatement(
                page="docs/specs/first-page.md",
                line=4,
                text="FIRST-TEXT-1187 the limit is 5.",
                ids=["BR-F4-01", "BR-F4-02"],
            ),
            second=ContradictionStatement(
                page="docs/specs/second-page.md",
                line=9,
                text="SECOND-TEXT-2290 the limit is 7.",
                ids=["BR-F4-01", "BR-F4-02"],
            ),
            shared_ids=["BR-F4-01", "BR-F4-02"],
        )

    def _adapter(self, script: str, executable: Optional[str] = None) -> RecordingAiToolAdapter:
        adapter = RecordingAiToolAdapter(executable=executable)
        adapter.script = script
        return adapter

    def _journal(self, project: ContradictionProject) -> CallJournal:
        return CallJournal(project.specs, home=project.root.parent / "journal-home")

    def _agent(self, project: ContradictionProject, adapter: RecordingAiToolAdapter) -> ContradictionAgent:
        config = project.config_with_tool()
        return ContradictionAgent(
            config,
            project.specs,
            routing=AgentRouting(config, adapters={"gemini": adapter}),
            journal=self._journal(project),
        )

    def _review(self, agent: ContradictionAgent) -> ContradictionCandidate:
        return asyncio.run(agent.review(self._candidate(), 3))

    def test_the_brief_holds_both_statements_and_nothing_else_of_the_candidate(self, tmp_path: Path) -> None:
        agent = self._agent(ContradictionProject(tmp_path), self._adapter("print('{}')"))

        brief = agent.brief(self._candidate(), 3)

        assert "FIRST-TEXT-1187 the limit is 5." in brief
        assert "SECOND-TEXT-2290 the limit is 7." in brief
        assert "first-page.md" not in brief
        assert "second-page.md" not in brief
        assert "docs/specs" not in brief
        assert "{first}" not in brief
        assert "{second}" not in brief

    def test_the_brief_asks_for_one_json_object_and_never_to_decide(self, tmp_path: Path) -> None:
        agent = self._agent(ContradictionProject(tmp_path), self._adapter("print('{}')"))

        brief = agent.brief(self._candidate(), 3)

        assert "JSON" in brief
        assert '"contradiction"' in brief
        assert "Never decide which statement holds" in brief

    def test_the_request_is_a_spec_judge_with_no_tool_in_an_empty_throwaway_folder(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        adapter = self._adapter("import os\nassert os.listdir('.') == []\nprint('{\"contradiction\": true}')")
        agent = self._agent(project, adapter)

        self._review(agent)

        (request,) = adapter.requests
        assert request.agent_kind is AgentKind.SPEC_JUDGE
        assert ContradictionAgent.KIND is AgentKind.SPEC_JUDGE
        assert request.tools == []
        assert request.task_id == "contradiction-3"
        assert request.prompt.startswith(agent.brief(self._candidate(), 3))
        worktree = Path(request.worktree).resolve()
        assert worktree != project.specs.resolve()
        assert not worktree.is_relative_to(project.specs.resolve())
        assert not worktree.exists()

    @pytest.mark.parametrize(
        ("answer", "status"),
        [("true", ContradictionStatus.CONFIRMED), ("false", ContradictionStatus.CLEARED)],
    )
    def test_the_answer_gives_the_status_of_a_new_candidate_and_never_which_statement_holds(
        self, tmp_path: Path, answer: str, status: ContradictionStatus
    ) -> None:
        candidate = self._candidate()
        adapter = self._adapter(f"print('{{\"contradiction\": {answer}}}')")
        agent = self._agent(ContradictionProject(tmp_path), adapter)

        reviewed = asyncio.run(agent.review(candidate, 1))

        assert reviewed == candidate.with_status(status)
        assert reviewed.first == candidate.first
        assert reviewed.second == candidate.second
        assert candidate.status == ContradictionStatus.POSSIBLE

    @pytest.mark.parametrize(
        "script",
        [
            'print(\'{"verdict": "maybe"}\')',
            'print(\'{"contradiction": "yes"}\')',
            "print('{\"contradiction\": 1}')",
        ],
        ids=["another-key", "a-word", "a-number"],
    )
    def test_an_answer_outside_the_brief_is_asked_again_and_then_fails(self, tmp_path: Path, script: str) -> None:
        project = ContradictionProject(tmp_path)
        adapter = self._adapter(script)

        with pytest.raises(SEContradictionAgentFailed) as caught:
            self._review(self._agent(project, adapter))

        assert isinstance(caught.value.__cause__, SEAgentAnswerInvalid)
        assert caught.value.cause == caught.value.__cause__.cause
        assert caught.value.action == ContradictionAgent.ACTION
        assert len(adapter.requests) == 2
        (record,) = self._journal(project).read()
        assert record.attempts == 2

    def test_a_missing_executable_fails_with_no_second_attempt(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        adapter = self._adapter("print('{}')", executable=str(tmp_path / "missing-tool"))

        with pytest.raises(SEContradictionAgentFailed) as caught:
            self._review(self._agent(project, adapter))

        assert isinstance(caught.value.__cause__, SEAgentUnavailable)
        assert caught.value.action == ContradictionAgent.ACTION
        (record,) = self._journal(project).read()
        assert record.attempts == 1

    def test_an_agent_that_writes_a_file_is_refused_and_the_project_is_unchanged(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        before = project.snapshot()
        adapter = self._adapter(
            "from pathlib import Path\n"
            "Path('made-up.txt').write_text('x', encoding='utf-8')\n"
            "print('{\"contradiction\": true}')"
        )

        with pytest.raises(SEContradictionAgentFailed) as caught:
            self._review(self._agent(project, adapter))

        assert isinstance(caught.value.__cause__, SEAgentWriteRefused)
        assert caught.value.action == ContradictionAgent.ACTION
        assert len(adapter.requests) == 1
        assert project.snapshot() == before

    @pytest.mark.parametrize(
        "script",
        ["print('{\"contradiction\": true}')", 'print(\'{"verdict": "maybe"}\')'],
        ids=["answered", "refused"],
    )
    def test_the_brief_is_never_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture, script: str) -> None:
        caplog.set_level(logging.DEBUG)
        agent = self._agent(ContradictionProject(tmp_path), self._adapter(script))

        with contextlib.suppress(SEContradictionAgentFailed):
            self._review(agent)

        assert caplog.records
        for secret in ("FIRST-TEXT-1187", "SECOND-TEXT-2290", "Never decide which statement holds"):
            assert secret not in caplog.text
