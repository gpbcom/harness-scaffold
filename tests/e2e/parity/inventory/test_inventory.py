from __future__ import annotations

import json
import re
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

import pytest

from tests.e2e.parity.inventory.inventory import BootstrapInventory
from tests.e2e.parity.inventory.item import InventoryItem


class TestBootstrapInventory:
    COMMANDS_FILE: ClassVar[str] = ".claude/rules/command-skills.json"
    MAIN: ClassVar[str] = 'import sys\n\nif __name__ == "__main__":\n    sys.exit(0)\n'
    SCRIPTS: ClassVar[Tuple[str, ...]] = (
        ".claude/hooks/x.py",
        ".claude/scripts/a/b.py",
        ".claude/skills/s/scripts/y.py",
        ".claude/workflows/ticket-run.js",
        ".github/scripts/r/z.py",
    )

    def _write(self, root: Path, name: str, text: str) -> None:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()}

    def _items(self, source: str, names: Tuple[str, ...]) -> List[InventoryItem]:
        return [InventoryItem(source, name) for name in names]

    @pytest.fixture
    def sample(self, tmp_path: Path) -> Path:
        for name in ("tkt-10.md", "tkt-2.md", "tkt-1.md", "README.md", "tkt-3.md.bak", "old-tkt-4.md"):
            self._write(tmp_path, f"docs/harness/rules/{name}", "# A rule\n")
        commands = {"commands": [{"skill": "tickets-list"}, {"skill": "tickets-approve"}]}
        self._write(tmp_path, self.COMMANDS_FILE, json.dumps(commands))
        for name in self.SCRIPTS:
            if name.endswith(".py"):
                self._write(tmp_path, name, self.MAIN)
        self._write(tmp_path, ".claude/scripts/pkg/helper.py", "class Helper:\n    pass\n")
        nested = 'class Nested:\n    def run(self) -> None:\n        if __name__ == "__main__":\n            pass\n'
        self._write(tmp_path, ".claude/scripts/pkg/nested.py", nested)
        self._write(tmp_path, ".claude/workflows/ticket-run.js", "export const meta = {}\n")
        self._write(tmp_path, ".claude/workflows/notes.txt", "Notes.\n")
        self._write(tmp_path, ".claude/workflows/old/ticket-old.js", "export const meta = {}\n")
        return tmp_path

    def test_the_rules_are_sorted_by_number_and_the_readme_is_left_out(self, sample: Path) -> None:
        assert BootstrapInventory(sample).rules() == self._items("rule", ("TKT-1", "TKT-2", "TKT-10"))

    def test_the_commands_are_the_skills_in_file_order(self, sample: Path) -> None:
        assert BootstrapInventory(sample).commands() == self._items("command", ("tickets-list", "tickets-approve"))

    def test_the_scripts_are_the_entry_points_and_the_workflows_as_sorted_paths(self, sample: Path) -> None:
        assert BootstrapInventory(sample).scripts() == self._items("script", self.SCRIPTS)

    def test_the_items_are_the_rules_then_the_commands_then_the_scripts(self, sample: Path) -> None:
        inventory = BootstrapInventory(sample)

        assert inventory.items() == inventory.rules() + inventory.commands() + inventory.scripts()
        assert len(inventory.items()) == 3 + 2 + len(self.SCRIPTS)

    def test_an_empty_root_holds_nothing(self, tmp_path: Path) -> None:
        inventory = BootstrapInventory(tmp_path)

        assert inventory.rules() == []
        assert inventory.commands() == []
        assert inventory.scripts() == []
        assert inventory.items() == []

    @pytest.mark.parametrize(
        "text",
        [
            "not json",
            "{}",
            '{"commands": {"skill": "tickets-list"}}',
            '{"commands": [{"command": "python3 tickets.py list"}]}',
            '{"commands": [{"skill": ""}]}',
            '{"commands": [{"skill": 3}]}',
        ],
    )
    def test_a_commands_file_that_cannot_be_read_is_refused_by_name(self, tmp_path: Path, text: str) -> None:
        self._write(tmp_path, self.COMMANDS_FILE, text)

        with pytest.raises(ValueError, match=re.escape(self.COMMANDS_FILE)):
            BootstrapInventory(tmp_path).commands()

    def test_listing_the_items_changes_no_byte_of_the_bootstrap(self, sample: Path) -> None:
        before = self._snapshot(sample)

        BootstrapInventory(sample).items()

        assert self._snapshot(sample) == before

    def test_the_inventory_of_this_repository_holds_its_rules_commands_and_scripts(self) -> None:
        root = Path(__file__).resolve().parents[4]
        inventory = BootstrapInventory(root)
        pages = list((root / "docs/harness/rules").glob("tkt-*.md"))
        commands = json.loads((root / self.COMMANDS_FILE).read_text(encoding="utf-8"))["commands"]
        scripts = {item.item for item in inventory.scripts()}

        assert pages
        assert len(inventory.rules()) == len(pages)
        assert inventory.commands() == self._items("command", tuple(entry["skill"] for entry in commands))
        assert {
            ".claude/scripts/tickets/plan.py",
            ".claude/hooks/guard_git.py",
            ".github/scripts/releases/close_done.py",
            ".claude/workflows/ticket-plan.js",
            ".claude/workflows/ticket-run.js",
        } <= scripts
