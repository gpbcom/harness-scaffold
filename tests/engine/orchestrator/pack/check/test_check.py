from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar, Dict, List, Set, Tuple

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.orchestrator.pack.check.check import WorkflowPackCheck
from hscaffold.engine.orchestrator.pack.check.exception import SEWorkflowPackCheckNotNeutral
from hscaffold.engine.orchestrator.pack.exception import SEWorkflowPackMissing, SEWorkflowPackUnreadable
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.extension.catalog.provider.provider import ProviderCatalogFile
from hscaffold.extension.registry.source.manifest.manifest import PackManifestFile
from hscaffold.model.engine.orchestrator.pack.finding.finding import PackWordFinding
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.registry.source.vendor.vendor import VendorCatalog


class TestWorkflowPackCheck:
    ENGINE_VERSION: ClassVar[str] = "0.1.0"
    SHIPPED: ClassVar[Tuple[str, str, str]] = ("default", "quick", "thorough")
    PLACEHOLDER_MODEL: ClassVar[str] = "default"
    STEP_LINE: ClassVar[int] = 6

    def _pack_text(self, name: str = "tiny", note: str = "runs the checks") -> str:
        return (
            f"name: {name}\n"
            'version: "1"\n'
            'engine: ">=0.1"\n'
            "steps:\n"
            "  # The gate comes first.\n"
            f"  - {{name: checks, kind: run-gate}}  # {note}\n"
            "  - {name: code-review, kind: stop-for-person}\n"
            "  - {name: finish, kind: commit-and-publish}\n"
        )

    def _write(self, folder: Path, text: str, name: str = "tiny") -> None:
        (folder / f"{name}.yaml").write_text(text, encoding="utf-8")

    def _check(self, folder: Path) -> WorkflowPackCheck:
        return WorkflowPackCheck(packs=WorkflowPackFile(folder=folder, version=self.ENGINE_VERSION))

    def _app_section(self, section: str) -> Dict[str, JsonValue]:
        data = yaml.safe_load(AppConfigFile().path.read_text(encoding="utf-8"))
        return data[section]

    def _expected_words(self) -> List[str]:
        words: Set[str] = set()
        vendors = VendorCatalog.model_validate(self._app_section("vendor-words"))
        words.update(vendors.words())
        catalogs = ProviderCatalogFile()
        for provider in catalogs.providers():
            catalog = catalogs.read(provider)
            words.add(provider)
            words.update(entry.name for entry in catalog.models)
            words.update(catalog.tiers.model_for(tier) for tier in AgentTier)
        words.discard(self.PLACEHOLDER_MODEL)
        return sorted(word.lower() for word in words)

    @pytest.mark.parametrize("word", ["opus", "gpt-5", "anthropic", "claude-code", "codex"])
    def test_a_pack_that_names_a_vendor_word_on_a_step_line_is_refused(self, tmp_path: Path, word: str) -> None:
        self._write(tmp_path, self._pack_text(note=f"runs on {word}"))

        with pytest.raises(SEWorkflowPackCheckNotNeutral) as raised:
            self._check(tmp_path).check("tiny")

        assert f"Workflow pack tiny names {word} on line {self.STEP_LINE}." in str(raised.value)
        assert raised.value.action == WorkflowPackCheck.NOT_NEUTRAL_ACTION

    def test_the_refusal_is_logged_as_an_error(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.ERROR), pytest.raises(SEWorkflowPackCheckNotNeutral):
            WorkflowPackCheck().ensure_text("tiny", "tier: opus\n")

        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_the_first_word_of_a_text_is_the_one_refused(self) -> None:
        with pytest.raises(SEWorkflowPackCheckNotNeutral) as raised:
            WorkflowPackCheck().ensure_text("tiny", "a\nsonnet then opus\nhaiku\n")

        assert "Workflow pack tiny names sonnet on line 2." in str(raised.value)

    def test_every_occurrence_is_found_in_the_order_of_the_text(self) -> None:
        text = "Opus and opus\n\nnothing here\nuse GPT-5, then Anthropic\nCLAUDE-CODE\n"

        findings = WorkflowPackCheck().findings("tiny", text)

        assert findings == [
            PackWordFinding(pack="tiny", line=line, word=word)
            for line, word in ((1, "opus"), (1, "opus"), (4, "gpt-5"), (4, "anthropic"), (5, "claude-code"))
        ]

    @pytest.mark.parametrize(
        ("text", "word"),
        [
            ("Opus", "opus"),
            ("GPT", "gpt"),
            ("gpt-5", "gpt-5"),
            ("gpt-5-codex", "gpt-5-codex"),
            ("gemini-2.5-pro", "gemini-2.5-pro"),
            ("model_opus_name", "opus"),
            ("(codex)", "codex"),
        ],
    )
    def test_a_whole_word_is_found_whatever_its_case(self, text: str, word: str) -> None:
        findings = WorkflowPackCheck().findings("tiny", text)

        assert findings == [PackWordFinding(pack="tiny", line=1, word=word)]

    @pytest.mark.parametrize("text", ["opusculum", "gptx", "magnum0opus1", "precursory", "codexes"])
    def test_a_word_inside_another_word_is_no_finding(self, text: str) -> None:
        assert WorkflowPackCheck().findings("tiny", text) == []

    @pytest.mark.parametrize("text", ["", "tier: strong, reasoning: high\nuse read, search, edit, write and shell\n"])
    def test_a_neutral_text_has_no_finding_and_is_accepted(self, text: str) -> None:
        check = WorkflowPackCheck()

        assert check.findings("tiny", text) == []
        check.ensure_text("tiny", text)

    def test_a_neutral_pack_of_a_folder_is_returned(self, tmp_path: Path) -> None:
        self._write(tmp_path, self._pack_text())

        pack = self._check(tmp_path).check("tiny")

        assert pack == WorkflowPack.model_validate(yaml.safe_load(self._pack_text()))

    def test_an_absent_pack_is_refused_as_the_reader_refuses_it(self, tmp_path: Path) -> None:
        with pytest.raises(SEWorkflowPackMissing):
            self._check(tmp_path).check("absent")

    @pytest.mark.parametrize("name", SHIPPED)
    def test_a_shipped_pack_passes_the_check(self, name: str) -> None:
        assert WorkflowPackCheck().check(name).name == name

    def test_every_shipped_pack_is_checked(self) -> None:
        assert WorkflowPackCheck().check_all() == list(self.SHIPPED)

    def test_checking_every_pack_stops_at_the_first_refusal(self, tmp_path: Path) -> None:
        self._write(tmp_path, self._pack_text("alpha", "on opus"), "alpha")
        self._write(tmp_path, self._pack_text("beta", "on codex"), "beta")

        with pytest.raises(SEWorkflowPackCheckNotNeutral) as raised:
            self._check(tmp_path).check_all()

        assert "Workflow pack alpha names opus" in str(raised.value)

    @pytest.mark.parametrize("name", SHIPPED)
    def test_the_text_of_a_shipped_pack_is_the_yaml_of_its_entry(self, name: str) -> None:
        entry = self._app_section("workflow-pack")[name]

        text = WorkflowPackCheck().text_of(name)

        assert text == yaml.safe_dump(entry, sort_keys=False, allow_unicode=True)

    def test_the_text_of_a_folder_pack_is_the_text_of_its_file(self, tmp_path: Path) -> None:
        self._write(tmp_path, self._pack_text(note="écrit à la main"))

        assert self._check(tmp_path).text_of("tiny") == self._pack_text(note="écrit à la main")

    @pytest.mark.parametrize("shipped", [True, False], ids=["shipped", "folder"])
    def test_the_text_of_an_absent_pack_is_refused(self, tmp_path: Path, shipped: bool) -> None:
        check = WorkflowPackCheck() if shipped else self._check(tmp_path)

        with pytest.raises(SEWorkflowPackMissing):
            check.text_of("absent")

    def test_the_text_of_a_file_that_is_not_utf8_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / "tiny.yaml").write_bytes(b"name: \x80\x81")

        with pytest.raises(SEWorkflowPackUnreadable):
            self._check(tmp_path).text_of("tiny")

    def test_the_words_are_those_of_the_vendors_and_of_the_catalogues(self) -> None:
        words = WorkflowPackCheck().words()

        assert words == self._expected_words()
        assert {"anthropic", "codex", "opus", "google", "gpt-5", "gemini-2.5-pro"} <= set(words)

    def test_the_words_of_the_given_catalogues_are_lower_case_and_listed_once(self, tmp_path: Path) -> None:
        (tmp_path / "acme.yaml").write_text(
            "provider: acme\n"
            'version: "1"\n'
            "tiers: {strong: Zephyr-9, mid: Zephyr-9, light: Zephyr-9}\n"
            "models:\n"
            "  - name: Zephyr-9\n"
            "    turn-limit: not-known\n"
            "    context-tokens: not-known\n"
            "    input-usd-per-token: not-known\n"
            "    output-usd-per-token: not-known\n",
            encoding="utf-8",
        )
        check = WorkflowPackCheck(
            manifests=PackManifestFile(vendors=VendorCatalog(providers=["ACME"], tools=["anvil"])),
            catalogs=ProviderCatalogFile(folder=tmp_path),
        )

        assert check.words() == ["acme", "anvil", "zephyr-9"]

    def test_a_provider_catalogue_that_cannot_be_read_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / "acme.yaml").write_text("provider: [unclosed", encoding="utf-8")
        check = WorkflowPackCheck(catalogs=ProviderCatalogFile(folder=tmp_path))

        with pytest.raises(SEWorkflowPackUnreadable):
            check.words()
