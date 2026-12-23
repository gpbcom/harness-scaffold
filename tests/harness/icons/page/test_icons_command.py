from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.markdown.markdown_anchors import MarkdownAnchors
from tests.harness.icons.page.helpers import commit_all, make_root, run_icons, write_page

LINKING = "# Overview\n\nSee [the events](b.md#events).\n"
LINKED = "# Overview\n\n## Events\n\n**Status:** done\n\n- [UC-F4-10 Create](uc.md)\n"
OPEN = "# Open ticket\n\n## Events\n"
DONE = "# Done ticket\n\n## Notes\n"


class TestIconsCommand:
    """Tests of the command file ``icons.py``, run as a child process on a fixture repository."""

    def make_repository(self, root: Path) -> Path:
        """Write the fixture repository under ``root``: two specification pages and two ticket folders."""
        make_root(root)
        write_page(root, "docs/specs/a.md", LINKING)
        write_page(root, "docs/specs/b.md", LINKED)
        write_page(root, "docs/tickets/T9.98/TICKET.md", OPEN)
        write_page(root, "docs/tickets/T9.99/TICKET.md", DONE)
        return root

    def read(self, root: Path, name: str) -> str:
        """Return the text of the page ``name`` of the repository."""
        return (root / name).read_text(encoding="utf-8")

    def test_restyle_then_check_prints_nothing_and_exits_zero(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        assert run_icons(root, "restyle", "--done", "T9.99").returncode == 0
        result = run_icons(root, "check", "--done", "T9.99")
        assert result.stdout == ""
        assert result.returncode == 0

    def test_restyle_reports_the_pages_it_wrote(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        result = run_icons(root, "restyle", "--done", "T9.99")
        assert result.stdout.strip().startswith("restyled ")
        assert result.stdout.strip().endswith("page(s)")

    def test_check_on_bare_pages_lists_the_problems_and_exits_one(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        result = run_icons(root, "check", "--done", "T9.99")
        assert result.returncode == 1
        lines = result.stdout.splitlines()
        assert any(line.startswith("docs/specs/b.md: line 3: ") for line in lines)
        assert any(line.startswith("docs/tickets/T9.99/TICKET.md: line 1: ") for line in lines)

    def test_only_tickets_leaves_the_specifications_untouched(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        assert run_icons(root, "restyle", "--only", "tickets", "--done", "T9.99").returncode == 0
        assert self.read(root, "docs/specs/b.md") == LINKED
        assert self.read(root, "docs/tickets/T9.99/TICKET.md") != DONE

    def test_only_specs_leaves_the_tickets_untouched(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        assert run_icons(root, "restyle", "--only", "specs", "--done", "T9.99").returncode == 0
        assert self.read(root, "docs/specs/b.md") != LINKED
        assert self.read(root, "docs/tickets/T9.99/TICKET.md") == DONE

    def test_a_ticket_folder_not_in_done_is_never_written(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        run_icons(root, "restyle", "--done", "T9.99")
        assert self.read(root, "docs/tickets/T9.98/TICKET.md") == OPEN

    def test_same_after_a_restyle_prints_nothing(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        commit_all(root)
        run_icons(root, "restyle", "--done", "T9.99")
        result = run_icons(root, "same", "--ref", "HEAD", "--done", "T9.99")
        assert result.stdout == ""
        assert result.returncode == 0

    def test_same_after_a_word_is_changed_names_the_page_and_exits_one(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        commit_all(root)
        run_icons(root, "restyle", "--done", "T9.99")
        page = root / "docs" / "specs" / "b.md"
        page.write_text(page.read_text(encoding="utf-8").replace("Create", "Destroy"), encoding="utf-8")
        result = run_icons(root, "same", "--ref", "HEAD", "--done", "T9.99")
        assert result.returncode == 1
        assert result.stdout.splitlines() == ["docs/specs/b.md: its text changed beyond icons and anchors"]

    def test_same_skips_a_page_absent_at_the_ref(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        commit_all(root)
        write_page(root, "docs/specs/new.md", "# Overview\n\nBrand new words.\n")
        result = run_icons(root, "same", "--ref", "HEAD", "--done", "T9.99")
        assert result.stdout == ""
        assert result.returncode == 0

    def test_a_link_to_a_heading_that_gained_an_icon_still_resolves(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        assert run_icons(root, "restyle", "--done", "T9.99").returncode == 0
        assert "events" in MarkdownAnchors().anchors_of(root / "docs" / "specs" / "b.md")

    def test_a_link_from_an_open_ticket_folder_is_kept_resolving(self, tmp_path: Path) -> None:
        root = self.make_repository(tmp_path)
        write_page(root, "docs/tickets/T9.98/PLAN.md", "See [events](../../specs/b.md#events).\n")
        run_icons(root, "restyle", "--done", "T9.99")
        assert "events" in MarkdownAnchors().anchors_of(root / "docs" / "specs" / "b.md")
        assert self.read(root, "docs/tickets/T9.98/PLAN.md") == "See [events](../../specs/b.md#events).\n"

    @pytest.mark.parametrize("action", ["restyle"])
    def test_running_it_twice_changes_nothing_the_second_time(self, tmp_path: Path, action: str) -> None:
        root = self.make_repository(tmp_path)
        run_icons(root, action, "--done", "T9.99")
        names = ["docs/specs/a.md", "docs/specs/b.md", "docs/tickets/T9.99/TICKET.md", "docs/tickets/T9.98/TICKET.md"]
        once = [self.read(root, name) for name in names]
        assert run_icons(root, action, "--done", "T9.99").returncode == 0
        assert [self.read(root, name) for name in names] == once

    def test_an_unreadable_list_is_one_line_with_exit_one(self, tmp_path: Path) -> None:
        write_page(tmp_path, "docs/specs/a.md", LINKING)
        result = run_icons(tmp_path, "check", "--done", "T9.99")
        assert result.returncode == 1
        assert len(result.stdout.strip().splitlines() + result.stderr.strip().splitlines()) >= 1
