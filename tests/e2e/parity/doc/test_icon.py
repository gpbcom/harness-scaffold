from __future__ import annotations

# Standard library imports
import re

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.rule.icon.icon import PageIconCheck
from hscaffold.module.spec.folder.folder import SpecFolder
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestIconParity:
    TITLE = "# 📏 BR-F4-01 First rule"
    BARE_TITLE = "# BR-F4-01 First rule"
    HEADING_ICON = re.compile(r"^(#{1,6} )[^\w\s]+ ", flags=re.MULTILINE)

    def _init(self, project: CheckProject) -> ExitCode:
        console = TerminalConsole(probe=TtyProbe(interactive=False))
        return SpecFolder(project.roots(), "1.0.0", assume_yes=True, console=console).init()

    def test_the_pages_written_take_their_icons_from_the_one_list(self, empty_project: CheckProject) -> None:
        """Proves the parity row of ``.claude/scripts/docs/icons.py``."""
        assert self._init(empty_project) == ExitCode.SUCCESS

        icons = DocumentIcons().every_icon()
        pages = sorted(empty_project.docs.rglob("*.md"))
        assert pages
        for page in pages:
            text = page.read_text(encoding="utf-8")
            assert not [left for left in ("{{icon:", "{{badge:", "{{legend:") if left in text]
            title = next(line for line in text.splitlines() if line.startswith("# "))
            assert any(title.startswith(f"# {icon} ") for icon in icons), f"{page.name}: {title!r}"

    def test_a_page_is_judged_the_same_whatever_the_icons_of_its_headings(self, spec_project: CheckProject) -> None:
        """Proves the parity row of ``.claude/scripts/docs/icons.py``."""
        for page in spec_project.docs.rglob("*.md"):
            page.write_text(self.HEADING_ICON.sub(r"\1", page.read_text(encoding="utf-8")), encoding="utf-8")

        code, output = spec_project.run()

        assert code == ExitCode.SUCCESS, output

    def test_a_heading_without_its_icon_is_reported(self, spec_project: CheckProject) -> None:
        """Proves the parity row of ``.claude/scripts/docs/icons.py``."""
        spec_project.replace(spec_project.RULE_ONE, self.TITLE, self.BARE_TITLE)

        findings = PageIconCheck().findings(spec_project.read(spec_project.RULE_ONE), spec_project.RULE_ONE)
        code, output = spec_project.run()

        assert any(
            finding.kind == FindingKind.ICON_MISSING and finding.subject == "# BR-F4-01 First rule"
            for finding in findings
        )
        assert code == ExitCode.SUCCESS, output

    @pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="The engine lacks a restyle of existing pages with the list's icons."
    )
    def test_a_page_written_by_hand_gets_its_icons_back(self, spec_project: CheckProject) -> None:
        """Proves the parity row of ``.claude/scripts/docs/icons.py``."""
        spec_project.replace(spec_project.RULE_ONE, self.TITLE, self.BARE_TITLE)

        self._init(spec_project)

        assert self.TITLE in spec_project.read(spec_project.RULE_ONE).splitlines()
