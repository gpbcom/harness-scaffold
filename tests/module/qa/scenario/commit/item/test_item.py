from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Optional, Type

import pytest

from hscaffold.module.qa.scenario.commit.item.item import TicketItems
from hscaffold.module.qa.scenario.exception import SEScenarioTicketUnreadable


class TestTicketItems:
    @staticmethod
    def ticket(folder: Path, text: str) -> Path:
        path = folder / "TICKET.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_the_ids_of_the_link_labels_are_read(self, tmp_path: Path) -> None:
        path = self.ticket(
            tmp_path,
            "# T9.34\n\n"
            "- [📝 UC-F6-09](../specs/uc-f6-09.md)\n"
            "- [🔌 I-T01-02](../specs/i-t01-02.md)\n"
            "- [🗃️ E-F8-03](../specs/e-f8-03.md)\n",
        )
        assert TicketItems().read(path) == ["E-F8-03", "I-T01-02", "UC-F6-09"]

    @pytest.mark.parametrize(
        "label",
        [
            "**BR-F8-02**",
            "`BR-F8-02`",
            "_BR-F8-02_",
            "(BR-F8-02)",
            "BR-F8-02:",
            "BR-F8-02,",
            "BR-F8-02;",
            "the rule BR-F8-02 of the fleet",
        ],
    )
    def test_an_id_is_read_from_among_the_punctuation_and_words_of_a_label(self, tmp_path: Path, label: str) -> None:
        path = self.ticket(tmp_path, f"See [{label}](br.md).\n")
        assert TicketItems().read(path) == ["BR-F8-02"]

    @pytest.mark.parametrize("label", ["T9.33", "P9", "S26", "D60", "🎫 T9.33", "the README"])
    def test_a_label_that_names_no_specification_item_is_not_read(self, tmp_path: Path, label: str) -> None:
        path = self.ticket(tmp_path, f"See [{label}](page.md).\n")
        assert TicketItems().read(path) == []

    @pytest.mark.parametrize(
        "text",
        [
            "The ticket delivers UC-F6-09.\n",
            "[the page](../specs/UC-F6-09.md)\n",
            "[the page](page.md) UC-F6-09\n",
            "UC-F6-09 [the page](page.md)\n",
            "[UC-F6-09] with no target\n",
        ],
    )
    def test_an_id_outside_a_link_label_is_not_read(self, tmp_path: Path, text: str) -> None:
        assert TicketItems().read(self.ticket(tmp_path, text)) == []

    def test_the_ids_are_sorted_and_listed_once(self, tmp_path: Path) -> None:
        path = self.ticket(
            tmp_path,
            "[UC-F8-03](a.md) and [BR-F8-02](b.md), [UC-F6-09](c.md)\n\n[📝 UC-F8-03](a.md) [BR-F8-02](b.md)\n",
        )
        assert TicketItems().read(path) == ["BR-F8-02", "UC-F6-09", "UC-F8-03"]

    @pytest.mark.parametrize(
        ("content", "cause"),
        [(None, FileNotFoundError), (b"\xff\xfe[UC-F6-09](a.md)", UnicodeDecodeError)],
    )
    def test_a_ticket_that_cannot_be_read_is_refused_and_logged(
        self,
        tmp_path: Path,
        caplog: pytest.LogCaptureFixture,
        content: Optional[bytes],
        cause: Type[Exception],
    ) -> None:
        path = tmp_path / "TICKET.md"
        if content is not None:
            path.write_bytes(content)
        with pytest.raises(SEScenarioTicketUnreadable) as raised:
            TicketItems().read(path)
        assert isinstance(raised.value.__cause__, cause)
        levels: List[int] = [record.levelno for record in caplog.records]
        assert logging.ERROR in levels
