from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Callable, Iterator, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.bitbucket.bitbucket import BitbucketAdapter
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.extension.adapter.git.bitbucket.release.release import BitbucketDownloads
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.core.credential.token.token import CredentialToken
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from tests.extension.adapter.git.bitbucket.release.stand_in_api import StandInBitbucketApi

TOKEN = "stand-in-token"
CONTENT = b"\x00\x1f\x8b\xff--\r\n\r\nline\nend\r\r\n"


class TestBitbucketDownloads:
    @pytest.fixture
    def serve(self) -> Iterator[Callable[[StandInBitbucketApi], BitbucketApi]]:
        started: List[StandInBitbucketApi] = []

        def start(stand_in: StandInBitbucketApi) -> BitbucketApi:
            stand_in.listen()
            started.append(stand_in)
            variable = CredentialToken.variable_of(CredentialName.BITBUCKET)
            store = CredentialStore(environment={variable: TOKEN})
            return BitbucketApi(repository="acme/demo", site=stand_in.url, store=store)

        yield start
        for stand_in in started:
            stand_in.close()

    def _file(self, folder: Path, name: str, content: bytes = CONTENT) -> Path:
        path = folder / name
        path.write_bytes(content)
        return path

    def test_the_multipart_field_is_files(self) -> None:
        assert BitbucketDownloads.FIELD == "files"

    def test_each_file_is_uploaded_alone_with_its_name_and_exact_bytes(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], tmp_path: Path
    ) -> None:
        stand_in = StandInBitbucketApi()
        downloads = BitbucketDownloads(serve(stand_in))
        first = self._file(tmp_path, "demo-1.0.0.tar.gz")
        second = self._file(tmp_path, "demo-1.0.0.whl", b"wheel")
        assert asyncio.run(downloads.attach("v1.0.0", [first, second])) is None
        assert [upload.parts for upload in stand_in.uploads] == [
            [("files", "demo-1.0.0.tar.gz", CONTENT)],
            [("files", "demo-1.0.0.whl", b"wheel")],
        ]

    def test_an_upload_is_a_multipart_body_sent_with_the_token(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], tmp_path: Path
    ) -> None:
        stand_in = StandInBitbucketApi()
        asyncio.run(BitbucketDownloads(serve(stand_in)).attach("v1", [self._file(tmp_path, "demo.whl")]))
        [upload] = stand_in.uploads
        assert upload.content_type.startswith("multipart/form-data; boundary=")
        assert upload.boundary not in CONTENT
        assert upload.authorisation == f"Bearer {TOKEN}"

    def test_a_file_already_in_downloads_is_skipped_even_on_a_later_page(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], tmp_path: Path
    ) -> None:
        stand_in = StandInBitbucketApi(downloads=["a.txt", "b.txt", "demo.whl"])
        assets = [self._file(tmp_path, "demo.whl"), self._file(tmp_path, "demo.tar.gz")]
        assert asyncio.run(BitbucketDownloads(serve(stand_in)).attach("v1", assets)) is None
        assert stand_in.uploaded_names() == ["demo.tar.gz"]

    def test_attaching_the_same_files_again_uploads_nothing_twice(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], tmp_path: Path
    ) -> None:
        stand_in = StandInBitbucketApi()
        downloads = BitbucketDownloads(serve(stand_in))
        assets = [self._file(tmp_path, "demo.whl")]
        asyncio.run(downloads.attach("v1", assets))
        assert asyncio.run(downloads.attach("v1", assets)) is None
        assert stand_in.uploaded_names() == ["demo.whl"]

    @pytest.mark.parametrize("status", [400, 413])
    def test_a_refused_file_is_named_and_the_others_are_still_uploaded(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], tmp_path: Path, status: int
    ) -> None:
        stand_in = StandInBitbucketApi(refusals={"big.bin": status})
        assets = [self._file(tmp_path, "big.bin"), self._file(tmp_path, "demo.whl")]
        result = asyncio.run(BitbucketDownloads(serve(stand_in)).attach("v1", assets))
        assert result == Degradation(
            operation="create_release",
            reason="Bitbucket refused the file big.bin of the release v1.",
            instead="Upload big.bin to the Downloads of the repository by hand.",
        )
        assert "demo.whl" in stand_in.downloads

    def test_every_refused_file_is_named(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], tmp_path: Path
    ) -> None:
        stand_in = StandInBitbucketApi(refusals={"one.bin": 400, "two.bin": 400})
        assets = [self._file(tmp_path, "one.bin"), self._file(tmp_path, "two.bin")]
        result = asyncio.run(BitbucketDownloads(serve(stand_in)).attach("v1", assets))
        assert isinstance(result, Degradation)
        assert "one.bin" in result.reason
        assert "two.bin" in result.reason
        assert "one.bin" in result.instead
        assert "two.bin" in result.instead

    @pytest.mark.parametrize(
        ("present", "expected"),
        [
            ([], []),
            (["e", "c", "a", "d", "b"], ["a", "b", "c", "d", "e"]),
        ],
    )
    def test_the_names_are_read_from_every_page_and_sorted(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], present: List[str], expected: List[str]
    ) -> None:
        assert asyncio.run(BitbucketDownloads(serve(StandInBitbucketApi(downloads=present))).names()) == expected

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("FIRST", True),
            ("LAST_TOKEN", True),
            ("LAST", False),
            ("last_token", False),
            ("MISSING", False),
        ],
    )
    def test_a_secret_exists_when_a_variable_of_any_page_has_exactly_its_name(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], name: str, expected: bool
    ) -> None:
        stand_in = StandInBitbucketApi(variables=["FIRST", "SECOND", "THIRD", "FOURTH", "LAST_TOKEN"])
        assert asyncio.run(BitbucketDownloads(serve(stand_in)).secret_exists(name)) is expected

    def test_a_person_s_release_uploads_the_files_and_keeps_its_degradation(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], git_config: GitConfig, tmp_path: Path
    ) -> None:
        stand_in = StandInBitbucketApi()
        adapter = BitbucketAdapter(git_config, GitCaller.PERSON, api=serve(stand_in))
        result = asyncio.run(adapter.create_release("v1", "notes", [self._file(tmp_path, "demo.whl")]))
        assert result == Degradation(
            operation="create_release",
            reason="Bitbucket has no releases.",
            instead="A person tags the release in Bitbucket.",
        )
        assert [upload.parts for upload in stand_in.uploads] == [[("files", "demo.whl", CONTENT)]]

    def test_the_adapter_lists_the_downloads_and_finds_a_variable(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], git_config: GitConfig
    ) -> None:
        stand_in = StandInBitbucketApi(downloads=["b.whl", "c.whl", "a.whl"], variables=["API_TOKEN"])
        adapter = BitbucketAdapter(git_config, GitCaller.PERSON, api=serve(stand_in))
        assert asyncio.run(adapter.release_assets("v1")) == ["a.whl", "b.whl", "c.whl"]
        assert asyncio.run(adapter.secret_exists("API_TOKEN")) is True
        assert asyncio.run(adapter.secret_exists("OTHER")) is False

    def test_an_agent_is_refused_a_release_and_nothing_is_sent(
        self, serve: Callable[[StandInBitbucketApi], BitbucketApi], git_config: GitConfig, tmp_path: Path
    ) -> None:
        stand_in = StandInBitbucketApi()
        adapter = BitbucketAdapter(git_config, GitCaller.AGENT, api=serve(stand_in))
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(adapter.create_release("v1", "notes", [self._file(tmp_path, "demo.whl")]))
        assert stand_in.requests == []
