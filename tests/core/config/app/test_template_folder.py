from __future__ import annotations

# Standard library imports
import inspect
from pathlib import Path

# First-party imports
import hscaffold
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.pack.python.python import PythonPack


class TestTemplateFolder:
    def test_the_owner_of_a_shipped_pack_is_its_folders_below_extension(self) -> None:
        assert AppConfigFile().owner_of(Path(inspect.getfile(PythonPack))) == ("pack", "python")

    def test_the_owner_of_a_shipped_adapter_is_its_folders_below_extension(self) -> None:
        assert AppConfigFile().owner_of(Path(inspect.getfile(ClaudeCodeAdapter))) == ("adapter", "ai", "claude")

    def test_the_templates_of_a_shipped_pack_are_in_the_conf_folder(self) -> None:
        conf = Path(hscaffold.__file__).resolve().parent / "conf"
        assert AppConfigFile().templates_of(Path(inspect.getfile(PythonPack))) == conf / "templates" / "pack" / "python"

    def test_the_templates_of_a_shipped_adapter_are_in_the_conf_folder(self) -> None:
        conf = Path(hscaffold.__file__).resolve().parent / "conf"
        module = Path(inspect.getfile(ClaudeCodeAdapter))
        assert AppConfigFile().templates_of(module) == conf / "templates" / "adapter" / "ai" / "claude"

    def test_a_module_outside_the_engine_has_no_owner(self, tmp_path: Path) -> None:
        assert AppConfigFile().owner_of(tmp_path / "third.py") == ()

    def test_the_templates_of_a_module_outside_the_engine_are_beside_it(self, tmp_path: Path) -> None:
        assert AppConfigFile().templates_of(tmp_path / "third.py") == tmp_path / "templates"
