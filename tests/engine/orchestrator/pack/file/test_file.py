from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.pack.exception import (
    SEWorkflowPackEngineExcluded,
    SEWorkflowPackInvalid,
    SEWorkflowPackMissing,
    SEWorkflowPackStepKindUnknown,
    SEWorkflowPackUnreadable,
)
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from tests.engine.orchestrator.pack.file.helpers import (
    ENGINE_VERSION,
    smallest_pack,
    smallest_pack_without_step,
    smallest_steps,
    write_pack,
)


class TestWorkflowPackFile:
    def test_a_pack_of_the_folder_is_read(self, tmp_path: Path) -> None:
        write_pack(tmp_path, smallest_pack())

        pack = WorkflowPackFile(folder=tmp_path, version=ENGINE_VERSION).read("tiny")

        assert pack == WorkflowPack.model_validate(smallest_pack())

    def test_the_names_of_the_packs_are_sorted(self, tmp_path: Path) -> None:
        for name in ("zulu", "tiny", "alpha"):
            write_pack(tmp_path, smallest_pack(name), name)
        (tmp_path / "notes.txt").write_text("not a pack", encoding="utf-8")

        assert WorkflowPackFile(folder=tmp_path).names() == ["alpha", "tiny", "zulu"]

    def test_the_path_of_a_pack_is_its_file_in_the_folder(self, tmp_path: Path) -> None:
        assert WorkflowPackFile(folder=tmp_path).path("tiny") == tmp_path / "tiny.yaml"

    def test_a_missing_pack_is_refused_by_name(self, tmp_path: Path) -> None:
        write_pack(tmp_path, smallest_pack())

        with pytest.raises(SEWorkflowPackMissing) as raised:
            WorkflowPackFile(folder=tmp_path, version=ENGINE_VERSION).read("absent")

        assert "absent" in str(raised.value)

    @pytest.mark.parametrize("content", [b"name: [unclosed", b"name: \x80\x81"], ids=["not-yaml", "not-utf-8"])
    def test_a_file_that_cannot_be_read_is_refused(self, tmp_path: Path, content: bytes) -> None:
        (tmp_path / "tiny.yaml").write_bytes(content)

        with pytest.raises(SEWorkflowPackUnreadable) as raised:
            WorkflowPackFile(folder=tmp_path, version=ENGINE_VERSION).read("tiny")

        assert raised.value.__cause__ is not None

    def test_a_step_kind_the_engine_does_not_know_is_refused(self, tmp_path: Path) -> None:
        steps: List[JsonValue] = [{"name": "ship", "kind": "deploy"}, *smallest_steps()]
        write_pack(tmp_path, {**smallest_pack(), "steps": steps})

        with pytest.raises(SEWorkflowPackStepKindUnknown) as raised:
            WorkflowPackFile(folder=tmp_path, version=ENGINE_VERSION).read("tiny")

        assert "deploy" in str(raised.value)

    def test_a_pack_whose_range_excludes_the_engine_is_refused(self, tmp_path: Path) -> None:
        write_pack(tmp_path, smallest_pack(engine=">=99"))

        with pytest.raises(SEWorkflowPackEngineExcluded) as raised:
            WorkflowPackFile(folder=tmp_path, version=ENGINE_VERSION).read("tiny")

        assert ">=99" in str(raised.value)
        assert ENGINE_VERSION in str(raised.value)

    def test_a_pack_whose_range_holds_the_engine_is_read(self, tmp_path: Path) -> None:
        write_pack(tmp_path, smallest_pack(engine=">=0.1"))

        assert WorkflowPackFile(folder=tmp_path, version=ENGINE_VERSION).read("tiny").engine == ">=0.1"

    @pytest.mark.parametrize(
        "data",
        [
            smallest_pack_without_step("code-review"),
            {**smallest_pack(), "credit-check": False},
        ],
        ids=["no-code-review", "unknown-key"],
    )
    def test_an_invalid_pack_is_refused_by_name(self, tmp_path: Path, data: Dict[str, JsonValue]) -> None:
        write_pack(tmp_path, data)

        with pytest.raises(SEWorkflowPackInvalid) as raised:
            WorkflowPackFile(folder=tmp_path, version=ENGINE_VERSION).read("tiny")

        assert "tiny" in str(raised.value)

    def test_a_pack_whose_name_differs_from_its_file_name_is_refused(self, tmp_path: Path) -> None:
        write_pack(tmp_path, smallest_pack("other"))

        with pytest.raises(SEWorkflowPackInvalid):
            WorkflowPackFile(folder=tmp_path, version=ENGINE_VERSION).read("tiny")
