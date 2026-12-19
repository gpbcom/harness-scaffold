from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.extension.pack.generic.proposal.marker.marker import MarkerProposalSource
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class TestMarkerProposalSource:
    FIVE = ("install", "format", "lint", "typecheck", "test")

    def _rows(self, proposals: List[CommandProposal]) -> List[Tuple[str, str, str, str, int]]:
        return [(p.name.value, p.command, p.working_folder, p.file, p.line) for p in proposals]

    @pytest.mark.parametrize(
        ("marker", "expected"),
        [
            (
                "go.mod",
                [
                    ("install", "go mod download"),
                    ("format", "gofmt -w ."),
                    ("lint", "go vet ./..."),
                    ("typecheck", "go build ./..."),
                    ("test", "go test ./..."),
                ],
            ),
            (
                "Cargo.toml",
                [
                    ("install", "cargo fetch"),
                    ("format", "cargo fmt"),
                    ("lint", "cargo clippy"),
                    ("typecheck", "cargo check"),
                    ("test", "cargo test"),
                ],
            ),
            ("pom.xml", [("typecheck", "mvn compile"), ("test", "mvn test")]),
            ("build.gradle", [("typecheck", "gradle classes"), ("test", "gradle test")]),
            ("build.gradle.kts", [("typecheck", "gradle classes"), ("test", "gradle test")]),
            ("Gemfile", [("install", "bundle install")]),
            ("composer.json", [("install", "composer install")]),
            (
                "mix.exs",
                [
                    ("install", "mix deps.get"),
                    ("format", "mix format"),
                    ("typecheck", "mix compile"),
                    ("test", "mix test"),
                ],
            ),
            (
                "App.sln",
                [
                    ("install", "dotnet restore"),
                    ("format", "dotnet format"),
                    ("typecheck", "dotnet build"),
                    ("test", "dotnet test"),
                ],
            ),
        ],
    )
    def test_a_marker_file_gives_the_usual_commands_of_its_ecosystem(
        self, tmp_path: Path, marker: str, expected: List[Tuple[str, str]]
    ) -> None:
        (tmp_path / marker).write_text("x\ny\n", encoding="utf-8")
        rows = self._rows(MarkerProposalSource().find(tmp_path))
        assert rows == [(name, command, ".", marker, 1) for name, command in expected]

    def test_the_commands_come_in_the_order_of_the_five_names(self, tmp_path: Path) -> None:
        (tmp_path / "go.mod").write_text("module x\n", encoding="utf-8")
        names = [p.name.value for p in MarkerProposalSource().find(tmp_path)]
        assert names == list(self.FIVE)

    def test_an_empty_folder_gives_nothing_and_logs_nothing(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level("DEBUG"):
            assert MarkerProposalSource().find(tmp_path) == []
        assert [r for r in caplog.records if r.levelname in ("WARNING", "ERROR")] == []

    def test_a_marker_in_a_sub_folder_is_not_read(self, tmp_path: Path) -> None:
        (tmp_path / "service").mkdir()
        (tmp_path / "service" / "go.mod").write_text("module x\n", encoding="utf-8")
        assert MarkerProposalSource().find(tmp_path) == []

    def test_a_missing_folder_gives_nothing(self, tmp_path: Path) -> None:
        assert MarkerProposalSource().find(tmp_path / "absent") == []

    def test_the_folder_is_left_as_it_was(self, tmp_path: Path) -> None:
        (tmp_path / "go.mod").write_text("module x\n", encoding="utf-8")
        before = sorted(p.name for p in tmp_path.iterdir()), (tmp_path / "go.mod").read_bytes()
        MarkerProposalSource().find(tmp_path)
        assert (sorted(p.name for p in tmp_path.iterdir()), (tmp_path / "go.mod").read_bytes()) == before

    def test_the_first_marker_in_the_order_of_the_table_gives_the_manager(self, tmp_path: Path) -> None:
        (tmp_path / "Cargo.toml").write_text("x", encoding="utf-8")
        (tmp_path / "go.mod").write_text("x", encoding="utf-8")
        assert MarkerProposalSource().manager(tmp_path) == "go"

    @pytest.mark.parametrize(
        ("marker", "manager"),
        [
            ("go.mod", "go"),
            ("Cargo.toml", "cargo"),
            ("pom.xml", "maven"),
            ("build.gradle", "gradle"),
            ("build.gradle.kts", "gradle"),
            ("Gemfile", "bundler"),
            ("composer.json", "composer"),
            ("mix.exs", "mix"),
            ("App.sln", "dotnet"),
        ],
    )
    def test_each_marker_names_its_manager(self, tmp_path: Path, marker: str, manager: str) -> None:
        (tmp_path / marker).write_text("x", encoding="utf-8")
        assert MarkerProposalSource().manager(tmp_path) == manager

    def test_a_folder_without_marker_has_no_manager(self, tmp_path: Path) -> None:
        assert MarkerProposalSource().manager(tmp_path) is None

    def test_a_marker_in_a_sub_folder_gives_no_manager(self, tmp_path: Path) -> None:
        (tmp_path / "sub").mkdir()
        (tmp_path / "sub" / "Cargo.toml").write_text("x", encoding="utf-8")
        assert MarkerProposalSource().manager(tmp_path) is None
