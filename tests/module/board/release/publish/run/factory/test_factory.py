from __future__ import annotations

import asyncio
from pathlib import Path

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.module.board.release.artefact.record.enums import PublicationDecision
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.module.board.release.publish.run.factory.factory import ArtefactPublishRunFactory
from hscaffold.module.board.release.publish.run.run import ArtefactPublishRun
from tests.module.board.release.publish.run.stand_in_index import StandInIndex


class TestArtefactPublishRunFactory:
    FILE = "demo-1.2.0.whl"
    SHA256 = "a" * 64

    def _factory(self, root: Path, index: StandInIndex) -> ArtefactPublishRunFactory:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [
                    {
                        "id": "generic",
                        "release": {
                            "build": {"command": "fake-build"},
                            "files": ["dist/*"],
                            "publish": {"command": "fake-publish"},
                        },
                    }
                ],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "release": {"artefacts": [{"name": "core", "kind": "package", "pack": "generic", "publish-to": "ix"}]},
            }
        )
        record = ReleaseArtefactRecord(
            name="core", kind=ArtefactKind.PACKAGE, file=self.FILE, sha256=self.SHA256, publish_to="ix"
        )
        return ArtefactPublishRunFactory(
            root, config, "1.2.0", root / "artefacts", [record], "core", index=index, environment={}
        )

    def test_create_returns_a_new_run_each_time(self, tmp_path: Path) -> None:
        factory = self._factory(tmp_path, StandInIndex())

        first = factory.create()
        second = factory.create()

        assert isinstance(first, ArtefactPublishRun)
        assert isinstance(second, ArtefactPublishRun)
        assert first is not second

    def test_the_created_run_publishes_the_artefact_the_factory_was_given(self, tmp_path: Path) -> None:
        index = StandInIndex({self.FILE: self.SHA256})
        publication = self._factory(tmp_path, index).create()

        asyncio.run(publication.execute())

        assert publication.decision is PublicationDecision.SKIP
        assert index.asked == [(self.FILE, "1.2.0")]
