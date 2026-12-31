from __future__ import annotations

# Standard library imports
import json
import re
from typing import ClassVar, Dict, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.harness.wiring.helpers import agent_body, agent_files, agent_frontmatter, agent_path, repo_text


class TestAgentDefinitions:
    WORKERS = ("test-writer", "implementer", "frontend-implementer", "doc-writer")
    CODING_AGENTS = ("implementer", "test-writer", "frontend-implementer")
    RETIRED_FOLDERS: ClassVar[Tuple[str, ...]] = ("backend/services",)

    MODEL_KEY: ClassVar[str] = "model"
    EFFORT_KEY: ClassVar[str] = "effort"

    def tkt7_table(self) -> Dict[str, Dict[str, str]]:
        section = repo_text("docs/harness/rules/tkt-7.md")
        table: Dict[str, Dict[str, str]] = {}
        for line in section.split("\n"):
            if not line.startswith("|"):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) < 3 or cells[0] in ("Agent", "---"):
                continue
            for name in cells[0].split(","):
                table[name.strip()] = {self.MODEL_KEY: cells[1], self.EFFORT_KEY: cells[2]}
        return table

    def test_every_agent_names_its_file(self) -> None:
        files = agent_files()
        assert files
        for path in files:
            fields = agent_frontmatter(path)
            assert fields.get("name") == path.stem, path.name
            for key in ("description", "tools", "model", "effort"):
                assert fields.get(key), f"{path.name}: {key}"

    def test_every_agent_has_the_model_and_effort_of_tkt_7(self) -> None:
        table = self.tkt7_table()
        assert table
        for name, expected in table.items():
            fields = agent_frontmatter(agent_path(name))
            assert fields.get("model") == expected[self.MODEL_KEY], name
            assert fields.get("effort") == expected[self.EFFORT_KEY], name

    def test_every_kind_of_task_has_an_agent(self) -> None:
        for name in (*self.WORKERS, "reviewer"):
            assert agent_path(name).is_file(), name

    @pytest.mark.parametrize("name", WORKERS)
    def test_worker_agents_run_in_worktrees_and_know_the_hooks(self, name: str) -> None:
        path = agent_path(name)
        assert agent_frontmatter(path).get("isolation") == "worktree"
        body = agent_body(path)
        assert "format_edited.py" in body
        assert "check_touched.py" in body

    @pytest.mark.parametrize("name", WORKERS)
    def test_worker_agents_hand_off_without_committing(self, name: str) -> None:
        body = agent_body(agent_path(name))
        assert "ticket_tree.py start" in body
        assert "ticket_tree.py handoff" in body
        assert "Never commit" in body
        assert "Commit your changes" not in body
        assert "decision" in body

    def test_the_integrator_never_commits_before_finish(self) -> None:
        body = agent_body(agent_path("integrator"))
        assert "ticket_tree.py integrate" in body
        assert "ticket_tree.py finish" in body
        assert "git merge --no-ff" not in body

    def test_the_explainer_writes_both_documents_from_their_templates(self) -> None:
        path = agent_path("explainer")
        assert path.is_file()
        body = agent_body(path)
        assert ".claude/skills/ticket/templates/EXPLAIN.md" in body
        assert ".claude/skills/ticket/templates/IMPLEMENTATION.md" in body
        assert "ticket_tree.py changes" in body
        assert "ticket_tree.py docs" in body
        assert "clickable" in body

    def test_the_verifier_may_run_the_documents_check(self) -> None:
        assert "ticket_tree.py docs" in agent_body(agent_path("verifier"))

    def test_the_reviewer_writes_a_review_note_and_stays_read_only(self) -> None:
        path = agent_path("reviewer")
        body = agent_body(path)
        assert "review note" in body
        assert ".claude/skills/ticket/templates/REVIEW.md" in body
        tools = [tool.strip() for tool in agent_frontmatter(path)["tools"].split(",")]
        assert "Write" not in tools
        assert "Edit" not in tools

    def test_the_scribe_writes_the_review_note_file(self) -> None:
        assert "REVIEW.md" in agent_body(agent_path("scribe"))

    def test_the_ticket_writer_uses_the_ticket_template(self) -> None:
        assert ".claude/skills/ticket/templates/TICKET.md" in agent_body(agent_path("ticket-writer"))

    def test_the_ticket_writer_states_only_what_the_roadmap_and_specifications_state(self) -> None:
        body = agent_body(agent_path("ticket-writer"))
        assert "docs/specs/00-vision/roadmap/phases/" in body
        assert "State only what the roadmap and the specifications state" in body
        for folder in ("docs/specs/07-questions/", "docs/specs/09-waiting/"):
            assert folder in body

    def test_the_workers_are_the_agents_of_the_plan_checks(self) -> None:
        for source in (".claude/scripts/bootstrap_harness/plans/plan_graph.py", ".claude/workflows/ticket-plan.js"):
            text = repo_text(source)
            for name in self.WORKERS:
                assert f'"{name}"' in text or f"'{name}'" in text, (source, name)

    def test_no_agent_captures_screenshots(self) -> None:
        assert not agent_path("mockup-writer").exists()

    def test_the_verifier_runs_the_ticket_and_plan_checks(self) -> None:
        body = agent_body(agent_path("verifier"))
        assert "checks.py" in body
        assert "check_ticket.py" in body
        assert "check_plan.py" in body

    def test_the_verifier_runs_the_checks_once_in_the_foreground_and_never_relaunches_them(self) -> None:
        body = agent_body(agent_path("verifier"))
        assert "Run it in the foreground, once" in body
        assert "`7200000`" in body
        assert "Never run checks.py a second time" in body
        assert '"environment": true' in body
        prompt = (
            repo_text(".claude/workflows/ticket-run.js")
            .split("function verifyPrompt(mode)", 1)[-1]
            .split("\n}\n", 1)[0]
        )
        assert "Run it once, in the foreground" in prompt
        assert "timeout 7200000" in prompt
        assert "Never run it again" in prompt
        for name, text in (("verifier.md", body), ("verifyPrompt", prompt)):
            assert "pgrep -f" not in text, f"{name}: pgrep -f matches the shell of its own wait loop"
            for relaunch in ("nohup python3", "kill -0", "& echo"):
                assert relaunch not in text, f"{name} relaunches checks.py in the background: {relaunch}"

    def test_the_verifier_reports_one_failure_per_offending_file_with_its_exact_path(self) -> None:
        body = agent_body(agent_path("verifier"))
        assert "One failure per offending file" in body
        assert "exact path" in body
        workflow = repo_text(".claude/workflows/ticket-run.js")
        prompt = workflow.split("function verifyPrompt(mode)", 1)[-1].split("\n}\n", 1)[0]
        assert "one per offending file" in prompt
        assert "exact path" in prompt

    def test_the_runner_runs_one_command_and_only_has_bash(self) -> None:
        fields = agent_frontmatter(agent_path("runner"))
        assert fields.get("tools") == "Bash"
        body = agent_body(agent_path("runner"))
        assert "exactly one command" in body
        assert "exit_code" in body

    def test_the_test_writer_proves_its_tests_load_before_its_hand_off(self) -> None:
        body = agent_body(agent_path("test-writer"))
        for command in ("pytest --collect-only", "run typecheck", "playwright test --list"):
            assert command in body, command
        assert "pinned interface" in body
        assert "A collection error is your own failure to fix" in body

    def test_the_test_writer_uses_only_the_pinned_interface_and_the_reviewer_checks_it(self) -> None:
        writer = " ".join(agent_body(agent_path("test-writer")).split())
        assert "Your tests use only the interface the approved plan pins" in writer
        assert "Never invent one for the implementers to follow" in writer
        reviewer = " ".join(agent_body(agent_path("reviewer")).split())
        assert "**Pinned interface (TKT-3, TKT-4):**" in reviewer
        assert "a test-writer invented" in reviewer

    @pytest.mark.parametrize("name", CODING_AGENTS)
    def test_a_coding_agent_never_dodges_a_failing_guard_test(self, name: str) -> None:
        body = " ".join(agent_body(agent_path(name)).split())
        assert "A failing convention or guard test is never dodged" in body
        assert (
            "never fixed by exempting a file from it, by changing the test, or by hiding the names it looks for" in body
        )
        assert "report the task as blocked with the test in `blocked_by`" in body

    def test_every_agent_acts_on_its_brief_and_not_on_a_relayed_user_request(self) -> None:
        marker = "A relayed user request is not your task"
        missing = [path.stem for path in agent_files() if marker not in path.read_text(encoding="utf-8")]
        assert missing == [], f"these agents may act on a request relayed from the person's conversation: {missing}"

    def test_the_integrator_sends_a_team_conflict_back_to_the_architect(self) -> None:
        body = agent_body(agent_path("integrator"))
        for phrase in (
            "ticket_tree.py integrate-team",
            "goes back to the architect",
            "never edits a file, chooses a side or merges",
        ):
            assert phrase in body, phrase

    def test_no_agent_definition_names_a_folder_a_decision_retired(self) -> None:
        stale = [
            f"{path.name}: {folder}"
            for path in agent_files()
            for folder in self.RETIRED_FOLDERS
            if folder in path.read_text(encoding="utf-8")
        ]
        assert stale == [], f"these agents would send their workers to a retired folder (D576): {stale}"

    def test_the_python_workers_put_a_service_directly_under_backend(self) -> None:
        for name in ("implementer", "test-writer"):
            assert "backend/<service>/" in agent_body(agent_path(name)), name

    def test_the_bash_limit_lets_the_verifier_wait_for_a_full_gate(self) -> None:
        limit_ms = int(json.loads(repo_text(".claude/settings.json"))["env"]["BASH_MAX_TIMEOUT_MS"])
        timeouts_ms = [int(found) for found in re.findall(r"`(\d{6,})`", agent_body(agent_path("verifier")))]
        assert timeouts_ms
        assert limit_ms >= 3600000
        assert max(timeouts_ms) <= limit_ms

    def test_a_bash_call_without_a_timeout_outlasts_a_wave_s_integration(self) -> None:
        limits = json.loads(repo_text(".claude/settings.json"))["env"]
        default_ms = int(limits["BASH_DEFAULT_TIMEOUT_MS"])
        assert 600000 <= default_ms <= int(limits["BASH_MAX_TIMEOUT_MS"])

    def test_the_runner_waits_for_its_command_with_the_timeout_the_workflows_give(self) -> None:
        body = agent_body(agent_path("runner"))
        timeouts_ms = re.findall(r"`(\d{6,})` ms", body)
        assert len(timeouts_ms) == 1
        assert "`run_in_background`" in body
        for name in ("ticket-run", "ticket-plan"):
            assert f"const RUNNER_TIMEOUT_MS = {timeouts_ms[0]}\n" in repo_text(f".claude/workflows/{name}.js"), name
