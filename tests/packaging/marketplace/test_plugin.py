from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType
from typing import Dict, List, Optional, Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.core.packaging.marketplace.catalogue.catalogue import MarketplaceCatalogue
from hscaffold.model.core.packaging.marketplace.entry.entry import CatalogueEntry
from hscaffold.model.core.packaging.marketplace.layout.exception import (
    SEToolLayoutInvalidCatalogue,
    SEToolLayoutInvalidManifest,
    SEToolLayoutInvalidSkills,
    SEToolLayoutInvalidValidator,
)
from hscaffold.model.core.packaging.marketplace.layout.layout import ToolLayout
from hscaffold.model.core.packaging.marketplace.manifest.manifest import PluginManifest
from hscaffold.model.core.packaging.marketplace.skill.skill import PluginSkill


class TestMarketplacePlugin:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging" / "marketplaces" / "plugin.py"
    VERSION = "1.2.3"
    TOOLS = ["claude-code", "codex"]
    SKILL_NAMES = ["board-show", "hscaffold-install", "tickets-plan"]
    LAYOUTS = {
        "claude-code": {
            "catalogue": ".claude-plugin/marketplace.json",
            "manifest": ".claude-plugin/plugin.json",
            "skills": "skills",
            "validator": "claude plugin validate",
        },
        "codex": {"catalogue": "", "manifest": ".codex-plugin/plugin.json", "skills": "skills", "validator": ""},
    }
    MANIFEST: Dict[str, JsonValue] = {
        "name": "hscaffold",
        "version": VERSION,
        "description": "Installs the Harness-Scaffold engine and its skills.",
        "homepage": "https://github.com/gpbcom/harness-scaffold",
        "repository": "https://github.com/gpbcom/harness-scaffold",
        "license": "Apache-2.0",
    }

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package.

        It is always called before a ``pytest.raises`` block, so that a missing script never passes a test.
        """
        spec = importlib.util.spec_from_file_location("marketplace_plugin", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _skill(self, name: str, body: str) -> str:
        """Return the text of a skill file."""
        return f"---\nname: {name}\ndescription: The {name} command.\n---\n\n{body}\n"

    def _skills_folder(self, tmp_path: Path, files: Optional[Dict[str, str]] = None) -> Path:
        """Write a stand-in skills folder, two well-formed skills unless other files are given."""
        folder = tmp_path / "command"
        folder.mkdir()
        if files is None:
            files = {
                "tickets-plan.md": self._skill("tickets-plan", "Plan the tickets of {{ project.name }}."),
                "board-show.md": self._skill("board-show", "Show the board."),
            }
        for name, text in files.items():
            (folder / name).write_text(text, encoding="utf-8")
        return folder

    def _plugin(
        self,
        tool: str,
        skills: Path,
        version: str = VERSION,
        tools: Optional[Path] = None,
        template: Optional[Path] = None,
    ) -> ModuleType:
        """Build the plugin under test."""
        return self._module().MarketplacePlugin(tool, version, skills, tools=tools, template=template)

    def _texts(self, plugin: ModuleType) -> Dict[str, str]:
        """Return the text of each skill of the plugin, by name."""
        return {skill.name: skill.text for skill in plugin.skills()}

    def _pyproject(self, tmp_path: Path, content: str) -> Path:
        """Write a stand-in pyproject.toml."""
        path = tmp_path / "pyproject.toml"
        path.write_text(content, encoding="utf-8")
        return path

    def _files(self, folder: Path) -> Dict[str, bytes]:
        """Return every file below a folder, by relative path."""
        return {path.relative_to(folder).as_posix(): path.read_bytes() for path in folder.rglob("*") if path.is_file()}

    def _json_text(self, data: Dict[str, JsonValue]) -> str:
        """Return the exact text a JSON file of the plugin holds."""
        return json.dumps(data, indent=2, sort_keys=True) + "\n"

    def _catalogue_data(self) -> Dict[str, JsonValue]:
        """Return the content the catalogue of the marketplace holds."""
        entry: Dict[str, JsonValue] = {
            "name": "hscaffold",
            "source": "./hscaffold",
            "description": self.MANIFEST["description"],
            "version": self.VERSION,
        }
        return {"name": "hscaffold", "owner": {"name": "gpbcom"}, "plugins": [entry]}

    def _tools_file(self, tmp_path: Path, entry: Dict[str, str]) -> Path:
        """Write a stand-in tools.json which lists claude-code with the entry."""
        path = tmp_path / "tools.json"
        path.write_text(json.dumps({"claude-code": entry}), encoding="utf-8")
        return path

    def _expected_paths(self, tool: str) -> List[str]:
        """Return the files a build of one tool writes, relative to the folder of that tool."""
        layout = self.LAYOUTS[tool]
        paths = [f"hscaffold/{layout['manifest']}"]
        paths += [f"hscaffold/{layout['skills']}/{name}/SKILL.md" for name in self.SKILL_NAMES]
        if layout["catalogue"]:
            paths.append(layout["catalogue"])
        return sorted(paths)

    def test_the_tools_are_claude_code_and_codex(self) -> None:
        assert self._module().MarketplacePlugin.tools() == self.TOOLS

    def test_a_missing_tools_file_is_refused_when_listing_the_tools(self, tmp_path: Path) -> None:
        plugin_class = self._module().MarketplacePlugin
        with pytest.raises(FileNotFoundError):
            plugin_class.tools(tmp_path / "missing.json")

    @pytest.mark.parametrize("content", ["[]", "not json"])
    def test_a_tools_file_which_is_not_a_json_object_is_refused(self, tmp_path: Path, content: str) -> None:
        path = tmp_path / "tools.json"
        path.write_text(content, encoding="utf-8")
        plugin_class = self._module().MarketplacePlugin
        with pytest.raises(ValueError, match=r".+"):
            plugin_class.tools(path)

    @pytest.mark.parametrize("tool", TOOLS)
    def test_the_layout_of_a_tool_is_its_entry(self, tmp_path: Path, tool: str) -> None:
        layout = self._plugin(tool, self._skills_folder(tmp_path)).layout()
        assert isinstance(layout, ToolLayout)
        assert layout.model_dump() == self.LAYOUTS[tool]

    def test_the_layout_of_an_unknown_tool_is_refused(self, tmp_path: Path) -> None:
        plugin = self._plugin("cursor", self._skills_folder(tmp_path))
        with pytest.raises(ValueError, match=r".+"):
            plugin.layout()

    @pytest.mark.parametrize("key", ["catalogue", "manifest", "skills", "validator"])
    def test_an_entry_lacking_a_key_is_refused(self, tmp_path: Path, key: str) -> None:
        entry = {name: value for name, value in self.LAYOUTS["claude-code"].items() if name != key}
        tools = self._tools_file(tmp_path, entry)
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path), tools=tools)
        with pytest.raises(ValidationError):
            plugin.layout()

    def test_an_entry_with_an_unknown_key_is_refused(self, tmp_path: Path) -> None:
        tools = self._tools_file(tmp_path, {**self.LAYOUTS["claude-code"], "extra": "value"})
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path), tools=tools)
        with pytest.raises(ValidationError):
            plugin.layout()

    @pytest.mark.parametrize(
        ("key", "value", "refusal"),
        [
            ("catalogue", "/marketplace.json", SEToolLayoutInvalidCatalogue),
            ("manifest", "../plugin.json", SEToolLayoutInvalidManifest),
            ("skills", "", SEToolLayoutInvalidSkills),
            ("validator", "claude plugin validate | tee log", SEToolLayoutInvalidValidator),
        ],
    )
    def test_an_entry_with_a_bad_value_is_refused(
        self, tmp_path: Path, key: str, value: str, refusal: Type[Exception]
    ) -> None:
        tools = self._tools_file(tmp_path, {**self.LAYOUTS["claude-code"], key: value})
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path), tools=tools)
        with pytest.raises(refusal):
            plugin.layout()

    def test_a_missing_tools_file_is_refused_when_reading_a_layout(self, tmp_path: Path) -> None:
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path), tools=tmp_path / "missing.json")
        with pytest.raises(FileNotFoundError):
            plugin.layout()

    @pytest.mark.parametrize("tool", TOOLS)
    def test_the_skills_are_named_by_their_front_matter_in_name_order(self, tmp_path: Path, tool: str) -> None:
        plugin = self._plugin(tool, self._skills_folder(tmp_path))
        skills = plugin.skills()
        assert all(isinstance(skill, PluginSkill) for skill in skills)
        assert [skill.name for skill in skills] == self.SKILL_NAMES
        assert self._texts(plugin)["board-show"] == self._skill("board-show", "Show the board.")

    @pytest.mark.parametrize("tool", TOOLS)
    def test_the_project_name_placeholder_is_replaced(self, tmp_path: Path, tool: str) -> None:
        skills = self._texts(self._plugin(tool, self._skills_folder(tmp_path)))
        assert skills["tickets-plan"] == self._skill("tickets-plan", "Plan the tickets of the current project.")

    @pytest.mark.parametrize("tool", TOOLS)
    @pytest.mark.parametrize(
        "phrase",
        [
            "name: hscaffold-install",
            "description: ",
            f"uv tool install harness-scaffold=={VERSION}",
            f"pipx install harness-scaffold=={VERSION}",
            "hscaffold --version",
            "ask the person",
            "wait for their answer",
            "install nothing",
        ],
    )
    def test_the_install_skill_holds_its_commands_and_its_confirmation(
        self, tmp_path: Path, tool: str, phrase: str
    ) -> None:
        plugin = self._plugin(tool, self._skills_folder(tmp_path), version=f" {self.VERSION} ")
        assert phrase in self._texts(plugin)["hscaffold-install"]

    @pytest.mark.parametrize("tool", TOOLS)
    def test_the_install_skill_has_no_placeholder_left(self, tmp_path: Path, tool: str) -> None:
        text = self._texts(self._plugin(tool, self._skills_folder(tmp_path)))["hscaffold-install"]
        assert text.startswith("---\n")
        assert "$" not in text
        assert "{{" not in text

    @pytest.mark.parametrize("version", ["", "   "])
    def test_a_blank_version_is_refused(self, tmp_path: Path, version: str) -> None:
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path), version=version)
        with pytest.raises(ValueError, match=r".+"):
            plugin.skills()

    def test_an_empty_skills_folder_is_refused(self, tmp_path: Path) -> None:
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path, {}))
        with pytest.raises(ValueError, match=r".+"):
            plugin.skills()

    @pytest.mark.parametrize(
        "content",
        [
            "Show the board.\n",
            "---\nname: board-show\n---\n\nShow the board.\n",
            "---\ndescription: Show the board.\n---\n\nShow the board.\n",
        ],
    )
    def test_a_skill_without_its_front_matter_is_refused(self, tmp_path: Path, content: str) -> None:
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path, {"board-show.md": content}))
        with pytest.raises(ValueError, match=r".+"):
            plugin.skills()

    def test_a_name_which_differs_from_the_file_stem_is_refused(self, tmp_path: Path) -> None:
        files = {"board-show.md": self._skill("board-prune", "Show the board.")}
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path, files))
        with pytest.raises(ValueError, match=r".+"):
            plugin.skills()

    def test_an_unknown_placeholder_of_a_skill_is_refused(self, tmp_path: Path) -> None:
        files = {"board-show.md": self._skill("board-show", "Show {{ project.owner }}.")}
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path, files))
        with pytest.raises(ValueError, match=r".+"):
            plugin.skills()

    def test_an_unknown_placeholder_of_the_template_is_refused(self, tmp_path: Path) -> None:
        template = tmp_path / "install.md.template"
        template.write_text(self._skill("hscaffold-install", "Install $version of $channel."), encoding="utf-8")
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path), template=template)
        with pytest.raises(ValueError, match=r".+"):
            plugin.skills()

    def test_a_missing_skills_folder_is_refused(self, tmp_path: Path) -> None:
        plugin = self._plugin("claude-code", tmp_path / "missing")
        with pytest.raises(FileNotFoundError):
            plugin.skills()

    def test_a_missing_template_is_refused(self, tmp_path: Path) -> None:
        template = tmp_path / "missing.template"
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path), template=template)
        with pytest.raises(FileNotFoundError):
            plugin.skills()

    @pytest.mark.parametrize("tool", TOOLS)
    def test_the_manifest_holds_the_version_of_the_engine_and_the_fixed_keys(self, tmp_path: Path, tool: str) -> None:
        plugin = self._plugin(tool, self._skills_folder(tmp_path), version=f" {self.VERSION}\n")
        manifest = plugin.manifest()
        assert isinstance(manifest, PluginManifest)
        assert manifest.model_dump() == self.MANIFEST

    @pytest.mark.parametrize("tool", TOOLS)
    def test_the_catalogue_lists_one_entry_for_the_plugin_at_the_version(self, tmp_path: Path, tool: str) -> None:
        catalogue = self._plugin(tool, self._skills_folder(tmp_path)).catalogue()
        assert isinstance(catalogue, MarketplaceCatalogue)
        assert [type(entry) for entry in catalogue.plugins] == [CatalogueEntry]
        assert catalogue.model_dump() == self._catalogue_data()

    @pytest.mark.parametrize("tool", TOOLS)
    def test_writing_lays_out_the_manifest_and_one_file_per_skill(self, tmp_path: Path, tool: str) -> None:
        plugin = self._plugin(tool, self._skills_folder(tmp_path))
        folder = tmp_path / "build"
        written = plugin.write(folder)
        assert written == folder / tool / "hscaffold"
        files = self._files(folder / tool)
        assert sorted(files) == self._expected_paths(tool)
        manifest = files[f"hscaffold/{self.LAYOUTS[tool]['manifest']}"]
        assert manifest.decode("utf-8") == self._json_text(self.MANIFEST)
        for name, text in self._texts(plugin).items():
            assert files[f"hscaffold/skills/{name}/SKILL.md"] == text.encode("utf-8")
        assert all(b"\r" not in content for content in files.values())

    def test_the_claude_code_catalogue_lists_the_plugin_at_the_version(self, tmp_path: Path) -> None:
        folder = tmp_path / "build"
        plugin = self._plugin("claude-code", self._skills_folder(tmp_path))
        plugin.write(folder)
        path = folder / "claude-code" / ".claude-plugin" / "marketplace.json"
        assert path.read_bytes().decode("utf-8") == self._json_text(self._catalogue_data())

    def test_codex_has_no_catalogue(self, tmp_path: Path) -> None:
        folder = tmp_path / "build"
        self._plugin("codex", self._skills_folder(tmp_path)).write(folder)
        assert list(folder.rglob("marketplace.json")) == []

    @pytest.mark.parametrize("tool", TOOLS)
    def test_writing_twice_gives_the_same_bytes(self, tmp_path: Path, tool: str) -> None:
        plugin = self._plugin(tool, self._skills_folder(tmp_path))
        folder = tmp_path / "build"
        plugin.write(folder)
        first = self._files(folder)
        plugin.write(folder)
        assert self._files(folder) == first

    @pytest.mark.parametrize("tool", TOOLS)
    def test_writing_removes_what_an_earlier_build_left(self, tmp_path: Path, tool: str) -> None:
        folder = tmp_path / "build"
        stale = [
            folder / tool / "stale.txt",
            folder / tool / "hscaffold" / "skills" / "gone-command" / "SKILL.md",
        ]
        for path in stale:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("stale\n", encoding="utf-8")
        self._plugin(tool, self._skills_folder(tmp_path)).write(folder)
        assert sorted(self._files(folder / tool)) == self._expected_paths(tool)

    @pytest.mark.parametrize("tool", TOOLS)
    def test_writing_touches_nothing_outside_the_folder_of_the_tool(self, tmp_path: Path, tool: str) -> None:
        skills = self._skills_folder(tmp_path)
        folder = tmp_path / "build"
        other = folder / "other-tool" / "kept.txt"
        other.parent.mkdir(parents=True)
        other.write_text("kept\n", encoding="utf-8")
        (folder / "kept.txt").write_text("kept\n", encoding="utf-8")
        before = self._files(tmp_path)
        self._plugin(tool, skills).write(folder)
        after = {name: data for name, data in self._files(tmp_path).items() if not name.startswith(f"build/{tool}/")}
        assert after == before

    def test_the_version_of_a_project_is_read_and_stripped(self, tmp_path: Path) -> None:
        path = self._pyproject(tmp_path, f'[project]\nname = "harness-scaffold"\nversion = " {self.VERSION} "\n')
        assert self._module().MarketplacePlugin.version_of(path) == self.VERSION

    @pytest.mark.parametrize(
        "content",
        [
            "",
            '[project]\nname = "harness-scaffold"\n',
            '[project]\nversion = "  "\n',
            "[project\n",
        ],
    )
    def test_a_project_without_a_version_is_refused(self, tmp_path: Path, content: str) -> None:
        path = self._pyproject(tmp_path, content)
        plugin_class = self._module().MarketplacePlugin
        with pytest.raises(ValueError, match=r".+"):
            plugin_class.version_of(path)

    def test_a_missing_project_file_is_refused(self, tmp_path: Path) -> None:
        plugin_class = self._module().MarketplacePlugin
        with pytest.raises(FileNotFoundError):
            plugin_class.version_of(tmp_path / "missing.toml")

    def test_the_command_builds_every_plugin_and_prints_its_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        output = tmp_path / "build"
        pyproject = self._pyproject(tmp_path, f'[project]\nversion = "{self.VERSION}"\n')
        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv("HSCAFFOLD_PYPROJECT", str(pyproject))
        monkeypatch.setenv("HSCAFFOLD_SKILLS_FOLDER", str(self._skills_folder(tmp_path)))
        monkeypatch.setenv("HSCAFFOLD_MARKETPLACE_FOLDER", str(output))
        assert self._module().MarketplacePlugin.main() == 0
        assert capsys.readouterr().out.splitlines() == [str(output / tool / "hscaffold") for tool in self.TOOLS]
        for tool in self.TOOLS:
            manifest = output / tool / "hscaffold" / self.LAYOUTS[tool]["manifest"]
            assert manifest.read_bytes().decode("utf-8") == self._json_text(self.MANIFEST)

    def test_the_command_fails_without_the_skills_folder(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        pyproject = self._pyproject(tmp_path, f'[project]\nversion = "{self.VERSION}"\n')
        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv("HSCAFFOLD_PYPROJECT", str(pyproject))
        monkeypatch.setenv("HSCAFFOLD_SKILLS_FOLDER", str(tmp_path / "missing"))
        monkeypatch.setenv("HSCAFFOLD_MARKETPLACE_FOLDER", str(tmp_path / "build"))
        assert self._module().MarketplacePlugin.main() == 1
