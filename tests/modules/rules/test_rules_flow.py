from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.models.config.rules.rules_config import RulesConfig
from hscaffold.modules.rules.exceptions import SERuleConfigRefusedError, SERuleModuleOffError
from hscaffold.modules.rules.rules_flow import RulesFlow


class TestRulesFlow:
    @staticmethod
    def write_config(root: Path, rules_module: bool = True, extra: Optional[Dict[str, JsonValue]] = None) -> None:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"rules": rules_module},
        }
        if extra:
            data.update(extra)
        (root / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def test_harness_loads_the_configuration(self, tmp_path: Path) -> None:
        self.write_config(tmp_path)

        config = RulesFlow(tmp_path).harness()

        assert config.project.name == "demo"
        assert config.modules.rules is True

    def test_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SERuleConfigRefusedError):
            RulesFlow(tmp_path).harness()

    @pytest.mark.parametrize("content", ["project: [unclosed", "project:\n  name: demo\n"])
    def test_an_invalid_file_is_refused(self, tmp_path: Path, content: str) -> None:
        (tmp_path / "harness.yaml").write_text(content, encoding="utf-8")

        with pytest.raises(SERuleConfigRefusedError):
            RulesFlow(tmp_path).harness()

    def test_a_module_that_is_off_is_refused(self, tmp_path: Path) -> None:
        self.write_config(tmp_path, rules_module=False)
        flow = RulesFlow(tmp_path)

        with pytest.raises(SERuleModuleOffError):
            flow.settings(flow.harness())

    def test_settings_default_without_a_rules_key(self, tmp_path: Path) -> None:
        self.write_config(tmp_path)
        flow = RulesFlow(tmp_path)

        assert flow.settings(flow.harness()) == RulesConfig()

    def test_settings_give_the_configured_values(self, tmp_path: Path) -> None:
        self.write_config(tmp_path, extra={"rules": {"id-prefix": "TKT", "statement-lines-max": 5}})
        flow = RulesFlow(tmp_path)

        settings = flow.settings(flow.harness())

        assert settings.id_prefix == "TKT"
        assert settings.statement_lines_max == 5

    def test_project_path_joins_the_root_and_a_posix_path(self, tmp_path: Path) -> None:
        flow = RulesFlow(tmp_path)

        assert flow.project_path(".harness/rules/index.md") == tmp_path / ".harness" / "rules" / "index.md"
