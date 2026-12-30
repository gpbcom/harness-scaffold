from __future__ import annotations

import importlib.util
import json
import os
import shutil
import stat
import sys
import time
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
    CHECKSUM = "a" * 64
    OTHER_CHECKSUM = "b" * 64
    INSTALL_SKILL = "hscaffold-install"
    SETUP_SKILL = "hscaffold-setup"
    ONBOARDING = "skills/hscaffold-setup/SKILL.md"
    URL = "https://github.com/gpbcom/harness-scaffold"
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
    TOOLS = ["claude-code", "codex"]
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

    def _write_json(self, path: Path, content: JsonValue) -> Path:
        return self._write(path, json.dumps(content))

    def _skill(self, name: str, body: str = "Do the work.") -> str:
        return f"---\nname: {name}\ndescription: Runs {name}.\n---\n\n{body}\n"

    def _manifest(self, tool: str) -> Dict[str, JsonValue]:
        manifest: Dict[str, JsonValue] = {
            "name": "hscaffold",
            "version": self.VERSION,
            "description": "Installs the engine.",
            "homepage": self.URL,
            "repository": self.URL,
            "license": "Apache-2.0",
        }
        if self.LAYOUTS[tool]["onboarding"]:
            manifest["extensions"] = {"com.openai": {"onboardingSkill": self.ONBOARDING}}
        return manifest

    def _servers(self) -> Dict[str, JsonValue]:
        return {"mcpServers": {"hscaffold": {"args": ["mcp", "serve"], "command": "hscaffold"}}}

    def _entry(self, name: str = "hscaffold", version: str = VERSION) -> Dict[str, JsonValue]:
        return {"name": name, "source": "./hscaffold", "description": "Installs the engine.", "version": version}

    def _catalogue(self, entries: List[JsonValue]) -> Dict[str, JsonValue]:
        return {"name": "hscaffold", "owner": {"name": "gpbcom"}, "plugins": [*entries]}

    def _settings(self) -> Dict[str, JsonValue]:
        return {
            "distribution": "harness-scaffold",
            "sha256": self.CHECKSUM,
            "url": f"{self.URL}/releases/download/v{self.VERSION}/wheel.whl",
            "version": self.VERSION,
            "wheel": "harness_scaffold-1.2.3-py3-none-any.whl",
        }

    def _plugin(self, tmp_path: Path) -> Path:
        """Build the well-formed bundle of both tools by hand, and return its plugin folder."""
        bundle = tmp_path / "build" / "marketplaces"
        folder = bundle / "hscaffold"
        for tool, layout in self.LAYOUTS.items():
            self._write_json(folder / layout["manifest"], self._manifest(tool))
            self._write_json(folder / layout["mcp"], self._servers())
        self._write_json(bundle / self.LAYOUTS["claude-code"]["catalogue"], self._catalogue([self._entry()]))
        install = folder / "skills" / self.INSTALL_SKILL
        self._write(install / "SKILL.md", self._skill(self.INSTALL_SKILL, f"The wheel's SHA-256 is {self.CHECKSUM}."))
        self._write(install / "scripts" / "wheel.py", "print('wheel')\n")
        self._write_json(install / "scripts" / "wheel.json", self._settings())
        self._write(folder / "skills" / self.SETUP_SKILL / "SKILL.md", self._skill(self.SETUP_SKILL))
        return folder

    def _manifest_path(self, folder: Path, tool: str) -> Path:
        return folder / self.LAYOUTS[tool]["manifest"]

    def _mcp_path(self, folder: Path, tool: str) -> Path:
        return folder / self.LAYOUTS[tool]["mcp"]

    def _catalogue_path(self, folder: Path) -> Path:
        return folder.parent / self.LAYOUTS["claude-code"]["catalogue"]

    def _source(self, folder: Path, name: str) -> Path:
        return folder / "skills" / name / "SKILL.md"

    def _settings_path(self, folder: Path) -> Path:
        return folder / "skills" / self.INSTALL_SKILL / "scripts" / "wheel.json"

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

    def _validator(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, body: str) -> None:
        """Put a ``claude`` program first on ``PATH`` that runs the body."""
        program = self._write(tmp_path / "bin" / "claude", f"#!{sys.executable}\nimport sys\nimport time\n{body}")
        program.chmod(program.stat().st_mode | stat.S_IXUSR)
        monkeypatch.setenv("PATH", f"{program.parent}{os.pathsep}{os.environ.get('PATH', '')}")

    def _empty_path(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        folder = tmp_path / "empty"
        folder.mkdir()
        monkeypatch.setenv("PATH", str(folder))
        monkeypatch.chdir(folder)

    @pytest.mark.parametrize("tool", TOOLS)
    def test_a_well_formed_bundle_has_no_problems(self, tmp_path: Path, tool: str) -> None:
        assert self._problems(tool, self._plugin(tmp_path)) == []

    @pytest.mark.parametrize("tool", TOOLS)
    def test_a_missing_plugin_folder_is_reported_alone(self, tmp_path: Path, tool: str) -> None:
        folder = tmp_path / "missing" / "hscaffold"
        assert self._problems(tool, folder) == [f"The plugin folder {folder} is missing."]

    @pytest.mark.parametrize("tool", TOOLS)
    def test_a_missing_manifest_is_reported_once(self, tmp_path: Path, tool: str) -> None:
        folder = self._plugin(tmp_path)
        path = self._manifest_path(folder, tool)
        path.unlink()
        assert self._problems(tool, folder) == [f"The manifest {path} is missing."]

    @pytest.mark.parametrize("tool", TOOLS)
    def test_a_missing_mcp_file_is_reported_once(self, tmp_path: Path, tool: str) -> None:
        folder = self._plugin(tmp_path)
        path = self._mcp_path(folder, tool)
        path.unlink()
        assert self._problems(tool, folder) == [f"The MCP file {path} is missing."]

    def test_a_missing_catalogue_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        path = self._catalogue_path(folder)
        path.unlink()
        assert self._problems("claude-code", folder) == [f"The catalogue {path} is missing."]

    def test_a_tool_without_a_catalogue_does_not_read_one(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        self._catalogue_path(folder).unlink()
        assert self._problems("codex", folder) == []

    @pytest.mark.parametrize("label", ["manifest", "MCP file", "catalogue"])
    @pytest.mark.parametrize(
        ("text", "ending"),
        [
            ("not json", "cannot be read as JSON."),
            ("[1, 2]", "is not a JSON object."),
            ('"hscaffold"', "is not a JSON object."),
        ],
    )
    def test_a_file_that_is_not_a_json_object_is_reported_once(
        self, tmp_path: Path, label: str, text: str, ending: str
    ) -> None:
        folder = self._plugin(tmp_path)
        paths = {
            "manifest": self._manifest_path(folder, "claude-code"),
            "MCP file": self._mcp_path(folder, "claude-code"),
            "catalogue": self._catalogue_path(folder),
        }
        self._write(paths[label], text)
        assert self._problems("claude-code", folder) == [f"The {label} {paths[label]} {ending}"]

    @pytest.mark.parametrize("value", [None, "", "   "])
    @pytest.mark.parametrize("key", ["name", "version", "description"])
    @pytest.mark.parametrize("tool", TOOLS)
    def test_a_missing_or_blank_required_key_is_reported_once(
        self, tmp_path: Path, tool: str, key: str, value: Optional[str]
    ) -> None:
        folder = self._plugin(tmp_path)
        manifest = self._manifest(tool)
        if value is None:
            del manifest[key]
        else:
            manifest[key] = value
        self._write_json(self._manifest_path(folder, tool), manifest)
        assert self._problems(tool, folder) == [f"The manifest key '{key}' is missing or blank."]

    @pytest.mark.parametrize("name", ["Hscaffold", "h_scaffold", "-hscaffold", "h scaffold"])
    def test_a_name_that_is_not_kebab_case_is_reported_once(self, tmp_path: Path, name: str) -> None:
        folder = self._plugin(tmp_path)
        self._write_json(self._manifest_path(folder, "codex"), {**self._manifest("codex"), "name": name})
        assert self._problems("codex", folder) == [f"The manifest name {name!r} is not kebab-case."]

    def test_another_version_in_the_manifest_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        self._write_json(self._manifest_path(folder, "codex"), {**self._manifest("codex"), "version": "9.9.9"})
        assert self._problems("codex", folder) == ["The manifest version '9.9.9' is not the engine's '1.2.3'."]

    @pytest.mark.parametrize(
        ("tool", "changes", "reason"),
        [
            ("claude-code", {"author": "gpbcom"}, "refused keys 'author'"),
            ("codex", {"author": "gpbcom"}, "refused keys 'author'"),
            ("codex", {"keywords": [], "author": "gpbcom"}, "refused keys 'author, keywords'"),
            ("claude-code", {"extensions": {}}, "refused keys 'extensions'"),
            ("claude-code", {"homepage": "http://github.com"}, "SEPluginManifestInvalidHomepage"),
            ("claude-code", {"repository": ""}, "SEPluginManifestInvalidRepository"),
            ("codex", {"license": 1}, "SEPluginManifestInvalidLicense"),
            ("codex", {"extensions": "com.openai"}, "SEAgentPluginManifestInvalidExtensions"),
        ],
    )
    def test_a_manifest_the_model_refuses_is_reported_once(
        self, tmp_path: Path, tool: str, changes: Dict[str, JsonValue], reason: str
    ) -> None:
        folder = self._plugin(tmp_path)
        self._write_json(self._manifest_path(folder, tool), {**self._manifest(tool), **changes})
        assert self._problems(tool, folder) == [f"The manifest is not a valid plugin manifest ({reason})."]

    @pytest.mark.parametrize(
        "extensions",
        [
            {},
            {"com.openai": {}},
            {"com.openai": {"onboardingSkill": "skills/hscaffold-install/SKILL.md"}},
        ],
    )
    def test_a_manifest_that_does_not_name_the_onboarding_skill_is_reported_once(
        self, tmp_path: Path, extensions: Dict[str, JsonValue]
    ) -> None:
        folder = self._plugin(tmp_path)
        manifest = {**self._manifest("codex"), "extensions": extensions}
        self._write_json(self._manifest_path(folder, "codex"), manifest)
        expected = f"The manifest does not name the onboarding skill {self.ONBOARDING!r}."
        assert self._problems("codex", folder) == [expected]

    def test_a_missing_onboarding_skill_is_reported_with_its_empty_folder(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        source = self._source(folder, self.SETUP_SKILL)
        source.unlink()
        assert sorted(self._problems("codex", folder)) == sorted(
            [
                f"The onboarding skill {folder / self.ONBOARDING} is missing.",
                f"The skill folder {source.parent} has no SKILL.md.",
            ]
        )

    def test_a_skill_folder_without_a_skill_file_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        source = self._source(folder, self.SETUP_SKILL)
        source.unlink()
        assert self._problems("claude-code", folder) == [f"The skill folder {source.parent} has no SKILL.md."]

    @pytest.mark.parametrize(
        ("text", "ending"),
        [
            ("Do the work.\n", "has no front matter with a name and a description."),
            (f"---\nname: {SETUP_SKILL}\n---\n\nDo it.\n", "has no front matter with a name and a description."),
            ("---\ndescription: Runs.\n---\n\nDo it.\n", "has no front matter with a name and a description."),
            ("---\nname: hscaffold-other\ndescription: Runs.\n---\n\nDo it.\n", f"is not named {SETUP_SKILL}."),
            (f"---\nname: {SETUP_SKILL}\ndescription: Runs.\n---\n\nOn {{{{ name }}}}.\n", "keeps a placeholder."),
        ],
    )
    @pytest.mark.parametrize("tool", TOOLS)
    def test_a_badly_written_skill_is_reported_once(self, tmp_path: Path, tool: str, text: str, ending: str) -> None:
        folder = self._plugin(tmp_path)
        source = self._write(self._source(folder, self.SETUP_SKILL), text)
        assert self._problems(tool, folder) == [f"The skill {source} {ending}"]

    @pytest.mark.parametrize("name", ["hscaffold-status", "ticket-plan"])
    def test_a_skill_that_is_not_of_the_bundle_is_reported_once(self, tmp_path: Path, name: str) -> None:
        folder = self._plugin(tmp_path)
        self._write(self._source(folder, name), self._skill(name))
        assert self._problems("claude-code", folder) == [f"The skill {name} is not a skill of the bundle."]

    def test_a_missing_skills_folder_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        shutil.rmtree(folder / "skills")
        assert self._problems("claude-code", folder) == [f"The skills folder {folder / 'skills'} is missing."]

    def test_a_missing_install_skill_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        shutil.rmtree(folder / "skills" / self.INSTALL_SKILL)
        expected = f"The install skill hscaffold-install is missing from {folder / 'skills'}."
        assert self._problems("claude-code", folder) == [expected]

    def test_a_missing_setup_skill_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        shutil.rmtree(folder / "skills" / self.SETUP_SKILL)
        expected = f"The setup skill hscaffold-setup is missing from {folder / 'skills'}."
        assert self._problems("claude-code", folder) == [expected]

    def test_a_missing_install_script_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        script = folder / "skills" / self.INSTALL_SKILL / "scripts" / "wheel.py"
        script.unlink()
        assert self._problems("codex", folder) == [f"The install script {script} is missing."]

    def test_missing_install_settings_are_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        path = self._settings_path(folder)
        path.unlink()
        assert self._problems("codex", folder) == [f"The install settings {path} are missing or invalid."]

    @pytest.mark.parametrize("text", ["not json", "[1, 2]", '"hscaffold"'])
    def test_install_settings_that_are_not_a_json_object_are_reported_once(self, tmp_path: Path, text: str) -> None:
        folder = self._plugin(tmp_path)
        path = self._write(self._settings_path(folder), text)
        assert self._problems("codex", folder) == [f"The install settings {path} are missing or invalid."]

    @pytest.mark.parametrize("value", [None, "", "  ", 1])
    @pytest.mark.parametrize("key", ["distribution", "sha256", "url", "version", "wheel"])
    def test_install_settings_without_a_key_are_reported_once(self, tmp_path: Path, key: str, value: JsonValue) -> None:
        folder = self._plugin(tmp_path)
        settings = self._settings()
        if value is None:
            del settings[key]
        else:
            settings[key] = value
        path = self._write_json(self._settings_path(folder), settings)
        assert self._problems("codex", folder) == [f"The install settings {path} are missing or invalid."]

    @pytest.mark.parametrize("body", ["No checksum here.", f"Too short: {'a' * 63}.", f"Upper case: {'A' * 64}."])
    def test_an_install_skill_without_a_checksum_is_reported_once(self, tmp_path: Path, body: str) -> None:
        folder = self._plugin(tmp_path)
        source = self._write(self._source(folder, self.INSTALL_SKILL), self._skill(self.INSTALL_SKILL, body))
        assert self._problems("codex", folder) == [f"The install skill {source} carries no SHA-256 checksum."]

    def test_settings_with_another_checksum_than_the_skill_are_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        settings = {**self._settings(), "sha256": self.OTHER_CHECKSUM}
        path = self._write_json(self._settings_path(folder), settings)
        expected = f"The install settings {path} carry another checksum than the install skill."
        assert self._problems("codex", folder) == [expected]

    def test_settings_naming_another_version_are_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        path = self._write_json(self._settings_path(folder), {**self._settings(), "version": "9.9.9"})
        expected = f"The install settings {path} name the version '9.9.9', not the engine's '1.2.3'."
        assert self._problems("codex", folder) == [expected]

    @pytest.mark.parametrize("name", ["hooks", "hooks.json"])
    @pytest.mark.parametrize("tool", TOOLS)
    def test_hooks_are_reported_once(self, tmp_path: Path, tool: str, name: str) -> None:
        folder = self._plugin(tmp_path)
        path = folder / name
        if name == "hooks":
            path.mkdir()
        else:
            self._write_json(path, {})
        assert self._problems(tool, folder) == [f"The plugin holds hooks: {path}."]

    @pytest.mark.parametrize("tool", TOOLS)
    def test_a_top_level_bin_folder_is_reported_once(self, tmp_path: Path, tool: str) -> None:
        folder = self._plugin(tmp_path)
        (folder / "bin").mkdir()
        assert self._problems(tool, folder) == [f"The plugin holds a top-level bin folder {folder / 'bin'}."]

    @pytest.mark.parametrize(
        "changes",
        [
            {"env": {"TOKEN": "value"}},
            {"command": "hscaffold mcp"},
            {"args": "mcp serve"},
        ],
    )
    def test_an_mcp_file_the_model_refuses_is_reported_once(
        self, tmp_path: Path, changes: Dict[str, JsonValue]
    ) -> None:
        folder = self._plugin(tmp_path)
        server: Dict[str, JsonValue] = {"args": ["mcp", "serve"], "command": "hscaffold", **changes}
        path = self._write_json(self._mcp_path(folder, "codex"), {"mcpServers": {"hscaffold": server}})
        problems = self._problems("codex", folder)
        assert len(problems) == 1
        assert problems[0].startswith(f"The MCP file {path} is not a valid MCP file (")
        assert problems[0].endswith(").")

    @pytest.mark.parametrize(
        "servers",
        [
            {"other": {"args": ["mcp", "serve"], "command": "hscaffold"}},
            {"hscaffold": {"args": ["mcp", "serve"], "command": "uvx"}},
            {"hscaffold": {"args": ["serve"], "command": "hscaffold"}},
            {"hscaffold": {"command": "hscaffold"}},
            {
                "hscaffold": {"args": ["mcp", "serve"], "command": "hscaffold"},
                "other": {"args": [], "command": "other"},
            },
        ],
    )
    def test_an_mcp_file_with_another_server_is_reported_once(
        self, tmp_path: Path, servers: Dict[str, JsonValue]
    ) -> None:
        folder = self._plugin(tmp_path)
        path = self._write_json(self._mcp_path(folder, "claude-code"), {"mcpServers": servers})
        expected = (
            f"The MCP file {path} does not declare only the server 'hscaffold', started as 'hscaffold mcp serve'."
        )
        assert self._problems("claude-code", folder) == [expected]

    @pytest.mark.parametrize(
        ("changes", "reason"),
        [
            ({"extra": 1}, "refused keys 'extra'"),
            ({"plugins": []}, "SEMarketplaceCatalogueInvalidPlugins"),
            ({"name": "Not Kebab"}, "SEMarketplaceCatalogueInvalidName"),
        ],
    )
    def test_a_catalogue_the_model_refuses_is_reported_once(
        self, tmp_path: Path, changes: Dict[str, JsonValue], reason: str
    ) -> None:
        folder = self._plugin(tmp_path)
        path = self._catalogue_path(folder)
        self._write_json(path, {**self._catalogue([self._entry()]), **changes})
        expected = f"The catalogue {path} is not a valid marketplace catalogue ({reason})."
        assert self._problems("claude-code", folder) == [expected]

    def test_a_catalogue_with_two_plugins_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        path = self._catalogue_path(folder)
        self._write_json(path, self._catalogue([self._entry(), self._entry("other")]))
        assert self._problems("claude-code", folder) == [f"The catalogue {path} lists 2 plugins, not one."]

    @pytest.mark.parametrize(("name", "version"), [("hscaffold", "9.9.9"), ("other", VERSION)])
    def test_a_catalogue_not_listing_the_plugin_version_is_reported_once(
        self, tmp_path: Path, name: str, version: str
    ) -> None:
        folder = self._plugin(tmp_path)
        path = self._catalogue_path(folder)
        self._write_json(path, self._catalogue([self._entry(name, version)]))
        expected = f"The catalogue {path} does not list the plugin 'hscaffold' at version '1.2.3'."
        assert self._problems("claude-code", folder) == [expected]

    @pytest.mark.skipif(
        sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0),
        reason="file modes do not bind on Windows or for the superuser",
    )
    def test_a_plugin_that_cannot_be_read_is_reported_once(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        skills = folder / "skills"
        skills.chmod(0)
        try:
            problems = self._problems("claude-code", folder)
        finally:
            skills.chmod(stat.S_IRWXU)
        assert problems.count(f"The plugin {folder} cannot be read.") == 1

    def test_two_faults_are_reported_as_two_problems(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        (folder / "bin").mkdir()
        self._write_json(self._manifest_path(folder, "codex"), {**self._manifest("codex"), "version": "9.9.9"})
        assert sorted(self._problems("codex", folder)) == sorted(
            [
                "The manifest version '9.9.9' is not the engine's '1.2.3'.",
                f"The plugin holds a top-level bin folder {folder / 'bin'}.",
            ]
        )

    @NOT_WINDOWS
    def test_a_tool_without_a_validator_has_no_own_check(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        record = self._stand_in(tmp_path, monkeypatch, 1)
        assert self._check("codex", self._plugin(tmp_path)).own_check() is None
        assert not record.exists()

    def test_a_validator_that_is_not_installed_gives_no_own_check(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        folder = self._plugin(tmp_path)
        self._empty_path(tmp_path, monkeypatch)
        assert self._check("claude-code", folder).own_check() is None

    @NOT_WINDOWS
    @pytest.mark.parametrize(("code", "passed"), [(0, True), (1, False)])
    def test_the_own_check_follows_the_exit_code_of_the_validator(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: int, passed: bool
    ) -> None:
        record = self._stand_in(tmp_path, monkeypatch, code)
        folder = self._plugin(tmp_path)
        assert self._check("claude-code", folder).own_check() is passed
        assert json.loads(record.read_text(encoding="utf-8")) == ["plugin", "validate", str(folder)]

    @NOT_WINDOWS
    def test_a_validator_that_runs_past_the_timeout_fails_the_own_check(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._validator(tmp_path, monkeypatch, "time.sleep(30)\n")
        module = self._module()
        monkeypatch.setattr(module.PluginCheck, "TIMEOUT_S", 1)
        layout = ToolLayout.model_validate(self.LAYOUTS["claude-code"])
        check = module.PluginCheck("claude-code", self._plugin(tmp_path), self.VERSION, layout)
        started_s = time.monotonic()
        assert check.own_check() is False
        assert time.monotonic() - started_s < 10

    @NOT_WINDOWS
    @pytest.mark.parametrize(("code", "passed"), [(0, True), (1, False)])
    def test_what_a_validator_writes_to_stderr_leaves_the_exit_code_deciding(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: int, passed: bool
    ) -> None:
        self._validator(tmp_path, monkeypatch, f"sys.stderr.write('a remark\\n')\nsys.exit({code})\n")
        assert self._check("claude-code", self._plugin(tmp_path)).own_check() is passed

    def test_the_own_check_is_run_by_a_fixed_command_and_not_by_the_script(self) -> None:
        source = self.SCRIPT.read_text(encoding="utf-8")
        assert "subprocess" not in source
        assert "FixedCommandFactory" in source

    @NOT_WINDOWS
    def test_a_failed_own_check_fails_a_plugin_with_no_problems(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._stand_in(tmp_path, monkeypatch, 1)
        check = self._check("claude-code", self._plugin(tmp_path))
        assert check.problems() == []
        assert check.passes() is False

    def test_a_plugin_with_no_problems_and_no_own_check_passes(self, tmp_path: Path) -> None:
        assert self._check("codex", self._plugin(tmp_path)).passes() is True

    def test_a_plugin_with_a_problem_does_not_pass(self, tmp_path: Path) -> None:
        folder = self._plugin(tmp_path)
        (folder / "bin").mkdir()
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
