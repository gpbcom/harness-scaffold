from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError, SEPackLayerUnreadableError
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.extension.registry.source.range.range import EngineRange
from tests.module.lifecycle.workflow.extension.extension.helpers import (
    a_change,
    extension_data,
    extensions,
    write_data,
    write_extension,
    write_file,
)
from tests.module.lifecycle.workflow.update.update.helpers import ENGINE, workflow_text


class TestWorkflowExtensionRead:
    def test_the_team_extensions_live_in_the_workflows_folder(self, root: Path) -> None:
        assert extensions(root).folder() == root / ".hscaffold" / "workflows"
        assert extensions(root).path("mine") == root / ".hscaffold" / "workflows" / "mine.yaml"

    def test_a_file_that_extends_another_pack_is_an_extension(self, root: Path) -> None:
        write_extension(root, "mine")

        assert extensions(root).is_extension("mine") is True

    def test_a_full_copy_is_not_an_extension(self, root: Path) -> None:
        write_file(root, "copy", workflow_text("copy").encode("utf-8"))

        assert extensions(root).is_extension("copy") is False

    def test_a_missing_file_is_not_an_extension(self, root: Path) -> None:
        assert extensions(root).is_extension("mine") is False

    def test_an_extension_is_read(self, root: Path) -> None:
        write_extension(root, "mine", changes=[a_change("waves", **{"max-agents": 4})])

        extension = extensions(root).read("mine")

        assert extension.name == "mine"
        assert extension.extends.name == "default"
        assert [change.key for change in extension.changes] == ["waves"]

    @pytest.mark.parametrize("content", [b"\xff\xfe\x00name", b"name: [unclosed"])
    def test_a_file_that_is_not_utf_8_or_not_yaml_is_unreadable(self, root: Path, content: bytes) -> None:
        write_file(root, "mine", content)

        with pytest.raises(SEPackLayerUnreadableError):
            extensions(root).read("mine")

    def test_a_file_that_cannot_be_read_is_unreadable(self, root: Path) -> None:
        extensions(root).path("mine").mkdir(parents=True)

        with pytest.raises(SEPackLayerUnreadableError):
            extensions(root).read("mine")

    @pytest.mark.parametrize(
        "changed",
        [{"unknown": "key"}, {"version": "one"}, {"extends": "default"}, {"changes": "none"}],
    )
    def test_an_invalid_extension_is_refused(self, root: Path, changed: dict) -> None:
        write_data(root, {**extension_data("mine"), **changed})

        with pytest.raises(SEPackLayerChangeError):
            extensions(root).read("mine")

    def test_an_extension_filed_under_another_name_is_refused(self, root: Path) -> None:
        write_data(root, extension_data("other"), filed_as="mine")

        with pytest.raises(SEPackLayerChangeError):
            extensions(root).read("mine")

    def test_the_extensions_of_a_base_are_listed_by_name_without_the_others(self, root: Path) -> None:
        write_extension(root, "zed")
        write_extension(root, "alpha")
        write_extension(root, "other", extends="quick@>=1")
        write_file(root, "copy", workflow_text("copy").encode("utf-8"))

        found = extensions(root).extensions_of("default")

        assert [extension.name for extension in found] == ["alpha", "zed"]

    def test_a_project_with_no_folder_has_no_extension(self, root: Path) -> None:
        assert extensions(root).extensions_of("default") == []

    @pytest.mark.parametrize("source", ["default", "quick"])
    def test_a_blank_extension_holds_no_change_and_names_the_shipped_version(self, root: Path, source: str) -> None:
        shipped = WorkflowPackFile(version=ENGINE).read(source)
        following = int(shipped.version.split(".")[0]) + 1
        expected = EngineRange(text=f">={shipped.version},<{following}").text

        extension = extensions(root).blank(source, "mine")

        assert extension.name == "mine"
        assert extension.version == shipped.version
        assert extension.engine == shipped.engine
        assert extension.extends.text == f"{source}@{expected}"
        assert extension.base == shipped.version
        assert extension.changes == []
        assert not extensions(root).path("mine").exists()

    def test_rendering_gives_the_same_yaml_bytes_with_lf_line_ends(self, root: Path) -> None:
        extension = PackExtension.model_validate(
            extension_data("mine", changes=[a_change("waves", **{"max-agents": 4})])
        )

        first = extensions(root).render(extension)

        assert extensions(root).render(extension) == first
        assert first.endswith(b"\n")
        assert b"\r" not in first
        data = yaml.safe_load(first.decode("utf-8"))
        assert data == extension.model_dump(mode="json", by_alias=True, exclude_none=True)
        assert list(data) == ["name", "version", "engine", "extends", "base", "changes"]

    def test_writing_creates_the_folder_and_leaves_only_the_whole_file(self, root: Path) -> None:
        workflows = extensions(root)
        extension = workflows.blank("default", "mine")

        workflows.write(extension)

        assert workflows.path("mine").read_bytes() == workflows.render(extension)
        assert [item.name for item in workflows.folder().iterdir()] == ["mine.yaml"]
        assert workflows.read("mine") == extension

    def test_writing_replaces_the_file_already_there(self, root: Path) -> None:
        write_extension(root, "mine", changes=[a_change("waves", **{"max-agents": 4})])
        workflows = extensions(root)
        extension = workflows.blank("default", "mine")

        workflows.write(extension)

        assert workflows.path("mine").read_bytes() == workflows.render(extension)
