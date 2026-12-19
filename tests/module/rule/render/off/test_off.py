from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import yaml
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.rule.render.render import RuleRender

RULE = "one-class-per-file"


class TestOff:
    @staticmethod
    def config(packs: Optional[List[JsonValue]] = None) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if packs is not None:
            data["rules"] = {"packs": packs}
        return HarnessConfigFile().validate(yaml.safe_load(yaml.safe_dump(data)))

    @staticmethod
    def python_entry(source: str, off: Optional[List[str]] = None) -> Dict[str, JsonValue]:
        entry: Dict[str, JsonValue] = {
            "name": "python",
            "version": "1.0.0",
            "source": source,
            "off": [{"rule": name, "reason": "Generated code."} for name in off or []],
        }
        return entry

    @staticmethod
    def expected() -> List[str]:
        return [f"- **python:{rule.name}** {rule.statement}" for rule in PythonPack().rules()]

    def test_without_rules_packs_every_rule_of_the_pack_has_its_line_in_the_pack_order(self, tmp_path: Path) -> None:
        lines = RuleRender().lines(self.config(), tmp_path)

        assert [line for _, line in lines] == self.expected()
        assert [key for key, _ in lines] == [f"python:{rule.name}" for rule in PythonPack().rules()]

    def test_a_rule_turned_off_leaves_only_its_own_line(self, tmp_path: Path) -> None:
        config = self.config([self.python_entry("registry", [RULE])])

        lines = RuleRender().lines(config, tmp_path)

        assert [line for _, line in lines] == [line for line in self.expected() if f"python:{RULE}**" not in line]
        assert f"python:{RULE}" not in [key for key, _ in lines]
        assert len(lines) == len(PythonPack().rules()) - 1

    def test_a_git_pack_entry_named_python_takes_nothing_away(self, tmp_path: Path) -> None:
        config = self.config([self.python_entry("git", [RULE])])

        lines = RuleRender().lines(config, tmp_path)

        assert [line for _, line in lines] == self.expected()
