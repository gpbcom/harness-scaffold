from __future__ import annotations

# Standard library imports
import importlib
import re
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import BaseModel

# First-party imports
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.layout.documentation.technical.page.page import TechnicalPage
from tests.layout.documentation.technical.signature.signature import InterfaceSignature


class TestInterfacePages:
    PAGES_DIR: ClassVar[Path] = TechnicalPage.ROOT / "docs" / "technical" / "interfaces"
    ORDER: ClassVar[Tuple[str, ...]] = (
        "Operations",
        "Signatures",
        "Models",
        "Errors",
        "Registration",
        "Contract tests",
    )
    SPECS: ClassVar[Dict[str, Tuple[str, str, RegistryKind, str]]] = {
        "language-pack.md": (
            "hscaffold.extension.pack.pack",
            "LanguagePack",
            RegistryKind.LANGUAGE_PACK,
            "tests/contract/language/pack",
        ),
        "git-host.md": (
            "hscaffold.extension.adapter.git.host",
            "GitHostAdapter",
            RegistryKind.GIT_HOST,
            "tests/contract/git/host",
        ),
        "pm-tool.md": (
            "hscaffold.extension.adapter.pm.tool",
            "ProjectToolAdapter",
            RegistryKind.PM_TOOL,
            "tests/contract/pm",
        ),
        "ai-tool.md": (
            "hscaffold.extension.adapter.ai.tool",
            "AiToolAdapter",
            RegistryKind.AI_TOOL,
            "tests/contract/ai",
        ),
    }

    def pytest_generate_tests(self, metafunc: pytest.Metafunc) -> None:
        if "name" in metafunc.fixturenames:
            names = list(self.SPECS)
            metafunc.parametrize("name", names, ids=names)

    def _page(self, name: str) -> TechnicalPage:
        return TechnicalPage(self.PAGES_DIR / name)

    def _source(self, name: str) -> str:
        module = importlib.import_module(self.SPECS[name][0])
        return Path(str(module.__file__)).read_text(encoding="utf-8")

    def _block(self, name: str) -> str:
        blocks = self._page(name).blocks("python", "Signatures")
        assert len(blocks) == 1
        return blocks[0]

    def _rows(self, name: str, heading: str, columns: List[str]) -> List[Dict[str, str]]:
        rows = self._page(name).table(heading)
        assert rows
        for row in rows:
            assert list(row) == columns
        return rows

    def test_the_page_starts_with_a_title(self, name: str) -> None:
        assert self._page(name).title().strip()

    def test_the_headings_come_in_order(self, name: str) -> None:
        headings = self._page(name).headings()
        present = [heading for heading in headings if heading in self.ORDER]
        assert present == list(self.ORDER)

    def test_the_signatures_match_the_class(self, name: str) -> None:
        class_name = self.SPECS[name][1]
        signature = InterfaceSignature(class_name)
        page = signature.from_block(self._block(name))
        code = signature.from_source(self._source(name))
        assert code
        assert signature.differences(page, code) == []

    def test_the_block_declares_the_class(self, name: str) -> None:
        class_name = self.SPECS[name][1]
        assert re.search(rf"^class {class_name}\(.*\):", self._block(name), re.MULTILINE)

    def test_a_changed_signature_is_reported(self, name: str) -> None:
        class_name = self.SPECS[name][1]
        signature = InterfaceSignature(class_name)
        code = signature.from_source(self._source(name))
        block = self._block(name)
        changed = re.sub(r"(\) -> )(\w+)", r"\1Changed", block, count=1)
        assert changed != block
        assert signature.differences(signature.from_block(changed), code) != []

    def test_the_operations_are_methods_of_the_block(self, name: str) -> None:
        class_name = self.SPECS[name][1]
        methods = InterfaceSignature(class_name).from_block(self._block(name))
        cells = {row["Operation"] for row in self._rows(name, "Operations", ["Operation", "What it does"])}
        assert cells <= set(methods)

    def test_the_operations_are_those_of_the_class(self, name: str) -> None:
        class_name = self.SPECS[name][1]
        cls = getattr(importlib.import_module(self.SPECS[name][0]), class_name)
        cells = {row["Operation"] for row in self._rows(name, "Operations", ["Operation", "What it does"])}
        if hasattr(cls, "OPERATIONS"):
            assert cells == set(cls.OPERATIONS)

    def test_the_models_are_pydantic_models(self, name: str) -> None:
        for row in self._rows(name, "Models", ["Model", "Module"]):
            model = getattr(importlib.import_module(row["Module"]), row["Model"])
            assert issubclass(model, BaseModel)

    def test_the_errors_are_se_exceptions(self, name: str) -> None:
        for row in self._rows(name, "Errors", ["Error", "Module"]):
            error = getattr(importlib.import_module(row["Module"]), row["Error"])
            assert issubclass(error, Exception)
            assert row["Error"].startswith("SE")

    def test_the_registration_names_its_entry_point_group(self, name: str) -> None:
        group = self.SPECS[name][2].group
        page = self._page(name)
        assert f"`{group}`" in page.section("Registration")
        toml = "\n".join(page.blocks("toml", "Registration"))
        assert f'[project.entry-points."{group}"]' in toml

    def test_the_contract_tests_are_linked_and_exist(self, name: str) -> None:
        contract = self.SPECS[name][3]
        section = self._page(name).section("Contract tests")
        pattern = re.escape(TechnicalPage.REPOSITORY_URL) + r"(?:blob|tree)/develop/([^\s)>\]]+)"
        paths = [path.rstrip("/") for path in re.findall(pattern, section)]
        matching = [path for path in paths if path.startswith(contract)]
        assert matching
        for path in matching:
            assert (TechnicalPage.ROOT / path).exists()

    def test_every_link_of_the_page_reaches_a_target(self, name: str) -> None:
        assert self._page(name).missing_targets() == []
