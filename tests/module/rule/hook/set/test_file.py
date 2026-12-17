from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

from hscaffold.model.extension.pack.hook.set.set import HookSet
from hscaffold.module.rule.hook.exception import SEHookSetUnreadableError
from hscaffold.module.rule.hook.set.set import HookSetFile

VALID = """\
pack: python
formatters:
  - name: ruff-format
    pattern: '\\.py$'
    command: [ruff, format, '{file}']
checks:
  - name: ruff-check
    pattern: '\\.py$'
    command: [ruff, check, '{files}']
    cost-class: heavy
"""


class TestHookSetFile:
    @staticmethod
    def write(tmp_path: Path, text: str) -> Path:
        path = tmp_path / "hook-set.yaml"
        path.write_text(text, encoding="utf-8")
        return path

    @staticmethod
    def load_module(tmp_path: Path, name: str, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
        module_path = tmp_path / f"{name}.py"
        module_path.write_text("class StandInPack:\n    pass\n", encoding="utf-8")
        spec = importlib.util.spec_from_file_location(name, module_path)
        if spec is None or spec.loader is None:
            raise AssertionError("the stand-in module cannot be loaded")
        module = importlib.util.module_from_spec(spec)
        monkeypatch.setitem(sys.modules, name, module)
        spec.loader.exec_module(module)
        return module

    def test_the_names_of_the_file_are_pinned(self) -> None:
        assert HookSetFile.FOLDER == "hook"
        assert HookSetFile.FILE_NAME == "hook-set.yaml"

    def test_a_valid_file_is_loaded(self, tmp_path: Path) -> None:
        hook_set = HookSetFile().load(self.write(tmp_path, VALID))

        assert hook_set.pack == "python"
        assert [formatter.name for formatter in hook_set.formatters] == ["ruff-format"]
        assert [check.name for check in hook_set.checks] == ["ruff-check"]

    def test_a_missing_file_is_refused_with_its_name(self, tmp_path: Path) -> None:
        with pytest.raises(SEHookSetUnreadableError) as caught:
            HookSetFile().load(tmp_path / "hook-set.yaml")

        assert "hook-set.yaml" in caught.value.cause

    @pytest.mark.parametrize(
        "text",
        [
            "pack: [unclosed\n",
            "- python\n- ruff\n",
            "pack: python\nformatters:\n  - name: f\n    pattern: '('\n    command: [f, '{file}']\n",
            "pack: python\nformatters:\n  - name: f\n    pattern: x\n    command: [f]\n",
            "pack: ''\n",
        ],
    )
    def test_an_invalid_file_is_refused_with_its_name(self, tmp_path: Path, text: str) -> None:
        with pytest.raises(SEHookSetUnreadableError) as caught:
            HookSetFile().load(self.write(tmp_path, text))

        assert "hook-set.yaml" in caught.value.cause

    def test_a_pack_without_a_hook_folder_has_no_set(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        module = self.load_module(tmp_path, "bare_stand_in_pack", monkeypatch)

        assert HookSetFile().of_pack(module.StandInPack) is None

    def test_a_pack_with_a_set_next_to_its_module_gets_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        (tmp_path / "hook").mkdir()
        (tmp_path / "hook" / "hook-set.yaml").write_text(VALID, encoding="utf-8")
        module = self.load_module(tmp_path, "stand_in_pack", monkeypatch)

        hook_set = HookSetFile().of_pack(module.StandInPack)

        assert hook_set is not None
        assert hook_set.pack == "python"

    def test_a_pack_with_an_unreadable_set_is_refused(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        (tmp_path / "hook").mkdir()
        (tmp_path / "hook" / "hook-set.yaml").write_text("- nope\n", encoding="utf-8")
        module = self.load_module(tmp_path, "broken_stand_in_pack", monkeypatch)

        with pytest.raises(SEHookSetUnreadableError):
            HookSetFile().of_pack(module.StandInPack)

    def test_the_installed_sets_are_a_list_of_hook_sets(self) -> None:
        sets = HookSetFile().installed()

        assert isinstance(sets, list)
        assert all(isinstance(hook_set, HookSet) for hook_set in sets)
