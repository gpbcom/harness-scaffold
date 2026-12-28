from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.manual.page.page import ManualPage


class TestInstallPage:
    CHANNELS: ClassVar[List[str]] = ["Binary", "PyPI", "Homebrew", "winget", "Scoop", "Install scripts"]
    CHECK: ClassVar[str] = "Check the install"
    SIGNING: ClassVar[str] = "Signing"

    def _page(self) -> ManualPage:
        return ManualPage(ManualPage.FOLDER / "install.md")

    def test_the_headings_are_the_channels_then_the_check_and_the_signing(self) -> None:
        expected = [*self.CHANNELS, self.CHECK, self.SIGNING]
        found = [heading for heading in self._page().headings() if heading in expected]
        assert found == expected, f"install.md: the '## ' headings are {found}"

    @pytest.mark.parametrize("heading", CHANNELS)
    def test_each_channel_gives_its_command(self, heading: str) -> None:
        page = self._page()
        blocks = page.blocks("shell", heading) + page.blocks("powershell", heading)
        assert blocks, f"install.md: no 'shell' or 'powershell' block under '## {heading}'"

    def test_the_check_of_the_install_runs_the_version_command(self) -> None:
        lines = [line.rstrip() for block in self._page().blocks("console", self.CHECK) for line in block.splitlines()]
        assert "$ hscaffold --version" in lines, f"install.md: '## {self.CHECK}' does not run '--version'"

    @pytest.mark.parametrize(
        "path",
        [
            "docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md",
            "docs/specs/07-questions/q4-code-signing-of-the-binaries.md",
        ],
    )
    def test_the_signing_note_links_its_specification(self, path: str) -> None:
        targets = [target.split("#")[0] for target in ManualPage.LINK.findall(self._page().section(self.SIGNING))]
        assert ManualPage.REPOSITORY_URL + path in targets, f"install.md: '## {self.SIGNING}' does not link {path}"
