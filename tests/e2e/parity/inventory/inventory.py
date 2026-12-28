from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import ClassVar, List, Tuple

# First-party imports
from tests.e2e.parity.inventory.item import InventoryItem


class BootstrapInventory:
    """What the bootstrap harness holds: its TKT rules, its commands, its scripts and its workflows.

    Attributes:
        RULES_FOLDER (ClassVar[str]): The folder of the rule pages, from the repository root.
        RULE_FILE (ClassVar[re.Pattern[str]]): The file name of a rule page, its number as the first group.
        COMMANDS_FILE (ClassVar[str]): The list of the commands the person runs, from the repository root.
        SCRIPT_ROOTS (ClassVar[Tuple[str, ...]]): The folders searched for command files, at any depth.
        WORKFLOWS_FOLDER (ClassVar[str]): The folder of the workflows, from the repository root.
        MAIN_LINE (ClassVar[str]): The line that makes a Python file a command file.
        root (Path): The repository root.

    Notes:
        It only reads, and changes no file of the bootstrap (D34).
    """

    RULES_FOLDER: ClassVar[str] = "docs/harness/rules"
    RULE_FILE: ClassVar[re.Pattern[str]] = re.compile(r"tkt-(\d+)\.md")
    COMMANDS_FILE: ClassVar[str] = ".claude/rules/command-skills.json"
    SCRIPT_ROOTS: ClassVar[Tuple[str, ...]] = (".claude/scripts", ".claude/hooks", ".claude/skills", ".github/scripts")
    WORKFLOWS_FOLDER: ClassVar[str] = ".claude/workflows"
    MAIN_LINE: ClassVar[str] = 'if __name__ == "__main__":'

    def __init__(self, root: Path) -> None:
        """Keep the root of the repository to read.

        Args:
            root (Path): The repository root.
        """
        self.root = root

    ############################
    # Publicly Exposed Methods #
    ############################

    def rules(self) -> List[InventoryItem]:
        """List the TKT rules, one per rule page, in the order of their numbers.

        Returns:
            List[InventoryItem]: The rules, none when the folder is missing.
        """
        matches = (self.RULE_FILE.fullmatch(path.name) for path in (self.root / self.RULES_FOLDER).glob("*.md"))
        numbers = sorted((match.group(1) for match in matches if match), key=int)
        return [InventoryItem("rule", f"TKT-{number}") for number in numbers]

    def commands(self) -> List[InventoryItem]:
        """List the commands the person runs, by their skill names, in file order.

        Returns:
            List[InventoryItem]: The commands, none when the file is missing.

        Raises:
            ValueError: When the file is not valid JSON, has no ``commands`` list, or an entry has no skill name.
        """
        path = self.root / self.COMMANDS_FILE
        if not path.is_file():
            return []
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as error:
            raise ValueError(f"The file {self.COMMANDS_FILE} is not valid JSON.") from error
        entries = data.get("commands") if isinstance(data, dict) else None
        if not isinstance(entries, list):
            raise ValueError(f'The file {self.COMMANDS_FILE} has no "commands" list.')
        items: List[InventoryItem] = []
        for entry in entries:
            skill = entry.get("skill") if isinstance(entry, dict) else None
            if not isinstance(skill, str) or not skill:
                raise ValueError(f'An entry of {self.COMMANDS_FILE} has no non-empty "skill" name.')
            items.append(InventoryItem("command", skill))
        return items

    def scripts(self) -> List[InventoryItem]:
        """List the command files and the workflows, by their POSIX paths, sorted.

        Returns:
            List[InventoryItem]: The scripts and workflows, none for a missing folder.
        """
        paths = [
            path
            for folder in self.SCRIPT_ROOTS
            for path in (self.root / folder).rglob("*.py")
            if path.is_file() and self.MAIN_LINE in path.read_text(encoding="utf-8").splitlines()
        ]
        paths.extend(path for path in (self.root / self.WORKFLOWS_FOLDER).glob("*.js") if path.is_file())
        return [
            InventoryItem("script", name) for name in sorted(path.relative_to(self.root).as_posix() for path in paths)
        ]

    def items(self) -> List[InventoryItem]:
        """List everything the bootstrap holds: the rules, then the commands, then the scripts.

        Returns:
            List[InventoryItem]: Every item of the inventory.
        """
        return self.rules() + self.commands() + self.scripts()
