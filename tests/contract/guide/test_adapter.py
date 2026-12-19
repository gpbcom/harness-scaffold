from __future__ import annotations

# Standard library imports
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Callable, ClassVar, Dict, Iterator, List, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.ai.contract import AiAdapterContract
from tests.contract.guide.script import GuideScript


class TestAdapterGuide:
    contract = AiAdapterContract()
    REPOSITORY: ClassVar[Path] = Path(__file__).resolve().parents[3]
    PAGE: ClassVar[Path] = REPOSITORY / "docs" / "technical" / "guides" / "adapter.md"
    HEADINGS: ClassVar[List[str]] = [
        "1. Choose the kind",
        "2. Package layout",
        "3. The entry point",
        "4. The interface",
        "5. Scopes and degradations",
        "6. Credentials in the keyring",
        "7. Contract tests",
        "8. Publish the adapter",
    ]
    KINDS: ClassVar[List[Tuple[str, str, str]]] = [
        ("GitHostAdapter", "hscaffold.git_hosts", "../interfaces/git-host.md"),
        ("ProjectToolAdapter", "hscaffold.pm_tools", "../interfaces/pm-tool.md"),
        ("AiToolAdapter", "hscaffold.ai_tools", "../interfaces/ai-tool.md"),
    ]
    PACKAGE: ClassVar[str] = "hscaffold-sample-tool"
    MODULE: ClassVar[str] = "hscaffold_sample_tool"

    @pytest.fixture
    def guide(self) -> GuideScript:
        return GuideScript(self.PAGE)

    @pytest.fixture
    def sample_class(
        self, guide: GuideScript, site: Path, monkeypatch: pytest.MonkeyPatch
    ) -> Iterator[Type[AiToolAdapter]]:
        guide.install(site, self.PACKAGE)
        monkeypatch.syspath_prepend(str(site))
        registry = Registry(paths=[str(site)])
        yield registry.get(RegistryKind.AI_TOOL, "sample")
        for name in [name for name in sys.modules if name == self.MODULE or name.startswith(f"{self.MODULE}.")]:
            del sys.modules[name]

    def test_the_page_opens_with_its_title(self) -> None:
        assert self.PAGE.read_text(encoding="utf-8").splitlines()[0] == "# Write an adapter"

    def test_the_headings_come_in_order(self, guide: GuideScript) -> None:
        assert [heading.removeprefix("## ") for heading in guide.headings()] == self.HEADINGS

    def test_the_kind_table_has_its_three_rows(self, guide: GuideScript) -> None:
        text = guide.section("1. Choose the kind")
        assert "| Kind | Interface | Base class | Entry-point group |" in text
        rows = [
            [cell.strip().replace("`", "") for cell in line.strip().strip("|").split("|")]
            for line in text.splitlines()
            if line.startswith("|") and "---" not in line and "Entry-point group" not in line
        ]
        assert [(row[2], row[3]) for row in rows] == [(base, group) for base, group, _ in self.KINDS]
        for row, (_, _, link) in zip(rows, self.KINDS, strict=True):
            assert f"({link})" in row[1]

    @pytest.mark.parametrize("word", ["`scopes`", "`lacks`", "`Lack`", "`Degradation`"])
    def test_the_scopes_section_names_the_degradation_vocabulary(self, guide: GuideScript, word: str) -> None:
        assert word in guide.section("5. Scopes and degradations")

    def test_the_credentials_section_names_the_store_and_the_variable(self, guide: GuideScript) -> None:
        text = guide.section("6. Credentials in the keyring")
        assert "`CredentialStore`" in text
        assert "hscaffold credentials set" in text
        assert re.search(r"`HSCAFFOLD_[A-Z0-9_]+`", text)
        names = {name.value for name in CredentialName}
        set_match = re.search(r"hscaffold credentials set ([a-z0-9-]+)", text)
        assert set_match is not None
        assert set_match.group(1) in names
        variable_match = re.search(r"`HSCAFFOLD_([A-Z0-9_]+)_TOKEN`", text)
        assert variable_match is not None
        assert variable_match.group(1).lower().replace("_", "-") in names

    def test_the_sample_files_are_the_ones_the_guide_needs(self, guide: GuideScript) -> None:
        files: Dict[str, str] = guide.files()
        assert {"pyproject.toml", "src/hscaffold_sample_tool/__init__.py", "src/hscaffold_sample_tool/tool.py"} <= set(
            files
        )

    def test_the_only_entry_point_is_the_sample_tool(self, guide: GuideScript) -> None:
        points: List[Tuple[str, str, str]] = guide.entry_points()
        assert points == [("hscaffold.ai_tools", "sample", "hscaffold_sample_tool.tool:SampleToolAdapter")]

    def test_the_page_names_the_three_groups_and_the_test_command(self, guide: GuideScript) -> None:
        text = self.PAGE.read_text(encoding="utf-8")
        for group in ("hscaffold.ai_tools", "hscaffold.git_hosts", "hscaffold.pm_tools"):
            assert f"`{group}`" in text
        assert "uv run pytest tests/contract/ai -n 2" in guide.section("7. Contract tests")

    def test_the_sample_is_listed_and_loaded_by_the_registry(
        self, guide: GuideScript, site: Path, sample_class: Type[AiToolAdapter]
    ) -> None:
        registry = Registry(paths=[str(site)])
        assert registry.names(RegistryKind.AI_TOOL) == ["sample"]
        assert sample_class.__name__ == "SampleToolAdapter"
        assert issubclass(sample_class, AiToolAdapter)
        assert sample_class.ID == "sample"

    def test_the_sample_passes_every_check_of_the_contract(
        self,
        sample_class: Type[AiToolAdapter],
        harness_config: HarnessConfig,
        project_folder: Path,
        home_folder: Path,
        an_agent_request: Callable[[AgentTier, List[AgentTool]], AgentRequest],
        tmp_path: Path,
    ) -> None:
        self.contract.check_scopes(sample_class())
        self.contract.check_target_paths(sample_class())
        self.contract.check_undeclared_scope(sample_class(), harness_config, project_folder, home_folder)
        self.contract.check_global_scope(sample_class(), harness_config)
        self.contract.check_capabilities(sample_class())
        self.contract.check_headless_commands(sample_class, an_agent_request)
        self.contract.check_missing_executable(sample_class, tmp_path)
        self.contract.check_instruction_files(sample_class(), tmp_path)
        self.contract.check_forbidden_actions(sample_class())
        self.contract.check_interface_version(sample_class())

    def test_the_contract_suite_passes_on_the_sample_in_a_child_process(self, guide: GuideScript, site: Path) -> None:
        guide.install(site, self.PACKAGE)
        env = dict(os.environ)
        env["PYTHONPATH"] = os.pathsep.join([str(site), str(self.REPOSITORY)])
        done = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "tests/contract/ai/test_contract.py",
                "-k",
                "SampleToolAdapter",
                "-p",
                "no:cacheprovider",
                "-q",
            ],
            cwd=self.REPOSITORY,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert done.returncode == 0, done.stdout + done.stderr
        assert re.search(r"\d+ passed", done.stdout)
        assert "failed" not in done.stdout

    def test_the_last_section_names_pypi(self, guide: GuideScript) -> None:
        assert "PyPI" in guide.section("8. Publish the adapter")
