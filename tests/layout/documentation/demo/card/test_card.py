from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.demo.card.card import TitleCard
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard
from tests.layout.documentation.demo.storyboard.style import Style


class TestTitleCard:
    BACKGROUND: ClassVar[str] = "#05061a"
    VERSION: ClassVar[str] = "9.8.7"
    VIEW_BOX: ClassVar[str] = "0 0 1920 1080"
    PATHS: ClassVar[List[str]] = ["M196 30 L172 74 Z", "M10 10 H20 V20 Z"]
    WORDS: ClassVar[List[str]] = ["Harness", "Scaffold", "SPEC-DRIVEN · AGENT-POWERED"]
    COMMAND: ClassVar[str] = "uv tool install harness-scaffold"
    OTHER_COMMAND: ClassVar[str] = "pipx install harness-scaffold"
    SITE: ClassVar[str] = "example.invalid/site"
    REPOSITORY: ClassVar[str] = "example.invalid/repo"
    CLOSING: ClassVar[List[str]] = [COMMAND, SITE, REPOSITORY, VERSION]

    def _svg(self, body: str, view_box: str = VIEW_BOX) -> str:
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}">{body}</svg>'

    def _card(
        self,
        texts: List[str],
        paths: List[str],
        view_box: str = VIEW_BOX,
        background: Optional[str] = BACKGROUND,
    ) -> str:
        width, height = view_box.split()[2:]
        body = "" if background is None else f'<rect width="{width}" height="{height}" fill="{background}"/>'
        body += "".join(f'<path d="{path}"/>' for path in paths)
        body += "".join(f'<text fill="#ffffff">{text}</text>' for text in texts)
        return self._svg(body, view_box)

    def _write(self, root: Path, name: str, content: str) -> None:
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(content)

    def _root(self, root: Path, opening: Optional[str] = None, closing: Optional[str] = None) -> Path:
        self._write(root, "assets/logo.svg", self._svg("".join(f"<text>{word}</text>" for word in self.WORDS)))
        self._write(root, "assets/logo-mark.svg", self._svg("".join(f'<path d="{path}"/>' for path in self.PATHS)))
        self._write(
            root,
            "docs/manual/install.md",
            "# Install\n\n"
            f"```shell\n{self.COMMAND}\n```\n\n"
            "```console\n$ hscaffold --version\n```\n\n"
            f"```shell\n\n  {self.OTHER_COMMAND}  \n```\n",
        )
        self._write(
            root,
            "mkdocs.yml",
            "site_name: Sample\n"
            f"repo_url: https://{self.REPOSITORY}\n"
            "copyright: !ENV [SAMPLE_COPYRIGHT, Sample]\n"
            f"site_url: https://{self.SITE}/\n",
        )
        self._write(
            root,
            "packaging/demo/card/opening.svg",
            self._card(self.WORDS, self.PATHS) if opening is None else opening,
        )
        self._write(
            root,
            "packaging/demo/card/closing.svg",
            self._card(self.CLOSING, []) if closing is None else closing,
        )
        return root

    def _scene(self, name: str, card: Optional[str]) -> Scene:
        return Scene(
            id=name,
            kind="terminal" if card is None else "card",
            duration_s=5.0,
            caption=["A caption."],
            chapter="install.md",
            command="hscaffold --version" if card is None else None,
            card=card,
            topic=None,
            not_live=None,
        )

    def _storyboard(self) -> Storyboard:
        style = Style(
            font="JetBrains Mono",
            font_version="1.0",
            font_licence="OFL-1.1",
            font_size_px=28,
            columns=80,
            width_px=1920,
            height_px=1080,
            frame_rate=30,
            background=self.BACKGROUND,
            foreground="#ffffff",
            accent="#00e5ff",
            caption_foreground="#ffffff",
            caption_background="#000000",
            prompt="$ ",
        )
        return Storyboard(
            version=self.VERSION,
            typing_ms=50,
            short_start_s=0.0,
            short_end_s=12.0,
            style=style,
            scenes=[
                self._scene("opening", "opening.svg"),
                self._scene("version", None),
                self._scene("closing", "closing.svg"),
            ],
        )

    def _assert_one_problem(self, root: Path, card: str) -> None:
        problems = TitleCard(root).problems(self._storyboard())

        assert len(problems) == 1, problems
        assert problems[0].startswith(f"{card}: "), problems

    @pytest.mark.parametrize(
        ("body", "expected"),
        [
            ("<text>Harness</text><text>Scaffold</text>", ["Harness", "Scaffold"]),
            ("<text><tspan>Harness</tspan><tspan>Scaffold</tspan></text>", ["Harness Scaffold"]),
            ("<text>\n  <tspan>Harness</tspan>\n  <tspan>Scaffold</tspan>\n</text>", ["Harness Scaffold"]),
            ("<text>  spec \n\t driven  </text>", ["spec driven"]),
            ("<text>rules &amp; checks &lt;here&gt; &#183;</text>", ["rules & checks <here> ·"]),
            ('<g><text>inside</text></g><rect width="1" height="1"/>', ["inside"]),
        ],
    )
    def test_the_texts_are_read_joined_collapsed_and_decoded(self, body: str, expected: List[str]) -> None:
        assert TitleCard.texts(self._svg(body)) == expected

    def test_the_texts_of_a_card_without_a_namespace_are_read(self) -> None:
        assert TitleCard.texts('<svg viewBox="0 0 1 1"><text>plain</text></svg>') == ["plain"]

    def test_each_text_takes_its_own_fill_or_that_of_its_nearest_ancestor(self) -> None:
        svg = self._svg(
            '<g fill="#111111"><text>a</text><g fill="#222222"><text>b</text></g>'
            '<g><text>c</text></g><text fill="#333333">d</text></g>'
        )

        assert TitleCard.text_fills(svg) == ["#111111", "#222222", "#111111", "#333333"]

    @pytest.mark.parametrize(
        ("body", "expected"),
        [
            ('<rect width="1920" height="1080" fill="#05061a"/>', "#05061a"),
            (
                '<rect width="10" height="10" fill="#111111"/><rect width="1920" height="1080" fill="#222222"/>',
                "#222222",
            ),
            (
                '<rect width="1920" height="1080" fill="#111111"/><rect width="1920" height="1080" fill="#222222"/>',
                "#111111",
            ),
            ('<rect width="1920" height="100" fill="#111111"/>', None),
            ("<text>no rectangle</text>", None),
        ],
    )
    def test_the_background_is_the_fill_of_the_first_rectangle_covering_the_view_box(
        self, body: str, expected: Optional[str]
    ) -> None:
        assert TitleCard.background(self._svg(body)) == expected

    def test_the_install_commands_are_the_lines_of_the_shell_blocks(self, tmp_path: Path) -> None:
        card = TitleCard(self._root(tmp_path))

        assert card.install_commands() == [self.COMMAND, self.OTHER_COMMAND]

    def test_the_addresses_are_the_site_then_the_repository_without_scheme_and_slash(self, tmp_path: Path) -> None:
        card = TitleCard(self._root(tmp_path))

        assert card.addresses() == [self.SITE, self.REPOSITORY]

    def test_good_cards_have_no_problem(self, tmp_path: Path) -> None:
        assert TitleCard(self._root(tmp_path)).problems(self._storyboard()) == []

    def test_a_background_written_in_another_case_is_accepted(self, tmp_path: Path) -> None:
        opening = self._card(self.WORDS, self.PATHS, background=self.BACKGROUND.upper())

        assert TitleCard(self._root(tmp_path, opening=opening)).problems(self._storyboard()) == []

    def test_a_closing_card_with_the_other_install_command_is_accepted(self, tmp_path: Path) -> None:
        closing = self._card([f"$ {self.OTHER_COMMAND}", self.SITE, self.REPOSITORY, self.VERSION], [])

        assert TitleCard(self._root(tmp_path, closing=closing)).problems(self._storyboard()) == []

    @pytest.mark.parametrize("name", ["opening.svg", "closing.svg"])
    def test_a_missing_card_file_is_reported_once(self, tmp_path: Path, name: str) -> None:
        root = self._root(tmp_path)
        (root / "packaging" / "demo" / "card" / name).unlink()

        self._assert_one_problem(root, name)

    def test_a_wrong_view_box_is_reported_once(self, tmp_path: Path) -> None:
        opening = self._card(self.WORDS, self.PATHS, view_box="0 0 1280 720")

        self._assert_one_problem(self._root(tmp_path, opening=opening), "opening.svg")

    @pytest.mark.parametrize("background", ["#000000", None])
    def test_another_or_no_background_is_reported_once(self, tmp_path: Path, background: Optional[str]) -> None:
        closing = self._card(self.CLOSING, [], background=background)

        self._assert_one_problem(self._root(tmp_path, closing=closing), "closing.svg")

    @pytest.mark.parametrize("missing", PATHS)
    def test_a_missing_path_of_the_mark_is_reported_once(self, tmp_path: Path, missing: str) -> None:
        opening = self._card(self.WORDS, [path for path in self.PATHS if path != missing])

        self._assert_one_problem(self._root(tmp_path, opening=opening), "opening.svg")

    @pytest.mark.parametrize("missing", WORDS)
    def test_a_missing_text_of_the_logo_is_reported_once(self, tmp_path: Path, missing: str) -> None:
        opening = self._card([word for word in self.WORDS if word != missing], self.PATHS)

        self._assert_one_problem(self._root(tmp_path, opening=opening), "opening.svg")

    @pytest.mark.parametrize("missing", CLOSING)
    def test_a_missing_command_address_or_version_is_reported_once(self, tmp_path: Path, missing: str) -> None:
        closing = self._card([text for text in self.CLOSING if text != missing], [])

        self._assert_one_problem(self._root(tmp_path, closing=closing), "closing.svg")
