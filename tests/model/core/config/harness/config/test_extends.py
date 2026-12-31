from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.company.reference.exception import SEInvalidCompanyReferenceException
from hscaffold.model.core.config.company.reference.reference import CompanyReference
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigInvalidExtends


class TestExtends:
    REFERENCE: ClassVar[str] = "git@host:acme/company.git@v1.2.0"

    def minimal(self) -> Dict[str, JsonValue]:
        return {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }

    @pytest.mark.parametrize("data", [{}, {"extends": None}])
    def test_a_config_without_extends_dumps_as_before(self, data: Dict[str, JsonValue]) -> None:
        config = HarnessConfig.model_validate({**self.minimal(), **data})

        assert config.extends is None
        assert config.company is None
        assert list(config.model_dump(mode="json")) == [
            "project",
            "languages",
            "git",
            "project-management",
            "ai-tools",
            "modules",
            "rules",
            "specs",
            "telemetry",
            "orchestrator",
            "gui",
            "team",
            "board",
            "release",
            "qa",
            "tickets",
            "packs",
        ]

    def test_a_valid_extends_is_kept_and_gives_the_company_reference(self) -> None:
        config = HarnessConfig.model_validate({**self.minimal(), "extends": self.REFERENCE})

        assert config.extends == self.REFERENCE
        assert config.company == CompanyReference.model_validate(self.REFERENCE)

    def test_a_config_with_extends_survives_a_round_trip(self) -> None:
        config = HarnessConfig.model_validate({**self.minimal(), "extends": self.REFERENCE})

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json", exclude_none=True), sort_keys=False))

        assert dumped["extends"] == self.REFERENCE
        assert HarnessConfig.model_validate(dumped) == config

    @pytest.mark.parametrize(
        "value",
        [
            "/srv/company@latest",
            "/srv/company@^1.2.0",
            "/srv/company@>=1.0.0",
            "/srv/company@1.x",
            "/srv/company",
            "",
        ],
    )
    def test_an_extends_that_is_not_an_exact_version_is_refused(self, value: str) -> None:
        with pytest.raises(SEHarnessConfigInvalidExtends) as caught:
            HarnessConfig.model_validate({**self.minimal(), "extends": value})

        assert caught.value.cause == f"Invalid extends: {value!r}."
        assert caught.value.action == "Must be <git-url>@<exact version>, never a range or latest."
        assert isinstance(caught.value.__cause__, SEInvalidCompanyReferenceException)
