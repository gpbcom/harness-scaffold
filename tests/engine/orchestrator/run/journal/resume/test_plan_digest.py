from __future__ import annotations

# Standard library imports
import copy
import hashlib
import re
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalPlanInvalid
from hscaffold.engine.orchestrator.run.journal.resume.resume import JournalResumePlanner
from hscaffold.model.engine.orchestrator.run.journal.digest.digest import TaskDigest


def a_plan() -> List[Dict[str, JsonValue]]:
    return [
        {"id": "K01", "title": "Models", "brief": "Write the models.", "depends_on": []},
        {"id": "K02", "title": "Digest", "brief": "Write the digest.", "depends_on": ["K01"]},
        {"id": "K03", "title": "Naïve café", "brief": "Écrire.", "depends_on": ["K01", "K02"]},
    ]


class TestPlanDigest:
    def test_a_digest_is_sha256_then_64_lowercase_hex_characters(self) -> None:
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", JournalResumePlanner().digest({"id": "K01"}))

    def test_a_digest_is_the_sha256_of_the_canonical_json(self) -> None:
        planner = JournalResumePlanner()
        value: JsonValue = {"b": 1, "a": "é"}
        expected = hashlib.sha256(planner.canonical(value).encode("utf-8")).hexdigest()
        assert planner.digest(value) == f"sha256:{expected}"

    def test_the_key_order_does_not_change_the_digest(self) -> None:
        planner = JournalResumePlanner()
        first: JsonValue = {"id": "K01", "nested": {"a": 1, "b": [1, 2]}, "z": "x"}
        second: JsonValue = {"z": "x", "nested": {"b": [1, 2], "a": 1}, "id": "K01"}
        assert planner.digest(first) == planner.digest(second)

    def test_a_different_value_gives_a_different_digest(self) -> None:
        planner = JournalResumePlanner()
        assert planner.digest({"id": "K01"}) != planner.digest({"id": "K02"})

    def test_the_canonical_form_has_no_whitespace_between_tokens(self) -> None:
        assert JournalResumePlanner().canonical({"b": [1, 2], "a": {"c": None}}) == '{"a":{"c":null},"b":[1,2]}'

    def test_the_canonical_form_keeps_non_ascii_letters(self) -> None:
        canonical = JournalResumePlanner().canonical({"title": "Naïve café"})
        assert canonical == '{"title":"Naïve café"}'
        assert "\\u" not in canonical

    def test_task_digests_gives_one_digest_per_task_in_plan_order(self) -> None:
        planner = JournalResumePlanner()
        plan = a_plan()
        digests = planner.task_digests(plan)
        assert [entry.id for entry in digests] == ["K01", "K02", "K03"]
        assert digests == [TaskDigest(id=str(task["id"]), digest=planner.digest(task)) for task in plan]

    def test_editing_one_brief_changes_that_task_digest_only(self) -> None:
        planner = JournalResumePlanner()
        before = planner.task_digests(a_plan())
        edited = copy.deepcopy(a_plan())
        edited[1]["brief"] = "Write the digest, differently."
        after = planner.task_digests(edited)
        assert after[1].digest != before[1].digest
        assert after[0] == before[0]
        assert after[2] == before[2]

    def test_the_plan_digest_is_stable_for_the_same_plan(self) -> None:
        planner = JournalResumePlanner()
        assert planner.plan_digest(a_plan()) == planner.plan_digest(a_plan())
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", planner.plan_digest(a_plan()))

    def test_the_plan_digest_does_not_depend_on_key_order(self) -> None:
        planner = JournalResumePlanner()
        reordered = [dict(reversed(list(task.items()))) for task in a_plan()]
        assert planner.plan_digest(reordered) == planner.plan_digest(a_plan())

    def test_the_plan_digest_changes_when_the_task_order_changes(self) -> None:
        planner = JournalResumePlanner()
        plan = a_plan()
        assert planner.plan_digest(list(reversed(plan))) != planner.plan_digest(plan)

    def test_the_plan_digest_changes_when_a_task_changes(self) -> None:
        planner = JournalResumePlanner()
        edited = copy.deepcopy(a_plan())
        edited[2]["brief"] = "Changed."
        assert planner.plan_digest(edited) != planner.plan_digest(a_plan())

    @pytest.mark.parametrize(
        "bad_tasks",
        [
            [{"id": "K01"}, {"title": "no id"}],
            [{"id": ""}],
            [{"id": "   "}],
            [{"id": 3}],
            [{"id": None}],
            [{"id": ["K01"]}],
            [{"id": "K01"}, {"id": "K01"}],
        ],
        ids=["missing-id", "empty-id", "blank-id", "number-id", "null-id", "list-id", "duplicate-id"],
    )
    @pytest.mark.parametrize("method", ["task_digests", "plan_digest"])
    def test_a_plan_with_a_bad_task_id_is_refused(self, method: str, bad_tasks: List[Dict[str, JsonValue]]) -> None:
        with pytest.raises(SEJournalPlanInvalid):
            getattr(JournalResumePlanner(), method)(bad_tasks)
