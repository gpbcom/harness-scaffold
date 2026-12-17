from __future__ import annotations

import socket
import threading
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import pytest

from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.module.spec.check.structure.reference.link import SpecLinkCheck
from hscaffold.module.spec.tree.tree import SpecTree


class TestSpecLinkCheck:
    PAGE = "area/br-f4-01-rule.md"

    @staticmethod
    def build(root: Path, files: Dict[str, Union[str, bytes]]) -> SpecTree:
        folder = root / "specs"
        folder.mkdir(parents=True, exist_ok=True)
        for relative, content in files.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.write_text(content, encoding="utf-8")
        tree = SpecTree(folder)
        for path in sorted(folder.rglob("*.md")):
            tree.add(path)
        return tree

    def judge(
        self, root: Path, body: str, extra: Optional[Dict[str, Union[str, bytes]]] = None
    ) -> List[Tuple[str, int, SpecCheckName, str]]:
        files: Dict[str, Union[str, bytes]] = {f"specs/{self.PAGE}": f"# Page\n\n{body}\n"}
        files.update(extra or {})
        tree = self.build(root, files)
        return [(f.page, f.line, f.check, f.message) for f in SpecLinkCheck().check(tree)]

    def test_the_check_is_named_links(self) -> None:
        assert SpecLinkCheck.NAME == SpecCheckName.LINKS

    def test_a_link_to_an_existing_page_is_accepted(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](other.md)", {"specs/area/other.md": "# Other\n"}) == []

    def test_a_missing_file_is_reported_at_its_line(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](missing.md)") == [
            (self.PAGE, 3, SpecCheckName.LINKS, "missing.md does not exist.")
        ]

    def test_a_missing_anchor_is_reported_at_its_line(self, tmp_path: Path) -> None:
        extra: Dict[str, Union[str, bytes]] = {"specs/area/other.md": "# Other\n\n## Real\n"}
        assert self.judge(tmp_path, "[x](other.md#nope)", extra) == [
            (self.PAGE, 3, SpecCheckName.LINKS, "The anchor #nope of other.md does not exist.")
        ]

    def test_an_existing_anchor_is_accepted(self, tmp_path: Path) -> None:
        extra: Dict[str, Union[str, bytes]] = {"specs/area/other.md": "# Other\n\n## Real Part\n"}
        assert self.judge(tmp_path, "[x](other.md#real-part)", extra) == []

    def test_an_anchor_of_the_same_page_is_accepted(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "## Here\n\n[x](#here)") == []

    def test_a_missing_anchor_of_the_same_page_is_reported(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](#nope)") == [
            (self.PAGE, 3, SpecCheckName.LINKS, "The anchor #nope does not exist.")
        ]

    def test_an_explicit_html_anchor_is_accepted(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, '<a id="custom"></a>\n\n[x](#custom)') == []

    def test_a_percent_encoded_target_is_decoded(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](my%20file.md)", {"specs/area/my file.md": "# Mine\n"}) == []

    def test_a_percent_encoded_anchor_is_decoded(self, tmp_path: Path) -> None:
        extra: Dict[str, Union[str, bytes]] = {"specs/area/other.md": "# Other\n\n## Real Part\n"}
        assert self.judge(tmp_path, "[x](other.md#real%2Dpart)", extra) == []

    def test_an_anchor_written_with_a_variation_selector_is_accepted(self, tmp_path: Path) -> None:
        extra: Dict[str, Union[str, bytes]] = {"specs/area/other.md": "# Other\n\n## Section\n"}
        assert self.judge(tmp_path, "[x](other.md#sec️tion)", extra) == []

    def test_a_link_to_a_folder_is_accepted(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](sub/)", {"specs/area/sub/other.md": "# Other\n"}) == []

    def test_a_link_to_an_image_is_accepted(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](pic.png)", {"specs/area/pic.png": b"\x89PNG"}) == []

    def test_a_link_to_a_file_outside_the_specifications_folder_is_accepted(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](../../src/code.py)", {"src/code.py": "x = 1\n"}) == []

    def test_a_missing_file_outside_the_specifications_folder_is_reported(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](../../src/gone.py)") == [
            (self.PAGE, 3, SpecCheckName.LINKS, "../../src/gone.py does not exist.")
        ]

    def test_an_anchor_of_a_markdown_file_outside_the_tree_is_judged(self, tmp_path: Path) -> None:
        extra: Dict[str, Union[str, bytes]] = {"outside.md": "# Outside\n\n## Real\n"}
        assert self.judge(tmp_path, "[x](../../outside.md#real)", extra) == []
        assert self.judge(tmp_path, "[x](../../outside.md#nope)", extra) == [
            (self.PAGE, 3, SpecCheckName.LINKS, "The anchor #nope of ../../outside.md does not exist.")
        ]

    def test_an_unreadable_markdown_file_outside_the_tree_has_no_anchor(self, tmp_path: Path) -> None:
        extra: Dict[str, Union[str, bytes]] = {"outside.md": b"\xff\xfe\x00bad"}
        assert self.judge(tmp_path, "[x](../../outside.md#real)", extra) == [
            (self.PAGE, 3, SpecCheckName.LINKS, "The anchor #real of ../../outside.md does not exist.")
        ]

    def test_an_anchor_on_a_file_that_is_not_markdown_is_not_judged(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](code.py#L10)", {"specs/area/code.py": "x = 1\n"}) == []

    @pytest.mark.parametrize(
        "target",
        [
            "https://example.invalid/page",
            "http://example.invalid/page",
            "mailto:someone@example.invalid",
            "//host/path",
            "/absolute/path",
        ],
    )
    def test_a_target_with_a_scheme_or_an_absolute_path_is_left_alone(self, tmp_path: Path, target: str) -> None:
        assert self.judge(tmp_path, f"[x]({target})") == []

    def test_a_link_in_code_is_left_alone(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "`[x](missing.md)`\n\n```\n[y](gone.md)\n```") == []

    def test_a_broken_link_in_a_readme_is_reported(self, tmp_path: Path) -> None:
        tree = self.build(tmp_path, {"specs/area/README.md": "# Area\n\n[x](missing.md)\n"})
        found = [(f.page, f.line, f.check, f.message) for f in SpecLinkCheck().check(tree)]
        assert found == [("area/README.md", 3, SpecCheckName.LINKS, "missing.md does not exist.")]

    def test_a_remote_link_is_never_fetched(self, tmp_path: Path) -> None:
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        listener.bind(("127.0.0.1", 0))
        listener.listen(5)
        listener.settimeout(0.2)
        requests: List[int] = []
        stop = threading.Event()

        def serve() -> None:
            while not stop.is_set():
                try:
                    connection, _ = listener.accept()
                except OSError:
                    continue
                requests.append(1)
                connection.close()

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        try:
            port = listener.getsockname()[1]
            assert self.judge(tmp_path, f"[x](http://127.0.0.1:{port}/page)") == []
        finally:
            stop.set()
            thread.join()
            listener.close()
        assert requests == []
