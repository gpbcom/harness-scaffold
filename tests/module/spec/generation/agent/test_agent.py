from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Callable, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry
from hscaffold.model.module.spec.generation.verdict.verdict import GenerationVerdict
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.generation.agent.agent import GenerationAgents
from hscaffold.module.spec.generation.exception import SESpecGenerationAgentFailed
from tests.contract.ai.fake.tool import FakeAiToolAdapter
from tests.module.spec.generation.agent.stand_in_tool import StandInGenerationTool
from tests.module.spec.generation.helpers import a_confirmed_record, a_project


class TestGenerationAgents:
    TICKET = "run-1"
    TASK = "K01"
    SPECS = "docs/specs"
    RECORD = "docs/INTERVIEW.md"
    PAGE = "docs/specs/02-functional/f01-demo/use-cases/uc-f1-01-demo.md"
    SOURCED = "Sourced from the record."
    MARKER = "The invoice is paid in 30 days."

    def _config(self, ai_tool: bool) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}] if ai_tool else [],
            }
        )

    def _entry(self) -> GenerationEntry:
        return GenerationEntry(item_id="t01", spec_id="UC-F1-01", path=self.PAGE, digest="a" * 64)

    def _git(self, root: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    def _writer_brief(self) -> str:
        return f"Write these pages.\n\n- UC-F1-01 {self.PAGE}\n"

    def _reviewer_brief(self) -> str:
        return f"Review this page.\n\nUC-F1-01 {self.PAGE}\n"

    def _agents(self, root: Path) -> GenerationAgents:
        return GenerationAgents(root, self.TICKET)

    def _write(self, root: Path, tool: StandInGenerationTool) -> List[str]:
        return asyncio.run(self._agents(root).write(tool, self.TASK, self._writer_brief(), self.SPECS, self.RECORD))

    def _review(self, root: Path, tool: StandInGenerationTool) -> GenerationVerdict:
        return asyncio.run(self._agents(root).review(tool, "K02", self._reviewer_brief(), self.PAGE))

    def _lines(self, calls: Path) -> List[str]:
        return calls.read_text(encoding="utf-8").splitlines() if calls.is_file() else []

    def test_the_adapter_given_is_the_tool(self, tmp_path: Path) -> None:
        adapter = FakeAiToolAdapter()
        assert GenerationAgents(tmp_path, self.TICKET, adapter=adapter).tool_for(self._config(True)) is adapter

    def test_without_an_ai_tool_there_is_no_tool(self, tmp_path: Path) -> None:
        assert GenerationAgents(tmp_path, self.TICKET).tool_for(self._config(False)) is None

    def test_the_writer_brief_holds_the_record_the_topic_its_facts_the_pages_and_the_findings(
        self, tmp_path: Path
    ) -> None:
        record = a_confirmed_record()
        topic = record.topics[0]
        brief = self._agents(tmp_path).writer_brief(self.RECORD, topic, [self._entry()], ["The date is missing."])
        assert self.RECORD in brief
        assert topic.id in brief
        assert topic.title in brief
        for answer in topic.answers:
            assert answer.id in brief
            assert answer.question in brief
            assert answer.answer is not None
            assert answer.answer in brief
        assert f"- UC-F1-01 {self.PAGE}" in brief
        assert "- The date is missing." in brief

    def test_the_writer_brief_says_none_without_findings_and_gives_the_reason_of_an_open_topic(
        self, tmp_path: Path
    ) -> None:
        topic = a_confirmed_record().topics[2]
        assert topic.reason is not None
        brief = self._agents(tmp_path).writer_brief(self.RECORD, topic, [self._entry()], [])
        assert topic.reason in brief
        assert "None" in brief

    def test_the_reviewer_brief_holds_the_record_the_topic_its_facts_and_the_page(self, tmp_path: Path) -> None:
        topic = a_confirmed_record().topics[0]
        brief = self._agents(tmp_path).reviewer_brief(self.RECORD, topic, self._entry())
        assert self.RECORD in brief
        assert topic.title in brief
        assert str(topic.answers[0].answer) in brief
        assert f"UC-F1-01 {self.PAGE}" in brief

    def test_the_briefs_hold_no_icon(self, tmp_path: Path) -> None:
        topic = a_confirmed_record().topics[0]
        agents = self._agents(tmp_path)
        briefs = [
            agents.writer_brief(self.RECORD, topic, [self._entry()], []),
            agents.reviewer_brief(self.RECORD, topic, self._entry()),
        ]
        for brief in briefs:
            assert "{{" not in brief
            assert not any(icon in brief for icon in DocumentIcons().every_icon())

    def test_the_writer_runs_in_its_worktree_and_its_edited_page_is_integrated(
        self, tmp_path: Path, calls: Path, tool: StandInGenerationTool
    ) -> None:
        root = a_project(tmp_path, a_confirmed_record())

        integrated = self._write(root, tool)

        assert integrated == [self.PAGE]
        assert (root / self.PAGE).read_text(encoding="utf-8") == f"{self.SOURCED}\n"
        assert self._lines(calls) == [f"writer {self.TASK}"]

    def test_the_writer_leaves_no_worktree_and_no_hand_off_and_no_commit(
        self, tmp_path: Path, tool: StandInGenerationTool
    ) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        head = self._git(root, "rev-parse", "HEAD")

        self._write(root, tool)

        assert self._git(root, "rev-parse", "HEAD") == head
        folder = WorktreeFolder(root, self.TICKET).path
        assert not folder.exists() or not list(folder.iterdir())
        assert len(self._git(root, "worktree", "list").splitlines()) == 1
        assert not asyncio.run(HandoffFile(root, self.TICKET).patch_path(self.TASK)).exists()
        assert not asyncio.run(HandoffFile(root, self.TICKET).record_path(self.TASK)).exists()

    @pytest.mark.parametrize(
        "make",
        [
            lambda calls: StandInGenerationTool(calls, touch_record=True),
            lambda calls: StandInGenerationTool(calls, commit=True),
            lambda calls: StandInGenerationTool(calls, fail="writer"),
        ],
        ids=["touches the record", "commits", "fails"],
    )
    def test_a_writer_that_touches_the_record_commits_or_fails_applies_nothing(
        self, tmp_path: Path, calls: Path, make: Callable[[Path], StandInGenerationTool]
    ) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        record = (root / self.RECORD).read_bytes()
        head = self._git(root, "rev-parse", "HEAD")

        with pytest.raises(SESpecGenerationAgentFailed):
            self._write(root, make(calls))

        assert (root / self.RECORD).read_bytes() == record
        assert not (root / self.PAGE).exists()
        assert self._git(root, "rev-parse", "HEAD") == head
        assert self._git(root, "status", "--porcelain") == ""
        folder = WorktreeFolder(root, self.TICKET).path
        assert not folder.exists() or not list(folder.iterdir())
        assert not asyncio.run(HandoffFile(root, self.TICKET).patch_path(self.TASK)).exists()

    def _page(self, root: Path, lines: Optional[List[str]] = None) -> None:
        path = root / self.PAGE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(f"{line}\n" for line in lines or [self.SOURCED]), encoding="utf-8")

    def test_the_reviewer_accepts_a_sourced_page(
        self, tmp_path: Path, calls: Path, tool: StandInGenerationTool
    ) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        self._page(root)

        verdict = self._review(root, tool)

        assert verdict.path == self.PAGE
        assert verdict.accepted is True
        assert verdict.unsourced == []
        assert self._lines(calls) == ["reviewer K02"]

    def test_the_reviewer_refuses_a_page_with_the_marker_statement_and_lists_it(
        self, tmp_path: Path, calls: Path
    ) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        self._page(root, [self.SOURCED, self.MARKER])

        verdict = self._review(root, StandInGenerationTool(calls, refuse=self.MARKER))

        assert verdict.accepted is False
        assert verdict.unsourced == [self.MARKER]

    def test_a_reviewer_that_fails_is_reported(self, tmp_path: Path, calls: Path) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        self._page(root)

        with pytest.raises(SESpecGenerationAgentFailed):
            self._review(root, StandInGenerationTool(calls, fail="reviewer"))

    def test_an_answer_with_no_verdict_is_reported(self, tmp_path: Path, calls: Path) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        self._page(root)
        tool = StandInGenerationTool(calls)
        tool.bare = True

        with pytest.raises(SESpecGenerationAgentFailed):
            self._review(root, tool)
