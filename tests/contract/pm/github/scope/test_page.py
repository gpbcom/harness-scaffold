from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Set

from hscaffold.extension.adapter.pm.github.github import GitHubProjectAdapter


class TestGitHubProjectScopePage:
    PAGE = Path(__file__).resolve().parents[5] / "docs" / "technical" / "adapters" / "github-projects.md"
    HEADER = "| Feature | Scopes |"

    def _text(self) -> str:
        return self.PAGE.read_text(encoding="utf-8")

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
        assert "`github`" in text
        assert "`HSCAFFOLD_GITHUB_TOKEN`" in text

    def test_the_page_holds_the_table_of_scopes(self) -> None:
        assert any(line.startswith(self.HEADER) for line in self._text().splitlines())

    def test_each_declared_feature_has_one_row_with_exactly_its_scopes(self) -> None:
        rows = self._rows()
        for feature, scopes in GitHubProjectAdapter.TOKEN_SCOPES.items():
            assert feature in rows
            assert rows[feature] == set(scopes)

    def test_no_row_names_a_feature_the_adapter_does_not_declare(self) -> None:
        assert set(self._rows()) <= set(GitHubProjectAdapter.TOKEN_SCOPES)
