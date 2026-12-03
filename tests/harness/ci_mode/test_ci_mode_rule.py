from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from tests.harness.wiring.helpers import read_json, repo_root, repo_text


class TestCiModeRule:
    RULES = ".claude/rules/tickets.md"
    PAGE = "docs/harness/rules/tkt-31.md"

    def section(self) -> str:
        return repo_text(self.PAGE) if (repo_root() / self.PAGE).is_file() else ""

    def entries(self) -> List[Dict[str, str]]:
        return read_json(".claude/rules/enforcement.json")["rules"]["TKT-31"]  # type: ignore[index,return-value]

    def test_the_rule_has_its_index_entry_and_its_page(self) -> None:
        assert '<a id="tkt-31"></a>[**TKT-31**](../../docs/harness/rules/tkt-31.md)' in repo_text(self.RULES)
        assert self.section().startswith('# <a id="tkt-31"></a>TKT-31: ')

    @pytest.mark.parametrize(
        "name",
        [
            ".claude/roles.json",
            ".claude/ci/settings.json",
            ".claude/hooks/guard_role.py",
            "HS_HARNESS_MODE",
            "HS_AGENT_ROLE",
            "BR-F25-05",
            "E-F25-20",
            "**Rule:**",
            "**Why:**",
            "**Check:**",
        ],
    )
    def test_the_rule_section_names_what_it_must(self, name: str) -> None:
        assert name in self.section()

    def test_the_rule_is_enforced_by_the_role_guard_hook(self) -> None:
        assert any(e["kind"] == "hook" and e["path"] == ".claude/hooks/guard_role.py" for e in self.entries())

    def test_the_rule_is_enforced_by_a_guard_role_test(self) -> None:
        assert any(e["kind"] == "test" and e["path"].startswith("tests/harness/guard_role/") for e in self.entries())

    @pytest.mark.parametrize("path", [".claude/roles.json", ".claude/ci/settings.json", ".claude/hooks/guard_role.py"])
    def test_the_files_of_the_ci_mode_exist(self, path: str) -> None:
        assert (repo_root() / path).is_file()
