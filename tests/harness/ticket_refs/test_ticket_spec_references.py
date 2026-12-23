"""``TicketSpecReferences`` writes each link of the 📚 Specifications section with the icon of its kind."""

from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.tickets.models.spec_link import SpecLink
from bootstrap_harness.tickets.ticket_spec_references import TicketSpecReferences
from tests.harness.check_ticket.helpers import build_root, repo_root, ticket_file


class TestTicketSpecReferences:
    def test_a_link_gets_the_icon_of_its_kind(self) -> None:
        block = TicketSpecReferences(repo_root()).section([SpecLink(text="D53: One icon list", href="d53.md")])
        assert "## 📚 Specifications" in block
        assert "- [📜 D53: One icon list](d53.md)" in block

    def test_a_link_that_holds_its_icon_is_not_given_a_second(self) -> None:
        block = TicketSpecReferences(repo_root()).section([SpecLink(text="📜 D53: One icon list", href="d53.md")])
        assert "- [📜 D53: One icon list](d53.md)" in block

    @pytest.mark.parametrize("text", ["CI/CD and stages", "Design"])
    def test_a_link_without_an_id_gets_no_icon(self, text: str) -> None:
        block = TicketSpecReferences(repo_root()).section([SpecLink(text=text, href="page.md")])
        assert f"- [{text}](page.md)" in block

    def test_the_references_are_read_without_their_icon(self, tmp_path: Path) -> None:
        root = build_root(tmp_path)
        found = TicketSpecReferences(root).references(ticket_file(root))
        assert "BR-F6-01: Acceptance is proven" in [link.text for link in found.links]
