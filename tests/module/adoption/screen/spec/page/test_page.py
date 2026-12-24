from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.module.adoption.screen.spec.page.page import DrawnPage
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.page.template.template import SpecPageTemplate
from hscaffold.module.spec.screen.screen import SpecScreenTemplate


class TestDrawnPage:
    ROUTE_FILE = "src/shop/routes.py"
    ROUTE_SOURCE = "src/shop/routes.py#L12"
    SHOT = "docs/specs/02-functional/f06-customers/application/customers-empty.png"
    BREADCRUMB = "🏠 [Demo](../../../README.md) › 🖥️ S-F6-01 web screen /customers"
    HEADING = "# 🖥️ S-F6-01 web screen /customers"
    FOOTER = "⬆️ [Up](README.md)"
    PAGE = "\n".join(
        [
            "[Home](README.md)",
            "",
            "# A page",
            "",
            "**Status:** 🔄 drawn from the code",
            "",
            "## Purpose",
            "",
            "<!-- a comment -->",
            "Lists the customers (Proposed). Source: `src/a.py#L3`",
            "",
            "```text",
            "+-- Customers (Proposed) --+",
            "```",
            "",
            "### Detail",
            "",
            "Opened from the menu. Source: `src/a.py#L4`",
            "",
            "## States",
            "",
            "| State | What it shows |",
            "| --- | --- |",
            "| default | The list (Proposed). Source: `src/a.py#L5` |",
            "| empty | No customer (Proposed). Source: `docs/shot.png` |",
            "",
            "---",
            "",
            "[Up](README.md)",
            "",
        ]
    )

    def _template(self) -> str:
        screens = SpecScreenTemplate()
        path = next(item.path for item in screens.templates() if item.id == SpecScreenTemplate.SCREEN_ID)
        return DocumentIcons().fill(path.read_text(encoding="utf-8"))

    def _screen(self, states: List[str]) -> FoundScreen:
        return FoundScreen.model_validate(
            {
                "interface": "backoffice",
                "kind": "web",
                "route": "/customers",
                "origin": "route",
                "file": self.ROUTE_FILE,
                "line": 12,
                "pack": "python",
                "states": states,
            }
        )

    def _screenshot(self, state: str) -> ScreenshotEntry:
        return ScreenshotEntry.model_validate(
            {
                "path": self.SHOT,
                "screen": "customers",
                "state": state,
                "device": "desktop",
                "theme": "light",
                "sources": "sha256:" + "a" * 64,
                "width-px": 1280,
                "height-px": 720,
                "digest": "sha256:" + "b" * 64,
                "browser": "chromium",
                "system": "linux",
                "origin": "application",
                "route": "/customers",
            }
        )

    def _skeleton(self) -> str:
        screen = self._screen(["default", "empty"])
        return DrawnPage().skeleton_body(self._template(), screen, [self._screenshot("empty")])

    def test_the_status_line_says_the_page_is_drawn_from_the_code(self) -> None:
        assert DrawnPage().status_line() == "**Status:** 🔄 drawn from the code"

    def test_the_body_runs_from_the_first_section_to_the_closing_rule(self) -> None:
        body = DrawnPage().body_of(self.PAGE).strip().splitlines()

        assert body[0] == "## Purpose"
        assert body[-1] == "| empty | No customer (Proposed). Source: `docs/shot.png` |"

    def test_the_body_of_a_page_without_a_closing_rule_runs_to_the_end(self) -> None:
        body = DrawnPage().body_of("# A page\n\n## Purpose\n\nText.\n").strip()

        assert body == "## Purpose\n\nText."

    def test_statement_lines_give_the_one_based_line_of_each_statement_only(self) -> None:
        found = DrawnPage().statement_lines(self.PAGE)

        assert found == [
            (10, "Lists the customers (Proposed). Source: `src/a.py#L3`"),
            (18, "Opened from the menu. Source: `src/a.py#L4`"),
            (24, "| default | The list (Proposed). Source: `src/a.py#L5` |"),
            (25, "| empty | No customer (Proposed). Source: `docs/shot.png` |"),
        ]

    def test_state_rows_give_the_first_cell_of_each_data_row_of_the_states_table(self) -> None:
        text = self.PAGE.replace("## Purpose\n", "## Purpose\n\n| Field |\n| --- |\n| name |\n")

        found = DrawnPage().state_rows(text)

        lines = text.splitlines()
        assert [cell for _, cell in found] == ["default", "empty"]
        assert all(lines[number - 1].startswith(f"| {cell} |") for number, cell in found)

    def test_a_confirmed_statement_is_not_counted_as_waiting(self) -> None:
        assert DrawnPage().waiting_count(self.PAGE) == 3

        confirmed = self.PAGE.replace("The list (Proposed).", "The list.")

        assert DrawnPage().waiting_count(confirmed) == 2

    @pytest.mark.parametrize(
        ("statement", "source", "expected"),
        [
            ("Lists the customers.", "src/a.py#L3", "Lists the customers (Proposed). Source: `src/a.py#L3`"),
            ("Lists the customers", "docs/shot.png", "Lists the customers (Proposed). Source: `docs/shot.png`"),
        ],
    )
    def test_a_statement_line_holds_the_mark_and_its_source(self, statement: str, source: str, expected: str) -> None:
        line = DrawnPage().statement_line(statement, source)

        assert line == expected
        found = re.search(DrawnPage.SOURCE_PATTERN, line)
        assert found is not None
        assert found.group("path") == source.split("#")[0]

    def test_the_skeleton_has_every_section_of_the_template_in_order_and_none_blank(self) -> None:
        body = self._skeleton()

        template = SpecPageTemplate()
        assert template.sections(body) == template.sections(self._template())
        statements = [number for number, _ in DrawnPage().statement_lines(body)]
        starts = [number for number, line in enumerate(body.splitlines(), start=1) if line.startswith("## ")]
        ends = [*starts[1:], len(body.splitlines()) + 1]
        assert starts[0] == 1
        assert all(any(start < number < end for number in statements) for start, end in zip(starts, ends, strict=True))

    def test_every_statement_of_the_skeleton_is_marked_with_the_route_or_a_screenshot(self) -> None:
        body = self._skeleton()

        statements = DrawnPage().statement_lines(body)
        sources = [re.findall(r"Source: `([^`]+)`", line) for _, line in statements]
        assert statements
        assert all(DrawnPage.MARK in line for _, line in statements)
        assert all(len(found) == 1 and found[0] in (self.ROUTE_SOURCE, self.SHOT) for found in sources)
        assert "\\" not in body

    def test_the_skeleton_has_one_states_row_per_state_sourced_to_its_screenshot_or_the_route(self) -> None:
        body = self._skeleton()

        rows = DrawnPage().state_rows(body)

        lines = body.splitlines()
        assert [cell for _, cell in rows] == ["default", "empty"]
        assert f"Source: `{self.ROUTE_SOURCE}`" in lines[rows[0][0] - 1]
        assert f"Source: `{self.SHOT}`" in lines[rows[1][0] - 1]

    def test_assembling_replaces_the_status_and_the_sections_and_keeps_the_rest(self) -> None:
        created = SpecPageTemplate().page(self._template(), self.HEADING, self.BREADCRUMB, self.FOOTER)
        body = "## Purpose\n\nLists the customers (Proposed). Source: `src/a.py#L3`"

        page = DrawnPage().assemble(created, body)

        lines = page.splitlines()
        assert lines[0] == self.BREADCRUMB
        assert self.HEADING in lines
        assert [line for line in lines if line.startswith("**Status:**")] == [DrawnPage().status_line()]
        assert DrawnPage().body_of(page).strip() == body
        assert page.rstrip().endswith(f"---\n\n{self.FOOTER}")

    def test_the_proposal_of_a_page_sits_beside_it(self) -> None:
        page = Path("docs/specs/screens/s-f6-01-customers.md")

        assert DrawnPage().proposal_of(page) == Path("docs/specs/screens/s-f6-01-customers.proposal.md")
