from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import yaml
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.rule.render.source.source import RuleSource
from hscaffold.module.setup.generation.pack.set import PackSet


class TestRuleSource:
    INDEX: str = (
        "# Rules\n"
        "\n"
        '- <a id="rule-1"></a>[**RULE-1**](pages/RULE-1.md) **Tests come first.** Tasks write their tests.\n'
        "  They fail first.\n"
        '- <a id="rule-2"></a>[**RULE-2**](pages/RULE-2.md) **Old rule.** *Retired.* It no longer applies.\n'
        '- <a id="rule-3"></a>[**RULE-3**](pages/RULE-3.md) **Keep it small.** Files stay small.\n'
    )

    @staticmethod
    def config(
        languages: Optional[List[str]] = None,
        rules_module: bool = True,
        extra: Optional[Dict[str, JsonValue]] = None,
    ) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": list(languages) if languages else ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"rules": rules_module},
        }
        if extra:
            data.update(extra)
        return HarnessConfigFile().validate(yaml.safe_load(yaml.safe_dump(data)))

    @staticmethod
    def write_index(root: Path, relative: str = ".harness/rules/index.md") -> None:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(TestRuleSource.INDEX, encoding="utf-8")

    @staticmethod
    def pack_lines(config: HarnessConfig) -> List[Tuple[str, str]]:
        result: List[Tuple[str, str]] = []
        for pack in PackSet().packs(config):
            for rule in pack.rules():
                result.append(
                    (f"{pack.describe().id}:{rule.name}", f"- **{pack.describe().id}:{rule.name}** {rule.statement}")
                )
        return result

    def test_own_rules_come_first_in_index_order_without_the_retired_ones(self, tmp_path: Path) -> None:
        self.write_index(tmp_path)

        lines = RuleSource().lines(self.config(), tmp_path)

        assert [key for key, _ in lines[:2]] == ["RULE-1", "RULE-3"]
        assert "RULE-2" not in [key for key, _ in lines]

    def test_an_own_line_has_the_title_the_joined_statement_and_the_page(self, tmp_path: Path) -> None:
        self.write_index(tmp_path)

        lines = RuleSource().lines(self.config(), tmp_path)

        assert lines[0] == (
            "RULE-1",
            "- **RULE-1** **Tests come first.** Tasks write their tests. They fail first. "
            "See `.harness/rules/pages/RULE-1.md`.",
        )

    def test_the_rules_section_gives_the_index_and_the_pages_folder(self, tmp_path: Path) -> None:
        self.write_index(tmp_path, "docs/rules.md")
        config = self.config(extra={"rules": {"index-path": "docs/rules.md", "pages-dir": "docs/pages"}})

        lines = RuleSource().lines(config, tmp_path)

        assert lines[1] == (
            "RULE-3",
            "- **RULE-3** **Keep it small.** Files stay small. See `docs/pages/RULE-3.md`.",
        )

    def test_no_index_file_gives_only_the_pack_rules(self, tmp_path: Path) -> None:
        config = self.config(["typescript"])

        assert RuleSource().lines(config, tmp_path) == self.pack_lines(config)
        assert self.pack_lines(config)

    def test_the_rules_module_off_gives_only_the_pack_rules(self, tmp_path: Path) -> None:
        self.write_index(tmp_path)
        config = self.config(["typescript"], rules_module=False)

        assert RuleSource().lines(config, tmp_path) == self.pack_lines(config)

    def test_a_python_only_config_gives_the_python_lines_in_pack_order_after_the_own_ones(self, tmp_path: Path) -> None:
        self.write_index(tmp_path)
        config = self.config(["python"])

        lines = RuleSource().lines(config, tmp_path)

        assert lines == [lines[0], lines[1], *self.pack_lines(config)]
        assert [key for key, _ in lines[2:]] == [f"python:{rule.name}" for rule in PythonPack().rules()]

    def test_a_typescript_only_config_gives_no_python_line(self, tmp_path: Path) -> None:
        self.write_index(tmp_path)

        lines = RuleSource().lines(self.config(["typescript"]), tmp_path)

        keys = [key for key, _ in lines]
        assert not [key for key in keys if key.startswith("python:")]
        assert keys[2:] == [f"typescript:{rule.name}" for rule in TypeScriptPack().rules()]

    def test_several_languages_give_their_rules_in_config_order(self, tmp_path: Path) -> None:
        config = self.config(["typescript", "python"])

        keys = [key for key, _ in RuleSource().lines(config, tmp_path)]

        assert keys == [key for key, _ in self.pack_lines(config)]
        assert keys[0].startswith("typescript:")

    def test_a_pack_line_is_the_key_in_bold_then_the_statement(self, tmp_path: Path) -> None:
        rule = TypeScriptPack().rules()[0]

        lines = RuleSource().lines(self.config(["typescript"]), tmp_path)

        assert lines[0] == (f"typescript:{rule.name}", f"- **typescript:{rule.name}** {rule.statement}")
