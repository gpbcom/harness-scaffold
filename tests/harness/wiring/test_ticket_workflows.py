from __future__ import annotations

# Standard library imports
import json
import re
import subprocess

# Third-party imports
import pytest

# First-party imports
from tests.harness.wiring.helpers import phase_titles, repo_text


class TestTicketWorkflows:
    PLAN = ".claude/workflows/ticket-plan.js"
    RUN = ".claude/workflows/ticket-run.js"

    def test_ticket_plan_phases(self) -> None:
        assert phase_titles(self.PLAN) == ["Ticket", "Check", "Plan", "Write"]

    def test_ticket_plan_checks_the_ticket_and_the_plan(self) -> None:
        text = repo_text(self.PLAN)
        assert ".claude/skills/ticket/scripts/check_ticket.py" in text
        assert ".claude/skills/ticket/scripts/check_plan.py" in text

    def test_ticket_run_phases_are_unchanged(self) -> None:
        assert phase_titles(self.RUN) == ["Gate", "Waves", "Verify", "Review", "Finish"]

    def test_ticket_run_checks_the_plan_at_the_gate(self) -> None:
        assert ".claude/skills/ticket/scripts/check_plan.py" in repo_text(self.RUN)

    def test_ticket_run_reviewer_returns_a_note_written_to_review_md(self) -> None:
        text = repo_text(self.RUN)
        match = re.search(r"const REVIEW =.*?(?=^const )", text, re.DOTALL | re.MULTILINE)
        assert match
        block = match.group(0)
        assert "note:" in block
        lists = re.findall(r"required:\s*\[([^\]]*)\]", block)
        assert lists
        assert "'note'" in lists[-1]
        assert "REVIEW.md" in text
        assert ".claude/skills/ticket/templates/REVIEW.md" in text

    def test_ticket_run_makes_no_intermediate_commit(self) -> None:
        text = repo_text(self.RUN)
        assert "Commit with the message" not in text
        assert "merge ticket/" not in text
        assert "merge feature/" not in text
        for command in ("start", "handoff", "integrate", "status", "prepare", "finish", "diff", "docs"):
            assert f"ticket_tree.py {command}" in text, command

    def test_ticket_run_workers_report_decisions_for_implementation_md(self) -> None:
        text = repo_text(self.RUN)
        match = re.search(r"const RESULT =.*?(?=^const )", text, re.DOTALL | re.MULTILINE)
        assert match
        assert "'decisions'" in match.group(0)
        assert "agentType: 'explainer'" in text
        assert "IMPLEMENTATION.md" in text

    @pytest.mark.parametrize("name", ["EXPLAIN.md", "IMPLEMENTATION.md", "REVIEW.md", "TICKET.md"])
    def test_every_ticket_document_has_a_template(self, name: str) -> None:
        assert repo_text(f".claude/skills/ticket/templates/{name}")

    def test_the_explain_template_holds_the_generated_changes_table(self) -> None:
        text = repo_text(".claude/skills/ticket/templates/EXPLAIN.md")
        assert "<!-- changes -->" in text
        assert "<!-- /changes -->" in text

    def test_the_rules_hold_tkt_14(self) -> None:
        assert '<a id="tkt-14"></a>[**TKT-14**](../../docs/harness/rules/tkt-14.md)' in repo_text(
            ".claude/rules/tickets.md"
        )
        assert repo_text("docs/harness/rules/tkt-14.md").startswith('# <a id="tkt-14"></a>TKT-14: ')

    def test_ticket_run_applies_the_start_rule_at_the_gate(self) -> None:
        text = repo_text(self.RUN)
        assert "python3 .claude/scripts/tickets/tickets.py check --ticket" in text
        assert "--force" in text

    def test_ticket_run_works_in_the_ticket_s_own_worktree(self) -> None:
        text = repo_text(self.RUN)
        assert "home:" in text
        assert "inHome(" in text
        assert text.count("inHome(") >= 8

    def test_ticket_run_moves_the_ticket_on_the_board_and_publishes_it(self) -> None:
        text = repo_text(self.RUN)
        assert "board.py move --ticket ${ID} --status running" in text
        assert "pull_request" in text
        assert "feature/tickets" in text
        assert "only its own files" in text

    def test_ticket_plan_pins_the_task_ids_and_full_interfaces(self) -> None:
        text = repo_text(self.PLAN)
        task_id = "{ type: 'string', pattern: TASK_ID_PATTERN }"
        assert "const TASK_ID_PATTERN = '^K\\\\d{2,}$'" in text
        assert f"id: {task_id}," in text
        assert f"depends_on: {{ type: 'array', items: {task_id} }}," in text
        assert "Number the tasks K01, K02" in text
        assert "write every interface in full" in text
        assert "Write every files entry as a normalised path from the repository root" in text
        assert "Name every folder of a files entry below src/hscaffold/ and tests/ with one singular word" in text

    def test_ticket_plan_moves_the_ticket_to_planned(self) -> None:
        assert "board.py move --ticket ${ID} --status planned" in repo_text(self.PLAN)

    @pytest.mark.parametrize(
        "rule",
        [
            "tkt-15",
            "tkt-16",
            "tkt-17",
            "tkt-18",
            "tkt-19",
            "tkt-20",
            "tkt-21",
            "tkt-22",
            "tkt-23",
            "tkt-24",
            "tkt-25",
            "tkt-26",
        ],
    )
    def test_the_rules_hold_gitflow_parallel_tickets_and_the_board(self, rule: str) -> None:
        text = repo_text(".claude/rules/tickets.md")
        assert f'<a id="{rule}"></a>[**{rule.upper()}**](../../docs/harness/rules/{rule}.md)' in text
        assert repo_text(f"docs/harness/rules/{rule}.md").startswith(f'# <a id="{rule}"></a>{rule.upper()}: ')

    @pytest.mark.parametrize(("skill", "workflow"), [("issue-plan", "ticket-plan"), ("issue-run", "ticket-run")])
    def test_a_group_skill_runs_its_workflow_and_watches_the_group(self, skill: str, workflow: str) -> None:
        text = repo_text(f".claude/skills/{skill}/SKILL.md")
        assert f"`{workflow}`" in text
        assert "python3 .claude/scripts/tickets/tickets.py watch <refs> --every 120" in text
        assert "python3 .claude/scripts/tickets/tickets.py resolve <refs>" in text

    def test_only_the_person_approves_a_group(self) -> None:
        text = repo_text(".claude/skills/issue-plan/SKILL.md")
        assert "Never run the `tickets-approve` skill on your own initiative" in text

    def test_the_readme_explains_how_to_run_tickets_and_groups(self) -> None:
        text = repo_text("README.md")
        assert "## 🎫 Working on tickets" in text
        for command in ("/ticket-run", "/issue-plan", "/issue-run", "/tickets-approve", "/tickets-prune"):
            assert command in text

    @pytest.mark.parametrize("agent", ["planner", "ticket-writer", "reviewer", "frontend-implementer"])
    def test_the_agents_that_build_and_check_screens_know_tkt_21(self, agent: str) -> None:
        assert "TKT-21" in repo_text(f".claude/agents/{agent}.md")

    def test_the_ticket_template_asks_a_front_end_ticket_for_its_screens(self) -> None:
        text = repo_text(".claude/skills/ticket/templates/TICKET.md")
        assert "➖ No screen" in text  # noqa: RUF001
        assert "TKT-21" in text

    def test_ticket_plan_and_ticket_run_refuse_a_ticket_already_done(self) -> None:
        assert "python3 .claude/scripts/tickets/tickets.py done --ticket" in repo_text(self.PLAN)
        assert "python3 .claude/scripts/tickets/tickets.py check --ticket" in repo_text(self.RUN)
        assert "already done" in repo_text(self.RUN)

    @pytest.mark.parametrize("workflow", [".claude/workflows/ticket-run.js", ".claude/workflows/ticket-plan.js"])
    def test_a_command_run_exactly_goes_to_the_runner_and_the_exit_code_decides(self, workflow: str) -> None:
        text = repo_text(workflow)
        assert "agentType: 'runner'" in text
        assert "step.exit_code === expect.exit" in text
        for call in text.split("agentType: 'verifier'")[1:]:
            assert "VERDICT" in call.split("}")[0], "the verifier only runs checks.py and returns a VERDICT"

    def test_the_start_rule_is_run_by_the_runner_never_the_verifier(self) -> None:
        text = repo_text(self.RUN)
        steps = text.split("const GATE_STEPS = [", 1)[1].split("]\n", 1)[0]
        assert "tickets/tickets.py check --ticket" in steps
        assert "const gate = await runSteps('', GATE_STEPS" in text
        assert "const startRule = verdictOf(gate.start, { exit: 0, quiet: false })" in text
        assert "verifier" not in steps

    @pytest.mark.parametrize("path", [PLAN, RUN])
    def test_the_runner_gets_one_command_with_its_folder_as_a_cd_and_never_a_sentence(self, path: str) -> None:
        text = repo_text(path)
        assert "async function runExactly(dir, command, expect, opts)" in text
        assert "async function runSteps(dir, steps, opts)" in text
        assert "cd ${JSON.stringify(dir)} && " in text
        assert "work from there" not in text
        assert "From the repository root" not in text

    @pytest.mark.parametrize("path", [PLAN, RUN])
    def test_the_exit_code_is_the_one_the_command_prints(self, path: str) -> None:
        text = repo_text(path)
        assert "const EXIT_MARK = 'HS_EXIT_CODE='" in text
        assert 'HS_E_${step.name}=$?; echo "${EXIT_MARK}${step.name}:$HS_E_${step.name}"' in text
        assert "const passed = step.exit_code === expect.exit" in text
        assert "const parsed = parseSteps(lines, steps.map(s => s.name), ran ? ran.exit_code : null)" in text

    def test_ticket_run_does_not_hand_the_where_prefix_to_the_runner(self) -> None:
        text = repo_text(self.RUN)
        assert "runExactly(WHERE" not in text
        assert "const WHERE" not in text
        assert "runExactly(HOME, `python3 .claude/scripts/tickets/ticket_tree.py docs" in text
        assert "{ name: 'plan', command: `python3 .claude/skills/ticket/scripts/check_plan.py ${ID}` }" in text

    def test_a_task_blocked_only_by_files_of_later_waves_counts_as_done(self) -> None:
        text = repo_text(self.RUN)
        assert "function laterOnly(r, w)" in text
        assert "routed.every(x => x.kept.length > 0 && !x.sent.length && !x.unowned.length)" in text
        assert "(await runTasks(waveTasks, 'Waves')).map(r => laterOnly(r, w))" in text
        assert "concat(again.map(r => laterOnly(r, w)))" in text
        assert "does not block you" in text

    def test_a_bare_folder_gets_no_owner_and_the_verify_loop_stops_without_one(self) -> None:
        text = repo_text(self.RUN)
        assert "if (!namesAFile(f)) return []" in text
        assert "const owned = fixable.filter(f => ownersOf(f).length > 0)" in text
        assert "no failure has an owner" in text
        assert "await fixRound([...owned, ...toJudge], 'Verify')" in text

    def test_environment_failures_do_not_stop_the_fix_of_the_other_failures(self) -> None:
        text = repo_text(self.RUN)
        assert "const fixable = offendersOf(verdict.failures.filter(f => !f.environment))" in text
        assert "if (!fixable.length)" in text
        assert "verdict.failures.some(f => f.environment)) {" not in text

    def test_a_finding_with_several_owners_becomes_one_fix_task_owning_all_their_files(self) -> None:
        text = repo_text(self.RUN)
        assert "function mergeTasks(list)" in text
        assert "files: [...new Set(uniq.flatMap(t => t.files))]" in text
        assert "agent: uniq[0].agent" in text
        assert "function groupFixes(items)" in text
        assert "a.files.some(f => b.files.includes(f))" in text
        assert "const groups = groupFixes(items)" in text

    def test_the_reviewer_names_every_file_the_fix_must_change(self) -> None:
        text = repo_text(self.RUN)
        assert text.count("name every file the fix must change, tests included") == 2

    def test_findings_on_ticket_md_and_plan_md_go_to_the_ticket_writer_and_the_scribe(self) -> None:
        text = repo_text(self.RUN)
        assert "const DOC_OWNERS = { 'TICKET.md': 'ticket-writer', 'PLAN.md': 'scribe' }" in text
        assert "docs\\/tickets\\/[^/]+\\/(TICKET\\.md|PLAN\\.md)$" in text
        assert "const doc = docOwnerOf(item)" in text
        assert "if (doc) return [doc]" in text
        assert "if (g.task.direct)" in text

    def test_the_integrator_puts_the_refused_files_in_blocked_and_the_workflow_logs_them(self) -> None:
        text = repo_text(self.RUN)
        assert 'a list "refused"' in text
        assert "Put every entry of it in blocked" in text
        assert "blocked or refused:" in text

    @pytest.mark.parametrize(
        ("path", "is_file"),
        [
            ("tests", False),
            ("backend/models/tests", False),
            ("backend/platform/tests/image/test_image.py", True),
            ("backend/platform/Dockerfile", True),
            ("frontend/backoffice/Dockerfile", True),
            ("infra/compose/Containerfile.dev", True),
            ("Makefile", True),
        ],
    )
    def test_a_file_without_an_extension_such_as_a_dockerfile_gets_an_owner(self, path: str, is_file: bool) -> None:
        text = repo_text(self.RUN)
        source = re.search(r"^function namesAFile\(f\) \{\n.*?^\}", text, re.MULTILINE | re.DOTALL)
        assert source is not None
        script = f"{source.group(0)}\nprocess.stdout.write(String(namesAFile({json.dumps(path)})))"
        result = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
        assert result.stdout == str(is_file).lower()
