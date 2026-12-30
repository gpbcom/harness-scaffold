from __future__ import annotations

import asyncio
import hashlib
import logging
import shlex
import sys
from pathlib import Path
from typing import Dict, List, Mapping, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.module.board.release.artefact.record.enums import ArtefactState, PublicationDecision
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.module.board.release.exception import (
    SEReleasePublicationFailed,
    SEReleasePublicationRefused,
    SEReleaseSecretMissing,
)
from hscaffold.module.board.release.publish.index.index import ArtefactIndex
from hscaffold.module.board.release.publish.run.run import ArtefactPublishRun
from tests.module.board.release.publish.run.stand_in_index import StandInIndex


class TestArtefactPublishRun:
    VERSION = "1.2.0"
    WHEEL = "demo-1.2.0.whl"
    SOURCE = "demo-1.2.0.tar.gz"
    CREDENTIAL_KEY = "stand-in-index-token"
    VARIABLE = "STAND_IN_INDEX_TOKEN"
    SECRET = "sentinel-value-7f3a9c"
    OTHER_SHA256 = "0" * 64
    SCRIPT = (
        "import os, pathlib, shutil, sys; "
        'print(os.environ["STAND_IN_INDEX_TOKEN"]); '
        'pathlib.Path(sys.argv[2]).open("a").write("run\\n"); '
        '[shutil.copy(path, sys.argv[1]) for path in pathlib.Path("dist").iterdir()]; '
        'sys.exit(int(os.environ.get("STAND_IN_EXIT", "0")))'
    )

    def _index_folder(self, root: Path) -> Path:
        return root / "index"

    def _runs(self, root: Path) -> int:
        log = root / "runs.log"
        return len(log.read_text(encoding="utf-8").splitlines()) if log.is_file() else 0

    def _config(self, root: Path, artefact: Optional[Dict[str, JsonValue]] = None) -> HarnessConfig:
        publish = shlex.join([sys.executable, "-c", self.SCRIPT, str(self._index_folder(root)), str(root / "runs.log")])
        if artefact is None:
            artefact = {
                "name": "core",
                "kind": "package",
                "pack": "generic",
                "publish-to": str(self._index_folder(root)),
                "credential-key": self.CREDENTIAL_KEY,
            }
        release: Dict[str, JsonValue] = {
            "build": {"command": "fake-build", "working-folder": "app"},
            "files": ["dist/*"],
            "publish": {"command": publish, "working-folder": "app"},
        }
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [{"id": "generic", "release": release}],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "release": {"artefacts": [artefact]},
            }
        )

    def _records(
        self, root: Path, *files: str, name: str = "core", publish_to: Optional[str] = None
    ) -> List[ReleaseArtefactRecord]:
        """Write each file where the publish command and the artefacts folder expect it, and record it."""
        self._index_folder(root).mkdir(exist_ok=True)
        records: List[ReleaseArtefactRecord] = []
        for file in files or (self.WHEEL,):
            content = f"content of {file}".encode()
            for folder in (root / "app" / "dist", root / "artefacts"):
                folder.mkdir(parents=True, exist_ok=True)
                (folder / file).write_bytes(content)
            records.append(
                ReleaseArtefactRecord(
                    name=name,
                    kind=ArtefactKind.PACKAGE,
                    file=file,
                    sha256=hashlib.sha256(content).hexdigest(),
                    publish_to=publish_to or str(self._index_folder(root)),
                )
            )
        return records

    def _run(
        self,
        root: Path,
        records: List[ReleaseArtefactRecord],
        index: Optional[ArtefactIndex] = None,
        environment: Optional[Mapping[str, str]] = None,
        config: Optional[HarnessConfig] = None,
    ) -> ArtefactPublishRun:
        return ArtefactPublishRun(
            root,
            config or self._config(root),
            self.VERSION,
            root / "artefacts",
            records,
            "core",
            index=index,
            environment={self.VARIABLE: self.SECRET} if environment is None else environment,
        )

    def test_a_first_publication_runs_the_publish_command_once(self, tmp_path: Path) -> None:
        publication = self._run(tmp_path, self._records(tmp_path))

        asyncio.run(publication.execute())

        assert publication.decision is PublicationDecision.PUBLISH
        assert self._runs(tmp_path) == 1
        assert (self._index_folder(tmp_path) / self.WHEEL).is_file()
        [published] = publication.published
        assert published.file == self.WHEEL
        assert published.state is ArtefactState.PUBLISHED
        assert published.address == str(self._index_folder(tmp_path))

    def test_an_artefact_with_no_record_is_refused_and_runs_nothing(self, tmp_path: Path) -> None:
        publication = self._run(tmp_path, self._records(tmp_path, name="other"), index=StandInIndex())

        with pytest.raises(SEReleasePublicationRefused, match="core"):
            asyncio.run(publication.execute())

        assert publication.decision is PublicationDecision.REFUSE
        assert publication.published == []
        assert self._runs(tmp_path) == 0

    def test_a_second_run_skips_the_file_and_runs_nothing(self, tmp_path: Path) -> None:
        records = self._records(tmp_path)
        asyncio.run(self._run(tmp_path, records).execute())
        second = self._run(tmp_path, records)

        asyncio.run(second.execute())

        assert second.decision is PublicationDecision.SKIP
        assert self._runs(tmp_path) == 1
        [published] = second.published
        assert published.state is ArtefactState.PUBLISHED
        assert published.address == str(self._index_folder(tmp_path))

    def test_a_skipped_artefact_needs_no_secret(self, tmp_path: Path) -> None:
        records = self._records(tmp_path)
        index = StandInIndex({self.WHEEL: records[0].sha256})
        publication = self._run(tmp_path, records, index=index, environment={})

        asyncio.run(publication.execute())

        assert publication.decision is PublicationDecision.SKIP
        assert self._runs(tmp_path) == 0

    def test_only_the_records_of_the_artefact_are_looked_up(self, tmp_path: Path) -> None:
        records = self._records(tmp_path, self.WHEEL) + self._records(tmp_path, "other-1.2.0.whl", name="other")
        index = StandInIndex()
        publication = self._run(tmp_path, records, index=index)

        asyncio.run(publication.execute())

        assert index.asked == [(self.WHEEL, self.VERSION)]
        assert [record.file for record in publication.published] == [self.WHEEL]

    def test_a_file_missing_from_the_index_publishes_the_artefact_once(self, tmp_path: Path) -> None:
        records = self._records(tmp_path, self.WHEEL, self.SOURCE)
        publication = self._run(tmp_path, records, index=StandInIndex({self.WHEEL: records[0].sha256}))

        asyncio.run(publication.execute())

        assert publication.decision is PublicationDecision.PUBLISH
        assert self._runs(tmp_path) == 1
        assert [record.state for record in publication.published] == [ArtefactState.PUBLISHED] * 2

    def test_another_checksum_on_the_index_is_refused_and_runs_nothing(self, tmp_path: Path) -> None:
        records = self._records(tmp_path, self.SOURCE, self.WHEEL)
        publication = self._run(tmp_path, records, index=StandInIndex({self.WHEEL: self.OTHER_SHA256}))

        with pytest.raises(SEReleasePublicationRefused) as raised:
            asyncio.run(publication.execute())

        assert self.WHEEL in str(raised.value)
        assert publication.decision is PublicationDecision.REFUSE
        assert self._runs(tmp_path) == 0
        assert [record.state for record in publication.published] == [ArtefactState.FAILED] * 2

    @pytest.mark.parametrize("environment", [{}, {"STAND_IN_INDEX_TOKEN": ""}])
    def test_a_missing_secret_names_the_credential_key_and_runs_nothing(
        self, tmp_path: Path, environment: Dict[str, str]
    ) -> None:
        publication = self._run(tmp_path, self._records(tmp_path), environment=environment)

        with pytest.raises(SEReleaseSecretMissing) as raised:
            asyncio.run(publication.execute())

        assert self.CREDENTIAL_KEY in str(raised.value)
        assert self._runs(tmp_path) == 0
        assert [record.state for record in publication.published] == [ArtefactState.FAILED]

    def test_a_failing_publish_command_fails_the_publication(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        environment = {self.VARIABLE: self.SECRET, "STAND_IN_EXIT": "3"}
        publication = self._run(tmp_path, self._records(tmp_path), environment=environment)

        with caplog.at_level(logging.DEBUG), pytest.raises(SEReleasePublicationFailed) as raised:
            asyncio.run(publication.execute())

        assert self._runs(tmp_path) == 1
        assert [record.state for record in publication.published] == [ArtefactState.FAILED]
        assert self.SECRET not in str(raised.value)
        assert self.SECRET not in caplog.text

    def test_the_secret_value_is_never_logged_printed_or_recorded(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, capsys: pytest.CaptureFixture[str]
    ) -> None:
        publication = self._run(tmp_path, self._records(tmp_path))

        with caplog.at_level(logging.DEBUG):
            asyncio.run(publication.execute())

        assert self._runs(tmp_path) == 1
        assert self.SECRET not in caplog.text
        printed = capsys.readouterr()
        assert self.SECRET not in printed.out + printed.err
        assert self.SECRET not in "".join(record.model_dump_json() for record in publication.published)

    def test_the_secret_is_read_from_the_process_environment_by_default(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv(self.VARIABLE, self.SECRET)
        records = self._records(tmp_path)
        publication = ArtefactPublishRun(
            tmp_path, self._config(tmp_path), self.VERSION, tmp_path / "artefacts", records, "core"
        )

        asyncio.run(publication.execute())

        assert publication.decision is PublicationDecision.PUBLISH
        assert self._runs(tmp_path) == 1

    @pytest.mark.parametrize(
        "artefact",
        [
            {"name": "core", "kind": "package", "pack": "generic"},
            {
                "name": "core",
                "kind": "binary",
                "command": "fake-build",
                "outputs": ["bin/tool"],
                "publish-to": "index",
                "credential-key": "stand-in-index-token",
            },
        ],
        ids=["no-publish-to", "no-publish-step"],
    )
    def test_an_artefact_with_nothing_to_publish_has_no_decision(
        self, tmp_path: Path, artefact: Dict[str, JsonValue]
    ) -> None:
        publication = self._run(
            tmp_path, self._records(tmp_path), environment={}, config=self._config(tmp_path, artefact)
        )

        asyncio.run(publication.execute())

        assert publication.decision is None
        assert publication.published == []
        assert self._runs(tmp_path) == 0
