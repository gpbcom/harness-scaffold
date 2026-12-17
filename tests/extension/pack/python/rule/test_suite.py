from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from typing import ClassVar, List

import pytest

from hscaffold.extension.pack.python.rule.catalog import PythonRuleCatalog
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig


class TestConventionSuite:
    TIMEOUT_S: ClassVar[int] = 120
    RULES: ClassVar[List[str]] = [rule.name for rule in PythonRuleCatalog().rules()]

    def _run(self, project: Path, node_id: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "pytest", node_id, "-q", "-p", "no:cacheprovider"],
            cwd=project,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=self.TIMEOUT_S,
        )

    @pytest.mark.parametrize("rule", RULES, ids=RULES)
    def test_a_clean_generated_project_breaks_no_rule(self, generated_project: Path, rule: str) -> None:
        node_id = (
            f"{generated_project}/tests/convention/test_conventions.py"
            f"::TestConventions::test_the_project_breaks_no_rule[{rule}]"
        )
        result = self._run(generated_project, node_id)
        assert result.returncode == 0, f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"

    @pytest.mark.parametrize("rule", RULES, ids=RULES)
    def test_each_rule_fails_on_its_broken_fixture(self, generated_project: Path, rule: str) -> None:
        node_id = (
            f"{generated_project}/tests/convention/test_fixtures.py"
            f"::TestFixtures::test_each_rule_fails_on_its_broken_fixture[{rule}]"
        )
        result = self._run(generated_project, node_id)
        assert result.returncode == 0, f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"

    def test_two_classes_in_one_file_fail_and_name_the_file_and_the_rule(
        self, generated_project: Path, tmp_path: Path
    ) -> None:
        copy = tmp_path / "copy"
        shutil.copytree(generated_project, copy)
        (copy / "src" / "demo" / "two.py").write_text(
            "from __future__ import annotations\n\n\nclass First:\n    pass\n\n\nclass Second:\n    pass\n",
            encoding="utf-8",
            newline="\n",
        )
        result = self._run(copy, f"{copy}/tests/convention/test_conventions.py")
        assert result.returncode != 0
        assert "src/demo/two.py" in result.stdout
        assert "one class per file" in result.stdout

    def test_a_typescript_only_project_gets_no_python_convention_test(self) -> None:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["typescript"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )
        targets = [file.target_path for file in TypeScriptPack().skeleton(config, ["."])]
        assert targets
        assert not [target for target in targets if "tests/convention/" in str(target).replace("\\", "/")]
        assert not [target for target in targets if str(target).endswith(".py")]
