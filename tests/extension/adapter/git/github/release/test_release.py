from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, Iterator, List

# Third-party imports
import keyring.backends.null
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.github.client.client import GitHubClient
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.extension.adapter.git.github.release.release import GitHubRelease
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from tests.extension.adapter.git.github.release.stand_in_api import GitHubStandInApi

TOKEN = "ghp_recorded0000000000000000000000000000"


class TestGitHubRelease:
    @pytest.fixture
    def api(self) -> Iterator[GitHubStandInApi]:
        server = GitHubStandInApi()
        server.listen()
        yield server
        server.close()

    @pytest.fixture
    def config(self, api: GitHubStandInApi) -> GitConfig:
        return GitConfig.model_validate({"host": "github", "site": api.site, "repository": "octo/demo"})

    @pytest.fixture
    def store(self) -> CredentialStore:
        return CredentialStore(environment={"HSCAFFOLD_GITHUB_TOKEN": TOKEN}, backend=keyring.backends.null.Keyring())

    @pytest.fixture
    def release(self, config: GitConfig, store: CredentialStore) -> GitHubRelease:
        client = GitHubClient(config, store)
        return GitHubRelease(client, client.repository_path("create_release"))

    @pytest.fixture
    def adapter(self, config: GitConfig, store: CredentialStore) -> Callable[[GitCaller], GitHubAdapter]:
        return lambda caller: GitHubAdapter(config, caller, store)

    @pytest.fixture
    def files(self, tmp_path: Path) -> List[Path]:
        paths = [tmp_path / name for name in ("zeta.tar.gz", "my app+1.whl", "alpha.zip")]
        for path in paths:
            path.write_bytes(b"\x00\x01 " + path.name.encode("utf-8"))
        return paths

    def test_a_missing_release_is_created_with_its_tag_and_notes(
        self, release: GitHubRelease, api: GitHubStandInApi
    ) -> None:
        asyncio.run(release.create("v1.0.0", "The notes."))

        created = api.releases["v1.0.0"]
        assert (created["tag_name"], created["name"], created["body"]) == ("v1.0.0", "v1.0.0", "The notes.")

    def test_an_existing_release_is_kept_and_never_replaced(
        self, release: GitHubRelease, api: GitHubStandInApi
    ) -> None:
        api.add_release("v1.0.0", "The first notes.", {"kept.zip": b"kept"})

        asyncio.run(release.create("v1.0.0", "Other notes."))

        assert api.posted() == []
        assert api.releases["v1.0.0"]["body"] == "The first notes."
        assert api.assets["v1.0.0"] == {"kept.zip": b"kept"}

    def test_the_names_of_the_assets_are_sorted(self, release: GitHubRelease, api: GitHubStandInApi) -> None:
        api.add_release("v1.0.0", "Notes.", {"zeta": b"z", "alpha": b"a", "mid": b"m"})

        assert asyncio.run(release.names("v1.0.0")) == ["alpha", "mid", "zeta"]

    def test_a_missing_release_has_no_asset_names(self, release: GitHubRelease) -> None:
        assert asyncio.run(release.names("v9.9.9")) == []

    def test_every_file_is_uploaded_with_its_bytes_in_the_order_given(
        self, release: GitHubRelease, api: GitHubStandInApi, files: List[Path]
    ) -> None:
        api.add_release("v1.0.0", "Notes.")

        assert asyncio.run(release.attach("v1.0.0", files)) is None

        assert api.uploads == [path.name for path in files]
        assert api.content_types == [GitHubRelease.UPLOAD_CONTENT_TYPE] * len(files)
        assert api.assets["v1.0.0"] == {path.name: path.read_bytes() for path in files}

    def test_the_upload_content_type_is_a_byte_stream(self) -> None:
        assert GitHubRelease.UPLOAD_CONTENT_TYPE == "application/octet-stream"

    def test_a_run_again_uploads_only_the_missing_files(
        self, release: GitHubRelease, api: GitHubStandInApi, files: List[Path]
    ) -> None:
        api.add_release("v1.0.0", "Notes.", {files[1].name: b"already there"})

        assert asyncio.run(release.attach("v1.0.0", files)) is None
        assert asyncio.run(release.attach("v1.0.0", files)) is None

        assert api.uploads == [files[0].name, files[2].name]
        assert api.assets["v1.0.0"][files[1].name] == b"already there"

    def test_a_refused_upload_lets_the_next_files_be_tried_and_is_named(
        self, release: GitHubRelease, api: GitHubStandInApi, files: List[Path]
    ) -> None:
        api.add_release("v1.0.0", "Notes.")
        api.refused.add(files[0].name)

        outcome = asyncio.run(release.attach("v1.0.0", files))

        assert api.uploads == [path.name for path in files]
        assert sorted(api.assets["v1.0.0"]) == sorted(path.name for path in files[1:])
        assert outcome == Degradation(
            operation="create_release",
            reason=f"GitHub refused the file {files[0].name} of the release v1.0.0.",
            instead=f"Attach {files[0].name} to the release v1.0.0 by hand.",
        )

    def test_every_refused_file_is_named_once_all_were_tried(
        self, release: GitHubRelease, api: GitHubStandInApi, files: List[Path]
    ) -> None:
        api.add_release("v1.0.0", "Notes.")
        api.refused.update({files[0].name, files[2].name})

        outcome = asyncio.run(release.attach("v1.0.0", files))

        assert outcome is not None
        for text in (outcome.reason, outcome.instead):
            assert files[0].name in text
            assert files[2].name in text
            assert files[1].name not in text

    @pytest.mark.parametrize(("name", "expected"), [("PYPI_TOKEN", True), ("NPM_TOKEN", False)])
    def test_a_secret_exists_only_when_the_host_finds_it(
        self, release: GitHubRelease, api: GitHubStandInApi, name: str, expected: bool
    ) -> None:
        api.secrets.add("PYPI_TOKEN")

        assert asyncio.run(release.secret_exists(name)) is expected

    def test_the_adapter_creates_the_release_and_attaches_the_files_for_a_person(
        self, adapter: Callable[[GitCaller], GitHubAdapter], api: GitHubStandInApi, files: List[Path]
    ) -> None:
        assert asyncio.run(adapter(GitCaller.PERSON).create_release("v1.0.0", "The notes.", files)) is None

        assert api.releases["v1.0.0"]["body"] == "The notes."
        assert api.assets["v1.0.0"] == {path.name: path.read_bytes() for path in files}

    def test_the_adapter_refuses_an_agent_and_calls_nothing(
        self, adapter: Callable[[GitCaller], GitHubAdapter], api: GitHubStandInApi, files: List[Path]
    ) -> None:
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(adapter(GitCaller.AGENT).create_release("v1.0.0", "The notes.", files))

        assert api.requests == []

    def test_the_adapter_lists_the_assets_of_a_release(
        self, adapter: Callable[[GitCaller], GitHubAdapter], api: GitHubStandInApi
    ) -> None:
        api.add_release("v1.0.0", "Notes.", {"b.zip": b"b", "a.zip": b"a"})

        assert asyncio.run(adapter(GitCaller.AGENT).release_assets("v1.0.0")) == ["a.zip", "b.zip"]

    @pytest.mark.parametrize(("name", "expected"), [("PYPI_TOKEN", True), ("NPM_TOKEN", False)])
    def test_the_adapter_says_whether_a_secret_exists(
        self, adapter: Callable[[GitCaller], GitHubAdapter], api: GitHubStandInApi, name: str, expected: bool
    ) -> None:
        api.secrets.add("PYPI_TOKEN")

        assert asyncio.run(adapter(GitCaller.AGENT).secret_exists(name)) is expected
