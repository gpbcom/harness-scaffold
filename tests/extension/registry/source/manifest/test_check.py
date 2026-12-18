from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceNotNeutralError
from hscaffold.extension.registry.source.manifest.manifest import PackManifestFile
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.vendor.vendor import VendorCatalog


def catalog() -> VendorCatalog:
    return VendorCatalog(
        providers=["anthropic", "openai"],
        tools=["claude-code", "codex"],
        models=["claude", "gpt"],
    )


def write(folder: Path, name: str, text: str) -> None:
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def check(folder: Path) -> None:
    PackManifestFile(catalog()).ensure_neutral(folder, PackStore(folder).files(folder))


class TestPackManifestNeutrality:
    def test_the_section_name_is_pinned(self) -> None:
        assert PackManifestFile.VENDOR_SECTION == "vendor-words"

    @pytest.mark.parametrize(
        ("text", "word"),
        [("use Claude here\n", "claude"), ("model: gpt-4o\n", "gpt"), ("by Anthropic\n", "anthropic")],
    )
    def test_a_file_naming_a_vendor_is_refused_with_its_name_and_the_word(
        self, tmp_path: Path, text: str, word: str
    ) -> None:
        write(tmp_path, "agents/lead.md", text)
        with pytest.raises(SEPackSourceNotNeutralError) as caught:
            check(tmp_path)
        assert "agents/lead.md" in caught.value.cause
        assert word in caught.value.cause.lower()

    @pytest.mark.parametrize("text", ["tier: strong\n", "reasoning: high\n", "the gptx engine\n", "agpt and gpt1x\n"])
    def test_neutral_text_is_accepted(self, tmp_path: Path, text: str) -> None:
        write(tmp_path, "workflow.yaml", text)
        check(tmp_path)

    def test_a_binary_file_is_skipped(self, tmp_path: Path) -> None:
        (tmp_path / "image.bin").write_bytes(b"\xff\xfe claude \x00\x80")
        check(tmp_path)

    def test_words_under_the_git_folder_are_ignored(self, tmp_path: Path) -> None:
        write(tmp_path, ".git/config", "url = anthropic\n")
        write(tmp_path, "workflow.yaml", "tier: strong\n")
        check(tmp_path)

    def test_the_first_file_in_sorted_order_is_the_one_named(self, tmp_path: Path) -> None:
        write(tmp_path, "b.md", "openai\n")
        write(tmp_path, "a.md", "codex\n")
        with pytest.raises(SEPackSourceNotNeutralError) as caught:
            check(tmp_path)
        assert "a.md" in caught.value.cause

    def test_the_words_are_the_catalogue_words(self) -> None:
        assert PackManifestFile(catalog()).words() == catalog().words()

    @pytest.mark.parametrize(
        "word",
        [
            "anthropic", "openai", "mistral", "deepseek",
            "claude-code", "codex", "cursor", "copilot", "aider", "antigravity", "gemini-cli",
            "claude", "opus", "sonnet", "haiku", "gpt", "gemini", "llama", "codestral",
        ],
    )  # fmt: skip
    def test_the_default_catalogue_holds_the_pinned_words(self, word: str) -> None:
        words: List[str] = [item.lower() for item in PackManifestFile().words()]
        assert word in words
