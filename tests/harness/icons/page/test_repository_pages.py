from __future__ import annotations

from pathlib import Path

from bootstrap_harness.tickets.icons.repository_pages import RepositoryPages
from tests.harness.icons.page.helpers import write_page


class TestRepositoryPages:
    """Tests of the pages of a fixture repository."""

    def test_spec_pages_are_every_markdown_page_below_the_specs_sorted(self, tmp_path: Path) -> None:
        b = write_page(tmp_path, "docs/specs/b/two.md", "# Two\n")
        a = write_page(tmp_path, "docs/specs/a.md", "# A\n")
        write_page(tmp_path, "docs/specs/data.json", "{}")
        write_page(tmp_path, "docs/other/c.md", "# C\n")
        assert RepositoryPages(tmp_path).spec_pages() == sorted([a, b])

    def test_ticket_pages_only_include_the_ids_given(self, tmp_path: Path) -> None:
        write_page(tmp_path, "docs/tickets/T9.98/TICKET.md", "# One\n")
        done = write_page(tmp_path, "docs/tickets/T9.99/TICKET.md", "# Two\n")
        assert RepositoryPages(tmp_path).ticket_pages(["T9.99"]) == [done]

    def test_ticket_pages_are_the_documents_that_exist_sorted(self, tmp_path: Path) -> None:
        plan = write_page(tmp_path, "docs/tickets/T9.99/PLAN.md", "# Plan\n")
        ticket = write_page(tmp_path, "docs/tickets/T9.99/TICKET.md", "# Ticket\n")
        write_page(tmp_path, "docs/tickets/T9.99/NOTES.md", "# Not a document\n")
        assert RepositoryPages(tmp_path).ticket_pages(["T9.99"]) == sorted([plan, ticket])

    def test_ticket_pages_of_a_missing_folder_are_none(self, tmp_path: Path) -> None:
        assert RepositoryPages(tmp_path).ticket_pages(["T9.99"]) == []

    def test_linked_anchors_resolve_a_relative_link(self, tmp_path: Path) -> None:
        source = write_page(tmp_path, "docs/specs/a.md", "[go](b.md#events)\n")
        target = write_page(tmp_path, "docs/specs/b.md", "## Events\n")
        assert RepositoryPages(tmp_path).linked_anchors([source, target]) == {target: {"events"}}

    def test_linked_anchors_resolve_a_parent_folder_link(self, tmp_path: Path) -> None:
        source = write_page(tmp_path, "docs/specs/deep/a.md", "[go](../b.md#notes)\n")
        target = write_page(tmp_path, "docs/specs/b.md", "## Notes\n")
        assert RepositoryPages(tmp_path).linked_anchors([source, target]) == {target: {"notes"}}

    def test_a_bare_anchor_targets_its_own_page(self, tmp_path: Path) -> None:
        page = write_page(tmp_path, "docs/specs/a.md", "[here](#events)\n\n## Events\n")
        assert RepositoryPages(tmp_path).linked_anchors([page]) == {page: {"events"}}

    def test_the_anchors_asked_of_one_page_are_gathered(self, tmp_path: Path) -> None:
        source = write_page(tmp_path, "docs/specs/a.md", "[x](b.md#events) [y](b.md#notes)\n")
        target = write_page(tmp_path, "docs/specs/b.md", "")
        assert RepositoryPages(tmp_path).linked_anchors([source]) == {target: {"events", "notes"}}

    def test_a_link_without_an_anchor_asks_nothing(self, tmp_path: Path) -> None:
        source = write_page(tmp_path, "docs/specs/a.md", "[x](b.md)\n")
        write_page(tmp_path, "docs/specs/b.md", "")
        assert RepositoryPages(tmp_path).linked_anchors([source]) == {}
