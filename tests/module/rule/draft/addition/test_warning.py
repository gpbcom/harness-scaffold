from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from tests.module.rule.draft.addition.helpers import PAGES, RULE_ID, add, draft_file, flat, project, read_yaml

BREAKING = "value = 'forbidden'\n"
RESPECTING = "value = 'fine'\n"
DEFINITION = f"{PAGES}/{RULE_ID}.yaml"


class TestRuleAdditionWarning:
    def test_files_that_break_the_rule_give_a_warning_and_a_backlog(self, tmp_path: Path) -> None:
        root = project(tmp_path, {"app/old.py": BREAKING, "app/sub/older.py": BREAKING, "app/fine.py": RESPECTING})
        code, output = add(root, draft_file(tmp_path, severity="error"), assume_yes=True)
        assert code == ExitCode.SUCCESS, output
        definition = read_yaml(root, DEFINITION)
        assert definition["severity"] == "warning"
        assert definition["backlog"] == ["app/old.py", "app/sub/older.py"]
        assert "app/old.py" in flat(output)
        assert "app/sub/older.py" in flat(output)
        assert "app/fine.py" not in flat(output)

    def test_the_backlog_is_shown_in_the_preview_before_anything_is_written(self, tmp_path: Path) -> None:
        root = project(tmp_path, {"app/old.py": BREAKING})
        code, output = add(root, draft_file(tmp_path), interactive=False)
        assert code == ExitCode.FAILURE
        assert "app/old.py" in flat(output)
        assert not (root / ".harness").exists()

    def test_files_in_scope_that_respect_the_rule_give_a_warning_and_no_backlog(self, tmp_path: Path) -> None:
        root = project(tmp_path, {"app/fine.py": RESPECTING})
        code, output = add(root, draft_file(tmp_path, severity="error"), assume_yes=True)
        assert code == ExitCode.SUCCESS, output
        definition = read_yaml(root, DEFINITION)
        assert definition["severity"] == "warning"
        assert "backlog" not in definition

    def test_files_outside_the_scope_do_not_count(self, tmp_path: Path) -> None:
        root = project(tmp_path, {"other/old.py": BREAKING, "app/notes.txt": BREAKING})
        code, output = add(root, draft_file(tmp_path, severity="error"), assume_yes=True)
        assert code == ExitCode.SUCCESS, output
        definition = read_yaml(root, DEFINITION)
        assert definition["severity"] == "error"
        assert "backlog" not in definition

    @pytest.mark.parametrize("severity", ["error", "warning"])
    def test_no_file_in_scope_keeps_the_severity_of_the_draft(self, tmp_path: Path, severity: str) -> None:
        root = project(tmp_path)
        code, output = add(root, draft_file(tmp_path, severity=severity), assume_yes=True)
        assert code == ExitCode.SUCCESS, output
        definition = read_yaml(root, DEFINITION)
        assert definition["severity"] == severity
        assert "backlog" not in definition
