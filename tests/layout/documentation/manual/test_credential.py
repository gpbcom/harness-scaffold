from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.manual.page.page import ManualPage


class TestManualCredentials:
    SPECIFICATION: ClassVar[str] = "docs/specs/03-technical/t08-credentials-and-safety/README.md"
    NAMED: ClassVar[re.Pattern[str]] = re.compile(r"token|credential|keyring", re.IGNORECASE)
    KEYRING: ClassVar[re.Pattern[str]] = re.compile(r"\bkeyring\b", re.IGNORECASE)
    CODE: ClassVar[re.Pattern[str]] = re.compile(r"`([^`\n]+)`")
    VARIABLE: ClassVar[re.Pattern[str]] = re.compile(r"[A-Z][A-Z0-9]*_[A-Z0-9_]+")
    TOKENS: ClassVar[List[str]] = [
        r"ghp_[A-Za-z0-9]{20,}",
        r"gho_[A-Za-z0-9]{20,}",
        r"github_pat_[A-Za-z0-9_]{20,}",
        r"glpat-[A-Za-z0-9_-]{20,}",
        r"sk-[A-Za-z0-9]{20,}",
        r"xox[abp]-[A-Za-z0-9-]{10,}",
    ]

    def _names_a_credential(self, page: ManualPage) -> bool:
        return any(self.NAMED.search(line) for line in page.prose())

    def test_the_team_collaboration_chapter_points_to_the_keyring(self) -> None:
        page = ManualPage(ManualPage.FOLDER / "f09-team-collaboration.md")
        assert any(self.KEYRING.search(line) for line in page.prose()), f"{page.name}: the keyring is not named"

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_a_page_naming_a_credential_links_the_credentials_specification(self, page: ManualPage) -> None:
        if self._names_a_credential(page):
            assert self.SPECIFICATION in page.spec_paths(), f"{page.name}: no link to {self.SPECIFICATION}"

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_a_page_naming_a_credential_points_to_the_keyring(self, page: ManualPage) -> None:
        if self._names_a_credential(page):
            assert self.KEYRING.search(page.text()), f"{page.name}: the word 'keyring' is missing"

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_a_page_naming_a_credential_names_an_environment_variable(self, page: ManualPage) -> None:
        if self._names_a_credential(page):
            spans = [span for line in page.prose() for span in self.CODE.findall(line)]
            assert any(self.VARIABLE.fullmatch(span) for span in spans), (
                f"{page.name}: no environment variable in backticks"
            )

    @pytest.mark.parametrize("page", ManualPage.every(), ids=lambda page: page.path.stem)
    def test_no_page_shows_a_token(self, page: ManualPage) -> None:
        breaches = [
            f"{page.name}:{number}"
            for number, line in enumerate(page.lines, start=1)
            if any(re.search(pattern, line) for pattern in self.TOKENS)
        ]
        assert breaches == []
