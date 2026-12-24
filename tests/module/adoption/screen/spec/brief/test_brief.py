from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.adoption.screen.draft.finding.finding import DraftFinding
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.module.adoption.screen.spec.brief.brief import DrawingBrief


class TestDrawingBrief:
    ROUTE: ClassVar[str] = "/orders/overdue"
    INTERFACE: ClassVar[str] = "storefront-zed"
    STATES: ClassVar[List[str]] = ["awaiting-payment", "no-order-yet"]
    FILES: ClassVar[List[str]] = ["src/shop/orders.py", "src/shop/views/overdue.html"]
    SCREENSHOTS: ClassVar[List[str]] = [
        "docs/specs/04-ux/screenshots/overdue-empty.png",
        "docs/specs/04-ux/screenshots/overdue-full.png",
    ]
    TEMPLATE: ClassVar[str] = "## Layout of the storefront\n\nStanding words of the screen template.\n"
    SECRET: ClassVar[str] = "s3cr3t-value-that-must-not-travel"

    def _brief(self) -> str:
        screen = FoundScreen.model_validate(
            {
                "interface": self.INTERFACE,
                "kind": "web",
                "route": self.ROUTE,
                "origin": "link",
                "states": self.STATES,
            }
        )
        return DrawingBrief().drawing_brief(screen, self.FILES, self.SCREENSHOTS, self.TEMPLATE)

    def test_the_template_of_the_brief_is_shipped_with_the_engine(self) -> None:
        assert DrawingBrief.TEMPLATE == "adoption/screen/brief.md"
        assert (AppConfigFile().templates() / DrawingBrief.TEMPLATE).is_file()

    def test_the_brief_names_the_route_the_interface_and_the_states(self) -> None:
        brief = self._brief()

        assert self.ROUTE in brief
        assert self.INTERFACE in brief
        assert all(state in brief for state in self.STATES)

    def test_the_brief_lists_each_file_and_screenshot_on_its_own_line_with_forward_slashes(self) -> None:
        brief = self._brief()

        assert "\n".join(self.FILES) in brief
        assert "\n".join(self.SCREENSHOTS) in brief

    def test_the_brief_holds_the_text_of_the_screen_page_template(self) -> None:
        assert self.TEMPLATE.strip() in self._brief()

    def test_the_brief_asks_for_the_page_with_its_mark_and_its_source_syntax(self) -> None:
        brief = self._brief()

        assert DrawingBrief.ANSWER_KEY == "page"
        assert DrawingBrief.ANSWER_KEY in brief
        assert "(Proposed)" in brief
        assert "Source: `" in brief
        assert "#L" in brief

    def test_the_brief_leaves_no_placeholder(self) -> None:
        assert "{{" not in self._brief()

    def test_the_brief_never_holds_the_contents_of_a_source_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        source = tmp_path / self.FILES[0]
        source.parent.mkdir(parents=True)
        source.write_text(f'API_TOKEN = "{self.SECRET}"\n', encoding="utf-8")
        monkeypatch.chdir(tmp_path)

        brief = self._brief()

        assert self.FILES[0] in brief
        assert self.SECRET not in brief

    def test_a_retry_adds_one_line_per_finding_after_the_brief(self) -> None:
        findings = [
            DraftFinding.model_validate({"line": 3, "statement": "The list shows ten orders.", "cause": "no-mark"}),
            DraftFinding.model_validate({"line": 8, "statement": "A button pays.", "cause": "no-source"}),
        ]
        brief = "Draw the screen.\n"

        retry = DrawingBrief().retry_brief(brief, findings)

        assert retry.startswith(brief)
        assert [line for line in retry[len(brief) :].splitlines() if line.startswith("Line ")] == [
            "Line 3: no-mark: The list shows ten orders.",
            "Line 8: no-source: A button pays.",
        ]
