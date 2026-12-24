from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.adoption.report.backup.backup import ReportBackup
from hscaffold.model.module.adoption.report.backup.exception import (
    SEInvalidReportBackupException,
    SEReportBackupInvalidBackup,
    SEReportBackupInvalidOriginal,
    SEReportBackupInvalidSha256,
)

DIGEST = "0123456789abcdef" * 4


class TestReportBackup:
    def valid(self) -> Dict[str, JsonValue]:
        return {"original": "CLAUDE.md", "backup": ".hscaffold/adoption/backups/CLAUDE.md", "sha256": DIGEST}

    def test_defaults(self) -> None:
        backup = ReportBackup.model_validate(self.valid())

        assert backup.original == "CLAUDE.md"
        assert backup.backup == ".hscaffold/adoption/backups/CLAUDE.md"
        assert backup.sha256 == DIGEST
        assert ReportBackup.SHA256_PATTERN == r"^[0-9a-f]{64}$"

    def test_full_valid_construction(self) -> None:
        backup = ReportBackup.model_validate(
            {
                "original": "  docs/AGENTS.md  ",
                "backup": " .hscaffold/adoption/backups/run..1/docs/AGENTS.md ",
                "sha256": f" {DIGEST} ",
            }
        )

        assert backup.original == "docs/AGENTS.md"
        assert backup.backup == ".hscaffold/adoption/backups/run..1/docs/AGENTS.md"
        assert backup.sha256 == DIGEST

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("original", SEReportBackupInvalidOriginal),
            ("backup", SEReportBackupInvalidBackup),
            ("sha256", SEReportBackupInvalidSha256),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = None

        with pytest.raises(exception):
            ReportBackup.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("original", "", SEReportBackupInvalidOriginal),
            ("original", "   ", SEReportBackupInvalidOriginal),
            ("original", 5, SEReportBackupInvalidOriginal),
            ("original", True, SEReportBackupInvalidOriginal),
            ("original", "docs\\AGENTS.md", SEReportBackupInvalidOriginal),
            ("original", "/etc/AGENTS.md", SEReportBackupInvalidOriginal),
            ("original", "../AGENTS.md", SEReportBackupInvalidOriginal),
            ("original", "docs/../AGENTS.md", SEReportBackupInvalidOriginal),
            ("backup", "", SEReportBackupInvalidBackup),
            ("backup", 5, SEReportBackupInvalidBackup),
            ("backup", "backups\\AGENTS.md", SEReportBackupInvalidBackup),
            ("backup", "/tmp/AGENTS.md", SEReportBackupInvalidBackup),
            ("backup", "backups/..", SEReportBackupInvalidBackup),
            ("sha256", "", SEReportBackupInvalidSha256),
            ("sha256", 5, SEReportBackupInvalidSha256),
            ("sha256", DIGEST[:-1], SEReportBackupInvalidSha256),
            ("sha256", DIGEST + "0", SEReportBackupInvalidSha256),
            ("sha256", DIGEST.upper(), SEReportBackupInvalidSha256),
            ("sha256", "g" * 64, SEReportBackupInvalidSha256),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = value

        with pytest.raises(exception) as caught:
            ReportBackup.model_validate(data)

        assert isinstance(caught.value, SEInvalidReportBackupException)

    @pytest.mark.parametrize("key", ["original", "backup", "sha256"])
    def test_a_missing_required_key_is_a_validation_error_naming_it(self, key: str) -> None:
        data = self.valid()
        del data[key]

        with pytest.raises(ValidationError, match=key):
            ReportBackup.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            ReportBackup.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        backup = ReportBackup.model_validate(self.valid())

        with pytest.raises(ValidationError):
            backup.original = "other.md"

    def test_round_trip(self) -> None:
        backup = ReportBackup.model_validate(self.valid())

        written = backup.model_dump(by_alias=True)

        assert written == self.valid()
        assert ReportBackup.model_validate(written) == backup
        assert ReportBackup.model_validate_json(backup.model_dump_json(by_alias=True)) == backup
