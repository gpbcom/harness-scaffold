from __future__ import annotations

# Standard library imports
import tomllib
from pathlib import Path
from typing import Dict

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.bitbucket import BitbucketAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.enums import RegistryKind


class TestBitbucketRegistration:
    def test_the_installed_registry_loads_the_bitbucket_adapter(self) -> None:
        registry = Registry(contracts=[GitHostAdapter.CONTRACT])

        assert registry.get(RegistryKind.GIT_HOST, "bitbucket") is BitbucketAdapter

    def test_the_lookup_gives_the_bitbucket_adapter_for_the_bitbucket_host(self) -> None:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["fake"],
            "git": {"host": "bitbucket"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }

        assert AdapterLookup().git_host_class(HarnessConfig.model_validate(data)) is BitbucketAdapter

    def test_pyproject_declares_the_adapter_in_the_git_hosts_group(self) -> None:
        path = Path(__file__).resolve().parents[5] / "pyproject.toml"
        declared = tomllib.loads(path.read_text(encoding="utf-8"))["project"]["entry-points"]["hscaffold.git_hosts"]

        assert declared["bitbucket"] == "hscaffold.extension.adapter.git.bitbucket.bitbucket:BitbucketAdapter"
