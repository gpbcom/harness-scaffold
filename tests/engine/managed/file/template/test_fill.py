from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.engine.managed.exception import SETemplateVariableMissing
from hscaffold.engine.managed.file.template.template import TemplateRenderer


class TestTemplateRendererFill:
    def _template(self, folder: Path, text: str) -> Path:
        path = folder / "template.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_each_placeholder_is_replaced(self, tmp_path: Path) -> None:
        path = self._template(tmp_path, "# {{ticket-id}}: {{title}}\n")

        filled = TemplateRenderer().fill(path, {"ticket-id": "T5.06", "title": "Open"})

        assert filled == "# T5.06: Open\n"

    def test_spaces_inside_the_braces_are_allowed(self, tmp_path: Path) -> None:
        path = self._template(tmp_path, "{{ title }} and {{title}}")

        assert TemplateRenderer().fill(path, {"title": "x"}) == "x and x"

    def test_a_value_holding_a_placeholder_is_not_expanded_again(self, tmp_path: Path) -> None:
        path = self._template(tmp_path, "{{a}} {{b}}")

        filled = TemplateRenderer().fill(path, {"a": "{{b}}", "b": "two"})

        assert filled == "{{b}} two"

    def test_a_text_without_placeholder_is_unchanged(self, tmp_path: Path) -> None:
        path = self._template(tmp_path, "plain\n")

        assert TemplateRenderer().fill(path, {}) == "plain\n"

    def test_a_placeholder_without_a_value_is_named(self, tmp_path: Path) -> None:
        path = self._template(tmp_path, "{{known}} {{missing-one}}")

        with pytest.raises(SETemplateVariableMissing) as raised:
            TemplateRenderer().fill(path, {"known": "x"})

        assert "missing-one" in raised.value.cause
