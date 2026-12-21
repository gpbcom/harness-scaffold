from __future__ import annotations

import pytest

from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.theme.theme import Theme
from hscaffold.module.document.icon.icon import DocumentIcons


class TestTerminalAgreement:
    @pytest.mark.parametrize("kind", list(LineKind))
    def test_the_list_gives_each_line_kind_the_icon_of_the_terminal(self, kind: LineKind) -> None:
        assert DocumentIcons().icon(kind.value) == Theme.ICONS[kind]

    @pytest.mark.parametrize("kind", list(LineKind))
    def test_the_list_gives_each_line_kind_the_word_of_the_terminal_first(self, kind: LineKind) -> None:
        assert DocumentIcons().word(kind.value) == Theme.WORDS[kind]
