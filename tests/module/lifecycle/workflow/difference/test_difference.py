from __future__ import annotations

# Standard library imports
from logging import getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackEngineExcluded, SEWorkflowPackMissing
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.extension.catalog.exception import SECatalogInvalid, SECatalogUnparsable
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.workflow.difference.difference import PackDifference


class TestPackDifference:
    VERSION: ClassVar[str] = "1.0.0"
    NAME: ClassVar[str] = "default"

    def _pack(
        self,
        changes: Optional[Dict[str, Dict[str, JsonValue]]] = None,
        removed: Optional[List[str]] = None,
        added: Optional[List[Dict[str, JsonValue]]] = None,
    ) -> WorkflowPack:
        data = WorkflowPackFile(version=self.VERSION).read(self.NAME).model_dump(mode="json")
        steps = [step for step in data["steps"] if step["name"] not in (removed or [])]
        for step in steps:
            step.update((changes or {}).get(step["name"], {}))
        index = [step["name"] for step in steps].index("code-review")
        steps[index:index] = added or []
        data["steps"] = steps
        return WorkflowPack.model_validate(data)

    def _entry(
        self,
        name: str,
        turn_limit: JsonValue = 40,
        input_usd: JsonValue = 0.000003,
        output_usd: JsonValue = 0.000015,
    ) -> Dict[str, JsonValue]:
        return {
            "name": name,
            "turn-limit": turn_limit,
            "input-usd-per-token": input_usd,
            "output-usd-per-token": output_usd,
        }

    def _data(
        self,
        provider: str = "acme",
        tiers: Optional[Dict[str, str]] = None,
        reasoning: Optional[Dict[str, str]] = None,
        models: Optional[List[Dict[str, JsonValue]]] = None,
    ) -> Dict[str, JsonValue]:
        return {
            "provider": provider,
            "version": "1",
            "reasoning-kind": "effort",
            "tiers": {"strong": "big", "mid": "medium", "light": "small", **(tiers or {})},
            "reasoning": {"low": "low", "medium": "medium", "high": "high", **(reasoning or {})},
            "models": [*(models or [self._entry("big"), self._entry("medium"), self._entry("small")])],
        }

    def _catalogue(
        self,
        tiers: Optional[Dict[str, str]] = None,
        reasoning: Optional[Dict[str, str]] = None,
        models: Optional[List[Dict[str, JsonValue]]] = None,
    ) -> ProviderCatalog:
        return ProviderCatalog.model_validate(self._data(tiers=tiers, reasoning=reasoning, models=models))

    def _write(self, folder: Path, file: str, data: JsonValue) -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / file).write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return folder

    def _workflow_folder(self, folder: Path, pack: WorkflowPack) -> Path:
        self._write(folder, PackDifference.MANIFEST, {"kind": "workflow"})
        return self._write(folder, f"{self.NAME}.yaml", pack.model_dump(mode="json"))

    def _catalogue_folder(self, folder: Path, *catalogues: Dict[str, JsonValue]) -> Path:
        self._write(folder, PackDifference.MANIFEST, {"kind": "catalogue"})
        for data in catalogues:
            self._write(folder, f"{data['provider']}.yaml", data)
        return folder

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {str(path.relative_to(root)): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}

    def test_the_engine_version_and_the_logger_are_kept(self) -> None:
        logger = getLogger("difference")
        difference = PackDifference(self.VERSION, logger)
        assert (difference.engine_version, difference.logger) == (self.VERSION, logger)

    def test_the_manifest_is_the_pack_manifest(self) -> None:
        assert PackDifference.MANIFEST == "hscaffold-pack.yaml"

    def test_identical_workflow_packs_give_no_line(self) -> None:
        assert PackDifference().workflow(self._pack(), self._pack()) == []

    def test_a_workflow_pack_with_no_earlier_one_counts_its_steps_as_added(self) -> None:
        after = self._pack()
        assert PackDifference().workflow(None, after) == [f"steps: {len(after.steps)} added"]

    def test_an_added_step_is_counted_and_gives_no_line_of_its_own(self) -> None:
        extra: Dict[str, JsonValue] = {"name": "extra", "kind": "run-agent", "agent-kind": "explainer", "tier": "mid"}
        assert PackDifference().workflow(self._pack(), self._pack(added=[extra])) == ["steps: 1 added"]

    def test_removed_steps_are_counted(self) -> None:
        assert PackDifference().workflow(self._pack(), self._pack(removed=["explain"])) == ["steps: 1 removed"]

    def test_a_renamed_step_is_one_added_and_one_removed(self) -> None:
        after = self._pack(changes={"explain": {"name": "describe"}})
        assert PackDifference().workflow(self._pack(), after) == ["steps: 1 added", "steps: 1 removed"]

    @pytest.mark.parametrize(
        ("step", "change", "line"),
        [
            ("plan", {"max-turns": 60}, "turn limit of plan: 40 -> 60"),
            ("plan", {"max-turns": None}, "turn limit of plan: 40 -> none"),
            ("review", {"max-turns": 20}, "turn limit of review: none -> 20"),
            ("plan", {"tier": "mid"}, "tier of plan: strong -> mid"),
            ("explain", {"tier": None}, "tier of explain: mid -> none"),
            ("plan", {"reasoning": "low"}, "reasoning of plan: high -> low"),
            ("review", {"reasoning": "medium"}, "reasoning of review: none -> medium"),
        ],
    )
    def test_a_changed_setting_of_a_step_gives_its_line(
        self, step: str, change: Dict[str, JsonValue], line: str
    ) -> None:
        assert PackDifference().workflow(self._pack(), self._pack(changes={step: change})) == [line]

    def test_a_change_of_rounds_gives_no_line(self) -> None:
        assert PackDifference().workflow(self._pack(), self._pack(changes={"review": {"rounds": 3}})) == []

    def test_the_lines_of_a_workflow_keep_the_pinned_order(self) -> None:
        extra: Dict[str, JsonValue] = {"name": "extra", "kind": "run-gate"}
        after = self._pack(
            changes={
                "review": {"reasoning": "low", "tier": "mid", "max-turns": 10},
                "plan": {"reasoning": "medium", "max-turns": 50},
            },
            removed=["explain"],
            added=[extra],
        )
        assert PackDifference().workflow(self._pack(), after) == [
            "steps: 1 added",
            "steps: 1 removed",
            "turn limit of plan: 40 -> 50",
            "reasoning of plan: high -> medium",
            "turn limit of review: none -> 10",
            "tier of review: strong -> mid",
            "reasoning of review: none -> low",
        ]

    def test_identical_catalogues_give_no_line(self) -> None:
        assert PackDifference().catalogue(self._catalogue(), self._catalogue()) == []

    def test_a_catalogue_with_no_earlier_one_counts_its_entries_as_added(self) -> None:
        assert PackDifference().catalogue(None, self._catalogue()) == ["entries: 3 added"]

    @pytest.mark.parametrize(
        ("tiers", "line"),
        [
            ({"light": "medium"}, "models: 1 changed"),
            ({"strong": "small", "mid": "big", "light": "medium"}, "models: 3 changed"),
        ],
    )
    def test_the_tiers_that_map_to_another_model_are_counted(self, tiers: Dict[str, str], line: str) -> None:
        assert PackDifference().catalogue(self._catalogue(), self._catalogue(tiers=tiers)) == [line]

    @pytest.mark.parametrize(
        ("reasoning", "line"),
        [({"high": "max"}, "reasoning: 1 changed"), ({"low": "a", "medium": "b"}, "reasoning: 2 changed")],
    )
    def test_the_changed_reasoning_settings_are_counted(self, reasoning: Dict[str, str], line: str) -> None:
        assert PackDifference().catalogue(self._catalogue(), self._catalogue(reasoning=reasoning)) == [line]

    @pytest.mark.parametrize("without_first", [True, False])
    def test_a_reasoning_level_that_one_side_lacks_is_a_change(self, without_first: bool) -> None:
        data = self._data()
        data.pop("reasoning-kind")
        data.pop("reasoning")
        pair = [ProviderCatalog.model_validate(data), self._catalogue()]
        before, after = pair if without_first else list(reversed(pair))
        assert PackDifference().catalogue(before, after) == ["reasoning: 3 changed"]

    def test_added_and_removed_entries_are_counted_by_name(self) -> None:
        kept = [self._entry("big"), self._entry("medium"), self._entry("small")]
        before = self._catalogue(models=[*kept, self._entry("old")])
        after = self._catalogue(models=[*kept, self._entry("new", turn_limit=5), self._entry("newer", input_usd=1)])
        assert PackDifference().catalogue(before, after) == ["entries: 2 added", "entries: 1 removed"]

    def test_the_order_of_the_entries_is_no_change(self) -> None:
        models = [self._entry("small"), self._entry("medium"), self._entry("big")]
        assert PackDifference().catalogue(self._catalogue(), self._catalogue(models=models)) == []

    @pytest.mark.parametrize(
        ("entry", "line"),
        [
            ({"turn-limit": 80}, "turn limits: 1 changed"),
            ({"turn-limit": "not-known"}, "turn limits: 1 changed"),
            ({"input-usd-per-token": 0.5}, "prices: 1 changed"),
            ({"output-usd-per-token": 0.5}, "prices: 1 changed"),
            ({"input-usd-per-token": 0.5, "output-usd-per-token": "not-known"}, "prices: 1 changed"),
        ],
    )
    def test_a_changed_figure_of_an_entry_is_counted(self, entry: Dict[str, JsonValue], line: str) -> None:
        models = [{**self._entry("big"), **entry}, self._entry("medium"), self._entry("small")]
        assert PackDifference().catalogue(self._catalogue(), self._catalogue(models=models)) == [line]

    def test_the_lines_of_a_catalogue_keep_the_pinned_order(self) -> None:
        before = self._catalogue(
            models=[self._entry("big"), self._entry("medium"), self._entry("small"), self._entry("old")]
        )
        after = self._catalogue(
            tiers={"light": "new"},
            reasoning={"high": "max"},
            models=[
                self._entry("big", turn_limit=80, input_usd=0.5),
                self._entry("medium", output_usd=0.5),
                self._entry("small"),
                self._entry("new"),
            ],
        )
        assert PackDifference().catalogue(before, after) == [
            "models: 1 changed",
            "reasoning: 1 changed",
            "entries: 1 added",
            "entries: 1 removed",
            "turn limits: 1 changed",
            "prices: 2 changed",
        ]

    def test_of_compares_the_workflow_file_of_both_folders(self, tmp_path: Path) -> None:
        before = self._workflow_folder(tmp_path / "before", self._pack())
        after = self._workflow_folder(tmp_path / "after", self._pack(changes={"plan": {"max-turns": 60}}))
        lines = PackDifference(self.VERSION).of(PackKind.WORKFLOW, self.NAME, before, after)
        assert lines == ["turn limit of plan: 40 -> 60"]

    def test_of_a_workflow_pack_with_no_earlier_folder_counts_its_steps_as_added(self, tmp_path: Path) -> None:
        after = self._workflow_folder(tmp_path / "after", self._pack())
        lines = PackDifference(self.VERSION).of(PackKind.WORKFLOW, self.NAME, None, after)
        assert lines == [f"steps: {len(self._pack().steps)} added"]

    @pytest.mark.parametrize("missing", ["before", "after"])
    def test_of_passes_on_a_missing_workflow_file(self, tmp_path: Path, missing: str) -> None:
        for side in ("before", "after"):
            self._workflow_folder(tmp_path / side, self._pack())
        (tmp_path / missing / f"{self.NAME}.yaml").unlink()
        with pytest.raises(SEWorkflowPackMissing):
            PackDifference(self.VERSION).of(PackKind.WORKFLOW, self.NAME, tmp_path / "before", tmp_path / "after")

    def test_of_reads_a_workflow_pack_for_its_engine_version(self, tmp_path: Path) -> None:
        after = self._workflow_folder(tmp_path / "after", self._pack())
        with pytest.raises(SEWorkflowPackEngineExcluded):
            PackDifference("0.0.1").of(PackKind.WORKFLOW, self.NAME, None, after)

    def test_of_one_catalogue_file_gives_lines_with_no_prefix(self, tmp_path: Path) -> None:
        before = self._catalogue_folder(tmp_path / "before", self._data(), self._data(provider="zeta"))
        after = self._catalogue_folder(tmp_path / "after", self._data(reasoning={"high": "max"}))
        self._write(after / "nested", "other.yaml", {"not": "a catalogue"})
        (after / "README.md").write_text("A catalogue.\n", encoding="utf-8")
        lines = PackDifference().of(PackKind.CATALOGUE, "acme-models", before, after)
        assert lines == ["reasoning: 1 changed"]

    def test_of_several_catalogue_files_prefixes_each_line_with_its_provider(self, tmp_path: Path) -> None:
        before = self._catalogue_folder(tmp_path / "before", self._data(provider="zeta"), self._data())
        after = self._catalogue_folder(
            tmp_path / "after",
            self._data(provider="zeta", tiers={"light": "medium"}, reasoning={"high": "max"}),
            self._data(reasoning={"low": "min"}),
        )
        lines = PackDifference().of(PackKind.CATALOGUE, "models", before, after)
        assert lines == ["acme: reasoning: 1 changed", "zeta: models: 1 changed", "zeta: reasoning: 1 changed"]

    def test_of_counts_the_entries_of_a_new_catalogue_file_as_added(self, tmp_path: Path) -> None:
        before = self._catalogue_folder(tmp_path / "before", self._data())
        after = self._catalogue_folder(tmp_path / "after", self._data(), self._data(provider="zeta"))
        assert PackDifference().of(PackKind.CATALOGUE, "models", before, after) == ["zeta: entries: 3 added"]

    def test_of_a_catalogue_pack_with_no_earlier_folder_counts_its_entries_as_added(self, tmp_path: Path) -> None:
        after = self._catalogue_folder(tmp_path / "after", self._data())
        assert PackDifference().of(PackKind.CATALOGUE, "models", None, after) == ["entries: 3 added"]

    @pytest.mark.parametrize(
        ("text", "error"),
        [(yaml.safe_dump({"provider": "other"}), SECatalogInvalid), ("models: [", SECatalogUnparsable)],
    )
    def test_of_passes_on_a_bad_catalogue_file(self, tmp_path: Path, text: str, error: Type[Exception]) -> None:
        after = self._catalogue_folder(tmp_path / "after", self._data())
        (after / "acme.yaml").write_text(text, encoding="utf-8")
        with pytest.raises(error):
            PackDifference().of(PackKind.CATALOGUE, "models", None, after)

    @pytest.mark.parametrize("kind", [PackKind.AGENT, PackKind.LANGUAGE, PackKind.RULE])
    def test_of_another_kind_of_pack_gives_no_line(self, tmp_path: Path, kind: PackKind) -> None:
        after = self._catalogue_folder(tmp_path / "after", self._data())
        assert PackDifference().of(kind, "other", None, after) == []

    @pytest.mark.parametrize("kind", [PackKind.WORKFLOW, PackKind.CATALOGUE])
    def test_of_writes_nothing_in_the_folders(self, tmp_path: Path, kind: PackKind) -> None:
        for side in ("before", "after"):
            if kind is PackKind.WORKFLOW:
                self._workflow_folder(tmp_path / side, self._pack())
            else:
                self._catalogue_folder(tmp_path / side, self._data())
        snapshot = self._snapshot(tmp_path)
        PackDifference(self.VERSION).of(kind, self.NAME, tmp_path / "before", tmp_path / "after")
        assert self._snapshot(tmp_path) == snapshot
