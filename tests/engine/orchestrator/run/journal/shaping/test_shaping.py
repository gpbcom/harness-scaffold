from __future__ import annotations

# Standard library imports
import hashlib
import logging
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.journal.shaping.shaping import StepShapingBuilder
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.refusal.refusal import HookRefusal
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class TestStepShapingBuilder:
    HASH: ClassVar[str] = "sha256:" + "a" * 64
    SECRET_TEXT: ClassVar[str] = "Never-record-this-override-text."

    def _pin(self, kind: PackKind, name: str = "standard") -> PackPin:
        return PackPin(
            kind=kind,
            name=name,
            source="https://example.com/packs.git",
            version="1.2.0",
            engine=">=0.1",
            signature="unsigned",
            hash=self.HASH,
        )

    def _file(self, path: Path, text: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
        return path

    def _hash_of(self, text: str) -> str:
        return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()

    def test_the_builder_keeps_its_root(self, tmp_path: Path) -> None:
        assert StepShapingBuilder(tmp_path).root == tmp_path

    @pytest.mark.parametrize(
        ("pack_kind", "input_kind"),
        [
            (PackKind.WORKFLOW, ShapingInputKind.WORKFLOW_PACK),
            (PackKind.AGENT, ShapingInputKind.AGENT_PACK),
            (PackKind.CATALOGUE, ShapingInputKind.CATALOGUE),
        ],
    )
    def test_a_pack_pin_is_recorded_with_its_name_version_and_hash(
        self, tmp_path: Path, pack_kind: PackKind, input_kind: ShapingInputKind
    ) -> None:
        record = StepShapingBuilder(tmp_path).pack_input(self._pin(pack_kind))

        assert record is not None
        assert (record.kind, record.name, record.version, record.hash, record.path) == (
            input_kind,
            "standard",
            "1.2.0",
            self.HASH,
            None,
        )

    @pytest.mark.parametrize("pack_kind", [PackKind.LANGUAGE, PackKind.RULE])
    def test_a_language_or_rule_pin_is_not_an_input(self, tmp_path: Path, pack_kind: PackKind) -> None:
        assert StepShapingBuilder(tmp_path).pack_input(self._pin(pack_kind)) is None

    def test_a_file_in_the_root_is_recorded_by_its_relative_path_and_the_hash_of_its_bytes(
        self, tmp_path: Path
    ) -> None:
        path = self._file(tmp_path / "overrides" / "agents" / "coder.md", self.SECRET_TEXT)

        record = StepShapingBuilder(tmp_path).file_input(ShapingInputKind.OVERRIDE, path)

        assert record.kind == ShapingInputKind.OVERRIDE
        assert record.path == "overrides/agents/coder.md"
        assert record.hash == self._hash_of(self.SECRET_TEXT)

    def test_a_file_outside_the_root_is_recorded_by_its_absolute_path(self, tmp_path: Path) -> None:
        root = tmp_path / "root"
        root.mkdir()
        path = self._file(tmp_path / "home" / "coder.md", "Mine.")

        record = StepShapingBuilder(root).file_input(ShapingInputKind.PERSONAL_VARIANT, path)

        assert record.path == path.as_posix()
        assert record.hash == self._hash_of("Mine.")

    @pytest.mark.parametrize("is_folder", [False, True], ids=["missing", "folder"])
    def test_an_unreadable_file_has_no_hash_and_is_warned_about(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, is_folder: bool
    ) -> None:
        path = tmp_path / "gone.md"
        if is_folder:
            path.mkdir()

        with caplog.at_level(logging.WARNING):
            record = StepShapingBuilder(tmp_path).file_input(ShapingInputKind.OVERRIDE, path)

        assert (record.path, record.hash) == ("gone.md", None)
        assert logging.WARNING in [entry.levelno for entry in caplog.records]

    def test_the_text_of_a_file_is_never_in_the_record_or_the_log(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        path = self._file(tmp_path / "coder.md", self.SECRET_TEXT)

        with caplog.at_level(logging.DEBUG):
            record = StepShapingBuilder(tmp_path).build([], [path], [path])

        assert self.SECRET_TEXT not in record.model_dump_json()
        assert self.SECRET_TEXT not in caplog.text

    def test_the_inputs_are_the_packs_then_the_overrides_then_the_variants(self, tmp_path: Path) -> None:
        first = self._file(tmp_path / "first.md", "1")
        second = self._file(tmp_path / "second.md", "2")
        variant = self._file(tmp_path / "variant.md", "3")
        pins = [
            self._pin(PackKind.AGENT, "agents"),
            self._pin(PackKind.LANGUAGE, "french"),
            self._pin(PackKind.WORKFLOW, "flows"),
        ]

        record = StepShapingBuilder(tmp_path).build(pins, [second, first], [variant])

        assert [(item.kind, item.name, item.path) for item in record.inputs] == [
            (ShapingInputKind.AGENT_PACK, "agents", None),
            (ShapingInputKind.WORKFLOW_PACK, "flows", None),
            (ShapingInputKind.OVERRIDE, None, "second.md"),
            (ShapingInputKind.OVERRIDE, None, "first.md"),
            (ShapingInputKind.PERSONAL_VARIANT, None, "variant.md"),
        ]

    @pytest.mark.parametrize(
        ("source", "version"),
        [(None, None), ("https://example.com/company.git", "3.0.0")],
        ids=["without-company", "with-company"],
    )
    def test_the_company_source_and_version_are_recorded(
        self, tmp_path: Path, source: Optional[str], version: Optional[str]
    ) -> None:
        record = StepShapingBuilder(tmp_path).build([], [], [], company_source=source, company_version=version)

        assert (record.company_source, record.company_version) == (source, version)

    @pytest.mark.parametrize(
        ("tool_calls", "entries", "refusals"),
        [
            (
                {"shell": 1, "read": 2},
                [CountEntry(key="shell", count=1), CountEntry(key="read", count=2)],
                [HookRefusal(hook="guard-push", tool=AgentTool.SHELL)],
            ),
            ({}, [], []),
            (None, None, None),
        ],
        ids=["some", "none-made", "not-known"],
    )
    def test_the_tool_calls_and_refusals_come_from_the_output(
        self,
        tmp_path: Path,
        tool_calls: Optional[Dict[str, int]],
        entries: Optional[List[CountEntry]],
        refusals: Optional[List[HookRefusal]],
    ) -> None:
        output = AgentOutput.model_validate({"tool_calls": tool_calls, "refusals": refusals})

        record = StepShapingBuilder(tmp_path).build([], [], [], output=output)

        assert (record.tool_calls, record.refusals) == (entries, refusals)
        assert record.model_dump(mode="json", by_alias=True)["tool-calls"] == tool_calls

    def test_a_step_with_no_output_has_tool_calls_and_refusals_not_known(self, tmp_path: Path) -> None:
        record = StepShapingBuilder(tmp_path).build([], [], [])

        assert (record.inputs, record.tool_calls, record.refusals) == ([], None, None)
