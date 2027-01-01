from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceContentError
from hscaffold.extension.registry.source.hook.hook import PackHookFile
from tests.extension.registry.source.content.helpers import HOOKS, build, hook_files


class TestPackHookFile:
    def test_a_valid_file_is_read(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", hook_files())

        hooks = PackHookFile().read(folder)

        assert [entry.name for entry in hooks.hooks] == ["lint-edited"]
        assert hooks.hooks[0].command == "ruff check ."
        assert hooks.hooks[0].timeout_s == 30

    def test_a_missing_file_is_refused_naming_it(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", {})

        with pytest.raises(SEPackSourceContentError) as caught:
            PackHookFile().read(folder)

        assert "hooks.yaml" in caught.value.cause

    def test_a_file_that_cannot_be_read_is_refused(self, tmp_path: Path) -> None:
        folder = build(tmp_path / "pack", {})
        (folder / "hooks.yaml").mkdir()

        with pytest.raises(SEPackSourceContentError) as caught:
            PackHookFile().read(folder)

        assert "hooks.yaml" in caught.value.cause

    @pytest.mark.parametrize(
        "text",
        ["hooks: [unclosed\n", "- name\n- event\n", "just text\n", "", b"hooks: \xff\xfe\n"],
    )
    def test_a_file_that_is_not_a_yaml_mapping_is_refused_naming_it(
        self, tmp_path: Path, text: Union[str, bytes]
    ) -> None:
        folder = build(tmp_path / "pack", {"hooks.yaml": text})

        with pytest.raises(SEPackSourceContentError) as caught:
            PackHookFile().read(folder)

        assert "hooks.yaml" in caught.value.cause

    @pytest.mark.parametrize(
        ("text", "field"),
        [
            ("hooks: []\n", "hooks"),
            (HOOKS.replace("after-edit", "before-merge"), "event"),
            (HOOKS.replace("timeout-s: 30", "timeout-s: 0"), "timeout"),
            (HOOKS + "colour: red\n", "colour"),
        ],
    )
    def test_an_invalid_model_is_refused_naming_the_file_and_the_field(
        self, tmp_path: Path, text: str, field: str
    ) -> None:
        folder = build(tmp_path / "pack", {"hooks.yaml": text})

        with pytest.raises(SEPackSourceContentError) as caught:
            PackHookFile().read(folder)

        message = f"{caught.value.cause} {caught.value.action}"
        assert "hooks.yaml" in message
        assert field in message
