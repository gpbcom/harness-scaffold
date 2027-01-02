from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.adoption.ticket.exception import SECarryWriteError
from hscaffold.module.adoption.ticket.source.source import TicketSourceReader
from tests.module.adoption.ticket.carry.carry.helpers import (
    PUSH_APPROVED,
    STOPPED,
    a_carry,
    a_repository,
    contents,
    put_file,
    run,
)


class TestTicketCarryFailure:
    @pytest.fixture(autouse=True)
    def a_person(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("HSCAFFOLD_AGENT", raising=False)

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return a_repository(tmp_path)

    @pytest.mark.parametrize("blocked", [STOPPED, PUSH_APPROVED])
    def test_a_write_that_fails_restores_every_file_and_the_other_harness_still_reads(
        self, root: Path, blocked: str
    ) -> None:
        put_file(root / ".git" / "hscaffold" / blocked, "a file where the journal folder belongs\n")
        before = contents(root, (".hscaffold/",))
        read_before = TicketSourceReader(root).read_all()
        carry, _ = a_carry(root)

        with pytest.raises(SECarryWriteError):
            run(carry)

        assert contents(root, (".hscaffold/",)) == before
        assert TicketSourceReader(root).read_all() == read_before
        assert carry.report is None
