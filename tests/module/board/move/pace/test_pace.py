from __future__ import annotations

from itertools import pairwise
from time import monotonic, sleep
from typing import cast

import pytest

from hscaffold.module.board.move.exception import SEBoardMovePaceInvalid
from hscaffold.module.board.move.pace.pace import WritePace


class TestWritePace:
    def test_a_pace_without_a_limit_never_waits(self) -> None:
        pace = WritePace()

        assert pace.interval_s == 0.0
        assert pace.last_write_s is None
        started_s = monotonic()
        waits_s = [pace.wait() for _ in range(10)]

        assert monotonic() - started_s < 0.1
        assert waits_s == [0.0] * 10

    def test_the_interval_is_a_minute_shared_between_the_writes(self) -> None:
        assert WritePace(writes_per_minute=600).interval_s == 0.1

    def test_the_first_write_does_not_wait(self) -> None:
        assert WritePace(writes_per_minute=600).wait() == 0.0

    def test_successive_writes_are_spaced_by_the_interval(self) -> None:
        pace = WritePace(writes_per_minute=600)
        written_s = []
        for _ in range(10):
            pace.wait()
            written_s.append(monotonic())

        gaps_s = [later - earlier for earlier, later in pairwise(written_s)]

        assert min(gaps_s) >= pace.interval_s - 0.02

    def test_a_write_after_the_interval_has_passed_does_not_wait(self) -> None:
        pace = WritePace(writes_per_minute=600)
        pace.wait()
        sleep(pace.interval_s + 0.05)

        assert pace.wait() == 0.0

    @pytest.mark.parametrize("writes_per_minute", [0, -1, True, 1.5])
    def test_a_limit_that_is_not_a_positive_whole_number_is_refused(self, writes_per_minute: float) -> None:
        with pytest.raises(SEBoardMovePaceInvalid):
            WritePace(writes_per_minute=cast(int, writes_per_minute))

    def test_the_lowest_limit_and_the_length_of_a_minute_are_fixed(self) -> None:
        assert WritePace.WRITES_PER_MINUTE_MIN == 1
        assert WritePace.MINUTE_S == 60.0
