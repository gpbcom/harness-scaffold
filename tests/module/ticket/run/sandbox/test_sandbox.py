from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.sandbox.sandbox import SandboxPolicy
from hscaffold.module.ticket.run.sandbox.exception import SESandboxCatalogUnreadable, SESandboxConfigUnreadable
from hscaffold.module.ticket.run.sandbox.sandbox import SandboxPolicyReader


class TestSandboxPolicyReader:
    def _project(
        self,
        root: Path,
        git: Optional[Dict[str, JsonValue]] = None,
        orchestrator: Optional[Dict[str, JsonValue]] = None,
        languages: Optional[List[str]] = None,
    ) -> Path:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"] if languages is None else list(languages),
            "git": git if git is not None else {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True},
        }
        if orchestrator is not None:
            data["orchestrator"] = orchestrator
        HarnessConfigFile().write(HarnessConfig.model_validate(data), root / "harness.yaml")
        return root

    def test_a_github_project_with_the_python_pack_reaches_only_its_git_host_and_package_indexes(
        self, tmp_path: Path
    ) -> None:
        policy = SandboxPolicyReader(self._project(tmp_path)).read()

        assert policy.hosts == ["api.github.com", "files.pythonhosted.org", "github.com", "pypi.org"]

    def test_a_git_site_adds_its_host_name(self, tmp_path: Path) -> None:
        git: Dict[str, JsonValue] = {"host": "github", "site": "https://git.example.com:8443/code"}

        policy = SandboxPolicyReader(self._project(tmp_path, git=git)).read()

        assert policy.hosts == [
            "api.github.com",
            "files.pythonhosted.org",
            "git.example.com",
            "github.com",
            "pypi.org",
        ]

    def test_a_plain_git_host_adds_nothing(self, tmp_path: Path) -> None:
        policy = SandboxPolicyReader(self._project(tmp_path, git={"host": "plain"})).read()

        assert policy.hosts == ["files.pythonhosted.org", "pypi.org"]

    @pytest.mark.parametrize(
        ("orchestrator", "required"),
        [({"sandbox": "required"}, True), ({}, False), (None, False)],
        ids=["required", "section-without-key", "no-section"],
    )
    def test_the_sandbox_is_required_only_when_the_project_says_so(
        self, tmp_path: Path, orchestrator: Optional[Dict[str, JsonValue]], required: bool
    ) -> None:
        policy = SandboxPolicyReader(self._project(tmp_path, orchestrator=orchestrator)).read()

        assert policy.required is required

    def test_a_project_without_harness_yaml_gives_the_default_policy(self, tmp_path: Path) -> None:
        assert SandboxPolicyReader(tmp_path).read() == SandboxPolicy()

    @pytest.mark.parametrize(
        "text",
        ["project: [unclosed\n", "project:\n  name: demo\ngit:\n  host: no-such-host\n"],
        ids=["not-yaml", "refused-by-the-model"],
    )
    def test_an_invalid_harness_yaml_is_refused(self, tmp_path: Path, text: str) -> None:
        (tmp_path / "harness.yaml").write_text(text, encoding="utf-8")

        with pytest.raises(SESandboxConfigUnreadable):
            SandboxPolicyReader(tmp_path).read()

    def test_an_app_yaml_without_the_sandbox_section_is_refused(self, tmp_path: Path) -> None:
        app = tmp_path / "app.yaml"
        app.write_text("other: {}\n", encoding="utf-8")

        with pytest.raises(SESandboxCatalogUnreadable):
            SandboxPolicyReader(tmp_path, app=AppConfigFile(app)).catalog()

    def test_apply_gives_the_same_request_with_the_policy(self, tmp_path: Path) -> None:
        reader = SandboxPolicyReader(self._project(tmp_path, orchestrator={"sandbox": "required"}))
        request = AgentRequest(task_id="K01", tier=AgentTier.MID, prompt="Do it.", worktree="work", timeout_s=60)

        applied = reader.apply(request)

        assert applied == request.model_copy(update={"sandbox": reader.read()})
        assert applied.sandbox == reader.read()
