from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.log.mask import SecretMask
from hscaffold.module.ticket.done.check.evidence.evidence import EvidenceFile


class TestEvidenceFile:
    def test_write_creates_the_folder_and_the_file_with_the_whole_output(self, tmp_path: Path) -> None:
        folder = tmp_path / "tests-evidences"
        evidence = EvidenceFile(folder)

        path = evidence.write("ruff", ["uv", "run", "ruff", "check"], 1, "café à corriger\nsecond line\n")

        assert path == folder / "ruff.txt"
        assert path.read_text(encoding="utf-8") == (
            "Check: ruff\nCommand: uv run ruff check\nExit code: 1\n\ncafé à corriger\nsecond line\n"
        )

    def test_an_exit_code_of_none_is_written_as_none(self, tmp_path: Path) -> None:
        path = EvidenceFile(tmp_path / "ev").write("mypy", ["mypy"], None, "out")

        assert "Exit code: none\n" in path.read_text(encoding="utf-8")

    def test_an_empty_command_is_written_as_none(self, tmp_path: Path) -> None:
        path = EvidenceFile(tmp_path / "ev").write("mypy", [], 0, "out")

        assert "Command: none\n" in path.read_text(encoding="utf-8")

    def test_a_second_write_replaces_the_first_and_leaves_other_files(self, tmp_path: Path) -> None:
        folder = tmp_path / "ev"
        folder.mkdir()
        other = folder / "planner-facts.md"
        other.write_text("facts", encoding="utf-8")
        evidence = EvidenceFile(folder)

        evidence.write("pytest", ["pytest"], 1, "first run")
        path = evidence.write("pytest", ["pytest"], 0, "second run")

        text = path.read_text(encoding="utf-8")
        assert "second run" in text
        assert "first run" not in text
        assert other.read_text(encoding="utf-8") == "facts"

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("Ruff Check", "ruff-check.txt"),
            ("a/b", "a-b.txt"),
            ("Type  Check / Strict", "type-check-strict.txt"),
            ("pytest", "pytest.txt"),
        ],
    )
    def test_a_name_gives_a_kebab_case_file_inside_the_folder(self, tmp_path: Path, name: str, expected: str) -> None:
        folder = tmp_path / "ev"
        evidence = EvidenceFile(folder)

        assert evidence.path(name) == folder / expected
        assert evidence.write(name, ["x"], 0, "out") == folder / expected
        assert (folder / expected).is_file()

    def test_ansi_colour_codes_are_removed(self, tmp_path: Path) -> None:
        path = EvidenceFile(tmp_path / "ev").write("ruff", ["ruff"], 0, "\x1b[31mred\x1b[0m and \x1b[1;32mgreen\x1b[0m")

        text = path.read_text(encoding="utf-8")
        assert "\x1b" not in text
        assert text.endswith("red and green")

    def test_the_github_token_of_the_environment_is_masked_in_output_and_command(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_GITHUB_TOKEN", "made-up-token-value")
        path = EvidenceFile(tmp_path / "ev").write(
            "push", ["git", "push", "https://made-up-token-value@host"], 0, "auth made-up-token-value ok"
        )

        text = path.read_text(encoding="utf-8")
        assert "made-up-token-value" not in text
        assert "auth *** ok" in text
        assert "https://***@host" in text

    def test_a_variable_ending_in_api_key_is_masked(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("MADE_UP_API_KEY", "made-up-key-12345")
        path = EvidenceFile(tmp_path / "ev").write("run", ["run"], 0, "key made-up-key-12345 shown")

        text = path.read_text(encoding="utf-8")
        assert "made-up-key-12345" not in text
        assert "key *** shown" in text

    def test_a_value_shorter_than_the_minimum_is_left_alone(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        short = "x" * (EvidenceFile.SECRET_LENGTH_MIN - 1)
        monkeypatch.setenv("MADE_UP_API_KEY", short)
        path = EvidenceFile(tmp_path / "ev").write("run", ["run"], 0, f"value {short} stays")

        assert f"value {short} stays" in path.read_text(encoding="utf-8")

    def test_a_secret_registered_in_a_given_mask_is_masked(self, tmp_path: Path) -> None:
        mask = SecretMask()
        mask.register("registered-made-up-secret")
        path = EvidenceFile(tmp_path / "ev", mask=mask).write(
            "run", ["run", "registered-made-up-secret"], 0, "see registered-made-up-secret"
        )

        text = path.read_text(encoding="utf-8")
        assert "registered-made-up-secret" not in text
        assert "see ***" in text
