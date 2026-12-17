from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.generation import scan as scans_package
from hscaffold.engine.managed.generation.scan.exception import SEScanPatternFileUnparsable, SEScanPatternFileUnreadable
from hscaffold.engine.managed.generation.scan.scan import SafetyScan

PINNED: List[Tuple[str, str, str, str]] = [
    ("rm-recursive", "command", r"\brm\s+-[A-Za-z]*[rR]", "Removes files recursively with rm"),
    ("sudo", "command", r"\bsudo\s", "Runs a command as root with sudo"),
    (
        "shell-string",
        "command",
        r"\b(bash|sh|zsh|pwsh|powershell)(\.exe)?\s+-(c|Command)\b",
        "Runs a shell on a string of commands",
    ),
    ("pipe-to-shell", "command", r"\|\s*(sudo\s+)?(bash|sh|zsh|pwsh|iex)\b", "Pipes text into a shell"),
    ("eval", "command", r"""\beval\s*[("'$]""", "Evaluates text as code"),
    ("chmod", "command", r"\bchmod\s+(-R\s+)?(\+x|[0-7]{3,4})\b", "Changes the permissions of files"),
    ("curl", "network", r"\bcurl\b", "Reaches the network with curl"),
    ("wget", "network", r"\bwget\b", "Reaches the network with wget"),
    (
        "web-request",
        "network",
        r"\b(Invoke-WebRequest|Invoke-RestMethod)\b",
        "Reaches the network with a PowerShell web request",
    ),
    (
        "remote-shell",
        "network",
        r"\b(ssh|scp|sftp)\s+(-\w+\s+)*[\w.-]+@[\w.-]+",
        "Opens a connection to another machine",
    ),
    (
        "http-client",
        "network",
        r"\b(requests\.(get|post|put|patch|delete)|urlopen|fetch)\s*\(",
        "Reaches the network from code",
    ),
    ("private-key", "secret", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "Holds what looks like a private key"),
    (
        "github-token",
        "secret",
        r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})",
        "Holds what looks like a GitHub token",
    ),
    ("aws-key", "secret", r"\bAKIA[0-9A-Z]{16}\b", "Holds what looks like an AWS access key"),
    (
        "api-key",
        "secret",
        r"\b(sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[A-Za-z0-9-]{10,})",
        "Holds what looks like an API key",
    ),
    (
        "secret-variable",
        "secret",
        r"""\$\{?[A-Za-z0-9_]*(TOKEN|SECRET|PASSWORD|PASSWD|API_KEY|PRIVATE_KEY)"""
        r"""|\$\{\{\s*secrets\."""
        r"""|(getenv|environ(\.get)?)\s*[\[(]\s*["'][A-Za-z0-9_]*(TOKEN|SECRET|PASSWORD|PASSWD|API_KEY|PRIVATE_KEY)""",
        "Reads a secret from the environment",
    ),
    (
        "secret-file",
        "secret",
        r"(~|\$HOME|%USERPROFILE%)[/\\]\.(ssh|aws|gnupg|netrc|docker[/\\]config\.json)|(?<![\w.])\.env(\.\w+)?\b",
        "Reads a file that holds secrets",
    ),
]

UNPARSABLE: List[Tuple[str, str]] = [
    ("not-yaml", "patterns: [unclosed\n  - : :\n"),
    ("top-level-list", "- name: a\n"),
    ("no-patterns-key", "other: []\n"),
    ("patterns-not-a-list", "patterns: nope\n"),
    ("item-refused-by-the-model", "patterns:\n  - name: ''\n    kind: command\n    pattern: x\n    what: y\n"),
    (
        "name-listed-twice",
        "patterns:\n"
        "  - {name: dup, kind: command, pattern: a, what: one}\n"
        "  - {name: dup, kind: network, pattern: b, what: two}\n",
    ),
]


class TestSafetyScanPatterns:
    def test_the_location_is_the_packaged_catalogue_and_exists(self) -> None:
        location = SafetyScan(patterns=[]).catalogue()
        assert location.name == "scan-patterns.yaml"
        assert location.parent == Path(scans_package.__file__).parent
        assert location.is_file()

    def test_the_packaged_catalogue_holds_the_pinned_patterns_in_order(self) -> None:
        patterns = SafetyScan(patterns=[]).read_patterns()
        assert [(p.name, p.kind.value, p.pattern, p.what) for p in patterns] == PINNED

    def test_there_are_seventeen_patterns(self) -> None:
        assert len(SafetyScan(patterns=[]).read_patterns()) == 17

    def test_every_name_is_unique(self) -> None:
        names = [pattern.name for pattern in SafetyScan(patterns=[]).read_patterns()]
        assert len(names) == len(set(names))

    @pytest.mark.parametrize("kind", ["command", "network", "secret"])
    def test_each_kind_has_at_least_one_pattern(self, kind: str) -> None:
        assert any(pattern.kind.value == kind for pattern in SafetyScan(patterns=[]).read_patterns())

    def test_a_file_given_by_path_is_read(self, tmp_path: Path) -> None:
        path = tmp_path / "mine.yaml"
        path.write_text(
            "patterns:\n  - name: mine\n    kind: network\n    pattern: 'ftp'\n    what: Uses ftp\n",
            encoding="utf-8",
        )
        patterns = SafetyScan(patterns=[]).read_patterns(path)
        assert [(p.name, p.kind.value, p.pattern, p.what) for p in patterns] == [("mine", "network", "ftp", "Uses ftp")]

    def test_a_missing_file_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEScanPatternFileUnreadable):
            SafetyScan(patterns=[]).read_patterns(tmp_path / "absent.yaml")

    def test_a_folder_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEScanPatternFileUnreadable):
            SafetyScan(patterns=[]).read_patterns(tmp_path)

    @pytest.mark.parametrize(("label", "text"), UNPARSABLE, ids=[label for label, _ in UNPARSABLE])
    def test_a_file_that_is_not_a_catalogue_is_unparsable(self, tmp_path: Path, label: str, text: str) -> None:
        path = tmp_path / f"{label}.yaml"
        path.write_text(text, encoding="utf-8")
        with pytest.raises(SEScanPatternFileUnparsable):
            SafetyScan(patterns=[]).read_patterns(path)

    def test_a_refused_item_names_the_path_in_the_message(self, tmp_path: Path) -> None:
        path = tmp_path / "refused.yaml"
        path.write_text(UNPARSABLE[4][1], encoding="utf-8")
        with pytest.raises(SEScanPatternFileUnparsable) as caught:
            SafetyScan(patterns=[]).read_patterns(path)
        assert str(path) in caught.value.message
