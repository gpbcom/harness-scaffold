from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.company.company import CompanyLevelFile
from hscaffold.core.config.company.exception import (
    SECompanyLevelHashError,
    SECompanyLevelInvalidError,
    SECompanyLevelPinError,
    SECompanyLevelUnreadableError,
    SECompanyLevelUnsignedError,
)
from hscaffold.model.core.entry.value.value import JsonEntry
from tests.core.config.company.conftest import CompanyProject


class TestCompanyLevelFile:
    def test_the_folder_of_a_company_is_in_the_pack_store(self, tmp_path: Path) -> None:
        assert CompanyLevelFile(tmp_path).folder("acme") == tmp_path / ".hscaffold" / "packs" / "company" / "acme"

    def test_read_gives_the_settings_with_the_locked_keys_split_out(self, company_project: CompanyProject) -> None:
        settings: Dict[str, JsonValue] = {"orchestrator": {"max-agents": 6}}
        company_project.install({**settings, "locked": ["orchestrator.max-agents"]}, overrides=True)
        company = CompanyLevelFile(company_project.root).read(company_project.reference)
        assert company.settings == [JsonEntry(key="orchestrator", value={"max-agents": 6})]
        assert company.locked == ["orchestrator.max-agents"]
        assert company.source == company_project.source
        assert company.name == "acme"
        assert company.overrides == ".hscaffold/packs/company/acme/overrides"

    def test_read_gives_no_overrides_without_the_folder_and_no_settings_for_an_empty_file(
        self, company_project: CompanyProject
    ) -> None:
        company_project.write_raw(b"")
        company_project.write_lock()
        company = CompanyLevelFile(company_project.root).read(company_project.reference)
        assert company.settings == []
        assert company.locked == []
        assert company.overrides is None

    def test_pin_gives_the_company_pin_of_the_lock(self, company_project: CompanyProject) -> None:
        company_project.install({})
        pin = CompanyLevelFile(company_project.root).pin(company_project.reference)
        assert pin.name == "acme"
        assert pin.version == company_project.VERSION

    @pytest.mark.parametrize(
        "changes",
        [
            None,
            [{"kind": "rule"}],
            [{"source": "https://git.example.com/other/company.git"}],
            [{"version": "v1.3.0"}],
            [{"hash": "nothing"}],
        ],
        ids=["no-lock", "no-company-pin", "other-source", "other-version", "invalid-lock"],
    )
    def test_a_lock_that_does_not_pin_the_company_level_is_refused(
        self, company_project: CompanyProject, changes: Optional[List[Dict[str, str]]]
    ) -> None:
        company_project.install({})
        if changes is None:
            (company_project.root / "hscaffold.lock").unlink()
        else:
            company_project.write_lock([company_project.a_pin(**change) for change in changes])
        with pytest.raises(SECompanyLevelPinError) as raised:
            CompanyLevelFile(company_project.root).read(company_project.reference)
        assert "extends" in raised.value.cause
        assert "hscaffold.lock" in raised.value.cause
        assert "hscaffold company update" in raised.value.action

    def test_an_unsigned_pin_is_refused(self, company_project: CompanyProject) -> None:
        company_project.install({})
        company_project.write_lock([company_project.a_pin(signature="unsigned")])
        with pytest.raises(SECompanyLevelUnsignedError):
            CompanyLevelFile(company_project.root).read(company_project.reference)

    @pytest.mark.parametrize("name", ["harness.yaml", "overrides/added.md"])
    def test_a_file_changed_in_the_store_is_refused(self, company_project: CompanyProject, name: str) -> None:
        company_project.install({}, overrides=True)
        (company_project.folder / name).write_text("specs: {}\n", encoding="utf-8")
        with pytest.raises(SECompanyLevelHashError) as raised:
            CompanyLevelFile(company_project.root).read(company_project.reference)
        assert "acme" in raised.value.cause
        assert "hscaffold.lock" in raised.value.cause

    @pytest.mark.parametrize(
        "content",
        [None, b"- a\n- b\n", b"just text\n", b"rules: [\n", b"\xff\xfe\x00"],
        ids=["missing", "list", "text", "not-yaml", "not-utf-8"],
    )
    def test_a_missing_or_non_mapping_harness_yaml_is_refused(
        self, company_project: CompanyProject, content: Optional[bytes]
    ) -> None:
        company_project.write_override()
        if content is not None:
            company_project.write_raw(content)
        company_project.write_lock()
        with pytest.raises(SECompanyLevelUnreadableError):
            CompanyLevelFile(company_project.root).read(company_project.reference)

    def test_a_project_key_is_refused_with_the_key_and_the_file(self, company_project: CompanyProject) -> None:
        company_project.install({"project": {"name": "acme-api"}})
        with pytest.raises(SECompanyLevelInvalidError) as raised:
            CompanyLevelFile(company_project.root).read(company_project.reference)
        assert "'project'" in raised.value.cause
        assert "harness.yaml" in raised.value.cause

    def test_parse_reads_a_folder_that_no_lock_pins(self, tmp_path: Path) -> None:
        folder = tmp_path / "checkout"
        (folder / "overrides").mkdir(parents=True)
        (folder / "harness.yaml").write_text("specs: {}\nlocked:\n- specs\n", encoding="utf-8")
        source = f"{CompanyProject.URL}@{CompanyProject.VERSION}"
        company = CompanyLevelFile(tmp_path).parse(folder, source, "acme")
        assert company.settings == [JsonEntry(key="specs", value={})]
        assert company.locked == ["specs"]
        assert company.source == source
        assert company.name == "acme"
        assert company.overrides == "checkout/overrides"
