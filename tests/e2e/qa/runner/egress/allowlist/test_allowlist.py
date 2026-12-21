from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.qa.runner.egress.allowlist.allowlist import EgressAllowlist
from hscaffold.module.qa.runner.exception import SEQaRunnerAllowlistUnreadable


class TestEgressAllowlist:
    def _file(self, tmp_path: Path, text: str) -> Path:
        path = tmp_path / "allowlist.txt"
        path.write_text(text, encoding="utf-8")
        return path

    def test_comments_blank_lines_case_and_duplicates_are_parsed(self, tmp_path: Path) -> None:
        path = self._file(tmp_path, "# a comment\n\nExample.ORG\napi.example.org:8443  # trailing\nexample.org\n")
        assert EgressAllowlist(path).hosts() == ["example.org", "api.example.org:8443"]

    def test_extra_entries_come_after_the_files(self, tmp_path: Path) -> None:
        path = self._file(tmp_path, "one.example\ntwo.example\n")
        allowlist = EgressAllowlist(path, extra=("Three.example", "one.example"))
        assert allowlist.hosts() == ["one.example", "two.example", "three.example"]

    def test_a_bare_host_allows_any_port(self, tmp_path: Path) -> None:
        allowlist = EgressAllowlist(self._file(tmp_path, "example.org\n"))
        assert allowlist.allows("EXAMPLE.org", 443)
        assert allowlist.allows("example.org", 8080)

    def test_a_host_with_a_port_allows_only_that_port(self, tmp_path: Path) -> None:
        allowlist = EgressAllowlist(self._file(tmp_path, "example.org:8443\n"))
        assert allowlist.allows("example.org", 8443)
        assert not allowlist.allows("example.org", 443)

    def test_an_unlisted_host_is_not_allowed(self, tmp_path: Path) -> None:
        allowlist = EgressAllowlist(self._file(tmp_path, "example.org\n"))
        assert not allowlist.allows("other.org", 443)

    @pytest.mark.parametrize("entry", ["http://x", "a b", "x/y", "x:0", "x:70000"])
    def test_an_invalid_entry_is_refused(self, tmp_path: Path, entry: str) -> None:
        allowlist = EgressAllowlist(self._file(tmp_path, entry + "\n"))
        with pytest.raises(SEQaRunnerAllowlistUnreadable):
            allowlist.hosts()

    def test_an_invalid_entry_is_refused_by_allows(self, tmp_path: Path) -> None:
        allowlist = EgressAllowlist(self._file(tmp_path, "x:0\n"))
        with pytest.raises(SEQaRunnerAllowlistUnreadable):
            allowlist.allows("x", 1)

    def test_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEQaRunnerAllowlistUnreadable):
            EgressAllowlist(tmp_path / "missing.txt").hosts()

    def test_the_shipped_default_file_reads_without_error(self) -> None:
        assert isinstance(EgressAllowlist().hosts(), list)
