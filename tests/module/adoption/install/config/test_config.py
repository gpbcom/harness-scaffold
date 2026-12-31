from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.enums import AiToolId, AiToolScope
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.host.host import HostFinding
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.model.module.adoption.scan.tool.tool import ToolFinding
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.module.adoption.install.config.config import AdoptedConfig
from hscaffold.module.adoption.install.exception import SEInstallError


class TestAdoptedConfig:
    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        folder = tmp_path / "shop"
        folder.mkdir()
        return folder

    @pytest.fixture
    def adopted(self) -> AdoptedConfig:
        return AdoptedConfig(Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT]))

    def state(self, root: Path, extra_languages: Optional[List[LanguageFinding]] = None) -> AdoptState:
        python = LanguageFinding(id="python", name="Python", folders=["."], config_files=["pyproject.toml"])
        scan = ScanResult(
            root=root,
            languages=[python, *(extra_languages or [])],
            host=HostFinding(
                adapter_id="github", adapter_name="GitHub", remote="origin", address="github.com/acme/shop"
            ),
            ai_tools=[ToolFinding(id="claude-code", name="Claude Code", files=[FileFinding(path="CLAUDE.md")])],
        )
        return AdoptState(root=root, scan=scan)

    def keys(self, value: JsonValue) -> List[str]:
        if isinstance(value, dict):
            return [key for name, item in value.items() for key in [str(name), *self.keys(item)]]
        if isinstance(value, list):
            return [key for item in value for key in self.keys(item)]
        return []

    def test_the_project_is_named_after_its_folder(self, adopted: AdoptedConfig, root: Path) -> None:
        assert adopted.build(self.state(root)).project.name == "shop"

    def test_a_scanned_language_with_a_pack_is_listed(self, adopted: AdoptedConfig, root: Path) -> None:
        config = adopted.build(self.state(root))
        assert [language.id for language in config.languages] == ["python"]

    def test_a_scanned_language_with_no_registered_pack_is_left_out(self, adopted: AdoptedConfig, root: Path) -> None:
        rust = LanguageFinding(id="rust", name="Rust", folders=["native"])
        config = adopted.build(self.state(root, [rust]))
        assert [language.id for language in config.languages] == ["python"]

    def test_the_git_host_of_the_scan_is_kept(self, adopted: AdoptedConfig, root: Path) -> None:
        assert adopted.build(self.state(root)).git.host is GitHost.GITHUB

    def test_each_scanned_ai_tool_is_installed_in_the_project(self, adopted: AdoptedConfig, root: Path) -> None:
        tools = adopted.build(self.state(root)).ai_tools
        assert [(tool.id, tool.scope) for tool in tools] == [(AiToolId.CLAUDE_CODE, AiToolScope.PROJECT)]

    def test_the_rules_section_is_left_out(self, adopted: AdoptedConfig, root: Path) -> None:
        assert adopted.build(self.state(root)).rules is None

    def test_a_state_without_a_scan_is_refused(self, adopted: AdoptedConfig, root: Path) -> None:
        with pytest.raises(SEInstallError):
            adopted.build(AdoptState(root=root))

    def test_the_text_is_read_back_to_the_same_configuration(
        self, adopted: AdoptedConfig, root: Path, tmp_path: Path
    ) -> None:
        config = adopted.build(self.state(root))
        path = tmp_path / "harness.yaml"
        path.write_text(adopted.text(config), encoding="utf-8")
        assert HarnessConfigFile().load(path) == config

    def test_the_text_holds_no_credential(self, adopted: AdoptedConfig, root: Path) -> None:
        text = adopted.text(adopted.build(self.state(root)))
        keys = self.keys(yaml.safe_load(text))
        assert keys
        assert [key for key in keys if HarnessSection.is_credential(key)] == []

    def test_the_company_configuration_of_the_state_is_extended(self, adopted: AdoptedConfig, root: Path) -> None:
        state = self.state(root)
        state.extends = "https://example.test/acme/harness.git@1.2.0"
        config = adopted.build(state)
        assert config.extends == state.extends
        assert f"extends: {state.extends}" in adopted.text(config)

    def test_without_a_company_configuration_extends_is_left_out(self, adopted: AdoptedConfig, root: Path) -> None:
        state = self.state(root)
        assert state.extends is None
        config = adopted.build(state)
        assert config.extends is None
        assert "extends" not in adopted.text(config)
