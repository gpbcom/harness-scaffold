from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Tuple, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.model.core.config.release.artefact.exception import (
    SEInvalidReleaseArtefactConfigException,
    SEReleaseArtefactConfigInvalidCommand,
    SEReleaseArtefactConfigInvalidKind,
    SEReleaseArtefactConfigInvalidName,
    SEReleaseArtefactConfigInvalidPath,
    SEReleaseArtefactConfigInvalidPaths,
    SEReleaseArtefactConfigInvalidText,
    SEReleaseArtefactConfigKindMismatch,
)
from hscaffold.model.core.config.release.enums import ArtefactKind


class TestReleaseArtefactConfig:
    VALID: ClassVar[Dict[str, Dict[str, JsonValue]]] = {
        "package": {"name": "app", "kind": "package", "pack": "python"},
        "image": {"name": "app", "kind": "image", "image": "acme/app"},
        "binary": {"name": "app", "kind": "binary", "command": "make build", "outputs": ["bin/app"]},
        "archive": {"name": "app", "kind": "archive", "paths": ["docs/**/*.md"]},
    }

    def test_defaults(self) -> None:
        config = ReleaseArtefactConfig.model_validate(self.VALID["package"])

        assert ReleaseArtefactConfig.SECTION == "release.artefacts"
        assert config.kind is ArtefactKind.PACKAGE
        assert config.folder == "."
        assert config.publish_to is None
        assert config.credential_key is None
        assert config.dockerfile is None
        assert config.context is None
        assert config.image is None
        assert config.registry is None
        assert config.command is None
        assert config.outputs == []
        assert config.paths == []
        assert config.command_arguments == []

    def test_full_valid_construction(self) -> None:
        config = ReleaseArtefactConfig.model_validate(
            {
                "name": "  web-app_1.0  ",
                "kind": "image",
                "folder": "services/web",
                "publish-to": "  https://registry.example.com  ",
                "credential-key": "  registry-token  ",
                "dockerfile": "docker/Dockerfile",
                "context": "docker",
                "image": "  acme/web  ",
                "registry": "  registry.example.com  ",
            }
        )

        assert config.name == "web-app_1.0"
        assert config.kind is ArtefactKind.IMAGE
        assert config.folder == "services/web"
        assert config.publish_to == "https://registry.example.com"
        assert config.credential_key == "registry-token"
        assert config.dockerfile == "docker/Dockerfile"
        assert config.context == "docker"
        assert config.image == "acme/web"
        assert config.registry == "registry.example.com"

    def test_none_becomes_the_default(self) -> None:
        data: Dict[str, JsonValue] = {
            **self.VALID["package"],
            "folder": None,
            "publish-to": None,
            "credential-key": None,
            "dockerfile": None,
            "context": None,
            "image": None,
            "registry": None,
            "command": None,
            "outputs": None,
            "paths": None,
        }

        assert ReleaseArtefactConfig.model_validate(data) == ReleaseArtefactConfig.model_validate(self.VALID["package"])

    @pytest.mark.parametrize(
        ("kind", "key", "value", "error_type"),
        [
            ("package", "name", None, SEReleaseArtefactConfigInvalidName),
            ("package", "name", "", SEReleaseArtefactConfigInvalidName),
            ("package", "name", "   ", SEReleaseArtefactConfigInvalidName),
            ("package", "name", 5, SEReleaseArtefactConfigInvalidName),
            ("package", "name", True, SEReleaseArtefactConfigInvalidName),
            ("package", "kind", None, SEReleaseArtefactConfigInvalidKind),
            ("package", "kind", "wheel", SEReleaseArtefactConfigInvalidKind),
            ("package", "kind", 5, SEReleaseArtefactConfigInvalidKind),
            ("package", "pack", "", SEReleaseArtefactConfigInvalidText),
            ("package", "pack", 5, SEReleaseArtefactConfigInvalidText),
            ("package", "publish-to", "   ", SEReleaseArtefactConfigInvalidText),
            ("package", "publish-to", True, SEReleaseArtefactConfigInvalidText),
            ("package", "credential-key", "", SEReleaseArtefactConfigInvalidText),
            ("package", "credential-key", ["token"], SEReleaseArtefactConfigInvalidText),
            ("image", "image", "", SEReleaseArtefactConfigInvalidText),
            ("image", "registry", 5, SEReleaseArtefactConfigInvalidText),
            ("binary", "outputs", "bin/app", SEReleaseArtefactConfigInvalidPaths),
            ("binary", "outputs", [5], SEReleaseArtefactConfigInvalidPaths),
            ("binary", "outputs", ["bin/app", "../x"], SEReleaseArtefactConfigInvalidPaths),
            ("archive", "paths", "docs", SEReleaseArtefactConfigInvalidPaths),
            ("archive", "paths", [""], SEReleaseArtefactConfigInvalidPaths),
            ("archive", "paths", ["/x"], SEReleaseArtefactConfigInvalidPaths),
            ("archive", "paths", ["a\\b"], SEReleaseArtefactConfigInvalidPaths),
        ],
    )
    def test_rejects_bad_values(
        self,
        kind: str,
        key: str,
        value: JsonValue,
        error_type: Type[SEInvalidReleaseArtefactConfigException],
    ) -> None:
        data = {**self.VALID[kind], key: value}

        with pytest.raises(error_type):
            ReleaseArtefactConfig.model_validate(data)

    @pytest.mark.parametrize(
        ("key", "error_type"),
        [
            ("colour", SEHarnessConfigUnknownKey),
            ("publish_to", SEHarnessConfigUnknownKey),
            ("password", SEHarnessConfigCredential),
        ],
    )
    def test_rejects_unknown_keys(self, key: str, error_type: Type[Exception]) -> None:
        data = {**self.VALID["package"], key: "value"}

        with pytest.raises(error_type) as caught:
            ReleaseArtefactConfig.model_validate(data)

        assert f"release.artefacts.{key}" in str(caught.value)

    @pytest.mark.parametrize("kind", ["package", "image", "binary", "archive"])
    def test_round_trip(self, kind: str) -> None:
        config = ReleaseArtefactConfig.model_validate(
            {**self.VALID[kind], "publish-to": "https://index.example.com", "credential-key": "index-token"}
        )

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False))

        assert dumped["kind"] == kind
        assert dumped["publish-to"] == "https://index.example.com"
        assert dumped["credential-key"] == "index-token"
        assert ReleaseArtefactConfig.model_validate(dumped) == config

    @pytest.mark.parametrize("kind", ["package", "image", "binary", "archive"])
    def test_each_kind_with_its_required_keys_is_valid(self, kind: str) -> None:
        config = ReleaseArtefactConfig.model_validate(self.VALID[kind])

        assert config.kind is ArtefactKind(kind)

    @pytest.mark.parametrize("key", ["name", "kind"])
    def test_a_name_and_a_kind_are_required(self, key: str) -> None:
        data = dict(self.VALID["package"])
        del data[key]

        with pytest.raises(SEHarnessConfigMissingKey) as caught:
            ReleaseArtefactConfig.model_validate(data)

        assert f"release.artefacts.{key}" in str(caught.value)

    @pytest.mark.parametrize(
        ("kind", "key"),
        [
            ("package", "pack"),
            ("image", "image"),
            ("binary", "command"),
            ("binary", "outputs"),
            ("archive", "paths"),
        ],
    )
    def test_a_missing_required_field_of_a_kind_is_refused(self, kind: str, key: str) -> None:
        data = dict(self.VALID[kind])
        del data[key]

        with pytest.raises(SEReleaseArtefactConfigKindMismatch):
            ReleaseArtefactConfig.model_validate(data)

    @pytest.mark.parametrize(("kind", "key"), [("binary", "outputs"), ("archive", "paths")])
    def test_an_empty_required_list_is_refused(self, kind: str, key: str) -> None:
        data = {**self.VALID[kind], key: []}

        with pytest.raises(SEReleaseArtefactConfigKindMismatch):
            ReleaseArtefactConfig.model_validate(data)

    @pytest.mark.parametrize(
        ("key", "value", "kinds"),
        [
            ("pack", "python", ("image", "binary", "archive")),
            ("dockerfile", "Dockerfile", ("package", "binary", "archive")),
            ("context", "docker", ("package", "binary", "archive")),
            ("image", "acme/app", ("package", "binary", "archive")),
            ("registry", "registry.example.com", ("package", "binary", "archive")),
            ("command", "make build", ("package", "image", "archive")),
            ("outputs", ["bin/app"], ("package", "image", "archive")),
            ("paths", ["docs"], ("package", "image", "binary")),
        ],
    )
    def test_a_field_of_another_kind_is_refused(self, key: str, value: JsonValue, kinds: Tuple[str, ...]) -> None:
        for kind in kinds:
            with pytest.raises(SEReleaseArtefactConfigKindMismatch):
                ReleaseArtefactConfig.model_validate({**self.VALID[kind], key: value})

    @pytest.mark.parametrize("name", ["my package", "/x", "-app", ".app", "a/b"])
    def test_a_name_outside_the_pattern_is_refused(self, name: str) -> None:
        with pytest.raises(SEReleaseArtefactConfigInvalidName):
            ReleaseArtefactConfig.model_validate({**self.VALID["package"], "name": name})

    @pytest.mark.parametrize(
        ("kind", "key"),
        [("package", "folder"), ("image", "dockerfile"), ("image", "context")],
    )
    @pytest.mark.parametrize("path", ["../x", "a/../b", "/x", "~/x", "C:/x", "a\\b", "", 5])
    def test_a_path_outside_the_project_is_refused(self, kind: str, key: str, path: JsonValue) -> None:
        with pytest.raises(SEReleaseArtefactConfigInvalidPath):
            ReleaseArtefactConfig.model_validate({**self.VALID[kind], key: path})

    @pytest.mark.parametrize(
        "command",
        [
            "deploy-marker && other",
            "deploy-marker || other",
            "deploy-marker | other",
            "deploy-marker ; other",
            "deploy-marker & other",
            "deploy-marker > other",
            "deploy-marker >> other",
            "deploy-marker < other",
            "deploy-marker\nother",
            'deploy-marker "unclosed',
        ],
    )
    def test_a_command_that_is_not_one_command_line_is_refused_without_being_quoted(self, command: str) -> None:
        with pytest.raises(SEReleaseArtefactConfigInvalidCommand) as caught:
            ReleaseArtefactConfig.model_validate({**self.VALID["binary"], "command": command})

        assert "deploy-marker" not in caught.value.message

    @pytest.mark.parametrize("command", [5, ["make", "build"], True])
    def test_a_command_that_is_not_a_string_is_refused(self, command: JsonValue) -> None:
        with pytest.raises(SEReleaseArtefactConfigInvalidCommand):
            ReleaseArtefactConfig.model_validate({**self.VALID["binary"], "command": command})

    @pytest.mark.parametrize(
        ("command", "arguments"),
        [
            ("go build -o bin/app ./cmd", ["go", "build", "-o", "bin/app", "./cmd"]),
            ('sh -c "make && make install"', ["sh", "-c", "make && make install"]),
        ],
    )
    def test_the_command_is_split_into_its_arguments(self, command: str, arguments: List[str]) -> None:
        config = ReleaseArtefactConfig.model_validate({**self.VALID["binary"], "command": command})

        assert config.command_arguments == arguments

    @pytest.mark.parametrize("name", ["all", "none", "  all  ", "  none  "])
    def test_a_reserved_name_is_refused(self, name: str) -> None:
        with pytest.raises(SEReleaseArtefactConfigInvalidName):
            ReleaseArtefactConfig.model_validate({**self.VALID["package"], "name": name})

    @pytest.mark.parametrize("name", ["allowed", "nonesuch", "install-all"])
    def test_a_name_that_only_holds_a_reserved_word_is_accepted(self, name: str) -> None:
        config = ReleaseArtefactConfig.model_validate({**self.VALID["package"], "name": name})

        assert config.name == name
