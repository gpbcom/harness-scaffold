from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Callable, Coroutine, Dict, List, Optional, Sequence, Union

# Third-party imports
import pytest
from pydantic import BaseModel

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller

Call = Callable[
    [PlainGitAdapter, List[Path]],
    Coroutine[None, None, Optional[Union[BaseModel, Sequence[BaseModel], Sequence[str], bool]]],
]

RELEASE_CALLS: Dict[str, Call] = {
    "create_release": lambda adapter, assets: adapter.create_release("v1.0.0", "Notes", assets),
    "release_assets": lambda adapter, assets: adapter.release_assets("v1.0.0"),
    "secret_exists": lambda adapter, assets: adapter.secret_exists("PUBLISH_TOKEN"),
}


class TestPlainRelease:
    @pytest.fixture
    def adapter(self, tmp_path: Path) -> PlainGitAdapter:
        return PlainGitAdapter(
            GitConfig.model_validate({"host": "plain"}),
            GitCaller.PERSON,
            root=tmp_path / "missing",
            executable="no-such-git",
        )

    @pytest.fixture
    def assets(self, tmp_path: Path) -> List[Path]:
        paths = [tmp_path / "package.whl", tmp_path / "package.tar.gz"]
        for path in paths:
            path.write_text("built", encoding="utf-8")
        return paths

    @pytest.mark.parametrize("operation", sorted(RELEASE_CALLS))
    def test_each_release_call_gives_its_off_degradation(
        self, adapter: PlainGitAdapter, assets: List[Path], operation: str
    ) -> None:
        answer = asyncio.run(RELEASE_CALLS[operation](adapter, assets))
        assert isinstance(answer, Degradation)
        assert answer.off is True
        assert answer.operation == operation
        assert adapter.feature(operation) in answer.reason
        assert answer.instead == PlainGitAdapter.INSTEAD

    def test_creating_a_release_with_assets_attaches_nothing_and_warns_of_nothing(
        self, adapter: PlainGitAdapter, assets: List[Path], caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG):
            answer = asyncio.run(adapter.create_release("v1.0.0", "Notes", assets))
        assert isinstance(answer, Degradation)
        assert answer.operation == "create_release"
        assert not [record for record in caplog.records if record.levelno >= logging.WARNING]
        assert [path.read_text(encoding="utf-8") for path in assets] == ["built", "built"]
