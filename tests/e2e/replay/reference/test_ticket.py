from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

import pytest
import yaml
from pydantic import JsonValue

from tests.e2e.benchmark.contender.command import PlannedCommand
from tests.e2e.replay.reference.ticket import FrozenTicket


class TestFrozenTicket:
    SHIPPED: ClassVar[Tuple[str, ...]] = ("reading", "archive", "monthly")
    APPROVED_PLAN: ClassVar[str] = "# Plan\n\n**Plan:** 🟢 Approved\n"
    TREE: ClassVar[str] = "0123456789abcdef0123456789abcdef01234567"

    def _document(self) -> Dict[str, JsonValue]:
        return {
            "id": "T9.01",
            "sample": "existing",
            "start-tree": self.TREE,
            "steps": [
                {"step": "set-up", "kind": "command", "run": ["cp", "{ticket}/harness.yaml"], "interventions": 0},
                {"step": "run", "kind": "agent", "run": ["{engine}", "ticket", "run", "{id}"], "interventions": 1},
            ],
            "done-check": [{"name": "acceptance", "run": ["python3", "-m", "pytest", "{acceptance}"]}],
        }

    def _write(self, folder: Path, relative: str, text: str) -> None:
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _frozen(self, root: Path, document: Dict[str, JsonValue]) -> FrozenTicket:
        folder = root / "sample-ticket"
        self._write(folder, "ticket.yaml", yaml.safe_dump(document, sort_keys=False))
        self._write(folder, "TICKET.md", "# Ticket\n")
        self._write(folder, "PLAN.md", self.APPROVED_PLAN)
        self._write(folder, "harness.yaml", "project:\n  name: demo\n")
        self._write(folder, "spec/second.md", "# Second\n")
        self._write(folder, "spec/first.md", "# First\n")
        self._write(folder, "spec/notes.txt", "Not a page.\n")
        self._write(folder, "start/src/extra/extra-thing.py.txt", "VALUE = 1\n")
        self._write(folder, "start/doc/notes.md.txt", "Notes.\n")
        self._write(folder, "acceptance/test-extra-thing.py.txt", "def test_it() -> None:\n    pass\n")
        return FrozenTicket("sample-ticket", root)

    def _git(self, project: Path, *arguments: str) -> str:
        environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        command = ["git", "-C", str(project), *arguments]
        return subprocess.run(command, env=environment, capture_output=True, text=True, check=True).stdout

    def _files(self, root: Path) -> List[str]:
        return sorted(path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file())

    def test_the_shipped_tickets_are_read_from_the_folder_of_the_module(self) -> None:
        ticket = FrozenTicket("reading")

        assert Path(__file__).resolve().parent == FrozenTicket.FOLDER
        assert ticket.name == "reading"
        assert ticket.folder == FrozenTicket.FOLDER / "reading"
        assert ticket.document["id"] == "T1.01"

    def test_each_accessor_reads_its_key(self, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path, self._document())

        assert ticket.folder == tmp_path / "sample-ticket"
        assert ticket.document == self._document()
        assert ticket.ticket_id() == "T9.01"
        assert ticket.sample() == "existing"
        assert ticket.start_tree() == self.TREE

    def test_each_step_is_a_planned_command(self, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path, self._document())

        assert ticket.steps() == [
            PlannedCommand("set-up", "command", ["cp", "{ticket}/harness.yaml"], 0),
            PlannedCommand("run", "agent", ["{engine}", "ticket", "run", "{id}"], 1),
        ]

    def test_each_done_check_is_a_command_without_intervention(self, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path, self._document())

        assert ticket.done_check() == [
            PlannedCommand("acceptance", "command", ["python3", "-m", "pytest", "{acceptance}"], 0)
        ]

    def test_the_specifications_are_the_markdown_pages_in_order(self, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path, self._document())

        assert ticket.specifications() == [ticket.folder / "spec" / "first.md", ticket.folder / "spec" / "second.md"]

    def test_a_missing_descriptor_is_refused_by_its_path(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match="absent"):
            FrozenTicket("absent", tmp_path)

    @pytest.mark.parametrize("text", ["", "- id\n- sample\n", "just a sentence\n"])
    def test_a_descriptor_that_is_no_mapping_is_refused_by_its_path(self, text: str, tmp_path: Path) -> None:
        self._write(tmp_path / "broken", "ticket.yaml", text)

        with pytest.raises(ValueError, match="broken"):
            FrozenTicket("broken", tmp_path)

    @pytest.mark.parametrize("value", ["9.01", "T9.1", "T9.001", "t9.01", "T9.01 ", None])
    def test_an_id_that_is_no_roadmap_id_is_refused(self, value: JsonValue, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path, {**self._document(), "id": value})

        with pytest.raises(ValueError, match=r"(?i)\bid\b"):
            ticket.ticket_id()

    @pytest.mark.parametrize("value", ["legacy", "", None])
    def test_an_unknown_sample_is_refused(self, value: JsonValue, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path, {**self._document(), "sample": value})

        with pytest.raises(ValueError, match=r"(?i)sample"):
            ticket.sample()

    @pytest.mark.parametrize("value", ["a" * 39, "a" * 41, "A" * 40, "g" * 40, None])
    def test_a_start_tree_that_is_no_tree_id_is_refused(self, value: JsonValue, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path, {**self._document(), "start-tree": value})

        with pytest.raises(ValueError, match=r"(?i)start.tree"):
            ticket.start_tree()

    def test_a_complete_ticket_passes_the_check(self, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path, self._document())

        ticket.check()

    @pytest.mark.parametrize(
        ("removed", "named"),
        [
            (("TICKET.md",), r"TICKET\.md"),
            (("PLAN.md",), r"PLAN\.md"),
            (("harness.yaml",), r"harness\.yaml"),
            (("spec/first.md", "spec/second.md"), r"spec"),
        ],
    )
    def test_the_check_names_a_missing_file(self, removed: Tuple[str, ...], named: str, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path, self._document())
        for relative in removed:
            (ticket.folder / relative).unlink()

        with pytest.raises(ValueError, match=named):
            ticket.check()

    def test_the_check_refuses_a_plan_that_is_not_approved(self, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path, self._document())
        self._write(ticket.folder, "PLAN.md", "# Plan\n\n**Plan:** 🟡 Awaiting approval\n")

        with pytest.raises(ValueError, match=r"PLAN\.md"):
            ticket.check()

    @pytest.mark.parametrize(
        ("key", "value", "named"),
        [
            ("id", "T9", r"(?i)\bid\b"),
            ("sample", "legacy", r"(?i)sample"),
            ("start-tree", "abc", r"(?i)start.tree"),
            ("steps", [], r"(?i)step"),
            ("steps", [{"step": "run", "kind": "person", "run": ["x"], "interventions": 0}], r"(?i)kind"),
            ("steps", [{"step": "run", "kind": "agent", "run": ["x"], "interventions": -1}], r"(?i)intervention"),
            ("done-check", [], r"(?i)done.check"),
        ],
    )
    def test_the_check_names_a_wrong_descriptor_entry(
        self, key: str, value: JsonValue, named: str, tmp_path: Path
    ) -> None:
        ticket = self._frozen(tmp_path, {**self._document(), key: value})

        with pytest.raises(ValueError, match=named):
            ticket.check()

    @pytest.mark.parametrize("sample", ["new", "existing"])
    def test_a_start_lays_the_sample_the_ticket_and_its_files_in_one_clean_repository(
        self, sample: str, tmp_path: Path
    ) -> None:
        ticket = self._frozen(tmp_path / "frozen", {**self._document(), "sample": sample})
        target = tmp_path / "project"
        target.mkdir()

        project = ticket.start(target)

        tracked = self._git(project, "ls-files").splitlines()
        assert project == target
        assert self._git(project, "status", "--porcelain") == ""
        assert {
            "BRIEF.md",
            "docs/tickets/T9.01/TICKET.md",
            "docs/tickets/T9.01/PLAN.md",
            "docs/specs/first.md",
            "docs/specs/second.md",
            "src/extra/extra_thing.py",
            "doc/notes.md",
        } <= set(tracked)
        assert "docs/specs/notes.txt" not in tracked
        assert (project / "docs/tickets/T9.01/PLAN.md").read_text(encoding="utf-8") == self.APPROVED_PLAN
        assert (project / "src/extra/extra_thing.py").read_text(encoding="utf-8") == "VALUE = 1\n"

    def test_a_start_never_writes_to_the_repository_the_environment_names(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        ticket = self._frozen(tmp_path / "frozen", self._document())
        elsewhere = tmp_path / "elsewhere"
        monkeypatch.setenv("GIT_DIR", str(elsewhere))

        project = ticket.start(tmp_path / "project")

        assert (project / ".git").is_dir()
        assert not elsewhere.exists()

    def test_a_start_into_a_folder_that_is_not_empty_is_refused(self, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path / "frozen", self._document())
        target = tmp_path / "project"
        self._write(target, "notes.md", "Kept.\n")

        with pytest.raises(ValueError, match="project"):
            ticket.start(target)

        assert self._files(target) == ["notes.md"]

    def test_the_tree_is_the_tree_of_the_head_commit(self, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path / "frozen", self._document())
        project = ticket.start(tmp_path / "project")

        assert ticket.tree(project) == self._git(project, "rev-parse", "HEAD^{tree}").strip()

    def test_the_acceptance_tests_are_copied_under_their_stored_names(self, tmp_path: Path) -> None:
        ticket = self._frozen(tmp_path / "frozen", self._document())
        self._write(ticket.folder, "acceptance/notes.md", "Not copied.\n")
        target = tmp_path / "acceptance"
        target.mkdir()

        copied = ticket.acceptance(target)

        assert copied == target
        assert self._files(target) == ["test_extra_thing.py"]
        assert (target / "test_extra_thing.py").read_text(encoding="utf-8") == "def test_it() -> None:\n    pass\n"

    @pytest.mark.parametrize(
        ("name", "ticket_id", "sample"),
        [("reading", "T1.01", "new"), ("archive", "T1.02", "new"), ("monthly", "T1.03", "existing")],
    )
    def test_a_shipped_ticket_is_on_its_sample(self, name: str, ticket_id: str, sample: str) -> None:
        ticket = FrozenTicket(name)

        assert ticket.ticket_id() == ticket_id
        assert ticket.sample() == sample

    @pytest.mark.parametrize("name", SHIPPED)
    def test_a_shipped_ticket_passes_the_check(self, name: str) -> None:
        FrozenTicket(name).check()

    @pytest.mark.parametrize("name", SHIPPED)
    def test_a_shipped_ticket_starts_from_its_frozen_tree(self, name: str, tmp_path: Path) -> None:
        ticket = FrozenTicket(name)

        project = ticket.start(tmp_path / "project")

        assert ticket.tree(project) == ticket.start_tree()

    def test_the_archive_ticket_starts_with_a_reading_list(self, tmp_path: Path) -> None:
        project = FrozenTicket("archive").start(tmp_path / "project")

        assert (project / "src" / "reading" / "reading.py").is_file()
