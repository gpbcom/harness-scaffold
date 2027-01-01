from __future__ import annotations

from pathlib import Path
from typing import Callable

import pytest

from hscaffold.engine.managed.layer.exception import (
    SEPackLayerBaseMissingError,
    SEPackLayerBaseRangeError,
    SEPackLayerChangeError,
    SEPackLayerControlError,
    SEPackLayerLoopError,
    SEPackLayerTooDeepError,
)
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.workflow.extension.extension.helpers import (
    ANY_VERSION,
    a_change,
    an_added_step,
    extensions,
    write_extension,
    write_file,
)
from tests.module.lifecycle.workflow.update.update.helpers import (
    ENGINE,
    FIRST_TURNS,
    pinned_workflow,
    workflow_text,
)


class TestWorkflowExtensionResolve:
    @pytest.mark.parametrize("name", ["default", "quick"])
    def test_a_shipped_pack_extends_nothing(self, root: Path, name: str) -> None:
        shipped = WorkflowPackFile(version=ENGINE).read(name)

        resolved = extensions(root).resolve(name)

        assert resolved.pack == shipped
        assert resolved.chain == [f"{name}@{shipped.version}"]
        assert resolved.serialize_origins(resolved.origins) == {step.name: name for step in shipped.steps}
        assert resolved.extends_nothing is True

    @pytest.mark.parametrize("name", ["copy", "default"])
    def test_a_full_copy_of_the_team_runs_unchanged(self, root: Path, name: str) -> None:
        write_file(root, name, workflow_text(name, "7", 12).encode("utf-8"))

        resolved = extensions(root).resolve(name)

        assert resolved.chain == [f"{name}@7"]
        assert resolved.extends_nothing is True
        assert set(resolved.serialize_origins(resolved.origins).values()) == {name}
        assert resolved.pack.steps[0].max_turns == 12

    def test_an_extension_named_as_its_base_is_applied_on_the_shipped_pack(self, root: Path) -> None:
        write_extension(root, "default", changes=[a_change("waves", **{"max-agents": 4})], version="2")

        resolved = extensions(root).resolve("default")

        steps = {step.name: step for step in resolved.pack.steps}
        assert resolved.chain == ["default@1", "default@2"]
        assert resolved.extends_nothing is False
        assert steps["waves"].max_agents == 4
        assert len(steps) == len(WorkflowPackFile(version=ENGINE).read("default").steps)

    def test_an_extension_named_as_its_base_is_applied_on_the_pinned_pack(
        self, root: Path, local_source: Callable[[str], LocalSource]
    ) -> None:
        pinned_workflow(local_source, root)
        write_extension(root, "team", f"team@{ANY_VERSION}", [a_change("waves", **{"max-agents": 4})], "3")

        resolved = extensions(root).resolve("team")

        steps = {step.name: step for step in resolved.pack.steps}
        assert len(resolved.chain) == 2
        assert resolved.chain[0].startswith("team@1")
        assert resolved.chain[1] == "team@3"
        assert steps["plan"].max_turns == FIRST_TURNS
        assert steps["waves"].max_agents == 4

    def test_a_chain_is_applied_from_the_deepest_base_and_names_who_set_each_step(self, root: Path) -> None:
        write_extension(
            root,
            "middle",
            changes=[a_change("waves", **{"max-agents": 4}), an_added_step("security", "review")],
            version="2",
        )
        write_extension(root, "top", "middle@>=2", [a_change("done-check", rounds=3)], "3")

        resolved = extensions(root).resolve("top")

        steps = {step.name: step for step in resolved.pack.steps}
        names = [step.name for step in resolved.pack.steps]
        assert resolved.chain == ["default@1", "middle@2", "top@3"]
        assert resolved.pack.name == "top"
        assert steps["waves"].max_agents == 4
        assert steps["done-check"].rounds == 3
        assert names.index("security") == names.index("review") + 1
        assert resolved.serialize_origins(resolved.origins)["waves"] == "middle"
        assert resolved.serialize_origins(resolved.origins)["security"] == "middle"
        assert resolved.serialize_origins(resolved.origins)["done-check"] == "top"
        assert resolved.serialize_origins(resolved.origins)["plan"] == "default"
        assert set(resolved.serialize_origins(resolved.origins)) == set(names)

    def test_a_chain_of_three_extensions_is_resolved(self, root: Path) -> None:
        write_extension(root, "one")
        write_extension(root, "two", "one@>=1")
        write_extension(root, "three", "two@>=1")

        resolved = extensions(root).resolve("three")

        assert resolved.chain == ["default@1", "one@1", "two@1", "three@1"]

    def test_a_chain_of_four_extensions_is_refused(self, root: Path) -> None:
        write_extension(root, "one")
        write_extension(root, "two", "one@>=1")
        write_extension(root, "three", "two@>=1")
        write_extension(root, "four", "three@>=1")

        with pytest.raises(SEPackLayerTooDeepError):
            extensions(root).resolve("four")

    def test_a_loop_of_extensions_is_refused(self, root: Path) -> None:
        write_extension(root, "one", "two@>=1")
        write_extension(root, "two", "one@>=1")

        with pytest.raises(SEPackLayerLoopError):
            extensions(root).resolve("one")

    def test_a_base_that_no_pack_has_is_refused(self, root: Path) -> None:
        write_extension(root, "mine", "nowhere@>=1")

        with pytest.raises(SEPackLayerBaseMissingError):
            extensions(root).resolve("mine")

    def test_a_base_whose_version_is_outside_the_range_is_refused(self, root: Path) -> None:
        write_extension(root, "mine", "default@>=2,<3")

        with pytest.raises(SEPackLayerBaseRangeError):
            extensions(root).resolve("mine")

    @pytest.mark.parametrize(
        "change",
        [
            {"operation": "remove", "key": "plan-approval"},
            {"operation": "remove", "key": "code-review"},
            an_added_step("early", "plan", "implementer"),
        ],
    )
    def test_an_extension_that_removes_a_control_of_the_person_is_refused(self, root: Path, change: dict) -> None:
        write_extension(root, "mine", changes=[change])

        with pytest.raises(SEPackLayerControlError):
            extensions(root).resolve("mine")

    def test_a_change_of_a_step_the_base_lacks_is_refused(self, root: Path) -> None:
        write_extension(root, "mine", changes=[a_change("absent", rounds=3)])

        with pytest.raises(SEPackLayerChangeError):
            extensions(root).resolve("mine")
