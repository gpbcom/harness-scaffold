from __future__ import annotations

# Standard library imports
import asyncio
import logging
import subprocess
from pathlib import Path
from typing import List, Optional, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry
from hscaffold.model.module.spec.generation.verdict.verdict import GenerationVerdict
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.generation.agent.agent import GenerationAgents
from hscaffold.module.spec.generation.exception import SESpecGenerationAgentFailed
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

    def _config(self) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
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

    def _agents(self, root: Path, tool: Optional[StandInGenerationTool] = None) -> GenerationAgents:
        config = self._config()
        adapters = {"claude-code": tool} if tool is not None else {}
        return GenerationAgents(root, self.TICKET, config, routing=AgentRouting(config, adapters=adapters))

    def _write(self, root: Path, tool: StandInGenerationTool, brief: Optional[str] = None) -> List[str]:
        text = brief if brief is not None else self._writer_brief()
        return asyncio.run(self._agents(root, tool).write(self.TASK, text, self.SPECS, self.RECORD))

    def _review(self, root: Path, tool: StandInGenerationTool) -> GenerationVerdict:
        return asyncio.run(self._agents(root, tool).review("K02", self._reviewer_brief(), self.PAGE))

    def _worktrees_are_gone(self, root: Path) -> bool:
        folder = WorktreeFolder(root, self.TICKET).path
        left = list(folder.iterdir()) if folder.exists() else []
        return not left and len(self._git(root, "worktree", "list").splitlines()) == 1

    def _lines(self, calls: Path) -> List[str]:
        return calls.read_text(encoding="utf-8").splitlines() if calls.is_file() else []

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

    def test_the_writer_is_a_spec_writer_in_its_worktree_under_the_run_ticket(
        self, tmp_path: Path, tool: StandInGenerationTool
    ) -> None:
        root = a_project(tmp_path, a_confirmed_record())

        self._write(root, tool)

        [request] = tool.requests
        assert request.agent_kind == AgentKind.SPEC_WRITER
        assert request.task_id == self.TASK
        assert Path(request.worktree) == WorktreeFolder(root, self.TICKET).worktree_path(self.TASK).resolve()

    @pytest.mark.parametrize(
        ("attribute", "value", "cause", "runs"),
        [
            ("touch_record", True, "The hand-off of K01 was refused or conflicts.", 1),
            ("stray", "docs/specs/.generation.json", "The hand-off of K01 was refused or conflicts.", 1),
            ("stray", "src/outside.py", "The hand-off of K01 was refused or conflicts.", 1),
            ("commit", True, "The writer of K01 committed.", 1),
            ("fail", "writer", "The agent of K01 failed.", 2),
            ("block", "writer", "The agent of K01 did not finish.", 2),
        ],
        ids=["touches the record", "writes the ledger", "writes outside", "commits", "fails", "is blocked"],
    )
    def test_a_writer_that_strays_commits_or_fails_applies_nothing(
        self,
        tmp_path: Path,
        calls: Path,
        tool: StandInGenerationTool,
        attribute: str,
        value: Union[bool, str],
        cause: str,
        runs: int,
    ) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        record = (root / self.RECORD).read_bytes()
        head = self._git(root, "rev-parse", "HEAD")
        setattr(tool, attribute, value)

        with pytest.raises(SESpecGenerationAgentFailed) as raised:
            self._write(root, tool)

        assert raised.value.cause == cause
        assert self._lines(calls) == [f"writer {self.TASK}"] * runs
        assert (root / self.RECORD).read_bytes() == record
        assert not (root / self.PAGE).exists()
        assert self._git(root, "rev-parse", "HEAD") == head
        assert self._git(root, "status", "--porcelain") == ""
        assert self._worktrees_are_gone(root)
        assert not asyncio.run(HandoffFile(root, self.TICKET).patch_path(self.TASK)).exists()
        assert not asyncio.run(HandoffFile(root, self.TICKET).record_path(self.TASK)).exists()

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

        assert self._lines(calls) == ["reviewer K02", "reviewer K02"]

    def test_an_invalid_verdict_names_the_reviewer(self, tmp_path: Path, tool: StandInGenerationTool) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        self._page(root)
        tool.bare = True

        with pytest.raises(SESpecGenerationAgentFailed) as raised:
            self._review(root, tool)

        assert raised.value.cause == "The reviewer of K02 answered an invalid verdict."
        assert raised.value.action == GenerationAgents.RETRY_ACTION

    def test_a_reviewer_is_a_read_only_spec_reviewer_in_a_throwaway_worktree(
        self, tmp_path: Path, tool: StandInGenerationTool
    ) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        self._page(root)

        self._review(root, tool)

        [request] = tool.requests
        assert request.agent_kind == AgentKind.SPEC_REVIEWER
        assert Path(request.worktree).resolve() != root.resolve()
        assert not Path(request.worktree).exists()
        assert self._worktrees_are_gone(root)

    def test_the_reviewer_sees_the_uncommitted_page_the_writer_integrated(
        self, tmp_path: Path, tool: StandInGenerationTool
    ) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        self._write(root, tool)
        tool.refuse = self.SOURCED

        verdict = self._review(root, tool)

        assert verdict.accepted is False
        assert verdict.unsourced == [self.SOURCED]

    def test_a_reviewer_that_writes_a_file_is_refused(self, tmp_path: Path, tool: StandInGenerationTool) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        self._page(root)
        tool.scribble = True

        with pytest.raises(SESpecGenerationAgentFailed) as raised:
            self._review(root, tool)

        assert raised.value.cause == "The agent of K02 failed."
        assert isinstance(raised.value.__cause__, SEAgentWriteRefused)
        assert not (root / "scribble.txt").exists()
        assert self._worktrees_are_gone(root)

    def test_a_blocked_reviewer_did_not_finish(self, tmp_path: Path, tool: StandInGenerationTool) -> None:
        root = a_project(tmp_path, a_confirmed_record())
        self._page(root)
        tool.block = "reviewer"

        with pytest.raises(SESpecGenerationAgentFailed) as raised:
            self._review(root, tool)

        assert raised.value.cause == "The agent of K02 did not finish."

    def test_no_brief_or_page_text_is_logged(
        self, tmp_path: Path, tool: StandInGenerationTool, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)
        root = a_project(tmp_path, a_confirmed_record())
        self._write(root, tool, self._writer_brief() + "\nBRIEF-MARKER-7781\n")
        self._page(root, [self.SOURCED, "PAGE-MARKER-3302"])
        tool.refuse = "PAGE-MARKER-3302"

        self._review(root, tool)

        assert "BRIEF-MARKER-7781" not in caplog.text
        assert "PAGE-MARKER-3302" not in caplog.text
        assert self.SOURCED not in caplog.text
