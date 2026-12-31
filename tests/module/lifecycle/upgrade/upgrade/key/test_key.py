from __future__ import annotations

import asyncio
import json
import tomllib
from pathlib import Path
from typing import List

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.upgrade.upgrade.helpers import (
    AGENT_PATH,
    NEWER_AGENT_TEMPLATE,
    NEWER_AGENT_TEXT,
    build_upgrade,
    install,
    snapshot,
    write_templates,
)

CONFIG_PATH = ".codex/config.toml"
CONFIG_TEMPLATE = 'sandbox_mode = "workspace-write"\napproval_policy = "on-request"\n'
NEWER_CONFIG_TEMPLATE = CONFIG_TEMPLATE + 'web_search = "cached"\n'
TEAM_HEAD = '# The model our team chose.\nmodel = "team-model"\n'
TEAM_TABLE = '\n[mcp_servers.team]\ncommand = "team-mcp"\n'
SWITCH_WORDS = "key by key"


def config_spec() -> FileSpec:
    return FileSpec(
        kind=FileKind.PERMISSIONS,
        path=CONFIG_PATH,
        template="config.toml",
        template_version="1.0.0",
        repository_only=False,
    )


def write_config_template(templates: Path, text: str) -> None:
    (templates / "config.toml").write_text(text, encoding="utf-8")


def install_with_config(roots: ScopeRoots, templates: Path, specs: List[FileSpec]) -> Path:
    write_config_template(templates, CONFIG_TEMPLATE)
    install(roots, templates, specs)
    return roots.project / CONFIG_PATH


def add_team_content(config: Path) -> None:
    config.write_bytes(TEAM_HEAD.encode("utf-8") + config.read_bytes() + TEAM_TABLE.encode("utf-8"))


def record_as_managed_whole(project: Path, harness_bytes: bytes) -> None:
    manifest = project / ".hscaffold" / "manifest.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    for entry in data["files"]:
        if entry["path"] == CONFIG_PATH:
            entry.pop("keys", None)
            entry["hash"] = TextFile().digest(harness_bytes)
    manifest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def switch_lines(output: str) -> List[str]:
    return [line for line in output.splitlines() if SWITCH_WORDS in line]


class TestUpgradeKeyManaged:
    def test_upgrading_twice_keeps_the_team_entries_and_writes_the_harness_keys_once(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        all_specs = [*specs, config_spec()]
        config = install_with_config(roots, templates, all_specs)
        add_team_content(config)
        write_config_template(templates, NEWER_CONFIG_TEMPLATE)

        first, _ = build_upgrade(roots, templates, all_specs, assume_yes=True)
        assert asyncio.run(first.upgrade()) == ExitCode.SUCCESS

        text = config.read_text(encoding="utf-8")
        data = tomllib.loads(text)
        assert data["model"] == "team-model"
        assert data["mcp_servers"]["team"] == {"command": "team-mcp"}
        assert data["sandbox_mode"] == "workspace-write"
        assert data["web_search"] == "cached"
        assert "# The model our team chose." in text
        for key in ("sandbox_mode", "approval_policy", "web_search"):
            assert text.count(key) == 1
        before = snapshot(project)

        second, _ = build_upgrade(roots, templates, all_specs, assume_yes=True)
        assert asyncio.run(second.upgrade()) == ExitCode.SUCCESS
        assert snapshot(project) == before

    def test_a_team_value_on_a_harness_key_gets_the_harness_value_back(
        self, roots: ScopeRoots, templates: Path, specs: List[FileSpec]
    ) -> None:
        all_specs = [*specs, config_spec()]
        config = install_with_config(roots, templates, all_specs)
        add_team_content(config)
        installed = config.read_text(encoding="utf-8")
        edited = installed.replace('"workspace-write"', '"danger-full-access"')
        assert edited != installed
        config.write_text(edited, encoding="utf-8")

        upgrade, _ = build_upgrade(roots, templates, all_specs, assume_yes=True)
        asyncio.run(upgrade.upgrade())

        data = tomllib.loads(config.read_text(encoding="utf-8"))
        assert data["sandbox_mode"] == "workspace-write"
        assert data["model"] == "team-model"
        assert data["mcp_servers"]["team"] == {"command": "team-mcp"}

    def test_a_file_managed_whole_is_shown_the_switch_and_keeps_every_byte_of_the_team(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        all_specs = [*specs, config_spec()]
        config = install_with_config(roots, templates, all_specs)
        harness_bytes = config.read_bytes()
        add_team_content(config)
        record_as_managed_whole(project, harness_bytes)
        before = config.read_bytes()
        write_templates(templates, agent=NEWER_AGENT_TEMPLATE)

        first, probe = build_upgrade(roots, templates, all_specs, assume_yes=True)
        assert asyncio.run(first.upgrade()) == ExitCode.SUCCESS

        lines = switch_lines(probe.output.getvalue())
        assert len(lines) == 1
        assert CONFIG_PATH in lines[0]
        assert config.read_bytes() == before
        assert (project / AGENT_PATH).read_bytes() == NEWER_AGENT_TEXT
        manifest = json.loads((project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        assert [entry["keys"] != [] for entry in manifest["files"] if entry["path"] == CONFIG_PATH] == [True]

        second, again = build_upgrade(roots, templates, all_specs, assume_yes=True)
        asyncio.run(second.upgrade())
        assert switch_lines(again.output.getvalue()) == []

    def test_an_empty_harness_part_shows_no_switch_on_its_upgrade(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        mcp = FileSpec(
            kind=FileKind.PERMISSIONS,
            path=".mcp.json",
            template="mcp.json",
            template_version="1.0.0",
            repository_only=False,
        )
        (templates / "mcp.json").write_text('{"mcpServers": {}}\n', encoding="utf-8")
        all_specs = [*specs, mcp]
        install(roots, templates, all_specs)
        write_templates(templates, agent=NEWER_AGENT_TEMPLATE)

        upgrade, probe = build_upgrade(roots, templates, all_specs, assume_yes=True)
        assert asyncio.run(upgrade.upgrade()) == ExitCode.SUCCESS

        assert switch_lines(probe.output.getvalue()) == []
        manifest = json.loads((project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        assert [entry["keys"] for entry in manifest["files"] if entry["path"] == ".mcp.json"] == [[]]

    def test_a_dry_run_shows_the_switch_and_writes_nothing(
        self, roots: ScopeRoots, project: Path, templates: Path, specs: List[FileSpec]
    ) -> None:
        all_specs = [*specs, config_spec()]
        config = install_with_config(roots, templates, all_specs)
        record_as_managed_whole(project, config.read_bytes())
        write_templates(templates, agent=NEWER_AGENT_TEMPLATE)
        before = snapshot(project)

        upgrade, probe = build_upgrade(roots, templates, all_specs, dry_run=True)
        assert asyncio.run(upgrade.upgrade()) == ExitCode.SUCCESS

        lines = switch_lines(probe.output.getvalue())
        assert len(lines) == 1
        assert CONFIG_PATH in lines[0]
        assert snapshot(project) == before
