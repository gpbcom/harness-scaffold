from __future__ import annotations

# Standard library imports
import re
import subprocess
import tomllib
from pathlib import Path
from typing import ClassVar, List, Tuple, Type

# Third-party imports
import yaml
from pathspec.gitignore import GitIgnoreSpec
from pydantic import JsonValue

Built = Tuple[subprocess.CompletedProcess[str], Path]


class TestDocumentationSite:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]
    MANUAL_PAGES: ClassVar[List[str]] = [
        "manual/index.md",
        "manual/install.md",
        "manual/f01-project-setup.md",
        "manual/f02-project-adoption.md",
        "manual/f03-harness-lifecycle.md",
        "manual/f04-specifications.md",
        "manual/f05-tickets.md",
        "manual/f06-board-gitflow-and-release.md",
        "manual/f07-rules-and-enforcement.md",
        "manual/f08-qa-persona-fleet.md",
        "manual/f09-team-collaboration.md",
        "manual/f10-ui-mock-ups-and-screenshots.md",
        "manual/f11-requirements-interview.md",
    ]
    TECHNICAL_PAGES: ClassVar[List[str]] = [
        "technical/architecture.md",
        "technical/layout.md",
        "technical/configuration.md",
        "technical/coding-rules.md",
        "technical/parity.md",
        "technical/interfaces/language-pack.md",
        "technical/interfaces/git-host.md",
        "technical/interfaces/pm-tool.md",
        "technical/interfaces/ai-tool.md",
        "technical/interfaces/capture.md",
        "technical/guides/pack.md",
        "technical/guides/adapter.md",
    ]
    HEAD_TO_HEAD_PAGES: ClassVar[List[str]] = ["head-to-head/result.md"]
    BENCHMARK_PAGES: ClassVar[List[str]] = ["benchmark/index.md"]
    DEMO_PAGES: ClassVar[List[str]] = ["demo/index.md"]
    SECTIONS: ClassVar[List[str]] = [
        "Home",
        "User manual",
        "Technical documentation",
        "Head-to-head",
        "Benchmark",
        "Demo",
    ]

    def _env(self, reader: yaml.SafeLoader, node: yaml.Node) -> JsonValue:
        assert isinstance(node, yaml.SequenceNode)
        return {"env": reader.construct_sequence(node)}

    def _loader(self) -> Type[yaml.SafeLoader]:
        loader: Type[yaml.SafeLoader] = type("SiteLoader", (yaml.SafeLoader,), {})
        loader.add_constructor("!ENV", self._env)
        loader.add_multi_constructor("tag:yaml.org,2002:python/name:", lambda reader, name, node: name)
        return loader

    def _get(self, *keys: str) -> JsonValue:
        with open(self.ROOT / "mkdocs.yml", encoding="utf-8") as handle:
            value: JsonValue = yaml.load(handle, Loader=self._loader())
        for key in keys:
            assert isinstance(value, dict), key
            value = value[key]
        return value

    def _nav(self) -> List[JsonValue]:
        nav = self._get("nav")
        assert isinstance(nav, list)
        return nav

    def _paths(self, item: JsonValue) -> List[str]:
        if isinstance(item, str):
            return [item]
        if isinstance(item, dict):
            return [path for value in item.values() for path in self._paths(value)]
        if isinstance(item, list):
            return [path for entry in item for path in self._paths(entry)]
        return []

    def test_the_configuration_loads_with_its_env_and_python_name_tags(self) -> None:
        assert isinstance(self._get(), dict)

    def test_the_site_has_its_published_address(self) -> None:
        assert self._get("site_url") == "https://gpbcom.github.io/harness-scaffold/"

    def test_the_theme_fetches_no_third_party_font(self) -> None:
        assert self._get("theme", "font") is False

    def test_the_copyright_is_read_from_the_environment_with_a_default(self) -> None:
        assert self._get("copyright") == {"env": ["HSCAFFOLD_SITE_COPYRIGHT", "Harness-Scaffold, development version"]}

    def test_mermaid_fences_are_rendered_by_superfences(self) -> None:
        extensions = self._get("markdown_extensions")
        assert isinstance(extensions, list)
        fences = [
            entry["pymdownx.superfences"]
            for entry in extensions
            if isinstance(entry, dict) and "pymdownx.superfences" in entry
        ]
        assert fences == [
            {
                "custom_fences": [
                    {"name": "mermaid", "class": "mermaid", "format": "pymdownx.superfences.fence_code_format"}
                ]
            }
        ]

    def test_the_site_has_its_identity(self) -> None:
        assert self._get("site_name") == "Harness-Scaffold"
        assert self._get("repo_url") == "https://github.com/gpbcom/harness-scaffold"
        assert self._get("docs_dir") == "docs"

    def test_the_theme_is_material_with_the_search_plugin(self) -> None:
        assert self._get("theme", "name") == "material"
        plugins = self._get("plugins")
        assert isinstance(plugins, list)
        names: List[str] = []
        for entry in plugins:
            if isinstance(entry, dict):
                names.extend(entry)
            elif isinstance(entry, str):
                names.append(entry)
        assert "search" in names

    def test_the_validation_levels_warn(self) -> None:
        assert self._get("validation", "nav", "omitted_files") == "warn"
        assert self._get("validation", "nav", "not_found") == "warn"
        assert self._get("validation", "links", "not_found") == "warn"
        assert self._get("validation", "links", "anchors") == "warn"

    def test_the_navigation_is_exactly_the_planned_one(self) -> None:
        nav = self._nav()
        sections = []
        for entry in nav:
            assert isinstance(entry, dict)
            sections.append(next(iter(entry)))
        assert sections == self.SECTIONS
        assert self._paths(nav[0]) == ["index.md"]
        assert self._paths(nav[1]) == self.MANUAL_PAGES
        adapters = sorted(
            path.relative_to(self.ROOT / "docs").as_posix()
            for path in (self.ROOT / "docs" / "technical" / "adapters").glob("*.md")
        )
        assert self._paths(nav[2]) == ["technical/index.md", *self.TECHNICAL_PAGES, *adapters]
        assert self._paths(nav[3]) == self.HEAD_TO_HEAD_PAGES
        assert self._paths(nav[4]) == self.BENCHMARK_PAGES
        assert self._paths(nav[5]) == self.DEMO_PAGES

    def test_every_navigation_page_exists_and_starts_with_a_title(self) -> None:
        for path in self._paths(self._nav()):
            page = self.ROOT / "docs" / path
            assert page.is_file(), path
            with open(page, encoding="utf-8") as handle:
                assert handle.readline().startswith("# "), path

    def test_the_build_exits_zero_without_a_warning(self, built_site: Built) -> None:
        result, _ = built_site
        assert result.returncode == 0, result.stderr
        for line in (result.stdout + result.stderr).splitlines():
            assert "WARNING" not in line, line

    def test_each_manual_page_is_built_at_its_html_path(self, built_site: Built) -> None:
        _, site = built_site
        expected = [site / "index.html", site / "technical" / "index.html", site / "manual" / "index.html"]
        for path in self.MANUAL_PAGES[1:]:
            expected.append(site / "manual" / Path(path).stem / "index.html")
        missing = [str(page) for page in expected if not page.is_file()]
        assert missing == []

    def test_the_specifications_and_tickets_are_not_in_the_site(self, built_site: Built) -> None:
        _, site = built_site
        assert site.is_dir()
        assert not (site / "specs").exists()
        assert not (site / "tickets").exists()

    def test_the_head_to_head_result_is_not_excluded(self) -> None:
        excluded = self._get("exclude_docs")
        assert isinstance(excluded, str)
        matching = [
            line
            for line in excluded.splitlines()
            if GitIgnoreSpec.from_lines([line]).match_file(self.HEAD_TO_HEAD_PAGES[0])
        ]
        assert matching == []

    def test_the_head_to_head_result_is_built_and_its_method_readme_is_not(self, built_site: Built) -> None:
        _, site = built_site
        assert (site / "head-to-head" / "result" / "index.html").is_file()
        assert not (site / "head-to-head" / "index.html").exists()

    def test_the_benchmark_page_is_not_excluded(self) -> None:
        excluded = self._get("exclude_docs")
        assert isinstance(excluded, str)
        matching = [
            line
            for line in excluded.splitlines()
            if GitIgnoreSpec.from_lines([line]).match_file(self.BENCHMARK_PAGES[0])
        ]
        assert matching == []

    def test_the_benchmark_page_and_its_charts_are_built(self, built_site: Built) -> None:
        _, site = built_site
        with open(self.ROOT / "docs" / "benchmark" / "index.md", encoding="utf-8") as handle:
            targets = re.findall(r'(?:\]\(|\bsrc(?:set)?=")(chart/[^)\s"#]+\.svg)', handle.read())
        charts = site / "benchmark" / "chart"
        expected = [site / "benchmark" / "index.html", charts / "matrix.svg"]
        expected.extend(site / "benchmark" / target for target in targets)
        missing = [str(path) for path in expected if not path.is_file()]
        assert missing == []
        themed = [path.name for path in charts.iterdir() if path.name.endswith(("-light.svg", "-dark.svg"))]
        assert themed == []

    def test_every_image_of_the_benchmark_page_has_a_text_alternative(self, built_site: Built) -> None:
        _, site = built_site
        with open(site / "benchmark" / "index.html", encoding="utf-8") as handle:
            images = re.findall(r'<img\b(?:[^>"]|"[^"]*")*>', handle.read())
        assert images
        missing = [image for image in images if not re.search(r'\salt="[^"]*[^"\s][^"]*"', image)]
        assert missing == []

    def test_the_demo_page_is_not_excluded(self) -> None:
        excluded = self._get("exclude_docs")
        assert isinstance(excluded, str)
        matching = [
            line for line in excluded.splitlines() if GitIgnoreSpec.from_lines([line]).match_file(self.DEMO_PAGES[0])
        ]
        assert matching == []

    def test_the_demo_page_its_poster_and_its_captions_are_built(self, built_site: Built) -> None:
        _, site = built_site
        demo = site / "demo"
        expected = [demo / "index.html", demo / "poster.svg", demo / "hscaffold-demo.vtt"]
        missing = [str(path) for path in expected if not path.is_file()]
        assert missing == []
        with open(demo / "index.html", encoding="utf-8") as handle:
            videos = re.findall(r'<video\b(?:[^>"]|"[^"]*")*>', handle.read())
        assert any(re.search(r'\sposter="poster\.svg"', video) for video in videos), videos

    def test_every_image_of_the_demo_page_has_a_text_alternative(self, built_site: Built) -> None:
        _, site = built_site
        with open(site / "demo" / "index.html", encoding="utf-8") as handle:
            images = re.findall(r'<img\b(?:[^>"]|"[^"]*")*>', handle.read())
        assert images
        missing = [image for image in images if not re.search(r'\salt="[^"]*[^"\s][^"]*"', image)]
        assert missing == []

    def test_the_demo_page_is_built_without_a_rendered_video(self, built_site: Built) -> None:
        result, site = built_site
        assert not (site / "demo" / "hscaffold-demo.mp4").exists()
        assert result.returncode == 0, result.stderr
        assert (site / "demo" / "index.html").is_file()

    def test_the_home_page_names_the_project_version(self) -> None:
        with open(self.ROOT / "pyproject.toml", "rb") as handle:
            version = tomllib.load(handle)["project"]["version"]
        with open(self.ROOT / "docs" / "index.md", encoding="utf-8") as handle:
            assert f"Harness-Scaffold {version}" in handle.read()

    def test_the_logo_of_the_site_is_the_logo_mark(self, built_site: Built) -> None:
        _, site = built_site
        logo = self._get("theme", "logo")
        assert isinstance(logo, str)
        built = site / logo
        assert built.is_file()
        assert built.read_bytes() == (self.ROOT / "assets" / "logo-mark.svg").read_bytes()

    def test_the_dev_group_holds_mkdocs_and_its_material_theme(self) -> None:
        with open(self.ROOT / "pyproject.toml", "rb") as handle:
            dev = tomllib.load(handle)["dependency-groups"]["dev"]
        names: List[str] = []
        for entry in dev:
            name = entry
            for mark in "<>=!~;[ ":
                name = name.split(mark)[0]
            names.append(name)
        assert "mkdocs" in names
        assert "mkdocs-material" in names

    def test_the_built_site_is_ignored_by_git(self) -> None:
        with open(self.ROOT / ".gitignore", encoding="utf-8") as handle:
            assert "/site/" in handle.read().splitlines()
