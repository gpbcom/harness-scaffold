from __future__ import annotations

# First-party imports
from hscaffold.module.adoption.pipeline.number.number import RuleNumbering


class TestRuleNumbering:
    def test_the_first_id_of_an_empty_list_is_ar_01(self) -> None:
        assert RuleNumbering([]).take() == "AR-01"

    def test_the_next_id_is_ar_02(self) -> None:
        numbering = RuleNumbering([])
        numbering.take()
        assert numbering.take() == "AR-02"

    def test_the_id_is_one_above_the_highest_taken(self) -> None:
        assert RuleNumbering(["AR-07", "AR-03"]).take() == "AR-08"

    def test_an_id_is_never_given_twice(self) -> None:
        numbering = RuleNumbering(["AR-02"])
        given = [numbering.take() for _ in range(5)]
        assert len(set(given)) == 5
        assert "AR-02" not in given
