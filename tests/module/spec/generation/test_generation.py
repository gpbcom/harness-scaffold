from __future__ import annotations

# Standard library imports
import re
import subprocess
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.generation.generation import SpecGeneration
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.generation.agent.stand_in_tool import StandInGenerationTool
from tests.module.spec.generation.helpers import a_confirmed_record, a_draft_record, a_project


class TestSpecGeneration:
    SOURCED = "Sourced from the record."
    CREATED = re.compile(r"^created (\S+) (\S+)$", re.MULTILINE)

    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        return a_project(tmp_path, a_confirmed_record())

    @pytest.fixture
    def tool(self, calls: Path) -> StandInGenerationTool:
        return StandInGenerationTool(calls)

    ############################
    # Internal Helpers Methods #
    ############################

    def _roots(self, root: Path) -> ScopeRoots:
        return ScopeRoots(project=root, home=root / ".home")

    def _generate(self, root: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe) -> ExitCode:
        probe.output.truncate(0)
        probe.output.seek(0)
        return SpecGeneration(self._roots(root), adapter=tool, console=console).generate()

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {
            str(path.relative_to(root)): path.read_bytes()
            for path in sorted(root.rglob("*"))
            if path.is_file() and ".git" not in path.relative_to(root).parts
        }

    def _git(self, root: Path, *arguments: str) -> str:
        return subprocess.run(
            ["git", *arguments], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8"
        ).stdout

    def _pages(self, root: Path) -> Dict[str, bytes]:
        return {
            name: data
            for name, data in self._snapshot(root).items()
            if name.startswith("docs/specs/") and self.SOURCED.encode("utf-8") in data
        }

    def _calls(self, calls: Path) -> List[str]:
        return calls.read_text(encoding="utf-8").splitlines() if calls.exists() else []

    def _created(self, output: str) -> List[Tuple[str, str]]:
        return self.CREATED.findall(output)

    def _changed(self, record: InterviewRecord) -> InterviewRecord:
        topics = list(record.topics)
        for index, topic in enumerate(topics):
            answers = list(topic.answers)
            for position, answer in enumerate(answers):
                if answer.state == AnswerState.ANSWERED:
                    answers[position] = answer.model_copy(update={"answer": "A changed answer."})
                    topics[index] = topic.model_copy(update={"answers": answers})
                    return record.model_copy(update={"topics": topics})
        raise AssertionError("The sample record has no answered answer.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def test_a_confirmed_record_creates_decision_and_question_pages(
        self, project: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        code = self._generate(project, tool, console, probe)

        created = self._created(probe.output.getvalue())
        assert code == ExitCode.SUCCESS
        assert len(created) == 6
        assert sorted(spec_id[0] for spec_id, _ in created) == ["D", "D", "D", "D", "Q", "Q"]
        assert len({spec_id for spec_id, _ in created}) == 6
        assert len(self._pages(project)) == 6
        for _, path in created:
            assert (project / path).is_file() or (project / "docs/specs" / path).is_file()

    def test_the_not_applicable_topic_gets_no_page(
        self, project: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        record = a_confirmed_record()
        self._generate(project, tool, console, probe)

        not_applicable = [topic for topic in record.topics if topic.state.value == "not-applicable"]
        assert len(not_applicable) == 1
        assert len(self._pages(project)) == 6
        for page in self._pages(project):
            assert not_applicable[0].title.lower() not in page.lower()

    def test_the_ledger_names_every_page_with_its_digest(
        self, project: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        self._generate(project, tool, console, probe)

        ledger = (project / "docs/specs/.generation.json").read_text(encoding="utf-8")
        for spec_id, _ in self._created(probe.output.getvalue()):
            assert spec_id in ledger
        assert "null" not in ledger

    def test_the_generated_specifications_pass_the_check(
        self, project: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        self._generate(project, tool, console, probe)

        check = SpecCheck(
            self._roots(project),
            "docs/specs",
            console=TerminalConsole(probe=TtyProbe(interactive=False)),
            report_format=SpecReportFormat.JSON,
        )
        assert check.check() == ExitCode.SUCCESS

    def test_the_output_lists_the_created_pages(
        self, project: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        self._generate(project, tool, console, probe)

        output = probe.output.getvalue()
        assert len(self._created(output)) == 6
        assert "Proposed items to confirm: None" in output

    def test_a_draft_record_is_refused_and_nothing_is_written(
        self, tmp_path: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe, calls: Path
    ) -> None:
        root = a_project(tmp_path, a_draft_record())
        before = self._snapshot(root)

        code = self._generate(root, tool, console, probe)

        assert code == ExitCode.USAGE
        assert self._snapshot(root) == before
        assert self._calls(calls) == []

    def test_a_page_with_an_invented_statement_is_refused_and_the_pages_stay(
        self, project: Path, calls: Path, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        statement = "The system sends a tweet for every order."
        tool = StandInGenerationTool(calls, invent=statement, refuse=statement)

        code = self._generate(project, tool, console, probe)

        output = probe.output.getvalue()
        assert code == ExitCode.FAILURE
        assert re.search(r"^refused \S+", output, re.MULTILINE)
        assert statement in output
        assert self._pages(project)

    def test_a_further_page_with_an_invented_statement_is_refused(
        self, project: Path, calls: Path, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        statement = "The system sends a tweet for every order."
        tool = StandInGenerationTool(calls, refuse=statement)
        tool.extra = statement

        code = self._generate(project, tool, console, probe)

        output = probe.output.getvalue()
        assert code == ExitCode.FAILURE
        assert re.search(r"^refused \S*further-page\S*$", output, re.MULTILINE)
        assert statement in output
        assert any(line.startswith("reviewer spec-reviewer-d") for line in self._calls(calls))

    def test_a_refused_further_page_is_reviewed_again_when_the_writer_leaves_it(
        self, project: Path, calls: Path, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        statement = "The system sends a tweet for every order."
        tool = StandInGenerationTool(calls, refuse=statement)
        tool.extra = statement
        first = self._generate(project, tool, console, probe)
        tool.ledger_only = True

        code = self._generate(project, tool, console, probe)

        output = probe.output.getvalue()
        assert first == ExitCode.FAILURE
        assert code == ExitCode.FAILURE
        assert re.search(r"^refused \S*further-page\S*$", output, re.MULTILINE)
        assert statement in output

    def test_a_deleted_refused_further_page_leaves_the_ledger(
        self, project: Path, calls: Path, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        statement = "The system sends a tweet for every order."
        tool = StandInGenerationTool(calls, refuse=statement)
        tool.extra = statement
        first = self._generate(project, tool, console, probe)
        specs = project / "docs/specs"
        for page in specs.rglob("*further-page*.md"):
            page.unlink()
        for page in specs.rglob("*.md"):
            lines = page.read_text(encoding="utf-8").splitlines(keepends=True)
            unlinked = [re.sub(r" · ➡️ \[[^\]]*\]\([^)]*further-page[^)]*\)", "", line) for line in lines]
            kept = [line for line in unlinked if not (line.startswith("|") and "further-page" in line)]
            if kept != lines:
                page.write_text("".join(kept), encoding="utf-8")
        tool.ledger_only = True

        code = self._generate(project, tool, console, probe)

        ledger = (project / "docs/specs/.generation.json").read_text(encoding="utf-8")
        assert first == ExitCode.FAILURE
        assert code == ExitCode.SUCCESS
        assert '"item-id": "page:' not in ledger

    def test_a_reviewed_further_page_is_listed_and_made_once(
        self, project: Path, calls: Path, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        tool = StandInGenerationTool(calls)
        tool.extra = "A sourced statement."
        self._generate(project, tool, console, probe)
        first = probe.output.getvalue()
        InterviewRecordFile().write(project / InterviewRecordFile.RECORD_PATH, self._changed(a_confirmed_record()))
        self._git(project, "add", "-A")

        code = self._generate(project, tool, console, probe)

        ledger = (project / "docs/specs/.generation.json").read_text(encoding="utf-8")
        assert code == ExitCode.SUCCESS
        assert re.search(r"^further \S+ \S*further-page\S*$", first, re.MULTILINE)
        assert ledger.count('"item-id": "page:') == 1
        assert "null" not in ledger
        assert len(list((project / "docs/specs").rglob("*further-page*.md"))) == 1

    def test_a_second_run_changes_nothing_and_starts_no_agent(
        self, project: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe, calls: Path
    ) -> None:
        self._generate(project, tool, console, probe)
        before = self._snapshot(project)
        calls_before = self._calls(calls)

        code = self._generate(project, tool, console, probe)

        assert code == ExitCode.SUCCESS
        assert "Nothing to generate" in probe.output.getvalue()
        assert self._calls(calls) == calls_before
        assert self._snapshot(project) == before

    def test_a_changed_answer_rewrites_only_its_page(
        self, project: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        self._generate(project, tool, console, probe)
        before = self._pages(project)
        InterviewRecordFile().write(project / InterviewRecordFile.RECORD_PATH, self._changed(a_confirmed_record()))
        self._git(project, "add", "-A")

        code = self._generate(project, tool, console, probe)

        after = self._pages(project)
        assert code == ExitCode.SUCCESS
        assert set(after) == set(before)
        assert [name for name in after if after[name] != before[name]] != []
        assert len([name for name in after if after[name] != before[name]]) == 1
        assert "updated " in probe.output.getvalue()

    def test_a_run_makes_no_commit(
        self, project: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        head = self._git(project, "rev-parse", "HEAD")

        self._generate(project, tool, console, probe)

        assert self._git(project, "rev-parse", "HEAD") == head

    def test_a_writer_that_commits_gets_no_commit_kept(
        self, project: Path, calls: Path, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        head = self._git(project, "rev-parse", "HEAD")

        self._generate(project, StandInGenerationTool(calls, commit=True), console, probe)

        assert self._git(project, "rev-parse", "HEAD") == head

    def test_the_interview_record_is_unchanged(
        self, project: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        record = project / InterviewRecordFile.RECORD_PATH
        before = record.read_bytes()

        self._generate(project, tool, console, probe)

        assert record.read_bytes() == before

    def test_no_worktree_of_the_run_is_left(
        self, project: Path, tool: StandInGenerationTool, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        self._generate(project, tool, console, probe)

        listed = [line for line in self._git(project, "worktree", "list").splitlines() if line.strip()]
        assert len(listed) == 1

    def test_a_writer_that_touches_the_record_fails_the_run(
        self, project: Path, calls: Path, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        record = project / InterviewRecordFile.RECORD_PATH
        before = record.read_bytes()

        code = self._generate(project, StandInGenerationTool(calls, touch_record=True), console, probe)

        assert code == ExitCode.FAILURE
        assert record.read_bytes() == before

    def test_a_project_without_an_ai_tool_is_refused_naming_the_setting(
        self, tmp_path: Path, console: TerminalConsole, probe: TtyProbe
    ) -> None:
        root = a_project(tmp_path, a_confirmed_record(), ai_tool=False)
        before = self._snapshot(root)

        code = SpecGeneration(self._roots(root), console=console).generate()

        assert code == ExitCode.USAGE
        assert "ai-tools" in probe.output.getvalue()
        assert self._snapshot(root) == before
