from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.engine.managed.file.template.placeholder.placeholder import PlaceholderFile
from hscaffold.module.ticket.exception import SETicketPlaceholderMissing


class TestPlaceholderFile:
    def _template(self, folder: Path, text: str) -> Path:
        path = folder / "template.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_each_placeholder_is_replaced(self, tmp_path: Path) -> None:
        path = self._template(tmp_path, "# {{ticket-id}}: {{title}}\n")

        filled = PlaceholderFile().fill(path, {"ticket-id": "T5.06", "title": "Open"})

        assert filled == "# T5.06: Open\n"

    def test_spaces_inside_the_braces_are_allowed(self, tmp_path: Path) -> None:
        path = self._template(tmp_path, "{{ title }} and {{title}}")

        assert PlaceholderFile().fill(path, {"title": "x"}) == "x and x"

    def test_a_value_holding_a_placeholder_is_not_expanded_again(self, tmp_path: Path) -> None:
        path = self._template(tmp_path, "{{a}} {{b}}")

        filled = PlaceholderFile().fill(path, {"a": "{{b}}", "b": "two"})

        assert filled == "{{b}} two"

    def test_a_text_without_placeholder_is_unchanged(self, tmp_path: Path) -> None:
        path = self._template(tmp_path, "plain\n")

        assert PlaceholderFile().fill(path, {}) == "plain\n"

    def test_a_placeholder_without_a_value_is_named(self, tmp_path: Path) -> None:
        path = self._template(tmp_path, "{{known}} {{missing-one}}")

        with pytest.raises(SETicketPlaceholderMissing) as raised:
            PlaceholderFile().fill(path, {"known": "x"})

        assert "missing-one" in raised.value.cause
