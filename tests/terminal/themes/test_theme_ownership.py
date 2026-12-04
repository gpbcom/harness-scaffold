from __future__ import annotations

# Standard library imports
import ast
import re
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.terminal.themes.theme_icons import ThemeIcons


class TestThemeOwnership:
    SOURCE = Path(__file__).resolve().parents[3] / "src" / "hscaffold"
    TAG = re.compile(
        r"\[/?(bold|dim|italic|underline|reverse|(bright_)?(black|red|green|yellow|blue|magenta|cyan|white))\b"
    )

    def _scan(self, root: Path, skip: Path) -> List[str]:
        forbidden = list(ThemeIcons().every_icon()) + list(ThemeIcons.MARKERS.values()) + ["\x1b"]
        found: List[str] = []
        for path in sorted(root.rglob("*.py")):
            if skip in path.parents:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    if any(alias.name == "rich" or alias.name.startswith("rich.") for alias in node.names):
                        found.append(f"{path}:{node.lineno}: imports rich")
                elif isinstance(node, ast.ImportFrom):
                    if node.module and (node.module == "rich" or node.module.startswith("rich.")):
                        found.append(f"{path}:{node.lineno}: imports rich")
                elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                    styled = any(item in node.value for item in forbidden) or bool(self.TAG.search(node.value))
                    if styled:
                        found.append(f"{path}:{node.lineno}: styling in a string")
        return found

    def test_nothing_outside_the_terminal_package_owns_a_colour_icon_or_rich_import(self) -> None:
        assert self._scan(self.SOURCE, self.SOURCE / "terminal") == []

    def test_the_scan_finds_an_icon_and_a_rich_import_in_a_tree(self, tmp_path: Path) -> None:
        (tmp_path / "icon.py").write_text('MESSAGE = "✅"\n', encoding="utf-8")
        (tmp_path / "console.py").write_text("import rich.console\n", encoding="utf-8")
        found = self._scan(tmp_path, tmp_path / "terminal")
        assert any("icon.py" in line for line in found)
        assert any("console.py" in line for line in found)

    @pytest.mark.parametrize("text", ["\\x1b[0m", "[ok]", "[red]", "[/bold]", "[bright_black]"])
    def test_the_scan_finds_an_escape_a_marker_and_a_colour_tag(self, tmp_path: Path, text: str) -> None:
        (tmp_path / "leak.py").write_text(f'VALUE = "{text}"\n', encoding="utf-8")
        assert len(self._scan(tmp_path, tmp_path / "terminal")) == 1
