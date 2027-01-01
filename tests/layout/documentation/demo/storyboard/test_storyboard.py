from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple, Union

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from tests.layout.documentation.demo.storyboard.scene import Scene
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard
from tests.layout.documentation.demo.storyboard.style import Style

KeyPath = Tuple[Union[str, int], ...]


class TestStoryboard:
    STYLE_KEYS: ClassVar[List[str]] = [
        "font",
        "font-version",
        "font-licence",
        "font-size-px",
        "columns",
        "width-px",
        "height-px",
        "frame-rate",
        "background",
        "foreground",
        "accent",
        "caption-foreground",
        "caption-background",
        "prompt",
    ]

    def _document(self) -> Dict[str, JsonValue]:
        return {
            "version": "1.2.3",
            "typing-ms": 50,
            "short-cut": {"start-s": 4, "end-s": 19.5},
            "style": {
                "font": "JetBrains Mono",
                "font-version": "2.304",
                "font-licence": "OFL-1.1",
                "font-size-px": 24,
                "columns": 100,
                "width-px": 1920,
                "height-px": 1080,
                "frame-rate": 30,
                "background": "#101418",
                "foreground": "#f0f0f0",
                "accent": "#4da3ff",
                "caption-foreground": "#ffffff",
                "caption-background": "#000000",
                "prompt": "$ ",
            },
            "scenes": [
                {
                    "id": "opening",
                    "kind": "card",
                    "duration-s": 4,
                    "caption": ["A harness for any project"],
                    "chapter": "index.md",
                    "card": "opening.svg",
                },
                {
                    "id": "version",
                    "kind": "terminal",
                    "duration-s": 5.5,
                    "caption": ["Print the version", "of the engine"],
                    "chapter": "install.md",
                    "command": "hscaffold version",
                    "topic": "version",
                },
                {
                    "id": "closing",
                    "kind": "card",
                    "duration-s": 6.0,
                    "caption": [],
                    "chapter": "f05-tickets.md",
                    "card": "closing.svg",
                    "not-live": "Tickets run by parallel agents",
                },
                {
                    "id": "check",
                    "kind": "terminal",
                    "duration-s": 3,
                    "caption": ["Check the health"],
                    "chapter": "f03-harness-lifecycle.md",
                    "command": "hscaffold doctor",
                },
            ],
        }

    def _write(self, folder: Path, content: JsonValue) -> Path:
        path = folder / "storyboard.yaml"
        path.write_text(yaml.safe_dump(content, sort_keys=False), encoding="utf-8")
        return path

    def _parent(self, document: Dict[str, JsonValue], keys: KeyPath) -> Dict[str, JsonValue]:
        node: JsonValue = document
        for key in keys[:-1]:
            if isinstance(key, int):
                assert isinstance(node, list)
                node = node[key]
            else:
                assert isinstance(node, dict)
                node = node[key]
        assert isinstance(node, dict)
        return node

    def _changed(self, keys: KeyPath, value: JsonValue) -> Dict[str, JsonValue]:
        document = self._document()
        self._parent(document, keys)[str(keys[-1])] = value
        return document

    def _without(self, keys: KeyPath) -> Dict[str, JsonValue]:
        document = self._document()
        del self._parent(document, keys)[str(keys[-1])]
        return document

    def _read(self, folder: Path) -> Storyboard:
        return Storyboard.read(self._write(folder, self._document()))

    def test_a_full_file_is_read_into_the_storyboard_fields(self, tmp_path: Path) -> None:
        storyboard = self._read(tmp_path)

        assert storyboard.version == "1.2.3"
        assert storyboard.typing_ms == 50
        assert storyboard.short_start_s == 4.0
        assert storyboard.short_end_s == 19.5

    def test_the_style_keys_are_read_into_the_style_fields(self, tmp_path: Path) -> None:
        storyboard = self._read(tmp_path)

        assert storyboard.style == Style(
            font="JetBrains Mono",
            font_version="2.304",
            font_licence="OFL-1.1",
            font_size_px=24,
            columns=100,
            width_px=1920,
            height_px=1080,
            frame_rate=30,
            background="#101418",
            foreground="#f0f0f0",
            accent="#4da3ff",
            caption_foreground="#ffffff",
            caption_background="#000000",
            prompt="$ ",
        )

    def test_the_scenes_are_read_in_order_with_absent_optional_keys_as_none(self, tmp_path: Path) -> None:
        storyboard = self._read(tmp_path)

        assert storyboard.scenes == [
            Scene(
                id="opening",
                kind="card",
                duration_s=4.0,
                caption=["A harness for any project"],
                chapter="index.md",
                command=None,
                card="opening.svg",
                topic=None,
                not_live=None,
            ),
            Scene(
                id="version",
                kind="terminal",
                duration_s=5.5,
                caption=["Print the version", "of the engine"],
                chapter="install.md",
                command="hscaffold version",
                card=None,
                topic="version",
                not_live=None,
            ),
            Scene(
                id="closing",
                kind="card",
                duration_s=6.0,
                caption=[],
                chapter="f05-tickets.md",
                command=None,
                card="closing.svg",
                topic=None,
                not_live="Tickets run by parallel agents",
            ),
            Scene(
                id="check",
                kind="terminal",
                duration_s=3.0,
                caption=["Check the health"],
                chapter="f03-harness-lifecycle.md",
                command="hscaffold doctor",
                card=None,
                topic=None,
                not_live=None,
            ),
        ]

    def test_a_caption_outside_ascii_is_read_as_utf_8(self, tmp_path: Path) -> None:
        document = self._changed(("scenes", 0, "caption"), ["Caf\u00e9 \u2192 ready"])
        path = tmp_path / "storyboard.yaml"
        path.write_text(yaml.safe_dump(document, allow_unicode=True), encoding="utf-8")

        assert Storyboard.read(path).scenes[0].caption == ["Caf\u00e9 \u2192 ready"]

    def test_the_total_is_the_sum_of_the_scene_durations(self, tmp_path: Path) -> None:
        assert self._read(tmp_path).total_s() == 18.5

    @pytest.mark.parametrize(("index", "start_s"), [(0, 0.0), (1, 4.0), (2, 9.5), (3, 15.5)])
    def test_a_scene_starts_after_the_scenes_before_it(self, tmp_path: Path, index: int, start_s: float) -> None:
        assert self._read(tmp_path).start_s(index) == start_s

    def test_the_terminal_scenes_are_given_in_storyboard_order(self, tmp_path: Path) -> None:
        assert [scene.id for scene in self._read(tmp_path).terminal_scenes()] == ["version", "check"]

    def test_the_card_scenes_are_given_in_storyboard_order(self, tmp_path: Path) -> None:
        assert [scene.id for scene in self._read(tmp_path).card_scenes()] == ["opening", "closing"]

    @pytest.mark.parametrize("content", [["version"], "storyboard", 3, None])
    def test_a_file_that_is_not_a_mapping_is_refused(self, tmp_path: Path, content: JsonValue) -> None:
        with pytest.raises(ValueError, match="mapping"):
            Storyboard.read(self._write(tmp_path, content))

    @pytest.mark.parametrize(
        "keys",
        [
            ("version",),
            ("typing-ms",),
            ("short-cut",),
            ("style",),
            ("scenes",),
            ("short-cut", "start-s"),
            ("short-cut", "end-s"),
            *[("style", key) for key in STYLE_KEYS],
            ("scenes", 1, "id"),
            ("scenes", 1, "kind"),
            ("scenes", 1, "duration-s"),
            ("scenes", 1, "caption"),
            ("scenes", 1, "chapter"),
        ],
    )
    def test_a_missing_required_key_is_refused_by_name(self, tmp_path: Path, keys: KeyPath) -> None:
        path = self._write(tmp_path, self._without(keys))

        with pytest.raises(ValueError, match=rf"\b{keys[-1]}\b"):
            Storyboard.read(path)

    @pytest.mark.parametrize(
        "keys",
        [
            ("surprise",),
            ("short-cut", "surprise"),
            ("style", "surprise"),
            ("scenes", 0, "surprise"),
        ],
    )
    def test_an_unknown_key_is_refused_by_name(self, tmp_path: Path, keys: KeyPath) -> None:
        path = self._write(tmp_path, self._changed(keys, "value"))

        with pytest.raises(ValueError, match="surprise"):
            Storyboard.read(path)

    @pytest.mark.parametrize(
        ("keys", "value"),
        [
            (("version",), 1),
            (("typing-ms",), True),
            (("typing-ms",), "50"),
            (("short-cut",), [4, 19]),
            (("short-cut", "start-s"), True),
            (("short-cut", "end-s"), "19"),
            (("style",), "dark"),
            (("style", "font"), 5),
            (("style", "font-size-px"), True),
            (("style", "font-size-px"), 24.5),
            (("style", "columns"), "100"),
            (("style", "width-px"), True),
            (("style", "height-px"), "1080"),
            (("style", "frame-rate"), True),
            (("style", "prompt"), 1),
            (("scenes",), {"id": "opening"}),
            (("scenes", 1, "id"), 2),
            (("scenes", 1, "kind"), 1),
            (("scenes", 1, "duration-s"), True),
            (("scenes", 1, "duration-s"), "5"),
            (("scenes", 1, "chapter"), 4),
            (("scenes", 1, "command"), 7),
            (("scenes", 0, "card"), 7),
            (("scenes", 1, "topic"), ["version"]),
            (("scenes", 2, "not-live"), False),
        ],
    )
    def test_a_value_of_the_wrong_type_is_refused_by_name(
        self, tmp_path: Path, keys: KeyPath, value: JsonValue
    ) -> None:
        path = self._write(tmp_path, self._changed(keys, value))

        with pytest.raises(ValueError, match=rf"\b{keys[-1]}\b"):
            Storyboard.read(path)

    @pytest.mark.parametrize("caption", ["Print the version", ["Print", 3], [None], {"line": "Print"}])
    def test_a_caption_that_is_not_a_list_of_strings_is_refused(self, tmp_path: Path, caption: JsonValue) -> None:
        path = self._write(tmp_path, self._changed(("scenes", 1, "caption"), caption))

        with pytest.raises(ValueError, match="caption"):
            Storyboard.read(path)

    def test_a_kind_that_is_neither_card_nor_terminal_is_refused(self, tmp_path: Path) -> None:
        path = self._write(tmp_path, self._changed(("scenes", 1, "kind"), "browser"))

        with pytest.raises(ValueError, match="kind"):
            Storyboard.read(path)

    @pytest.mark.parametrize(("index", "key"), [(1, "command"), (0, "card")])
    def test_a_scene_without_what_its_kind_shows_is_refused(self, tmp_path: Path, index: int, key: str) -> None:
        path = self._write(tmp_path, self._without(("scenes", index, key)))

        with pytest.raises(ValueError, match=rf"\b{key}\b"):
            Storyboard.read(path)

    def test_two_scenes_sharing_an_id_are_refused(self, tmp_path: Path) -> None:
        path = self._write(tmp_path, self._changed(("scenes", 3, "id"), "version"))

        with pytest.raises(ValueError, match=r"\bid\b"):
            Storyboard.read(path)

    @pytest.mark.parametrize(
        ("keys", "value"),
        [
            (("style", "font-size-px"), 10),
            (("style", "columns"), 500),
            (("style", "frame-rate"), 0),
            (("typing-ms",), 900),
            (("scenes", 1, "duration-s"), 0.5),
            (("short-cut", "end-s"), 1),
        ],
    )
    def test_a_value_out_of_its_bounds_is_still_read(self, tmp_path: Path, keys: KeyPath, value: JsonValue) -> None:
        storyboard = Storyboard.read(self._write(tmp_path, self._changed(keys, value)))

        assert len(storyboard.scenes) == 4
