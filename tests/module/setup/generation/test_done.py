from __future__ import annotations

import io
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.generation.generation import SetupGeneration

ROOT = Path("/home/dana/acme-api")
FILES = [("CLAUDE.md, .claude/", "the harness of Claude Code (project scope)")]
COMMANDS = [("uv sync", "check the Python skeleton"), ("uv run pytest", "run the tests")]
SKIPPED_ONE = [("GitHub Projects", "adapter not available yet")]
SKIPPED_TWO = [*SKIPPED_ONE, ("Docs site", "no theme chosen")]
PROBLEMS = [("The check found a missing file", "Run `hscaffold upgrade`."), ("A hook is not executable", "")]


def a_generation(probe: ModeProbe) -> SetupGeneration:
    roots = ScopeRoots(project=ROOT, home=ROOT.parent)
    return SetupGeneration(roots, engine_version="0.1.0", console=TerminalConsole(probe=probe))


def a_plain_generation() -> Tuple[SetupGeneration, io.StringIO]:
    output = io.StringIO()
    probe = ModeProbe(environment={"NO_COLOR": "1"}, stdout=output)
    return a_generation(probe), output


def shown(
    skipped: Optional[Sequence[Tuple[str, str]]] = None,
    problems: Optional[Sequence[Tuple[str, str]]] = None,
) -> Tuple[ExitCode, str]:
    generation, output = a_plain_generation()
    code = generation.show_done("acme-api", 94, 4.1, skipped or [], FILES, COMMANDS, problems or [])
    return code, output.getvalue()


class TestGenerationDone:
    def test_a_healthy_setup_prints_its_title_and_result_line(self) -> None:
        code, text = shown(skipped=SKIPPED_ONE)
        assert "Setup finished: acme-api" in text
        assert "94 files written in 4.1 s" in text
        assert "healthy" in text
        assert code == ExitCode.SUCCESS

    def test_the_files_block_lists_the_replay_file_the_manifest_and_each_row(self) -> None:
        _, text = shown()
        assert "harness.yaml" in text
        assert "hscaffold init --config harness.yaml" in text
        assert ".hscaffold/" in text
        assert "the manifest of the managed files" in text
        assert "CLAUDE.md, .claude/" in text
        assert "the harness of Claude Code (project scope)" in text

    def test_the_next_steps_come_in_order_after_the_cd_line(self) -> None:
        _, text = shown()
        start = text.index("Next steps")
        markers = [
            f"cd {ROOT}",
            "uv sync",
            "uv run pytest",
            "git add -A && git commit -m",
            "the first commit is yours",
            "Set the credentials your adapters need",
            "hscaffold doctor",
        ]
        positions = [text.index(marker, start) for marker in markers]
        assert positions == sorted(positions)

    def test_the_next_steps_are_numbered_from_one(self) -> None:
        _, text = shown()
        for number in range(1, 7):
            assert f"{number}." in text

    def test_the_commit_line_is_advice_with_the_message_in_double_quotes(self) -> None:
        _, text = shown()
        assert 'git add -A && git commit -m "Set up the harness"' in text

    def test_the_skipped_block_is_absent_without_skipped_steps(self) -> None:
        _, text = shown()
        assert "Skipped" not in text
        assert "0 steps skipped" in text

    @pytest.mark.parametrize(
        ("skipped", "count"),
        [(SKIPPED_ONE, "1 step skipped"), (SKIPPED_TWO, "2 steps skipped")],
    )
    def test_the_result_line_counts_the_skipped_steps(self, skipped: List[Tuple[str, str]], count: str) -> None:
        _, text = shown(skipped=skipped)
        assert count in text

    def test_each_skipped_step_prints_its_title_and_reason(self) -> None:
        _, text = shown(skipped=SKIPPED_TWO)
        assert "Skipped" in text
        assert "GitHub Projects: adapter not available yet." in text
        assert "Docs site: no theme chosen." in text

    def test_problems_change_the_title_and_the_verdict(self) -> None:
        _, text = shown(problems=PROBLEMS)
        assert "Setup finished with problems: acme-api" in text
        assert "doctor`: with problems." in text

    def test_each_problem_prints_with_its_fix_when_it_has_one(self) -> None:
        _, text = shown(problems=PROBLEMS)
        assert "Problems" in text
        assert "The check found a missing file" in text
        assert "Run `hscaffold upgrade`." in text
        assert "A hook is not executable" in text

    def test_problems_give_the_failure_exit_code(self) -> None:
        code, _ = shown(problems=PROBLEMS)
        assert code == ExitCode.FAILURE

    def test_a_healthy_setup_has_no_problems_block(self) -> None:
        _, text = shown()
        assert "Problems" not in text
        assert "with problems" not in text

    def test_the_plain_output_holds_no_escape_code(self) -> None:
        _, text = shown(skipped=SKIPPED_ONE, problems=PROBLEMS)
        assert "\x1b" not in text

    def test_the_rich_output_holds_escape_codes(self, monkeypatch: pytest.MonkeyPatch) -> None:
        output = io.StringIO()
        monkeypatch.setattr(output, "isatty", lambda: True)
        stdin = io.StringIO()
        monkeypatch.setattr(stdin, "isatty", lambda: True)
        probe = ModeProbe(environment={"COLUMNS": "100", "TERM": "xterm-256color"}, stdout=output, stdin=stdin)
        generation = a_generation(probe)
        generation.show_done("acme-api", 94, 4.1, [], FILES, COMMANDS, [])
        assert "\x1b" in output.getvalue()
        assert "Setup finished: acme-api" in output.getvalue()
