from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.spec.duplicate.enums import DuplicateStatus
from hscaffold.module.spec.duplicate.duplicate import DuplicateCheck
from tests.module.spec.duplicate.duplicate.helpers import DuplicateProject
from tests.module.spec.duplicate.duplicate.stand_in_tool import SameAnswerAdapter


class TestConfirm:
    def _two_pairs(self, project: DuplicateProject, mark: str = "") -> None:
        project.entity(1, "Customer")
        project.entity(2, "Customers")
        project.entity(3, "Invoice", body=f"A bill.\n\n{mark}")
        project.entity(4, "Invoices", body=f"Bills.\n\n{mark}")

    def test_with_no_ai_tool_every_pair_stays_possible(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._two_pairs(project)
        tree = project.tree()
        check = DuplicateCheck()
        pairs = check.candidates(tree)

        kept = check.confirm(tree, project.config(), pairs)

        assert len(pairs) == 2
        assert kept == pairs
        assert [pair.status for pair in kept] == [DuplicateStatus.POSSIBLE] * 2
        assert check.notices == []

    def test_an_agent_that_clears_a_pair_drops_it(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._two_pairs(project)
        tree = project.tree()
        check = DuplicateCheck(adapter=SameAnswerAdapter(SameAnswerAdapter.DIFFERENT))

        kept = check.confirm(tree, project.config(with_tool=True), check.candidates(tree))

        assert kept == []
        assert check.notices == []

    def test_an_agent_that_confirms_a_pair_keeps_it_and_picks_no_option(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._two_pairs(project)
        project.use_case(1, "Creates one E-F4-02.")
        before = project.snapshot()
        tree = project.tree()
        check = DuplicateCheck(adapter=SameAnswerAdapter(SameAnswerAdapter.SAME))
        pairs = check.candidates(tree)

        kept = check.confirm(tree, project.config(with_tool=True), pairs)

        assert kept == [pair.with_status(DuplicateStatus.CONFIRMED) for pair in pairs]
        assert check.finding(tree, kept[0]).options == DuplicateCheck().finding(tree, pairs[0]).options
        assert check.notices == []
        assert project.snapshot() == before

    def test_the_agent_reads_the_whole_text_of_both_pages_of_each_pair(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._two_pairs(project, SameAnswerAdapter.MARK)
        tree = project.tree()
        check = DuplicateCheck(adapter=SameAnswerAdapter(SameAnswerAdapter.SAME_WHEN_MARKED))

        kept = check.confirm(tree, project.config(with_tool=True), check.candidates(tree))

        assert [(pair.first_id, pair.second_id, pair.status) for pair in kept] == [
            ("E-F4-03", "E-F4-04", DuplicateStatus.CONFIRMED)
        ]

    @pytest.mark.parametrize(
        "adapter",
        [
            SameAnswerAdapter(executable="/nonexistent/tool-of-the-test"),
            SameAnswerAdapter(SameAnswerAdapter.FAILING),
            SameAnswerAdapter(SameAnswerAdapter.OUTSIDE),
            SameAnswerAdapter(SameAnswerAdapter.PLAIN),
        ],
        ids=["missing-executable", "failed-run", "answer-outside-the-brief", "plain-text"],
    )
    def test_an_agent_that_fails_keeps_the_pairs_possible_with_one_notice(
        self, tmp_path: Path, adapter: SameAnswerAdapter
    ) -> None:
        project = DuplicateProject(tmp_path)
        self._two_pairs(project)
        tree = project.tree()
        check = DuplicateCheck(adapter=adapter)
        pairs = check.candidates(tree)

        kept = check.confirm(tree, project.config(with_tool=True), pairs)

        assert kept == pairs
        assert check.notices == [DuplicateCheck.UNCONFIRMED_NOTICE.format(count=2)]

    def test_the_notice_counts_only_the_pairs_the_agent_failed_on(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._two_pairs(project, SameAnswerAdapter.MARK)
        tree = project.tree()
        check = DuplicateCheck(adapter=SameAnswerAdapter(SameAnswerAdapter.FAILING_WHEN_MARKED))

        kept = check.confirm(tree, project.config(with_tool=True), check.candidates(tree))

        assert [pair.status for pair in kept] == [DuplicateStatus.CONFIRMED, DuplicateStatus.POSSIBLE]
        assert check.notices == [DuplicateCheck.UNCONFIRMED_NOTICE.format(count=1)]

    def test_an_adapter_that_cannot_be_looked_up_keeps_every_pair_with_one_notice(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._two_pairs(project)
        tree = project.tree()
        empty = tmp_path / "no-package"
        empty.mkdir()
        check = DuplicateCheck(lookup=AdapterLookup(registry=Registry(paths=[str(empty)])))
        pairs = check.candidates(tree)

        kept = check.confirm(tree, project.config(with_tool=True), pairs)

        assert kept == pairs
        assert check.notices == [DuplicateCheck.UNCONFIRMED_NOTICE.format(count=2)]

    def test_no_pair_gives_nothing_and_no_notice(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        check = DuplicateCheck(adapter=SameAnswerAdapter(SameAnswerAdapter.FAILING))

        assert check.confirm(project.tree(), project.config(), []) == []
        assert check.notices == []
