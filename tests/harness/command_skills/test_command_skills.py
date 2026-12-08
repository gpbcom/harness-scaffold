"""Every harness command the person runs is a skill called from the chat, and nothing tells them to type it (TKT-34).

The commands are the data of ``.claude/rules/command-skills.json``, never a list of this test: a command added there
with its skill needs no change here (TKT-22).
"""

from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# Third-party imports
import pytest
import yaml

CommandEntry = Dict[str, Union[str, bool]]


class TestCommandSkills:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]
    CATALOGUE: ClassVar[str] = ".claude/rules/command-skills.json"
    PERSON_TEXTS: ClassVar[Tuple[str, ...]] = ("CLAUDE.md", "README.md", ".claude/rules/tickets.md")
    SKILLS: ClassVar[str] = ".claude/skills"
    SKILL_NAME: ClassVar[re.Pattern[str]] = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)+$")
    COMMANDS: ClassVar[List[CommandEntry]] = json.loads((ROOT / CATALOGUE).read_text(encoding="utf-8"))["commands"]

    def _catalogue(self, root: Path) -> List[CommandEntry]:
        commands: List[CommandEntry] = json.loads((root / self.CATALOGUE).read_text(encoding="utf-8"))["commands"]
        return commands

    def _script_and_action(self, entry: CommandEntry) -> Tuple[str, Optional[str]]:
        words = str(entry["command"]).split()
        return words[1], words[2] if len(words) > 2 else None

    def _line(self, entry: CommandEntry) -> str:
        return f"{entry['command']} {entry['arguments']}".rstrip()

    def _mention(self, entry: CommandEntry) -> re.Pattern[str]:
        script, action = self._script_and_action(entry)
        name = re.escape(Path(script).name)
        return re.compile(rf"\b{name}\s+{re.escape(action)}\b" if action else rf"\b{name}(?![\w.])")

    def _skill_problems(self, root: Path, entry: CommandEntry) -> List[str]:
        skill = str(entry["skill"])
        path = root / self.SKILLS / skill / "SKILL.md"
        if not path.is_file():
            return [f"{entry['command']} has no skill {self.SKILLS}/{skill}/SKILL.md"]
        text = path.read_text(encoding="utf-8")
        parts = text.split("---\n", 2)
        front = yaml.safe_load(parts[1]) if text.startswith("---\n") and len(parts) == 3 else None
        problems: List[str] = []
        if not isinstance(front, dict) or front.get("name") != skill or not str(front.get("description", "")).strip():
            problems.append(f"{skill}: its front matter does not hold its name and a description")
        if f"```bash\n   {self._line(entry)}\n   ```" not in text:
            problems.append(f"{skill}: it does not run its exact command, {self._line(entry)}")
        if "in full" not in text or "exit code is not 0" not in text:
            problems.append(f"{skill}: it does not relay the output in full and say what failed on an exit code not 0")
        if entry["confirmed"] and "asked in the chat" not in text:
            problems.append(f"{skill}: its command is confirmed, and it does not say the question is asked in the chat")
        return problems

    def _person_texts(self, root: Path) -> List[Path]:
        texts = [root / name for name in self.PERSON_TEXTS if (root / name).is_file()]
        return texts + sorted((root / self.SKILLS).glob("*/SKILL.md"))

    def _mention_problems(self, root: Path, commands: List[CommandEntry]) -> List[str]:
        problems: List[str] = []
        for path in self._person_texts(root):
            text = path.read_text(encoding="utf-8")
            for entry in commands:
                own = path.parent.name == entry["skill"] and path.name == "SKILL.md"
                if not own and self._mention(entry).search(text):
                    relative = path.relative_to(root).as_posix()
                    problems.append(f"{relative} names {entry['command']}: name the {entry['skill']} skill instead")
        return problems

    def _skill_text(self, entry: CommandEntry) -> str:
        confirmed = (
            "The hook asks the person first, and the question is asked in the chat.\n\n" if entry["confirmed"] else ""
        )
        return (
            f"---\nname: {entry['skill']}\ndescription: Run {entry['command']}.\n---\n\n{confirmed}"
            f"1. Run:\n\n   ```bash\n   {self._line(entry)}\n   ```\n\n"
            "2. Relay its output in full.\n3. When its exit code is not 0, say what failed.\n"
        )

    def _write_tree(self, root: Path, commands: List[CommandEntry], skills: List[CommandEntry]) -> None:
        (root / ".claude" / "rules").mkdir(parents=True)
        (root / self.CATALOGUE).write_text(json.dumps({"commands": commands}), encoding="utf-8")
        for entry in skills:
            folder = root / self.SKILLS / str(entry["skill"])
            folder.mkdir(parents=True)
            (folder / "SKILL.md").write_text(self._skill_text(entry), encoding="utf-8")

    def _problems(self, root: Path) -> List[str]:
        commands = self._catalogue(root)
        problems = [problem for entry in commands for problem in self._skill_problems(root, entry)]
        return problems + self._mention_problems(root, commands)

    def test_the_catalogue_names_one_kebab_case_skill_per_command_of_a_script_that_exists(self) -> None:
        skills = [str(entry["skill"]) for entry in self.COMMANDS]
        assert skills
        assert len(skills) == len(set(skills))
        for entry in self.COMMANDS:
            script, action = self._script_and_action(entry)
            stem = Path(script).stem.replace("_", "-")
            assert str(entry["command"]).startswith("python3 "), entry
            assert (self.ROOT / script).is_file(), entry
            assert self.SKILL_NAME.match(str(entry["skill"])), entry
            assert entry["skill"] == f"{stem}-{action}" if action else str(entry["skill"]).startswith(f"{stem}-"), entry
            assert isinstance(entry["confirmed"], bool), entry

    @pytest.mark.parametrize("entry", COMMANDS, ids=lambda entry: str(entry["skill"]))
    def test_each_command_has_its_skill_which_runs_that_exact_command(self, entry: CommandEntry) -> None:
        assert self._skill_problems(self.ROOT, entry) == []

    def test_no_person_facing_text_tells_the_person_to_type_a_command_of_the_catalogue(self) -> None:
        assert self._mention_problems(self.ROOT, self.COMMANDS) == []

    def test_a_catalogue_with_one_more_command_and_its_skill_needs_no_change_here(self, tmp_path: Path) -> None:
        commands = [
            *self.COMMANDS,
            {
                "skill": "tickets-next",
                "command": "python3 .claude/scripts/tickets/tickets.py next",
                "arguments": "<refs>",
                "confirmed": False,
            },
        ]
        self._write_tree(tmp_path, commands, commands)
        (tmp_path / "CLAUDE.md").write_text("Call the `tickets-next <refs>` skill.\n", encoding="utf-8")
        assert self._problems(tmp_path) == []

    def test_a_command_without_its_skill_is_found(self, tmp_path: Path) -> None:
        self._write_tree(tmp_path, self.COMMANDS, self.COMMANDS[1:])
        assert self._problems(tmp_path) == [
            f"{self.COMMANDS[0]['command']} has no skill {self.SKILLS}/{self.COMMANDS[0]['skill']}/SKILL.md"
        ]

    @pytest.mark.parametrize(
        ("field", "value", "expected"),
        [
            ("command", "python3 .claude/scripts/tickets/tickets.py approve --all", "does not run its exact command"),
            ("confirmed", True, "asked in the chat"),
        ],
        ids=["another command", "a confirmation not asked in the chat"],
    )
    def test_a_skill_that_does_not_wrap_its_command_as_the_rule_says_is_found(
        self, tmp_path: Path, field: str, value: Union[str, bool], expected: str
    ) -> None:
        entry = next(entry for entry in self.COMMANDS if not entry["confirmed"])
        self._write_tree(tmp_path, [{**entry, field: value}], [entry])
        problems = self._problems(tmp_path)
        assert len(problems) == 1
        assert expected in problems[0]

    @pytest.mark.parametrize(
        ("relative", "content"),
        [
            ("CLAUDE.md", "Run `python3 .claude/scripts/tickets/tickets.py approve <refs>`.\n"),
            (".claude/rules/tickets.md", "approved once with `tickets.py approve`.\n"),
            (".claude/skills/board/SKILL.md", "`tickets.py prune` removes them.\n"),
            ("README.md", "Push with `python3 .claude/scripts/github/publish.py --title <t>`.\n"),
        ],
        ids=["CLAUDE.md", "the index", "another skill", "the README"],
    )
    def test_a_text_that_tells_the_person_to_type_a_command_is_found(
        self, tmp_path: Path, relative: str, content: str
    ) -> None:
        self._write_tree(tmp_path, self.COMMANDS, self.COMMANDS)
        (tmp_path / relative).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / relative).write_text(content, encoding="utf-8")
        problems = self._problems(tmp_path)
        assert len(problems) == 1
        assert problems[0].startswith(f"{relative} names ")
