from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Set

from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.extension.adapter.pm.gitlab.gitlab import GitLabIssueAdapter


class TestGitLabIssueScopePage:
    ADAPTERS = Path(__file__).resolve().parents[5] / "docs" / "technical" / "adapters"
    PAGE = ADAPTERS / "gitlab-issues.md"
    GIT_PAGE = ADAPTERS / "gitlab.md"
    HEADER = "| Feature | Scopes |"
    SECTION = "### One token for both adapters"

    def _text(self) -> str:
        return self.PAGE.read_text(encoding="utf-8")

    def _section(self) -> str:
        lines: List[str] = []
        inside = False
        for line in self.GIT_PAGE.read_text(encoding="utf-8").splitlines():
            if line.strip() == self.SECTION:
                inside = True
                continue
            if inside and line.startswith("#"):
                break
            if inside:
                lines.append(line)
        return "\n".join(lines)

    def _rows(self) -> Dict[str, Set[str]]:
        rows: Dict[str, Set[str]] = {}
        in_table = False
        for line in self._text().splitlines():
            if line.startswith(self.HEADER):
                in_table = True
                continue
            if not in_table:
                continue
            if not line.startswith("|"):
                break
            cells: List[str] = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) < 2 or set(cells[0]) <= set("-: "):
                continue
            feature = re.fullmatch(r"`([^`]+)`", cells[0])
            if feature:
                rows[feature.group(1)] = set(re.findall(r"`([^`]+)`", cells[1]))
        return rows

    def test_the_page_names_the_credential_and_its_variable(self) -> None:
        text = self._text()
        assert "`gitlab`" in text
        assert "`HSCAFFOLD_GITLAB_TOKEN`" in text

    def test_the_page_holds_the_table_of_scopes(self) -> None:
        assert any(line.startswith(self.HEADER) for line in self._text().splitlines())

    def test_each_declared_feature_has_one_row_with_exactly_its_scopes(self) -> None:
        rows = self._rows()
        for feature, scopes in GitLabIssueAdapter.TOKEN_SCOPES.items():
            assert feature in rows
            assert rows[feature] == set(scopes)

    def test_no_row_names_a_feature_the_adapter_does_not_declare(self) -> None:
        assert set(self._rows()) <= set(GitLabIssueAdapter.TOKEN_SCOPES)

    def test_the_page_names_the_settings_and_the_link_and_epic_terms(self) -> None:
        text = self._text()
        for term in ("project-management.site", "project-management.project", "relates_to", "epic"):
            assert f"`{term}`" in text

    def test_the_git_page_has_the_section_for_one_token_for_both_adapters(self) -> None:
        assert self.SECTION in self.GIT_PAGE.read_text(encoding="utf-8").splitlines()

    def test_the_section_names_every_scope_of_both_adapters(self) -> None:
        section = self._section()
        union = set(GitLabAdapter.NEEDED_SCOPES)
        for scopes in GitLabIssueAdapter.TOKEN_SCOPES.values():
            union |= set(scopes)
        for scope in union:
            assert f"`{scope}`" in section

    def test_the_section_links_the_issues_page(self) -> None:
        assert "gitlab-issues.md" in self._section()
