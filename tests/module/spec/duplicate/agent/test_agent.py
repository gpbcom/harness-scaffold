from __future__ import annotations

# Standard library imports
import asyncio
import logging
from contextlib import suppress
from pathlib import Path
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentAnswerInvalid,
    SEAgentRunError,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason, DuplicateStatus
from hscaffold.model.module.spec.duplicate.pair.pair import DuplicatePair
from hscaffold.module.spec.duplicate.agent.agent import DuplicateAgent
from hscaffold.module.spec.duplicate.exception import SEDuplicateAgentFailed
from tests.engine.orchestrator.run.agent.call.call.conftest import RecordingAiToolAdapter


class TestDuplicateAgent:
    FIRST_TEXT = "# E-F4-01 Customer\n\nFIRST-TEXT-1187 buys things.\n"
    SECOND_TEXT = "# E-F4-02 Customers\n\nSECOND-TEXT-2290 pays for things.\n"
    SAME = '{"same": true, "reason": "Because."}'

    def _pair(self, kind: DuplicateKind = DuplicateKind.ENTITY) -> DuplicatePair:
        return DuplicatePair(
            kind=kind,
            first="02-functional/first-folder/e-f4-01-customer.md",
            second="02-functional/second-folder/e-f4-02-customers.md",
            first_id="E-F4-01",
            second_id="E-F4-02",
            reasons=[DuplicateReason.NAME],
        )

    def _script(self, tmp_path: Path, reply: str, before: str = "") -> str:
        """Build a tool script that notes its folder and how much it holds, then prints ``reply``."""
        return (
            "import os\n"
            "from pathlib import Path\n"
            f"with Path({str(tmp_path / 'runs.txt')!a}).open('a', encoding='utf-8') as stream:\n"
            "    stream.write(f'{len(os.listdir())}|{os.getcwd()}\\n')\n"
            f"{before}\n"
            f"print({reply!a})\n"
        )

    def _runs(self, tmp_path: Path) -> List[Tuple[int, Path]]:
        lines = (tmp_path / "runs.txt").read_text(encoding="utf-8").splitlines()
        return [(int(count), Path(folder)) for count, folder in (line.split("|", 1) for line in lines)]

    def _project(self, tmp_path: Path) -> Path:
        project = (tmp_path / "project").resolve()
        project.mkdir(exist_ok=True)
        (project / "page.md").write_text("# Page\n", encoding="utf-8")
        return project

    def _adapter(self, script: str, executable: Optional[str] = None) -> RecordingAiToolAdapter:
        adapter = RecordingAiToolAdapter(executable=executable)
        adapter.script = script
        return adapter

    def _agent(self, tmp_path: Path, adapter: RecordingAiToolAdapter) -> DuplicateAgent:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "gemini", "scope": "project"}],
                "modules": {"tickets": True},
            }
        )
        routing = AgentRouting(config, adapters={"gemini": adapter})
        return DuplicateAgent(config, self._project(tmp_path), routing=routing)

    def _review(self, agent: DuplicateAgent, pair: Optional[DuplicatePair] = None) -> DuplicatePair:
        return asyncio.run(agent.review(pair or self._pair(), self.FIRST_TEXT, self.SECOND_TEXT, 3))

    def test_the_agent_is_a_spec_judge(self) -> None:
        assert DuplicateAgent.KIND is AgentKind.SPEC_JUDGE

    @pytest.mark.parametrize("kind", [DuplicateKind.ENTITY, DuplicateKind.PERSONA])
    def test_the_brief_holds_the_kind_and_the_two_page_texts_only(self, tmp_path: Path, kind: DuplicateKind) -> None:
        agent = self._agent(tmp_path, self._adapter("print('{}')"))

        brief = agent.brief(self._pair(kind), self.FIRST_TEXT, self.SECOND_TEXT, 1)

        assert brief == DuplicateAgent.PROMPT.format(kind=kind.value, first=self.FIRST_TEXT, second=self.SECOND_TEXT)
        assert self.FIRST_TEXT in brief
        assert self.SECOND_TEXT in brief
        assert "first-folder" not in brief
        assert "second-folder" not in brief

    def test_the_brief_asks_for_one_json_object_and_never_to_decide(self, tmp_path: Path) -> None:
        agent = self._agent(tmp_path, self._adapter("print('{}')"))

        brief = agent.brief(self._pair(), self.FIRST_TEXT, self.SECOND_TEXT, 1)

        assert '{"same": bool, "reason": str}' in brief
        assert "never" in brief.lower()

    @pytest.mark.parametrize(
        ("reply", "status"),
        [
            ('{"same": true}', DuplicateStatus.CONFIRMED),
            (SAME, DuplicateStatus.CONFIRMED),
            ('{"same": false}', DuplicateStatus.CLEARED),
        ],
    )
    def test_the_answer_gives_the_status_of_a_new_pair(
        self, tmp_path: Path, reply: str, status: DuplicateStatus
    ) -> None:
        pair = self._pair()
        agent = self._agent(tmp_path, self._adapter(self._script(tmp_path, reply)))

        reviewed = self._review(agent, pair)

        assert reviewed == pair.with_status(status)
        assert pair.status == DuplicateStatus.POSSIBLE

    def test_the_request_is_a_spec_judge_with_no_tool_and_the_brief(self, tmp_path: Path) -> None:
        adapter = self._adapter(self._script(tmp_path, self.SAME))
        agent = self._agent(tmp_path, adapter)

        self._review(agent)

        (request,) = adapter.requests
        assert request.agent_kind is AgentKind.SPEC_JUDGE
        assert request.tools == []
        assert request.task_id == "duplicate-3"
        assert request.prompt.startswith(agent.brief(self._pair(), self.FIRST_TEXT, self.SECOND_TEXT, 3))

    def test_the_agent_works_in_an_empty_folder_that_is_thrown_away(self, tmp_path: Path) -> None:
        agent = self._agent(tmp_path, self._adapter(self._script(tmp_path, self.SAME)))

        self._review(agent)

        ((held, folder),) = self._runs(tmp_path)
        assert held == 0
        assert not folder.resolve().is_relative_to(self._project(tmp_path))
        assert not folder.exists()

    def test_the_agent_picks_no_option_and_edits_no_page(self, tmp_path: Path) -> None:
        agent = self._agent(tmp_path, self._adapter(self._script(tmp_path, self.SAME)))
        project = self._project(tmp_path)

        reviewed = self._review(agent)

        assert reviewed == self._pair().with_status(DuplicateStatus.CONFIRMED)
        assert [path.name for path in project.rglob("*")] == ["page.md"]
        assert (project / "page.md").read_text(encoding="utf-8") == "# Page\n"

    @pytest.mark.parametrize(
        "reply",
        ['{"reason": "No key."}', '{"same": "yes"}', '{"same": 1}', '{"same": null}', "Not a JSON answer."],
        ids=["no-key", "word", "number", "null", "plain-text"],
    )
    def test_an_answer_outside_the_brief_is_asked_again_then_fails(self, tmp_path: Path, reply: str) -> None:
        adapter = self._adapter(self._script(tmp_path, reply))

        with pytest.raises(SEDuplicateAgentFailed) as raised:
            self._review(self._agent(tmp_path, adapter))

        assert len(adapter.requests) == 2
        assert isinstance(raised.value.__cause__, SEAgentRunError)

    def test_the_failure_has_the_cause_of_the_engine_and_its_own_action(self, tmp_path: Path) -> None:
        adapter = self._adapter(self._script(tmp_path, '{"same": "yes"}'))

        with pytest.raises(SEDuplicateAgentFailed) as raised:
            self._review(self._agent(tmp_path, adapter))

        engine_error = raised.value.__cause__
        assert isinstance(engine_error, SEAgentAnswerInvalid)
        assert raised.value.cause == engine_error.cause
        assert raised.value.action == DuplicateAgent.ACTION

    def test_a_run_that_exits_with_an_error_fails(self, tmp_path: Path) -> None:
        adapter = self._adapter(self._script(tmp_path, self.SAME, before="raise SystemExit(3)"))

        with pytest.raises(SEDuplicateAgentFailed) as raised:
            self._review(self._agent(tmp_path, adapter))

        assert isinstance(raised.value.__cause__, SEAgentRunError)

    def test_a_missing_executable_is_not_retried(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        adapter = self._adapter("print('{}')", executable=str(tmp_path / "missing-tool"))

        with pytest.raises(SEDuplicateAgentFailed) as raised:
            self._review(self._agent(tmp_path, adapter))

        assert isinstance(raised.value.__cause__, SEAgentUnavailable)
        assert "Retrying" not in caplog.text

    def test_a_write_in_the_folder_fails_and_is_not_retried(self, tmp_path: Path) -> None:
        write = "Path('made-up.txt').write_text('x', encoding='utf-8')"
        adapter = self._adapter(self._script(tmp_path, self.SAME, before=write))

        with pytest.raises(SEDuplicateAgentFailed) as raised:
            self._review(self._agent(tmp_path, adapter))

        assert isinstance(raised.value.__cause__, SEAgentWriteRefused)
        assert len(adapter.requests) == 1
        assert not (self._project(tmp_path) / "made-up.txt").exists()

    @pytest.mark.parametrize(
        "reply",
        ['{"same": true, "reason": "OUTPUT-TEXT-3391"}', '{"same": "OUTPUT-TEXT-3391"}'],
        ids=["accepted", "refused"],
    )
    def test_no_page_text_and_no_output_is_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, reply: str
    ) -> None:
        caplog.set_level(logging.DEBUG)

        with suppress(SEDuplicateAgentFailed):
            self._review(self._agent(tmp_path, self._adapter(self._script(tmp_path, reply))))

        assert "FIRST-TEXT-1187" not in caplog.text
        assert "SECOND-TEXT-2290" not in caplog.text
        assert "OUTPUT-TEXT-3391" not in caplog.text
