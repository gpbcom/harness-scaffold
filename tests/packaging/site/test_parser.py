from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType
from typing import List

import pytest


class TestLinkParser:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging" / "site" / "parser.py"

    def _module(self) -> ModuleType:
        """Load the module by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("parser", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _links(self, html: str) -> List[str]:
        parser = self._module().LinkParser()
        parser.feed(html)
        parser.close()
        return list(parser.links)

    def test_the_tags_name_the_attribute_that_holds_their_link(self) -> None:
        assert self._module().LinkParser.TAGS == {"a": "href", "link": "href", "img": "src", "script": "src"}

    def test_a_new_parser_has_collected_no_link(self) -> None:
        assert self._module().LinkParser().links == []

    @pytest.mark.parametrize(
        ("html", "expected"),
        [
            ('<a href="guide/">Guide</a>', ["guide/"]),
            ('<link rel="stylesheet" href="assets/site.css">', ["assets/site.css"]),
            ('<img src="assets/logo.png" alt="Logo">', ["assets/logo.png"]),
            ('<script src="assets/site.js"></script>', ["assets/site.js"]),
            ('<img src="assets/logo.png"/>', ["assets/logo.png"]),
            ('<A HREF="Guide.html">Guide</A>', ["Guide.html"]),
        ],
    )
    def test_the_link_of_a_listed_element_is_collected(self, html: str, expected: List[str]) -> None:
        assert self._links(html) == expected

    def test_links_are_collected_in_document_order_repeats_included(self) -> None:
        html = (
            '<html><head><link href="a.css"><script src="b.js"></script></head>'
            '<body><a href="c.html">c</a><img src="d.png"><a href="c.html">again</a></body></html>'
        )

        assert self._links(html) == ["a.css", "b.js", "c.html", "d.png", "c.html"]

    @pytest.mark.parametrize(
        "html",
        [
            '<div href="a.html"></div>',
            '<iframe src="a.html"></iframe>',
            '<source src="a.mp4">',
            '<a src="a.html">a</a>',
            '<img href="a.png">',
            '<a name="top" data-href="a.html">a</a>',
            "<a>nowhere</a>",
            "<a href>nowhere</a>",
            "<img src>",
        ],
    )
    def test_other_elements_other_attributes_and_attributes_with_no_value_are_ignored(self, html: str) -> None:
        assert self._links(html) == []

    def test_only_the_attribute_of_the_tag_is_taken_from_a_start_tag(self) -> None:
        parser = self._module().LinkParser()

        parser.handle_starttag("a", [("class", "button"), ("href", "a.html"), ("title", "A")])
        parser.handle_starttag("a", [("href", None)])
        parser.handle_starttag("p", [("href", "b.html")])

        assert parser.links == ["a.html"]
