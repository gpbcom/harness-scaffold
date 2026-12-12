from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar

# Third-party imports
import pytest

# First-party imports
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.config.harness_config.exceptions import SEHarnessConfigCredential
from hscaffold.models.config.harness_section import HarnessSection
from hscaffold.modules.setup.credential_scans.credential_scan import CredentialScan
from hscaffold.modules.setup.replays.exceptions import SESetupReplayCredentialError


class TestHarnessFileTokens:
    BODY: ClassVar[str] = (
        "languages:\n"
        "- python\n"
        "git:\n"
        "  host: github\n"
        "  main-branch: main\n"
        "  development-branch: develop\n"
        "project-management:\n"
        "  tool: jira\n"
        "  site: https://acme.atlassian.net\n"
        "  project: PRJ\n"
        "ai-tools:\n"
        "- id: claude-code\n"
        "  scope: project\n"
        "modules:\n"
        "  tickets: true\n"
        "  specs: true\n"
        "  board: true\n"
        "  rules: true\n"
        "  qa: false\n"
    )

    @staticmethod
    def a_token(prefix: str) -> str:
        return prefix + "".join(chr(ord("a") + index % 26) + str(index % 10) for index in range(20))

    def a_file(self, folder: Path, description: str = "Billing API", git_extra: str = "") -> Path:
        text = f"project:\n  name: acme-api\n  description: {description}\n" + self.BODY
        text = text.replace("  host: github\n", "  host: github\n" + git_extra)
        path = folder / "harness.yaml"
        path.write_bytes(text.encode("utf-8"))
        return path

    def test_a_file_with_a_token_key_is_refused_naming_the_field_and_never_the_value(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        token = self.a_token("ghp_")
        path = self.a_file(tmp_path, git_extra=f"  token: {token}\n")
        with caplog.at_level(logging.DEBUG), pytest.raises(SEHarnessConfigCredential) as raised:
            HarnessConfigFile().load(path)
        assert "git.token" in raised.value.message
        assert token not in raised.value.message
        assert token not in str(raised.value)
        assert raised.value.exit_code == ExitCode.USAGE
        assert all(token not in record.getMessage() for record in caplog.records)

    @pytest.mark.parametrize("prefix", ["ghp_", "glpat-", "github_pat_"])
    def test_a_description_holding_a_known_token_loads_then_the_scan_refuses_it(
        self, tmp_path: Path, prefix: str
    ) -> None:
        token = self.a_token(prefix)
        config = HarnessConfigFile().load(self.a_file(tmp_path, description=token))
        with pytest.raises(SESetupReplayCredentialError) as raised:
            CredentialScan().scan_config(config)
        assert "project.description" in raised.value.message
        assert token not in raised.value.message

    @pytest.mark.parametrize("name", ["github", "HSCAFFOLD_GITHUB_TOKEN"])
    def test_a_credential_name_or_a_variable_name_is_accepted_by_the_load_and_the_scan(
        self, tmp_path: Path, name: str
    ) -> None:
        config = HarnessConfigFile().load(self.a_file(tmp_path, description=name))
        CredentialScan().scan_config(config)
        assert CredentialScan().find_credential(config) is None

    def test_a_key_ending_in_key_names_a_keyring_entry_and_a_token_key_does_not(self) -> None:
        assert HarnessSection.is_credential("github-key") is False
        assert HarnessSection.is_credential("token") is True
