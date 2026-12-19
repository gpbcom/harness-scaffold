from __future__ import annotations

# Standard library imports
import os
import subprocess
import sys
from pathlib import Path
from typing import Callable, List

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.guide.script import GuideScript
from tests.contract.language.pack.contract import LanguagePackContract
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestPackGuide:
    root = Path(__file__).resolve().parents[3]
    page = root / "docs" / "technical" / "guides" / "pack.md"
    contract = LanguagePackContract()
    headings: List[str] = [
        "1. Package layout",
        "2. The entry point",
        "3. The interface",
        "4. What a pack holds",
        "5. Templates",
        "6. Toolchain defaults",
        "7. Contract tests",
        "8. Publish the pack",
    ]

    def _sample(self, site: Path, install_package: Callable[[str], ThrowAwayPackage]) -> type:
        GuideScript(self.page).install(site, "hscaffold-sample-pack")
        registry = Registry(contracts=[LanguagePack.CONTRACT], paths=[str(site)])
        return registry.get(RegistryKind.LANGUAGE_PACK, "sample")

    def test_the_guide_has_its_headings_in_order(self) -> None:
        text = self.page.read_text(encoding="utf-8")

        assert text.splitlines()[0] == "# Write a language pack"
        assert GuideScript(self.page).headings() == self.headings

    def test_the_guide_names_the_entry_point_group_and_shows_the_contract_command(self) -> None:
        script = GuideScript(self.page)

        assert "`hscaffold.language_packs`" in self.page.read_text(encoding="utf-8")
        assert "uv run pytest tests/contract/language/pack -n 2" in script.section("7. Contract tests")

    def test_the_sample_pack_is_listed_and_loaded_under_the_name_sample(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        GuideScript(self.page).install(site, "hscaffold-sample-pack")
        registry = Registry(contracts=[LanguagePack.CONTRACT], paths=[str(site)])
        loaded = registry.get(RegistryKind.LANGUAGE_PACK, "sample")

        assert registry.names(RegistryKind.LANGUAGE_PACK) == ["sample"]
        assert loaded.__name__ == "SamplePack"
        assert issubclass(loaded, LanguagePack)
        assert loaded().describe().id == "sample"

    def test_the_sample_pack_passes_every_check_of_the_language_pack_contract(
        self,
        site: Path,
        install_package: Callable[[str], ThrowAwayPackage],
        harness_config: HarnessConfig,
        project_folder: Path,
    ) -> None:
        pack_class = self._sample(site, install_package)
        pack = pack_class()

        self.contract.check_operations(pack_class)
        self.contract.check_interface_version(pack)
        self.contract.check_comment_styles(pack, harness_config)
        self.contract.check_return_models(pack, harness_config, project_folder)
        self.contract.check_skeleton(pack, harness_config, ["app", "lib"], project_folder)
        self.contract.check_commands(pack, project_folder)
        self.contract.check_repeatable(pack, harness_config, project_folder)
        self.contract.check_agent_instructions(pack)
        self.contract.check_recognise(pack, project_folder)

    def test_the_contract_suite_passes_on_the_sample_pack_in_a_child_process(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        GuideScript(self.page).install(site, "hscaffold-sample-pack")
        environment = dict(os.environ)
        environment["PYTHONPATH"] = os.pathsep.join([str(site), str(self.root)])
        command = [
            sys.executable,
            "-m",
            "pytest",
            "tests/contract/language/pack/test_contract.py",
            "-k",
            "SamplePack",
            "-p",
            "no:cacheprovider",
            "-q",
        ]

        done = subprocess.run(command, cwd=self.root, env=environment, capture_output=True, text=True, check=False)

        assert done.returncode == 0, done.stdout + done.stderr
        assert " passed" in done.stdout
        assert " failed" not in done.stdout

    def test_the_last_section_names_pypi(self) -> None:
        assert "PyPI" in GuideScript(self.page).section("8. Publish the pack")
