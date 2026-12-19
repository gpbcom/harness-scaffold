from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.extension.pack.generic.proposal.proposal import CommandProposer
from hscaffold.model.core.config.language.config import LanguageConfig
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class TestCommandProposer:
    ORDER = ["install", "format", "lint", "typecheck", "test"]
    WORKFLOW = "jobs:\n  b:\n    steps:\n      - run: npm run lint\n      - run: npm test\n"

    def _project(self, folder: Path) -> None:
        (folder / "package.json").write_text('{\n  "scripts": {\n    "test": "vitest"\n  }\n}\n', encoding="utf-8")
        (folder / "go.mod").write_text("module x\n", encoding="utf-8")
        workflows = folder / ".github" / "workflows"
        workflows.mkdir(parents=True)
        (workflows / "ci.yml").write_text(self.WORKFLOW, encoding="utf-8")

    def _rows(self, proposals: List[CommandProposal]) -> List[Tuple[str, str, str, str, int]]:
        return [(p.name.value, p.command, p.working_folder, p.file, p.line) for p in proposals]

    def _snapshot(self, folder: Path) -> Dict[str, bytes]:
        found = {}
        for path in sorted(folder.rglob("*")):
            found[path.relative_to(folder).as_posix()] = path.read_bytes() if path.is_file() else b"<folder>"
        return found

    def test_there_is_one_proposal_per_command_in_the_order_of_the_five_names(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        proposals = CommandProposer().propose(tmp_path)
        assert [p.name.value for p in proposals] == self.ORDER

    def test_the_scripts_win_over_the_steps_and_the_steps_over_the_marker_files(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        workflow = ".github/workflows/ci.yml"
        assert self._rows(CommandProposer().propose(tmp_path)) == [
            ("install", "npm install", ".", "package.json", 1),
            ("format", "gofmt -w .", ".", "go.mod", 1),
            ("lint", "npm run lint", ".", workflow, 4),
            ("typecheck", "go build ./...", ".", "go.mod", 1),
            ("test", "npm run test", ".", "package.json", 3),
        ]

    def test_a_project_with_only_a_marker_gets_the_marker_commands(self, tmp_path: Path) -> None:
        (tmp_path / "Cargo.toml").write_text("[package]\n", encoding="utf-8")
        assert [p.command for p in CommandProposer().propose(tmp_path)] == [
            "cargo fetch",
            "cargo fmt",
            "cargo clippy",
            "cargo check",
            "cargo test",
        ]

    def test_an_empty_folder_gives_no_proposal(self, tmp_path: Path) -> None:
        assert CommandProposer().propose(tmp_path) == []

    def test_two_calls_give_equal_answers(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        proposer = CommandProposer()
        assert proposer.propose(tmp_path) == proposer.propose(tmp_path)

    def test_the_folder_holds_the_same_bytes_before_and_after(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        before = self._snapshot(tmp_path)
        CommandProposer().propose(tmp_path)
        assert self._snapshot(tmp_path) == before

    def test_the_entry_holds_the_confirmed_proposals_only(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        proposals = CommandProposer().propose(tmp_path)
        confirmed = [p for p in proposals if p.name.value in ("lint", "test")]
        entry = GenericPack().entry(confirmed)
        assert entry.model_dump() == {
            "id": "generic",
            "commands": {
                "lint": {"command": "npm run lint", "working-folder": "."},
                "test": {"command": "npm run test", "working-folder": "."},
            },
        }

    def test_nothing_confirmed_gives_the_bare_generic_entry(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        CommandProposer().propose(tmp_path)
        assert GenericPack().entry([]) == LanguageConfig(id="generic")

    def test_no_file_is_written_before_or_after_the_confirmation(self, tmp_path: Path) -> None:
        self._project(tmp_path)
        before = self._snapshot(tmp_path)
        proposals = CommandProposer().propose(tmp_path)
        assert self._snapshot(tmp_path) == before
        GenericPack().entry(proposals[:2])
        assert self._snapshot(tmp_path) == before

    @pytest.mark.parametrize("count", [0, 1, 5])
    def test_the_entry_holds_as_many_commands_as_were_confirmed(self, tmp_path: Path, count: int) -> None:
        (tmp_path / "go.mod").write_text("module x\n", encoding="utf-8")
        proposals = CommandProposer().propose(tmp_path)
        dumped = GenericPack().entry(proposals[:count]).model_dump()
        assert dumped == "generic" if count == 0 else len(dumped["commands"]) == count
