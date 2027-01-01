from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.demo.scan.scan import RecordScan


class TestRecordScan:
    USER: ClassVar[str] = "marguerite"
    HOST: ClassVar[str] = "buildbox"

    def _scan(self) -> RecordScan:
        return RecordScan(user=self.USER, host=self.HOST)

    @pytest.mark.parametrize(
        ("kind", "pieces"),
        [
            ("private-key", ("-----BEGIN ", "RSA PRIVATE", " KEY-----")),
            ("github-token", ("gh", "p_", "A" * 36)),
            ("github-token", ("github", "_pat_", "A" * 22)),
            ("gitlab-token", ("gl", "pat-", "a" * 24)),
            ("pypi-token", ("py", "pi-", "A" * 60)),
            ("aws-key", ("AK", "IA", "A" * 16)),
            ("api-key", ("s", "k-", "a" * 24)),
            ("slack-token", ("xo", "xb-", "1" * 12)),
        ],
    )
    def test_a_token_is_found_without_its_text(self, kind: str, pieces: Tuple[str, ...]) -> None:
        text = f"a clean line\nvalue = {''.join(pieces)}\n"
        assert self._scan().findings("demo.txt", text) == [f"demo.txt:2: {kind}"]

    @pytest.mark.parametrize(
        "path",
        [
            "/home/someone/project",
            "/Users/someone/project",
            "/root/project",
            "/tmp/project",
            "/var/folders/ab/project",
            "/runner/work/project",
            "C:\\Users\\someone",
            "C:/Users/someone",
        ],
    )
    def test_a_machine_path_is_found(self, path: str) -> None:
        findings = self._scan().findings("demo.txt", f"written to {path}\n")
        assert set(findings) == {"demo.txt:1: machine-path"}

    @pytest.mark.parametrize("placeholder", ["<project>", "<home>"])
    def test_a_masked_folder_is_found(self, placeholder: str) -> None:
        findings = self._scan().findings("demo.txt", f"written to {placeholder}\n")
        assert findings == ["demo.txt:1: placeholder"]

    @pytest.mark.parametrize(
        ("word", "kind"),
        [
            ("marguerite", "user-name"),
            ("Marguerite", "user-name"),
            ("buildbox", "host-name"),
            ("BUILDBOX", "host-name"),
        ],
    )
    def test_the_user_and_host_names_are_found_whatever_their_case(self, word: str, kind: str) -> None:
        assert self._scan().findings("demo.txt", f"signed by {word} here\n") == [f"demo.txt:1: {kind}"]

    def test_a_name_inside_a_longer_word_is_not_found(self) -> None:
        assert self._scan().findings("demo.txt", "marguerites and buildboxes\n") == []

    def test_a_name_shorter_than_four_characters_is_not_searched(self) -> None:
        assert RecordScan(user="bob", host="pi").findings("demo.txt", "bob works on pi\n") == []

    def test_an_address_outside_the_allowed_domain_is_found(self) -> None:
        findings = self._scan().findings("demo.txt", "write to someone@example.com\n")
        assert findings == ["demo.txt:1: e-mail"]

    def test_an_address_of_the_allowed_domain_is_not_found(self) -> None:
        assert self._scan().findings("demo.txt", "write to manual@example.invalid\n") == []

    def test_clean_text_gives_no_finding(self) -> None:
        assert self._scan().findings("demo.txt", "$ hscaffold --version\n<version>\n") == []
