from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import ClassVar, Iterator, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.gitlab.client.client import GitLabApi
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.extension.adapter.git.gitlab.release.release import GitLabRelease
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.model.extension.adapter.git.gitlab.registry.registry import GitLabPackageRegistry
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring
from tests.extension.adapter.git.gitlab.release.stand_in_api import StandInGitLabApi


class TestGitLabRelease:
    TOKEN: ClassVar[str] = "glpat-stand-in-token"
    TAG: ClassVar[str] = "v1.2.0"
    PROJECT: ClassVar[str] = "/api/v4/projects/hscaffold%2Fdemo"

    @pytest.fixture
    def server(self) -> Iterator[StandInGitLabApi]:
        stand_in = StandInGitLabApi()
        stand_in.listen()
        yield stand_in
        stand_in.close()

    @pytest.fixture
    def release(self, server: StandInGitLabApi) -> GitLabRelease:
        store = CredentialStore(environment={"HSCAFFOLD_GITLAB_TOKEN": self.TOKEN}, backend=StandInKeyring())
        return GitLabRelease(GitLabApi(server.url, "hscaffold/demo", store))

    @pytest.fixture
    def assets(self, tmp_path: Path) -> List[Path]:
        files = [tmp_path / "tool.whl", tmp_path / "checksums.txt"]
        for index, file in enumerate(files):
            file.write_bytes(f"content {index}".encode() + b"\x00\xff")
        return files

    def _adapter(self, server: StandInGitLabApi, caller: GitCaller, monkeypatch: pytest.MonkeyPatch) -> GitLabAdapter:
        monkeypatch.setenv("HSCAFFOLD_GITLAB_TOKEN", self.TOKEN)
        config = GitConfig.model_validate({"host": "gitlab", "site": server.url, "repository": "hscaffold/demo"})
        return GitLabAdapter(config, caller)

    def test_the_package_and_the_content_type_are_named(
        self, server: StandInGitLabApi, release: GitLabRelease, assets: List[Path]
    ) -> None:
        server.add_release(self.TAG, "The notes.")

        asyncio.run(release.attach(self.TAG, assets[:1]))

        section = GitLabPackageRegistry.model_validate(AppConfigFile().section(GitLabPackageRegistry.SECTION))
        assert f"/{section.package}/1.2.0/" in server.links[self.TAG][0]["url"]
        assert GitLabRelease.UPLOAD_CONTENT_TYPE == "application/octet-stream"

    def test_a_missing_release_is_created_with_its_notes(
        self, server: StandInGitLabApi, release: GitLabRelease
    ) -> None:
        asyncio.run(release.create(self.TAG, "The notes."))

        assert server.releases == {self.TAG: "The notes."}

    def test_an_existing_release_is_kept_unchanged(self, server: StandInGitLabApi, release: GitLabRelease) -> None:
        server.add_release(self.TAG, "The first notes.", ["tool.whl"])

        asyncio.run(release.create(self.TAG, "Other notes."))

        assert server.releases == {self.TAG: "The first notes."}
        assert server.sent("POST") == []
        assert server.sent("PUT") == []

    @pytest.mark.parametrize(("tag", "version"), [("v1.2.0", "1.2.0"), ("2.0.0", "2.0.0")])
    def test_each_file_is_uploaded_to_the_package_registry_and_linked(
        self, server: StandInGitLabApi, release: GitLabRelease, assets: List[Path], tag: str, version: str
    ) -> None:
        server.add_release(tag, "The notes.")

        degradation = asyncio.run(release.attach(tag, assets))

        assert degradation is None
        assert server.packages == {f"release/{version}/{file.name}": file.read_bytes() for file in assets}
        base = f"{server.url}{self.PROJECT}/packages/generic/release/{version}"
        assert server.links[tag] == [
            {"name": file.name, "url": f"{base}/{file.name}", "link_type": "package"} for file in assets
        ]

    def test_an_upload_carries_the_token_and_the_binary_content_type(
        self, server: StandInGitLabApi, release: GitLabRelease, assets: List[Path]
    ) -> None:
        server.add_release(self.TAG, "The notes.")

        asyncio.run(release.attach(self.TAG, assets[:1]))

        uploads = [request for request in server.requests if request[0] == "PUT"]
        assert [(token, kind) for _, _, token, kind, _ in uploads] == [(self.TOKEN, "application/octet-stream")]

    def test_a_run_again_uploads_and_links_only_the_files_not_linked_yet(
        self, server: StandInGitLabApi, release: GitLabRelease, assets: List[Path]
    ) -> None:
        server.add_release(self.TAG, "The notes.", [assets[0].name])

        degradation = asyncio.run(release.attach(self.TAG, assets))

        assert degradation is None
        assert server.sent("PUT") == [f"{self.PROJECT}/packages/generic/release/1.2.0/{assets[1].name}"]
        assert [link["name"] for link in server.links[self.TAG]] == [file.name for file in assets]
        assert len(server.sent("POST")) == 1

    def test_nothing_is_sent_again_when_every_file_is_linked(
        self, server: StandInGitLabApi, release: GitLabRelease, assets: List[Path]
    ) -> None:
        server.add_release(self.TAG, "The notes.", [file.name for file in assets])

        assert asyncio.run(release.attach(self.TAG, assets)) is None

        assert server.sent("PUT") == []
        assert server.sent("POST") == []

    @pytest.mark.parametrize("refused", ["refused_uploads", "refused_links"])
    def test_a_refusal_names_the_file_and_lets_the_others_be_tried(
        self, server: StandInGitLabApi, release: GitLabRelease, assets: List[Path], refused: str
    ) -> None:
        server.add_release(self.TAG, "The notes.")
        getattr(server, refused).add(assets[0].name)

        degradation = asyncio.run(release.attach(self.TAG, assets))

        assert degradation is not None
        assert degradation.operation == "create_release"
        assert degradation.reason == f"GitLab refused the file {assets[0].name} of the release {self.TAG}."
        assert degradation.instead == f"Attach {assets[0].name} to the release {self.TAG} by hand."
        assert [link["name"] for link in server.links[self.TAG]] == [assets[1].name]

    def test_every_refused_file_is_named(
        self, server: StandInGitLabApi, release: GitLabRelease, assets: List[Path]
    ) -> None:
        server.add_release(self.TAG, "The notes.")
        server.refused_uploads.update(file.name for file in assets)

        degradation = asyncio.run(release.attach(self.TAG, assets))

        assert degradation is not None
        assert all(file.name in degradation.reason and file.name in degradation.instead for file in assets)
        assert len(server.sent("PUT")) == len(assets)
        assert server.links[self.TAG] == []

    def test_the_names_of_the_links_are_sorted(self, server: StandInGitLabApi, release: GitLabRelease) -> None:
        server.add_release(self.TAG, "The notes.", ["zeta.zip", "alpha.zip", "mid.zip"])

        assert asyncio.run(release.names(self.TAG)) == ["alpha.zip", "mid.zip", "zeta.zip"]

    def test_a_missing_release_has_no_names(self, release: GitLabRelease) -> None:
        assert asyncio.run(release.names(self.TAG)) == []

    @pytest.mark.parametrize(("name", "found"), [("PYPI_TOKEN", True), ("NPM_TOKEN", False)])
    def test_a_secret_exists_only_when_gitlab_has_the_variable(
        self, server: StandInGitLabApi, release: GitLabRelease, name: str, found: bool
    ) -> None:
        server.variables.add("PYPI_TOKEN")

        assert asyncio.run(release.secret_exists(name)) is found

    def test_a_person_creates_the_release_with_its_files_through_the_adapter(
        self, server: StandInGitLabApi, assets: List[Path], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        adapter = self._adapter(server, GitCaller.PERSON, monkeypatch)

        degradation = asyncio.run(adapter.create_release(self.TAG, "The notes.", assets))

        assert degradation is None
        assert server.releases == {self.TAG: "The notes."}
        assert [link["name"] for link in server.links[self.TAG]] == [file.name for file in assets]

    def test_the_adapter_reads_the_release_files_and_the_variables(
        self, server: StandInGitLabApi, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        server.add_release(self.TAG, "The notes.", ["b.zip", "a.zip"])
        server.variables.add("PYPI_TOKEN")
        adapter = self._adapter(server, GitCaller.PERSON, monkeypatch)

        assert asyncio.run(adapter.release_assets(self.TAG)) == ["a.zip", "b.zip"]
        assert asyncio.run(adapter.secret_exists("PYPI_TOKEN")) is True
        assert asyncio.run(adapter.secret_exists("NPM_TOKEN")) is False

    def test_an_agent_is_refused_the_release(
        self, server: StandInGitLabApi, assets: List[Path], monkeypatch: pytest.MonkeyPatch
    ) -> None:
        adapter = self._adapter(server, GitCaller.AGENT, monkeypatch)

        with pytest.raises(SEGitHostReservedError):
            asyncio.run(adapter.create_release(self.TAG, "The notes.", assets))

        assert server.requests == []
