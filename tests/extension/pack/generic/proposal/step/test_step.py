from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.extension.pack.generic.proposal.step.step import StepProposalSource
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class TestStepProposalSource:
    GITHUB = (
        "name: ci\n"
        "on: push\n"
        "jobs:\n"
        "  build:\n"
        "    runs-on: ubuntu-latest\n"
        "    steps:\n"
        "      - uses: actions/checkout@v4\n"
        "      - run: npm install\n"
        "      - name: Format\n"
        "        working-directory: web\n"
        "        run: |\n"
        "          prettier --write .\n"
        "          npm run format\n"
        "      - run: cargo test\n"
    )

    def _rows(self, proposals: List[CommandProposal]) -> List[Tuple[str, str, str, str, int]]:
        return [(p.name.value, p.command, p.working_folder, p.file, p.line) for p in proposals]

    def _workflow(self, folder: Path, text: str, name: str = "ci.yml") -> None:
        target = folder / ".github" / "workflows"
        target.mkdir(parents=True, exist_ok=True)
        (target / name).write_text(text, encoding="utf-8")

    def _run_lines(self, lines: List[str]) -> str:
        body = "".join(f"      - run: {line}\n" for line in lines)
        return "jobs:\n  build:\n    steps:\n" + body

    def test_a_github_workflow_gives_its_commands_with_their_lines_and_folders(self, tmp_path: Path) -> None:
        self._workflow(tmp_path, self.GITHUB)
        workflow = ".github/workflows/ci.yml"
        assert self._rows(StepProposalSource().find(tmp_path)) == [
            ("install", "npm install", ".", workflow, 8),
            ("format", "npm run format", "web", workflow, 13),
            ("test", "cargo test", ".", workflow, 14),
        ]

    @pytest.mark.parametrize(("folder", "expected"), [("web/app", "web/app"), ("$ROOT/web", "."), ("/opt/web", ".")])
    def test_only_a_relative_working_directory_without_a_variable_is_kept(
        self, tmp_path: Path, folder: str, expected: str
    ) -> None:
        text = f"jobs:\n  b:\n    steps:\n      - working-directory: {folder}\n        run: npm test\n"
        self._workflow(tmp_path, text)
        assert [p.working_folder for p in StepProposalSource().find(tmp_path)] == [expected]

    def test_the_workflows_are_read_by_name_whatever_their_extension(self, tmp_path: Path) -> None:
        self._workflow(tmp_path, self._run_lines(["npm test"]), "b.yml")
        self._workflow(tmp_path, self._run_lines(["npm run lint"]), "a.yaml")
        files = [p.file for p in StepProposalSource().find(tmp_path)]
        assert files == [".github/workflows/a.yaml", ".github/workflows/b.yml"]

    def test_a_gitlab_file_gives_before_script_and_script_lines_in_file_order(self, tmp_path: Path) -> None:
        text = "stages: [test]\nbefore_script:\n  - npm install\nunit:\n  script:\n    - npm run lint\n    - npm test\n"
        (tmp_path / ".gitlab-ci.yml").write_text(text, encoding="utf-8")
        assert self._rows(StepProposalSource().find(tmp_path)) == [
            ("install", "npm install", ".", ".gitlab-ci.yml", 3),
            ("lint", "npm run lint", ".", ".gitlab-ci.yml", 6),
            ("test", "npm test", ".", ".gitlab-ci.yml", 7),
        ]

    def test_a_bitbucket_file_gives_its_script_lines(self, tmp_path: Path) -> None:
        text = "pipelines:\n  default:\n    - step:\n        script:\n          - npm install\n          - npm test\n"
        (tmp_path / "bitbucket-pipelines.yml").write_text(text, encoding="utf-8")
        assert self._rows(StepProposalSource().find(tmp_path)) == [
            ("install", "npm install", ".", "bitbucket-pipelines.yml", 5),
            ("test", "npm test", ".", "bitbucket-pipelines.yml", 6),
        ]

    @pytest.mark.parametrize(
        ("line", "name"),
        [
            ("make restore", "install"),
            ("cargo fmt", "format"),
            ("cargo clippy", "lint"),
            ("go vet ./...", "lint"),
            ("npm run type-check", "typecheck"),
            ("npm run check-types", "typecheck"),
            ("npm run typecheck", "typecheck"),
            ("npm run tests", "test"),
            ("make LINT", "lint"),
            ("pip install tests", "install"),
        ],
    )
    def test_a_line_is_named_after_the_first_word_of_the_table_it_holds(
        self, tmp_path: Path, line: str, name: str
    ) -> None:
        self._workflow(tmp_path, self._run_lines([line]))
        assert [(p.name.value, p.command) for p in StepProposalSource().find(tmp_path)] == [(name, line)]

    @pytest.mark.parametrize("line", ["uv run pytest", "npm run latest", "make fmtall", "uv sync", "npm run build"])
    def test_a_word_stuck_to_a_letter_or_a_digit_is_no_word(self, tmp_path: Path, line: str) -> None:
        self._workflow(tmp_path, self._run_lines([line]))
        assert StepProposalSource().find(tmp_path) == []

    @pytest.mark.parametrize(
        "line",
        [
            "npm test --token $FAKE_TOKEN",
            "npm run lint && npm test",
            "npm test | tee out.txt",
            "npm test > out.txt",
            'npm test "unclosed',
            "ruff format --check .",
            "sudo make install",
            "apt install tests",
            "apt-get install tests",
            "brew install tests",
            "choco install tests",
            "echo run the tests",
        ],
    )
    def test_each_kind_of_line_to_leave_out_is_left_out(self, tmp_path: Path, line: str) -> None:
        self._workflow(tmp_path, self._run_lines([line]))
        assert StepProposalSource().find(tmp_path) == []

    def test_a_line_left_out_does_not_hide_the_next_one(self, tmp_path: Path) -> None:
        self._workflow(tmp_path, self._run_lines(["npm test && npm run lint", "npm test"]))
        assert [(p.command, p.line) for p in StepProposalSource().find(tmp_path)] == [("npm test", 5)]

    def test_a_folder_without_ci_file_gives_nothing(self, tmp_path: Path) -> None:
        assert StepProposalSource().find(tmp_path) == []

    def test_a_file_that_cannot_be_parsed_warns_with_its_path_and_the_others_are_read(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        self._workflow(tmp_path, "a: [unclosed\n  - : :\n", "a.yml")
        self._workflow(tmp_path, self._run_lines(["npm test"]), "b.yml")
        with caplog.at_level("DEBUG"):
            found = StepProposalSource().find(tmp_path)
        assert [p.file for p in found] == [".github/workflows/b.yml"]
        warnings = [r for r in caplog.records if r.levelname == "WARNING"]
        assert len(warnings) == 1
        assert "a.yml" in warnings[0].getMessage()

    def test_a_link_that_leaves_the_folder_is_not_followed(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        outside = tmp_path / "outside"
        project = tmp_path / "project"
        outside.mkdir()
        project.mkdir()
        (outside / "real.yml").write_text(self._run_lines(["npm test"]), encoding="utf-8")
        (project / ".gitlab-ci.yml").symlink_to(outside / "real.yml")
        with caplog.at_level("DEBUG"):
            assert StepProposalSource().find(project) == []
        assert any(r.levelname == "WARNING" and ".gitlab-ci.yml" in r.getMessage() for r in caplog.records)

    def test_no_command_text_is_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        lines = ["npm run lint", "npm test --token $MADEUPTOKEN7788", "cargo test --features secretflag"]
        self._workflow(tmp_path, self._run_lines(lines))
        with caplog.at_level("DEBUG"):
            found = StepProposalSource().find(tmp_path)
        assert [p.command for p in found] == ["npm run lint", "cargo test --features secretflag"]
        for text in ("npm run lint", "MADEUPTOKEN7788", "secretflag", "cargo test"):
            assert text not in caplog.text

    def test_the_folder_is_left_as_it_was(self, tmp_path: Path) -> None:
        self._workflow(tmp_path, self.GITHUB)
        before = (tmp_path / ".github" / "workflows" / "ci.yml").read_bytes()
        StepProposalSource().find(tmp_path)
        assert (tmp_path / ".github" / "workflows" / "ci.yml").read_bytes() == before
        assert sorted(p.name for p in (tmp_path / ".github" / "workflows").iterdir()) == ["ci.yml"]
