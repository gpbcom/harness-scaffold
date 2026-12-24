from __future__ import annotations

import importlib.util
import json
import os
import shutil
import stat
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.core.packaging.marketplace.layout.layout import ToolLayout


class TestPluginCheck:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging" / "marketplaces" / "check.py"
    VERSION = "1.2.3"
    SKILL = "hscaffold-status"
    INSTALL_SKILL = "hscaffold-install"
    LAYOUTS = {
        "claude-code": {
            "catalogue": ".claude-plugin/marketplace.json",
            "manifest": ".claude-plugin/plugin.json",
            "skills": "skills",
            "validator": "claude plugin validate",
        },
        "codex": {"catalogue": "", "manifest": ".codex-plugin/plugin.json", "skills": "skills", "validator": ""},
    }
    NOT_WINDOWS = pytest.mark.skipif(sys.platform == "win32", reason="the stand-in program is a script with a shebang")

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("check", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _write(self, path: Path, text: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _skill(self, name: str, body: str = "Do the work.") -> str:
        return f"---\nname: {name}\ndescription: Runs {name}.\n---\n\n{body}\n"

    def _manifest(self) -> Dict[str, JsonValue]:
        return {
            "name": "hscaffold",
            "version": self.VERSION,
            "description": "Installs the engine.",
            "homepage": "https://github.com/gpbcom/harness-scaffold",
            "repository": "https://github.com/gpbcom/harness-scaffold",
            "license": "Apache-2.0",
        }

    def _catalogue(self, name: str = "hscaffold", version: str = VERSION) -> str:
        plugin = {"name": name, "source": "./hscaffold", "description": "Installs the engine.", "version": version}
        return json.dumps({"name": "hscaffold", "owner": {"name": "gpbcom"}, "plugins": [plugin]})

    def _plugin(self, tmp_path: Path, tool: str) -> Path:
        """Build a well-formed plugin of the tool by hand, and return its folder."""
        layout = self.LAYOUTS[tool]
        folder = tmp_path / "build" / tool / "hscaffold"
        self._write(folder / layout["manifest"], json.dumps(self._manifest()))
        for name in (self.INSTALL_SKILL, self.SKILL):
            self._write(folder / layout["skills"] / name / "SKILL.md", self._skill(name))
        if layout["catalogue"]:
            self._write(folder.parent / layout["catalogue"], self._catalogue())
        return folder

    def _check(self, tool: str, folder: Path) -> ModuleType:
        """Build the check of a plugin folder."""
        return self._module().PluginCheck(tool, folder, self.VERSION, ToolLayout.model_validate(self.LAYOUTS[tool]))

    def _problems(self, tool: str, folder: Path) -> List[str]:
        return self._check(tool, folder).problems()

    def _stand_in(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: int) -> Path:
        """Put a ``claude`` program first on ``PATH`` that records its arguments and exits with the code.

        Returns the file the arguments are recorded in.
        """
        record = tmp_path / "arguments.json"
        program = self._write(
            tmp_path / "bin" / "claude",
            f"#!{sys.executable}\n"
            "import json\n"
            "import sys\n"
            f"with open({str(record)!r}, 'w', encoding='utf-8') as handle:\n"
            "    json.dump(sys.argv[1:], handle)\n"
            "print('checked by the stand-in')\n"
            f"sys.exit({code})\n",
        )
        program.chmod(program.stat().st_mode | stat.S_IXUSR)
        monkeypatch.setenv("PATH", f"{program.parent}{os.pathsep}{os.environ.get('PATH', '')}")
        return record

    def _empty_path(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        folder = tmp_path / "empty"
        folder.mkdir()
        monkeypatch.setenv("PATH", str(folder))
        monkeypatch.chdir(folder)

    @pytest.mark.parametrize("tool", ["claude-code", "codex"])
    def test_a_well_formed_plugin_has_no_problems(self, tmp_path: Path, tool: str) -> None:
        assert self._problems(tool, self._plugin(tmp_path, tool)) == []

    def test_a_missing_plugin_folder_is_reported_once(self, tmp_path: Path) -> None:
        assert len(self._problems("codex", tmp_path / "codex" / "hscaffold")) == 1

    def test_a_missing_manifest_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path, "codex")
        (folder / self.LAYOUTS["codex"]["manifest"]).unlink()
        assert len(self._problems("codex", folder)) == 1

    @pytest.mark.parametrize("text", ["not json", "[1, 2]", '"hscaffold"'])
    def test_a_manifest_that_is_not_a_json_object_is_reported_once(self, tmp_path: Path, text: str) -> None:
        folder = self._plugin(tmp_path, "codex")
        self._write(folder / self.LAYOUTS["codex"]["manifest"], text)
        assert len(self._problems("codex", folder)) == 1

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("author", "gpbcom"),
            ("homepage", "http://github.com/gpbcom/harness-scaffold"),
            ("repository", ""),
            ("license", 1),
        ],
    )
    def test_a_manifest_that_is_not_a_valid_plugin_manifest_is_reported_once(
        self, tmp_path: Path, key: str, value: JsonValue
    ) -> None:
        folder = self._plugin(tmp_path, "codex")
        manifest = {**self._manifest(), key: value}
        self._write(folder / self.LAYOUTS["codex"]["manifest"], json.dumps(manifest))
        assert len(self._problems("codex", folder)) == 1

    @pytest.mark.parametrize("value", [None, "", "   "])
    @pytest.mark.parametrize("key", ["name", "version", "description"])
    def test_a_missing_or_blank_required_key_is_reported_once(
        self, tmp_path: Path, key: str, value: Optional[str]
    ) -> None:
        folder = self._plugin(tmp_path, "codex")
        manifest = self._manifest()
        if value is None:
            del manifest[key]
        else:
            manifest[key] = value
        self._write(folder / self.LAYOUTS["codex"]["manifest"], json.dumps(manifest))
        assert len(self._problems("codex", folder)) == 1

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            ("version", "9.9.9"),
            ("name", "Hscaffold"),
            ("name", "h_scaffold"),
            ("name", "-hscaffold"),
            ("name", "h scaffold"),
        ],
    )
    def test_a_wrong_version_or_a_bad_name_is_reported_once(self, tmp_path: Path, key: str, value: str) -> None:
        folder = self._plugin(tmp_path, "codex")
        manifest = {**self._manifest(), key: value}
        self._write(folder / self.LAYOUTS["codex"]["manifest"], json.dumps(manifest))
        assert len(self._problems("codex", folder)) == 1

    def test_a_missing_skills_folder_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path, "codex")
        shutil.rmtree(folder / "skills")
        assert len(self._problems("codex", folder)) == 1

    def test_a_skill_folder_without_a_skill_file_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path, "codex")
        (folder / "skills" / self.SKILL / "SKILL.md").unlink()
        assert len(self._problems("codex", folder)) == 1

    @pytest.mark.parametrize(
        "text",
        [
            "Do the work.\n",
            f"---\nname: {SKILL}\n---\n\nDo the work.\n",
            "---\ndescription: Runs a skill.\n---\n\nDo the work.\n",
        ],
    )
    def test_a_skill_without_front_matter_name_and_description_is_reported_once(
        self, tmp_path: Path, text: str
    ) -> None:
        folder = self._plugin(tmp_path, "codex")
        self._write(folder / "skills" / self.SKILL / "SKILL.md", text)
        assert len(self._problems("codex", folder)) == 1

    def test_a_skill_named_unlike_its_folder_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path, "codex")
        self._write(folder / "skills" / self.SKILL / "SKILL.md", self._skill("hscaffold-other"))
        assert len(self._problems("codex", folder)) == 1

    def test_a_missing_install_skill_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path, "codex")
        shutil.rmtree(folder / "skills" / self.INSTALL_SKILL)
        assert len(self._problems("codex", folder)) == 1

    def test_a_placeholder_left_in_a_skill_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path, "codex")
        text = self._skill(self.SKILL, "Work on {{ project.name }}.")
        self._write(folder / "skills" / self.SKILL / "SKILL.md", text)
        assert len(self._problems("codex", folder)) == 1

    def test_a_missing_catalogue_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path, "claude-code")
        (folder.parent / self.LAYOUTS["claude-code"]["catalogue"]).unlink()
        assert len(self._problems("claude-code", folder)) == 1

    @pytest.mark.parametrize("text", ["not json", "[1, 2]", '{"name": "hscaffold", "plugins": []}'])
    def test_a_catalogue_that_is_not_a_valid_catalogue_is_reported_once(self, tmp_path: Path, text: str) -> None:
        folder = self._plugin(tmp_path, "claude-code")
        self._write(folder.parent / self.LAYOUTS["claude-code"]["catalogue"], text)
        assert len(self._problems("claude-code", folder)) == 1

    @pytest.mark.parametrize(("name", "version"), [("hscaffold", "9.9.9"), ("other", VERSION)])
    def test_a_catalogue_not_listing_the_plugin_version_is_reported_once(
        self, tmp_path: Path, name: str, version: str
    ) -> None:
        folder = self._plugin(tmp_path, "claude-code")
        self._write(folder.parent / self.LAYOUTS["claude-code"]["catalogue"], self._catalogue(name, version))
        assert len(self._problems("claude-code", folder)) == 1

    def test_two_faults_are_reported_as_two_problems(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path, "codex")
        shutil.rmtree(folder / "skills" / self.INSTALL_SKILL)
        manifest = {**self._manifest(), "version": "9.9.9"}
        self._write(folder / self.LAYOUTS["codex"]["manifest"], json.dumps(manifest))
        assert len(self._problems("codex", folder)) == 2

    @NOT_WINDOWS
    def test_a_tool_without_a_validator_has_no_own_check(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        record = self._stand_in(tmp_path, monkeypatch, 1)
        assert self._check("codex", self._plugin(tmp_path, "codex")).own_check() is None
        assert not record.exists()

    def test_a_validator_that_is_not_installed_gives_no_own_check(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        folder = self._plugin(tmp_path, "claude-code")
        self._empty_path(tmp_path, monkeypatch)
        assert self._check("claude-code", folder).own_check() is None

    @NOT_WINDOWS
    @pytest.mark.parametrize(("code", "passed"), [(0, True), (1, False)])
    def test_the_own_check_follows_the_exit_code_of_the_validator(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: int, passed: bool
    ) -> None:
        record = self._stand_in(tmp_path, monkeypatch, code)
        folder = self._plugin(tmp_path, "claude-code")
        assert self._check("claude-code", folder).own_check() is passed
        assert json.loads(record.read_text(encoding="utf-8")) == ["plugin", "validate", str(folder)]

    @NOT_WINDOWS
    def test_a_failed_own_check_fails_a_plugin_with_no_problems(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._stand_in(tmp_path, monkeypatch, 1)
        check = self._check("claude-code", self._plugin(tmp_path, "claude-code"))
        assert check.problems() == []
        assert check.passes() is False

    def test_a_plugin_with_no_problems_and_no_own_check_passes(self, tmp_path: Path) -> None:
        assert self._check("codex", self._plugin(tmp_path, "codex")).passes() is True

    def test_a_plugin_with_a_problem_does_not_pass(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path, "codex")
        shutil.rmtree(folder / "skills" / self.INSTALL_SKILL)
        assert self._check("codex", folder).passes() is False

    def test_main_returns_2_when_the_marketplace_folder_does_not_exist(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        pyproject = self._write(tmp_path / "pyproject.toml", f'[project]\nname = "x"\nversion = "{self.VERSION}"\n')
        missing = tmp_path / "missing"
        monkeypatch.setenv("HSCAFFOLD_PYPROJECT", str(pyproject))
        monkeypatch.setenv("HSCAFFOLD_MARKETPLACE_FOLDER", str(missing))
        assert self._module().PluginCheck.main() == 2
        assert not missing.exists()
