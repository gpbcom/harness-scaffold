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
    SEInvalidToolLayoutException,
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
    SKILL_NAMES = ["hscaffold-install", "hscaffold-setup"]
    WHEEL = f"harness_scaffold-{VERSION}-py3-none-any.whl"
    URL = f"https://github.com/gpbcom/harness-scaffold/releases/download/v{VERSION}/{WHEEL}"
    SHA256 = "0123456789abcdef" * 4
    ONBOARDING = "skills/hscaffold-setup/SKILL.md"
    SCRIPTS = "hscaffold/skills/hscaffold-install/scripts"
    WHEEL_SCRIPT = b"#!/usr/bin/env python3\r\nprint('stand-in')\n"
    MISSING_SENTENCE = "The project file, the checksums or a file of the bundle is missing.\n"
    INVALID_SENTENCE = "The project file, the checksums, a template or a tool layout is not valid.\n"
    LAYOUTS = {
        "claude-code": {
            "catalogue": ".claude-plugin/marketplace.json",
            "manifest": ".claude-plugin/plugin.json",
            "mcp": ".mcp.json",
            "onboarding": "",
            "skills": "skills",
            "validator": "claude plugin validate",
        },
        "codex": {
            "catalogue": "",
            "manifest": "plugin.json",
            "mcp": "mcp.json",
            "onboarding": ONBOARDING,
            "skills": "skills",
            "validator": "",
        },
    }
    MANIFEST: Dict[str, JsonValue] = {
        "name": "hscaffold",
        "version": VERSION,
        "description": "Installs the Harness-Scaffold engine and sets a project up from the chat.",
        "homepage": "https://github.com/gpbcom/harness-scaffold",
        "repository": "https://github.com/gpbcom/harness-scaffold",
        "license": "Apache-2.0",
    }
    AGENT_MANIFEST: Dict[str, JsonValue] = {**MANIFEST, "extensions": {"com.openai": {"onboardingSkill": ONBOARDING}}}
    SERVERS: Dict[str, JsonValue] = {"mcpServers": {"hscaffold": {"command": "hscaffold", "args": ["mcp", "serve"]}}}
    PATHS = [
        ".claude-plugin/marketplace.json",
        "hscaffold/.claude-plugin/plugin.json",
        "hscaffold/.mcp.json",
        "hscaffold/mcp.json",
        "hscaffold/plugin.json",
        "hscaffold/skills/hscaffold-install/SKILL.md",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/__init__.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/__init__.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/packaging/__init__.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/packaging/download/__init__.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/packaging/download/download.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/packaging/download/factory/__init__.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/packaging/download/factory/factory.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/packaging/process/__init__.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/packaging/process/factory/__init__.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/packaging/process/factory/factory.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/packaging/process/process.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/runnable/__init__.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/runnable/asynchronous.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/runnable/base.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/runnable/factory/__init__.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/runnable/factory/factory.py",
        "hscaffold/skills/hscaffold-install/scripts/hscaffold/core/runnable/synchronous.py",
        "hscaffold/skills/hscaffold-install/scripts/wheel.json",
        "hscaffold/skills/hscaffold-install/scripts/wheel.py",
        "hscaffold/skills/hscaffold-setup/SKILL.md",
    ]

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
        return f"---\nname: {name}\ndescription: The {name} skill.\n---\n\n{body}\n"

    def _templates(self, tmp_path: Path, files: Optional[Dict[str, str]] = None) -> Path:
        """Write a stand-in templates folder with its wheel.py, the given files replacing the well-formed ones."""
        folder = tmp_path / "templates"
        folder.mkdir(exist_ok=True)
        body = "Install $distribution $version from $url, the wheel $wheel of sum $sha256."
        templates = {
            "install.md.template": self._skill("hscaffold-install", body),
            "setup.md.template": self._skill("hscaffold-setup", "Set the project up with $version."),
            **(files or {}),
        }
        for name, text in templates.items():
            (folder / name).write_text(text, encoding="utf-8")
        (folder / "wheel.py").write_bytes(self.WHEEL_SCRIPT)
        return folder

    def _checksums(self, tmp_path: Path, content: Optional[str] = None) -> Path:
        """Write a stand-in SHA256SUMS, which lists the wheel unless another content is given."""
        path = tmp_path / "SHA256SUMS"
        if content is None:
            content = f"{'f' * 64}  harness-scaffold.tar.gz\n{self.SHA256}  {self.WHEEL}\n"
        path.write_text(content, encoding="utf-8")
        return path

    def _plugin(
        self,
        tmp_path: Path,
        version: str = VERSION,
        checksums: Optional[Path] = None,
        tools: Optional[Path] = None,
        templates: Optional[Path] = None,
    ) -> ModuleType:
        """Build the plugin under test, on stand-in checksums and templates unless others are given."""
        module = self._module()
        return module.MarketplacePlugin(
            version,
            checksums or self._checksums(tmp_path),
            tools=tools,
            templates=templates or self._templates(tmp_path),
        )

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

    def _documents(self) -> Dict[str, Dict[str, JsonValue]]:
        """Return the content of every JSON file of the bundle, by relative path."""
        settings: Dict[str, JsonValue] = {
            "distribution": "harness-scaffold",
            "sha256": self.SHA256,
            "url": self.URL,
            "version": self.VERSION,
            "wheel": self.WHEEL,
        }
        return {
            ".claude-plugin/marketplace.json": self._catalogue_data(),
            "hscaffold/.claude-plugin/plugin.json": self.MANIFEST,
            "hscaffold/.mcp.json": self.SERVERS,
            "hscaffold/mcp.json": self.SERVERS,
            "hscaffold/plugin.json": self.AGENT_MANIFEST,
            f"{self.SCRIPTS}/wheel.json": settings,
        }

    def _tools_file(self, tmp_path: Path, entry: Dict[str, str]) -> Path:
        """Write a stand-in tools.json which lists claude-code with the entry."""
        path = tmp_path / "tools.json"
        path.write_text(json.dumps({"claude-code": entry}), encoding="utf-8")
        return path

    def _earlier_build(self, folder: Path) -> List[Path]:
        """Write the files an earlier build left in the folders a build replaces."""
        stale = [
            folder / ".claude-plugin" / "stale.json",
            folder / "hscaffold" / "hooks" / "hooks.json",
            folder / "hscaffold" / "skills" / "tickets-plan" / "SKILL.md",
        ]
        for path in stale:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("stale\n", encoding="utf-8")
        return stale

    def _environment(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, checksums: Path) -> Path:
        """Name the inputs of the command in the environment, and return the folder of the bundle."""
        output = tmp_path / "build"
        pyproject = self._pyproject(tmp_path, f'[project]\nversion = "{self.VERSION}"\n')
        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv("HSCAFFOLD_PYPROJECT", str(pyproject))
        monkeypatch.setenv("HSCAFFOLD_CHECKSUMS", str(checksums))
        monkeypatch.setenv("HSCAFFOLD_MARKETPLACE_FOLDER", str(output))
        return output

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
        layout = self._plugin(tmp_path).layout(tool)
        assert isinstance(layout, ToolLayout)
        assert layout.model_dump() == self.LAYOUTS[tool]

    def test_the_layout_of_an_unknown_tool_is_refused(self, tmp_path: Path) -> None:
        plugin = self._plugin(tmp_path)
        with pytest.raises(ValueError, match=r".+"):
            plugin.layout("cursor")

    @pytest.mark.parametrize("key", ["catalogue", "manifest", "mcp", "onboarding", "skills", "validator"])
    def test_an_entry_lacking_a_key_is_refused(self, tmp_path: Path, key: str) -> None:
        entry = {name: value for name, value in self.LAYOUTS["claude-code"].items() if name != key}
        plugin = self._plugin(tmp_path, tools=self._tools_file(tmp_path, entry))
        with pytest.raises(ValidationError):
            plugin.layout("claude-code")

    def test_an_entry_with_an_unknown_key_is_refused(self, tmp_path: Path) -> None:
        tools = self._tools_file(tmp_path, {**self.LAYOUTS["claude-code"], "extra": "value"})
        plugin = self._plugin(tmp_path, tools=tools)
        with pytest.raises(ValidationError):
            plugin.layout("claude-code")

    @pytest.mark.parametrize(
        ("key", "value", "refusal"),
        [
            ("catalogue", "/marketplace.json", SEToolLayoutInvalidCatalogue),
            ("manifest", "../plugin.json", SEToolLayoutInvalidManifest),
            ("mcp", "", SEInvalidToolLayoutException),
            ("onboarding", "../SKILL.md", SEInvalidToolLayoutException),
            ("skills", "", SEToolLayoutInvalidSkills),
            ("validator", "claude plugin validate | tee log", SEToolLayoutInvalidValidator),
        ],
    )
    def test_an_entry_with_a_bad_value_is_refused(
        self, tmp_path: Path, key: str, value: str, refusal: Type[Exception]
    ) -> None:
        tools = self._tools_file(tmp_path, {**self.LAYOUTS["claude-code"], key: value})
        plugin = self._plugin(tmp_path, tools=tools)
        with pytest.raises(refusal, match=key):
            plugin.layout("claude-code")

    def test_a_missing_tools_file_is_refused_when_reading_a_layout(self, tmp_path: Path) -> None:
        plugin = self._plugin(tmp_path, tools=tmp_path / "missing.json")
        with pytest.raises(FileNotFoundError):
            plugin.layout("claude-code")

    def test_a_plugin_reads_nothing_until_it_is_asked(self, tmp_path: Path) -> None:
        module = self._module()
        plugin = module.MarketplacePlugin(f" {self.VERSION}\n", tmp_path / "missing")
        assert plugin.version == self.VERSION
        assert plugin.checksums_file == tmp_path / "missing"
        assert plugin.tools_file == self.SCRIPT.parent / "tools.json"
        assert plugin.templates_folder == self.SCRIPT.parent

    def test_the_wheel_and_its_address_carry_the_version(self, tmp_path: Path) -> None:
        plugin = self._plugin(tmp_path, version=f" {self.VERSION} ")
        assert plugin.wheel() == self.WHEEL
        assert plugin.url() == self.URL

    @pytest.mark.parametrize("version", ["", "   "])
    def test_a_blank_version_is_refused(self, tmp_path: Path, version: str) -> None:
        plugin = self._plugin(tmp_path, version=version)
        with pytest.raises(ValueError, match=r".+"):
            plugin.wheel()
        with pytest.raises(ValueError, match=r".+"):
            plugin.skills()

    @pytest.mark.parametrize("separator", ["  ", " *"])
    @pytest.mark.parametrize("value", [SHA256, SHA256.upper()])
    def test_the_checksum_of_the_wheel_is_read_from_its_line(self, tmp_path: Path, separator: str, value: str) -> None:
        content = f"{'f' * 64}{separator}other-{self.WHEEL}\n{value}{separator}{self.WHEEL}\n"
        plugin = self._plugin(tmp_path, checksums=self._checksums(tmp_path, content))
        assert plugin.checksum() == self.SHA256

    def test_a_missing_checksums_file_is_refused(self, tmp_path: Path) -> None:
        plugin = self._plugin(tmp_path, checksums=tmp_path / "missing")
        with pytest.raises(FileNotFoundError):
            plugin.checksum()

    @pytest.mark.parametrize(
        "content",
        [
            "",
            f"{SHA256}  harness_scaffold-9.9.9-py3-none-any.whl\n",
            f"{SHA256}  other-{WHEEL}\n",
            f"{SHA256[:-1]}  {WHEEL}\n",
            f"{SHA256}0  {WHEEL}\n",
            f"{'g' * 64}  {WHEEL}\n",
        ],
    )
    def test_checksums_without_a_good_line_for_the_wheel_are_refused(self, tmp_path: Path, content: str) -> None:
        plugin = self._plugin(tmp_path, checksums=self._checksums(tmp_path, content))
        with pytest.raises(ValueError, match=r".+"):
            plugin.checksum()

    def test_the_skills_are_the_install_and_setup_skills_filled_from_their_templates(self, tmp_path: Path) -> None:
        skills = self._plugin(tmp_path).skills()
        assert all(isinstance(skill, PluginSkill) for skill in skills)
        assert [skill.name for skill in skills] == self.SKILL_NAMES
        filled = (
            f"Install harness-scaffold {self.VERSION} from {self.URL}, the wheel {self.WHEEL} of sum {self.SHA256}."
        )
        assert skills[0].text == self._skill("hscaffold-install", filled)
        assert skills[1].text == self._skill("hscaffold-setup", f"Set the project up with {self.VERSION}.")

    @pytest.mark.parametrize(
        ("template", "name"),
        [("install.md.template", "hscaffold-install"), ("setup.md.template", "hscaffold-setup")],
    )
    @pytest.mark.parametrize("body", ["Install $channel.", "Echo $$HOME.", "Name {{ project.name }}.", "Pay $ 5."])
    def test_a_template_with_a_placeholder_unknown_or_left_is_refused(
        self, tmp_path: Path, template: str, name: str, body: str
    ) -> None:
        templates = self._templates(tmp_path, {template: self._skill(name, body)})
        plugin = self._plugin(tmp_path, templates=templates)
        with pytest.raises(ValueError, match=r".+"):
            plugin.skills()

    @pytest.mark.parametrize("template", ["install.md.template", "setup.md.template"])
    @pytest.mark.parametrize(
        "content",
        [
            "No front matter.\n",
            "---\nname: tickets-plan\ndescription: Another skill.\n---\n\nBody.\n",
        ],
    )
    def test_a_template_without_the_front_matter_of_its_skill_is_refused(
        self, tmp_path: Path, template: str, content: str
    ) -> None:
        plugin = self._plugin(tmp_path, templates=self._templates(tmp_path, {template: content}))
        with pytest.raises(ValueError, match=r".+"):
            plugin.skills()

    @pytest.mark.parametrize("template", ["install.md.template", "setup.md.template"])
    def test_a_missing_template_is_refused(self, tmp_path: Path, template: str) -> None:
        templates = self._templates(tmp_path)
        (templates / template).unlink()
        plugin = self._plugin(tmp_path, templates=templates)
        with pytest.raises(FileNotFoundError):
            plugin.skills()

    def test_skills_without_the_checksums_are_refused(self, tmp_path: Path) -> None:
        plugin = self._plugin(tmp_path, checksums=tmp_path / "missing")
        with pytest.raises(FileNotFoundError):
            plugin.skills()

    def test_the_manifest_holds_the_version_of_the_engine_and_the_fixed_keys(self, tmp_path: Path) -> None:
        manifest = self._plugin(tmp_path, version=f" {self.VERSION}\n").manifest()
        assert isinstance(manifest, PluginManifest)
        assert manifest.model_dump() == self.MANIFEST

    def test_the_agent_manifest_names_the_onboarding_skill(self, tmp_path: Path) -> None:
        manifest = self._plugin(tmp_path).agent_manifest(self.ONBOARDING)
        assert isinstance(manifest, PluginManifest)
        assert type(manifest).__name__ == "AgentPluginManifest"
        assert manifest.model_dump() == self.AGENT_MANIFEST

    def test_the_servers_are_the_engine_alone_with_no_environment(self, tmp_path: Path) -> None:
        document = self._plugin(tmp_path).servers()
        assert type(document).__name__ == "McpDocument"
        assert document.model_dump(by_alias=True) == self.SERVERS

    def test_the_catalogue_lists_one_entry_for_the_plugin_at_the_version(self, tmp_path: Path) -> None:
        catalogue = self._plugin(tmp_path).catalogue()
        assert isinstance(catalogue, MarketplaceCatalogue)
        assert [type(entry) for entry in catalogue.plugins] == [CatalogueEntry]
        assert catalogue.model_dump() == self._catalogue_data()

    def test_writing_lays_out_one_bundle_for_both_apps(self, tmp_path: Path) -> None:
        folder = tmp_path / "build"
        assert self._plugin(tmp_path).write(folder) == folder / "hscaffold"
        assert sorted(self._files(folder)) == self.PATHS

    def test_writing_gives_each_json_file_its_exact_bytes(self, tmp_path: Path) -> None:
        folder = tmp_path / "build"
        self._plugin(tmp_path).write(folder)
        files = self._files(folder)
        for name, data in self._documents().items():
            assert files[name] == self._json_text(data).encode("utf-8"), name

    def test_writing_gives_each_skill_the_text_of_its_template(self, tmp_path: Path) -> None:
        folder = tmp_path / "build"
        plugin = self._plugin(tmp_path)
        plugin.write(folder)
        for name, text in self._texts(plugin).items():
            assert (folder / "hscaffold" / "skills" / name / "SKILL.md").read_bytes() == text.encode("utf-8")

    def test_writing_copies_the_wheel_script_byte_for_byte(self, tmp_path: Path) -> None:
        folder = tmp_path / "build"
        self._plugin(tmp_path).write(folder)
        assert (folder / self.SCRIPTS / "wheel.py").read_bytes() == self.WHEEL_SCRIPT

    def test_the_bundle_has_no_hook_no_program_folder_and_no_command_skill(self, tmp_path: Path) -> None:
        folder = tmp_path / "build"
        self._plugin(tmp_path).write(folder)
        plugin = folder / "hscaffold"
        assert not (plugin / "hooks").exists()
        assert list(plugin.rglob("hooks.json")) == []
        assert not (plugin / "bin").exists()
        assert sorted(path.name for path in (plugin / "skills").iterdir()) == self.SKILL_NAMES

    def test_writing_twice_gives_the_same_bytes(self, tmp_path: Path) -> None:
        plugin = self._plugin(tmp_path)
        folder = tmp_path / "build"
        plugin.write(folder)
        first = self._files(folder)
        plugin.write(folder)
        assert self._files(folder) == first

    def test_writing_replaces_an_earlier_build_and_keeps_every_other_file(self, tmp_path: Path) -> None:
        folder = tmp_path / "build"
        stale = self._earlier_build(folder)
        kept = [folder / "kept.txt", folder / "claude-code" / "kept.txt"]
        for path in kept:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("kept\n", encoding="utf-8")
        self._plugin(tmp_path).write(folder)
        assert not any(path.exists() for path in stale)
        assert sorted(self._files(folder)) == sorted([*self.PATHS, "claude-code/kept.txt", "kept.txt"])

    @pytest.mark.parametrize("missing", ["install.md.template", "setup.md.template", "wheel.py"])
    def test_a_missing_input_leaves_the_earlier_build(self, tmp_path: Path, missing: str) -> None:
        folder = tmp_path / "build"
        stale = self._earlier_build(folder)
        templates = self._templates(tmp_path)
        (templates / missing).unlink()
        plugin = self._plugin(tmp_path, templates=templates)
        with pytest.raises(FileNotFoundError):
            plugin.write(folder)
        assert all(path.is_file() for path in stale)

    def test_checksums_without_the_wheel_leave_the_earlier_build(self, tmp_path: Path) -> None:
        folder = tmp_path / "build"
        stale = self._earlier_build(folder)
        plugin = self._plugin(tmp_path, checksums=self._checksums(tmp_path, ""))
        with pytest.raises(ValueError, match=r".+"):
            plugin.write(folder)
        assert all(path.is_file() for path in stale)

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

    def test_the_command_builds_the_bundle_and_prints_the_folder_of_the_plugin(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        output = self._environment(tmp_path, monkeypatch, self._checksums(tmp_path))
        assert self._module().MarketplacePlugin.main() == 0
        assert capsys.readouterr().out.splitlines() == [str(output / "hscaffold")]
        files = self._files(output)
        assert sorted(files) == self.PATHS
        for name, data in self._documents().items():
            assert files[name] == self._json_text(data).encode("utf-8"), name

    def test_the_command_reads_and_writes_below_the_working_folder_by_default(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._pyproject(tmp_path, f'[project]\nversion = "{self.VERSION}"\n')
        (tmp_path / "release").mkdir()
        self._checksums(tmp_path / "release")
        monkeypatch.chdir(tmp_path)
        for name in ("HSCAFFOLD_PYPROJECT", "HSCAFFOLD_CHECKSUMS", "HSCAFFOLD_MARKETPLACE_FOLDER"):
            monkeypatch.delenv(name, raising=False)
        assert self._module().MarketplacePlugin.main() == 0
        assert sorted(self._files(tmp_path / "build" / "marketplaces")) == self.PATHS

    def test_the_command_fails_without_the_checksums_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._environment(tmp_path, monkeypatch, tmp_path / "missing")
        assert self._module().MarketplacePlugin.main() == 1
        assert capsys.readouterr().out == self.MISSING_SENTENCE

    def test_the_command_fails_on_checksums_without_the_wheel(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._environment(tmp_path, monkeypatch, self._checksums(tmp_path, ""))
        assert self._module().MarketplacePlugin.main() == 1
        assert capsys.readouterr().out == self.INVALID_SENTENCE
