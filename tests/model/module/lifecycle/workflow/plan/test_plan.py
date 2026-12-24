from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.model.module.lifecycle.workflow.change.change import PackChange
from hscaffold.model.module.lifecycle.workflow.plan.exception import (
    SEInvalidWorkflowUpdatePlanException,
    SEWorkflowUpdatePlanDuplicateChange,
    SEWorkflowUpdatePlanInvalidChanges,
    SEWorkflowUpdatePlanInvalidRefusals,
)
from hscaffold.model.module.lifecycle.workflow.plan.plan import WorkflowUpdatePlan
from hscaffold.model.module.lifecycle.workflow.refusal.refusal import PackRefusal

REFUSAL = {
    "kind": "workflow",
    "name": "ci-flow",
    "reason": "unsigned",
    "detail": "The pack carries no signature.",
}

ChangeFactory = Callable[[str, str, str], PackChange]


class TestWorkflowUpdatePlan:
    @pytest.fixture
    def make_change(self, tmp_path: Path) -> ChangeFactory:
        def make(kind: str, name: str, version: str) -> PackChange:
            current: Dict[str, str] = {
                "kind": kind,
                "name": name,
                "source": "https://example.com/packs.git",
                "version": "1.0.0",
                "engine": ">=0.4",
                "signature": "unsigned",
                "hash": "sha256:" + "ab" * 32,
            }
            offered = PackPin.model_validate({**current, "version": version, "previous": "1.0.0"})
            preview = PackPreview.model_validate({"pin": offered, "files": ["pack.yaml"], "checkout": tmp_path})
            return PackChange.model_validate({"preview": preview, "current": PackPin.model_validate(current)})

        return make

    def test_defaults(self) -> None:
        plan = WorkflowUpdatePlan.model_validate({})
        assert plan.changes == []
        assert plan.refusals == []

    def test_full_valid_construction(self, make_change: ChangeFactory) -> None:
        change = make_change("rule", "alpha", "1.1.0")
        refusal = PackRefusal.model_validate(REFUSAL)
        plan = WorkflowUpdatePlan.model_validate({"changes": [change], "refusals": [refusal]})
        assert plan.changes == [change]
        assert plan.refusals == [refusal]

    def test_mappings_validate_as_changes_and_refusals(self, make_change: ChangeFactory) -> None:
        change = make_change("rule", "alpha", "1.1.0")
        plan = WorkflowUpdatePlan.model_validate({"changes": [change.model_dump()], "refusals": [dict(REFUSAL)]})
        assert plan.changes == [change]
        assert plan.refusals == [PackRefusal.model_validate(REFUSAL)]

    @pytest.mark.parametrize("field", ["changes", "refusals"])
    def test_none_becomes_the_default(self, field: str) -> None:
        plan = WorkflowUpdatePlan.model_validate({field: None})
        assert plan.changes == []
        assert plan.refusals == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("changes", "alpha", SEWorkflowUpdatePlanInvalidChanges),
            ("changes", 7, SEWorkflowUpdatePlanInvalidChanges),
            ("changes", {}, SEWorkflowUpdatePlanInvalidChanges),
            ("refusals", "alpha", SEWorkflowUpdatePlanInvalidRefusals),
            ("refusals", 7, SEWorkflowUpdatePlanInvalidRefusals),
            ("refusals", {}, SEWorkflowUpdatePlanInvalidRefusals),
        ],
    )
    def test_rejects_bad_values(
        self,
        field: str,
        value: Union[str, int, Dict[str, str]],
        exception: Type[SEInvalidWorkflowUpdatePlanException],
    ) -> None:
        with pytest.raises(exception) as caught:
            WorkflowUpdatePlan.model_validate({field: value})
        assert caught.value.cause == f"Invalid {field}: {value!r}."
        assert caught.value.action.startswith("Must be")

    def test_two_changes_of_the_same_kind_and_name_are_refused(self, make_change: ChangeFactory) -> None:
        changes: List[PackChange] = [make_change("rule", "alpha", "1.1.0"), make_change("rule", "alpha", "1.2.0")]
        with pytest.raises(SEWorkflowUpdatePlanDuplicateChange):
            WorkflowUpdatePlan.model_validate({"changes": changes})

    @pytest.mark.parametrize(("kind", "name"), [("workflow", "alpha"), ("rule", "beta")])
    def test_changes_differing_in_kind_or_name_are_accepted(
        self, make_change: ChangeFactory, kind: str, name: str
    ) -> None:
        changes: List[PackChange] = [make_change("rule", "alpha", "1.1.0"), make_change(kind, name, "1.1.0")]
        assert WorkflowUpdatePlan.model_validate({"changes": changes}).changes == changes

    def test_a_plan_without_changes_is_idle_even_with_refusals(self) -> None:
        assert WorkflowUpdatePlan.model_validate({}).idle is True
        assert WorkflowUpdatePlan.model_validate({"refusals": [dict(REFUSAL)]}).idle is True

    def test_a_plan_with_a_change_is_not_idle(self, make_change: ChangeFactory) -> None:
        plan = WorkflowUpdatePlan.model_validate({"changes": [make_change("rule", "alpha", "1.1.0")]})
        assert plan.idle is False

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            WorkflowUpdatePlan.model_validate({"colour": "red"})

    def test_round_trip(self, make_change: ChangeFactory) -> None:
        plan = WorkflowUpdatePlan.model_validate(
            {"changes": [make_change("rule", "alpha", "1.1.0")], "refusals": [dict(REFUSAL)]}
        )
        assert WorkflowUpdatePlan.model_validate(plan.model_dump()) == plan

    def test_the_model_is_frozen(self) -> None:
        plan = WorkflowUpdatePlan.model_validate({})
        with pytest.raises(ValidationError):
            plan.changes = []

    @pytest.mark.parametrize(
        "exception",
        [
            SEWorkflowUpdatePlanDuplicateChange,
            SEWorkflowUpdatePlanInvalidChanges,
            SEWorkflowUpdatePlanInvalidRefusals,
        ],
    )
    def test_every_exception_belongs_to_the_invalid_model_family(
        self, exception: Type[SEInvalidWorkflowUpdatePlanException]
    ) -> None:
        assert issubclass(exception, SEInvalidWorkflowUpdatePlanException)
        assert issubclass(exception, SEInvalidModelException)
