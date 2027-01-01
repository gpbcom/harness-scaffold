from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Tuple

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.demo.page.page import DemoPage
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard
from tests.layout.documentation.demo.storyboard.style import Style


class TestDemoPage:
    SCENES: ClassVar[List[Tuple[List[str], str]]] = [
        (["Meet Harness-Scaffold."], "install.md"),
        (["Check the health of a project,", "in one command."], "f03-harness-lifecycle.md"),
        (["Open a ticket."], "f05-tickets.md"),
    ]
    TITLE: ClassVar[str] = "# Demo\n"
    VIDEO_OPEN: ClassVar[str] = '<video controls poster="poster.svg">\n'
    SOURCE: ClassVar[str] = '  <source src="hscaffold-demo.mp4" type="video/mp4">\n'
    TRACK: ClassVar[str] = '  <track kind="captions" src="hscaffold-demo.vtt" srclang="en" label="English">\n'
    IMAGE: ClassVar[str] = '  <img src="poster.svg" alt="The opening card of the screencast">\n'
    VIDEO_CLOSE: ClassVar[str] = "</video>\n"

    def _scene(self, index: int) -> Scene:
        caption, chapter = self.SCENES[index]
        return Scene(
            id=f"scene-{index}",
            kind="terminal",
            duration_s=5.0,
            caption=caption,
            chapter=chapter,
            command="hscaffold --version",
            card=None,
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
            background="#05061a",
            foreground="#ffffff",
            accent="#00e5ff",
            caption_foreground="#ffffff",
            caption_background="#000000",
            prompt="$ ",
        )
        return Storyboard(
            version="9.8.7",
            typing_ms=50,
            short_start_s=0.0,
            short_end_s=12.0,
            style=style,
            scenes=[self._scene(index) for index in range(len(self.SCENES))],
        )

    def _item(self, index: int) -> str:
        caption, chapter = self.SCENES[index]
        return f"{' '.join(caption)} [Manual chapter](../manual/{chapter})"

    def _items(self) -> List[str]:
        return [self._item(index) for index in range(len(self.SCENES))]

    def _list(self, items: List[str]) -> str:
        return "".join(f"{number}. {item}\n" for number, item in enumerate(items, start=1))

    def _page(self, items: List[str]) -> str:
        player = self.VIDEO_OPEN + self.SOURCE + self.TRACK + self.IMAGE + self.VIDEO_CLOSE
        return f"{self.TITLE}\n{player}\n## Scenes\n\n{self._list(items)}"

    def _problems(self, text: str) -> List[str]:
        return DemoPage().problems(text, self._storyboard())

    def test_a_good_page_has_no_problem(self) -> None:
        assert self._problems(self._page(self._items())) == []

    @pytest.mark.parametrize(
        ("part", "replacement"),
        [
            pytest.param(TITLE, "Demo\n", id="no-title"),
            pytest.param(TITLE, "## Demo\n", id="second-level-title"),
            pytest.param(VIDEO_OPEN, '<video poster="poster.svg">\n', id="no-controls"),
            pytest.param(VIDEO_OPEN, "<video controls>\n", id="no-poster"),
            pytest.param(VIDEO_OPEN, '<video controls poster="other.svg">\n', id="other-poster"),
            pytest.param(SOURCE, "", id="no-source"),
            pytest.param(SOURCE, '  <source src="other.mp4" type="video/mp4">\n', id="other-video"),
            pytest.param(SOURCE, '  <source src="hscaffold-demo.mp4">\n', id="no-video-type"),
            pytest.param(TRACK, "", id="no-track"),
            pytest.param(TRACK, TRACK.replace("captions", "subtitles"), id="other-track-kind"),
            pytest.param(TRACK, TRACK.replace("hscaffold-demo.vtt", "other.vtt"), id="other-captions"),
            pytest.param(TRACK, TRACK.replace(' srclang="en"', ""), id="no-track-language"),
            pytest.param(TRACK, TRACK.replace(' label="English"', ""), id="no-track-label"),
            pytest.param(IMAGE, "", id="no-image"),
            pytest.param(IMAGE, IMAGE.replace("poster.svg", "other.svg"), id="other-image"),
            pytest.param(IMAGE, '  <img src="poster.svg">\n', id="no-text-alternative"),
            pytest.param(IMAGE, '  <img src="poster.svg" alt="">\n', id="empty-text-alternative"),
        ],
    )
    def test_each_missing_part_of_the_player_is_one_problem(self, part: str, replacement: str) -> None:
        text = self._page(self._items()).replace(part, replacement)

        assert len(self._problems(text)) == 1, self._problems(text)

    @pytest.mark.parametrize("part", [SOURCE, TRACK, IMAGE])
    def test_a_part_outside_the_video_is_one_problem(self, part: str) -> None:
        text = self._page(self._items()).replace(part, "").replace(self.VIDEO_CLOSE, self.VIDEO_CLOSE + part)

        assert len(self._problems(text)) == 1, self._problems(text)

    @pytest.mark.parametrize("missing", range(len(SCENES)))
    def test_a_missing_item_is_one_problem(self, missing: int) -> None:
        items = [item for index, item in enumerate(self._items()) if index != missing]

        assert len(self._problems(self._page(items))) == 1, self._problems(self._page(items))

    def test_an_item_out_of_order_is_one_problem(self) -> None:
        items = self._items()
        text = self._page([items[-1], *items[:-1]])

        assert len(self._problems(text)) == 1, self._problems(text)

    @pytest.mark.parametrize(
        "item",
        [
            pytest.param("[Manual chapter](../manual/f05-tickets.md)", id="no-caption"),
            pytest.param("Open a ticket.", id="no-chapter-link"),
            pytest.param("Open a ticket. [Manual chapter](../manual/install.md)", id="other-chapter"),
        ],
    )
    def test_an_item_without_its_caption_or_chapter_link_is_one_problem(self, item: str) -> None:
        text = self._page([*self._items()[:-1], item])

        assert len(self._problems(text)) == 1, self._problems(text)

    def test_scenes_outside_an_ordered_list_are_each_a_problem(self) -> None:
        text = self._page([]) + "".join(f"- {item}\n" for item in self._items())

        assert len(self._problems(text)) == len(self.SCENES), self._problems(text)
