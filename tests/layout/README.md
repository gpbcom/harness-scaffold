<p align="center">
  <h1 align="center">🗂️ <code>layout/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The layout tests</b> prove that the repository is laid out as its specification says: every folder of the layout
  exists with its <code>README.md</code>, every package is a Python package, the licence and the GitHub topics are the
  ones decided, pytest and Ruff are configured as <code>AGENT.md</code> needs, the <b>root README</b> keeps the shape of
  SimpleERP's (REQ-T11-01), the <b>documentation site</b> builds without a warning, the <b>published benchmark</b> keeps
  its data, its charts and its page in step with the head-to-head (REQ-T11-10), and the <b>user manual</b> runs its
  own commands and documents every command and option of <code>hscaffold --help</code>.
</p>

> [!NOTE]
> **Status:** all of these tests run today. The list of packages in `test_repository_layout.py` is written by hand: a
> package added to the engine is added to it by the ticket that creates the package.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

The folder holds the layout tests, the tests of the technical documentation and the tests of the user manual. The layout tests read the repository tree
and its configuration files (`pyproject.toml`, `mkdocs.yml`, `.gitignore`, `LICENSE`, `.github/repository.yaml`,
`README.md`). The technical tests read the pages of `docs/technical/` and the source of the abstract classes they
describe, and import only the few engine models that the interface pages name. They are part of the `checks` job of
[`ci.yml`](../../.github/workflows/README.md), so a missing README, a broken site or a stale technical page fails a pull
request on every system CI runs.

| Delivers | Specification |
| --- | --- |
| The layout of the repository, folder by folder | [Repository layout](../../docs/specs/03-technical/repository-layout.md) |
| The layers and the one-class-per-entity layout | [D54](../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) |
| Pydantic validators written without `@classmethod` | D37, in [`AGENT.md`](../../AGENT.md) |
| Technical documentation pages, checked against the code | [REQ-T11-04](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md) |
| READMEs in the shape of SimpleERP's, with a README check (criterion 6) | [REQ-T11-01](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md) |
| The logo is provided by the owner, and the tests check its files | [D23](../../docs/specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md) |
| The user manual: its pages, its console transcripts and its coverage of the help | [REQ-T11-03](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md) |
| The published benchmark: its data, its charts, its page and its claims, checked against the head-to-head result | [REQ-T11-10](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md) |

## 💼 Business logic

- **Every folder explains itself.** A person arriving in any folder of the layout finds its `README.md`. The test lists
  the 37 packages of `src/hscaffold/` that the layout names and 13 other folders (`tests`, `tests/convention`,
  `tests/contract`, `tests/e2e`, `tests/layout`, `packaging`, `docs`, `docs/specs`, `docs/manual`, `docs/technical`,
  `docs/tickets`, `assets`, `.github/workflows`).
- **A package is a package.** Each of the 37 has an `__init__.py`.
- **The licence is Apache-2.0** (`LICENSE` holds "Apache License" and "Version 2.0, January 2004"), and the GitHub
  settings in `.github/repository.yaml` hold 20 topics, including `sdlc`, `bmad-method` and `spec-driven-development`.
- **Two folders may each hold a `test_enums.py`.** pytest is told to import test files by path
  (`--import-mode=importlib` in `addopts`), since `tests/` has no `__init__.py`.
- **A validator takes `cls` without `@classmethod`.** Ruff's `pep8-naming` lists `pydantic.field_validator` and
  `pydantic.model_validator` as class-method decorators (D37).
- **The root README keeps one shape**, so the first thing a visitor reads is the same on every release.
- **The root README keeps one shape**, checked by the layout tests. The folder READMEs follow the readme skill, and
  `readmes.py check` of the harness lists each gap in them, printing nothing when they are clean.
- **The documentation site builds with `--strict`**, and leaves the specifications and the tickets out.
- **The specifications name only what exists.** Every page of `docs/specs/` is read: a path under `src/hscaffold/`,
  `tests/` or `packaging/`, a `hscaffold` command and a configuration key must exist in the code, unless the page marks
  it as not built (`**Built:**`), it is in an example, or it is in a roadmap row of a ticket that is not done. A mark
  that names something the code has is reported too.
- **The manual shows what the program does.** Each command of a `console` block runs on a sample project, and its output
  is the one the page shows, after the volatile parts are masked. Every command and option of `hscaffold --help` appears
  in the manual.
- **The published benchmark matches its data.** The page and its charts are written from `docs/benchmark/benchmark.yaml`
  and the head-to-head result, so a stale page, a cell without its source or date, or a line that claims the engine
  beats a contender the data names fails the test. Every such line of the README and `docs/` is reported, with no
  result consulted.
- **The technical pages match the code.** The interface pages of `docs/technical/interfaces/` list the signatures of
  their abstract class, so a change to the class that its page does not follow fails the test, and every page keeps its
  links and its names true.

## ⚙️ How it works

```mermaid
flowchart LR
    pytest[pytest tests/layout] --> files[Reads files of the repository root]
    files --> layout[test_repository_layout: READMEs, __init__.py, LICENSE, topics]
    files --> pyproject[pyproject.toml: pytest and ruff settings]
    files --> readme[documentation/readme: README.md of the root and of the folders]
    readme --> check[ReadmeCheck: header, sections, steps, diagram, footer, links]
    check --> mermaid[MermaidBlock: parse of each Mermaid fence]
    readme --> quick[TestQuickStart: install commands and the hscaffold command]
    readme --> logo[TestLogo: the SVG files of assets]
    files --> site[documentation/test_site: mkdocs.yml]
    site --> build[built_site: python -m mkdocs build --strict]
    build --> html[(temporary site folder)]
    files --> technical[documentation/technical: pages of docs/technical]
    technical --> signature[InterfaceSignature: signatures of the abstract classes]
    technical --> links[Links, paths and names of each page]
    files --> manual[documentation/manual: pages of docs/manual]
    manual --> transcript[ManualTranscript: console blocks of each page]
    transcript --> sandbox[ManualSandbox: sample project, installed hscaffold]
    sandbox --> mask[OutputMask: volatile parts of the output]
    mask --> run[TestManualRun: each command against its shown output]
    manual --> help[CommandTree: commands and options of hscaffold --help]
    help --> coverage[TestManualHelpCoverage: each one is in the manual]
    manual --> chapters[TestManualChapters, TestInstallPage, TestManualCredentials, TestManualNavigation]
    files --> spec[documentation/spec: pages of docs/specs]
    spec --> drift[SpecDrift: paths, commands and configuration keys against the code]
    files --> benchmark[documentation/benchmark: docs/benchmark and the head-to-head result]
    benchmark --> bcheck[BenchmarkCheck: the rules of REQ-T11-10 in order]
    bcheck --> rules[rule/: evidence, measure, only, fit, link, prose and order]
    benchmark --> render[render/: BenchmarkPage, BenchmarkTable, BenchmarkChart and the tool sections]
    benchmark --> content[TestPublishedBenchmark: the content of the page against its data]
    render --> charts[ScoreGrid, ScoreBar, ScorePalette and LabelLayout: one SVG per chart on a light background]
    render --> rendered[TestBenchmarkRender: the page rewritten from the data]
```

| File | Class | Tests | What it proves |
| --- | --- | --- | --- |
| [`test_repository_layout.py`](test_repository_layout.py) | `TestRepositoryLayout` | `test_every_folder_of_the_layout_exists_with_its_readme`, `test_every_folder_of_the_package_is_a_python_package` (one per folder of its lists), `test_the_licence_is_the_apache_licence_2_0`, `test_the_repository_settings_hold_twenty_topics` | The folders and README files above, the `__init__.py` of each of the 37 packages, the licence text and the 20 topics of `.github/repository.yaml` (counted as the lines starting with two spaces and `- `) |
| [`test_pytest_settings.py`](test_pytest_settings.py) | `TestPytestSettings` | `test_test_files_are_imported_by_path` | `--import-mode=importlib` is in the `addopts` of `[tool.pytest.ini_options]` |
| [`test_ruff_settings.py`](test_ruff_settings.py) | `TestRuffSettings` | `test_both_pydantic_validators_take_cls_without_a_classmethod` | `pydantic.field_validator` and `pydantic.model_validator` are in `lint.pep8-naming.classmethod-decorators` |
| [`documentation/readme/test_readme.py`](documentation/readme/test_readme.py) | `TestRootReadme` | the tests of the root README | See below |
| [`documentation/readme/test_quickstart.py`](documentation/readme/test_quickstart.py) | `TestQuickStart` | the tests of the Quick start | See below |
| [`documentation/readme/test_logo.py`](documentation/readme/test_logo.py) | `TestLogo` | the tests of the logo files | See below |
| [`documentation/readme/check/test_check.py`](documentation/readme/check/test_check.py) | `TestReadmeCheck` | the README check, on sample READMEs | See below |
| [`documentation/readme/mermaid/test_mermaid.py`](documentation/readme/mermaid/test_mermaid.py) | `TestMermaidBlock` | the Mermaid parse, on sample blocks | See below |
| [`documentation/test_site.py`](documentation/test_site.py) | `TestDocumentationSite` | twelve tests | See below |
| [`documentation/conftest.py`](documentation/conftest.py) | none | fixture `built_site` | Runs `python -m mkdocs build --strict --config-file mkdocs.yml --site-dir <temporary>` once per session, from the repository root, with a 240 second timeout, and gives its `CompletedProcess` and the site folder |
| [`documentation/technical/test_architecture.py`](documentation/technical/test_architecture.py) | `TestTechnicalPages` | the architecture, layout, configuration and coding rules pages | See below |
| [`documentation/technical/test_interface.py`](documentation/technical/test_interface.py) | `TestInterfacePages` | the four interface pages | See below |
| [`documentation/technical/test_link.py`](documentation/technical/test_link.py) | `TestTechnicalLinks` | every page of `docs/technical/` | See below |
| [`documentation/technical/page/test_page.py`](documentation/technical/page/test_page.py) | `TestTechnicalPage` | the reader of one page | The reader of [`page.py`](documentation/technical/page/page.py) returns the title, the headings outside fences, a section, the blocks of a language, a table, the links and the names in backticks, and it reports a broken relative link or repository URL |
| [`documentation/technical/signature/test_signature.py`](documentation/technical/signature/test_signature.py) | `TestInterfaceSignature` | the signature comparison | See below |
| [`documentation/spec/test_drift.py`](documentation/spec/test_drift.py) | `TestSpecDrift` | every page of `docs/specs/`, and sample pages | No page names a path, a command or a configuration key the code lacks without marking it, and no mark is stale (classes `SpecDrift`, `SpecPage`, `EngineCommands`, `ConfigKeys`) |
| [`documentation/benchmark/check.py`](documentation/benchmark/check.py) | `BenchmarkCheck` | `TestBenchmarkCheck` | Lists every problem of the published benchmark, in the order of the prose below: the data, its charts and its page, the claims, the links and the prose |
| [`documentation/benchmark/test_benchmark.py`](documentation/benchmark/test_benchmark.py) | `TestBenchmarkCheck` | the check, on the clean benchmark and on each broken fixture | The clean benchmark has no problem, and each broken fixture fails its rule once and names its file |
| [`documentation/benchmark/test_render.py`](documentation/benchmark/test_render.py) | `TestBenchmarkRender` | the rendering, on the clean benchmark | Rendering the same data twice gives the same bytes, and the page is rewritten only when `HSCAFFOLD_BENCHMARK_RENDER=1` is set |
| [`documentation/benchmark/test_content.py`](documentation/benchmark/test_content.py) | `TestPublishedBenchmark` | the content of the page and its data | The sections of the page come in order, each source was read from 3 December to the page date, the weak points are framed, and the page and its data hold no private framing and no em dash |
| [`documentation/benchmark/data/`](documentation/benchmark/data/) | `Benchmark`, `Cell`, `Contender`, `Criterion`, `Source` | none (data holders) | The published benchmark as `docs/benchmark/benchmark.yaml` states it: its contenders, its criteria, and each cell with its score, its words and its sources |
| The screencast, rendered from a script: its storyboard, tape, captions, cards, text record and cuts | [REQ-T11-09](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-09-a-promotional-screencast-rendered-from-a-script.md) |
| [`documentation/benchmark/data/section/`](documentation/benchmark/data/section/) | `Combination`, `Context`, `Figure`, `Need`, `Profile` | none (data holders) | The optional sections of the data file as they are read: the tools used together, the contexts, the measured figures, the needs another tool fits better and the profile of each contender but the engine (REQ-T11-10) |
| [`documentation/benchmark/schema/`](documentation/benchmark/schema/) | `BenchmarkFile` | `TestBenchmarkFile` | Reads and validates `docs/benchmark/benchmark.yaml` (D38 kebab-case keys) |
| [`documentation/benchmark/schema/field/`](documentation/benchmark/schema/field/) | `YamlFields` | `TestYamlFields` | The checks of the raw YAML values, written once for every reader of the benchmark data |
| [`documentation/benchmark/schema/section/`](documentation/benchmark/schema/section/) | `BenchmarkSections` | `TestBenchmarkSections` | Reads the optional sections of `docs/benchmark/benchmark.yaml` (D38) |
| [`documentation/benchmark/result/`](documentation/benchmark/result/) | `HeadToHeadResult` | `TestHeadToHeadResult` | Reads the head-to-head result page back, for the criteria the page compares with it |
| [`documentation/benchmark/render/table/`](documentation/benchmark/render/table/) | `BenchmarkTable` | `TestBenchmarkTable` | Renders the tables and lists of the page in Markdown |
| [`documentation/benchmark/render/chart/`](documentation/benchmark/render/chart/) | `BenchmarkChart` | `TestBenchmarkChart` | Renders every chart of the page (the stacked bars and the score grids) as one SVG each, on its own light background |
| [`documentation/benchmark/render/page/`](documentation/benchmark/render/page/) | `BenchmarkPage` | `TestBenchmarkPage` | Renders the page from the data, among the prose written by hand |
| [`documentation/benchmark/render/palette/`](documentation/benchmark/render/palette/) | `ScorePalette` | `TestScorePalette` | The colours of every chart, each one readable on its own light background (NFR-ACC-07) |
| [`documentation/benchmark/render/label/`](documentation/benchmark/render/label/) | `LabelLayout` | `TestLabelLayout` | The estimated box of each SVG label, so that no two labels overlap |
| [`documentation/benchmark/render/grid/`](documentation/benchmark/render/grid/) | `ScoreGrid` | `TestScoreGrid` | The score grid of one group of criteria, as SVG, with its horizontal wrapped headers |
| [`documentation/benchmark/render/bar/`](documentation/benchmark/render/bar/) | `ScoreBar` | `TestScoreBar` | One stacked bar per scored tool, sorted by ✅, with every count written, as SVG |
| [`documentation/benchmark/render/profile/`](documentation/benchmark/render/profile/) | `ToolProfile` | `TestToolProfile` | The section of one tool, in Markdown: what it is good and bad at |
| [`documentation/benchmark/render/guide/`](documentation/benchmark/render/guide/) | `ToolGuide` | `TestToolGuide` | The guide by context and the combinations of tools, in Markdown |
| [`documentation/benchmark/render/fit/`](documentation/benchmark/render/fit/) | `FitLines` | `TestFitLines` | The lines of "Where others are a better fit", rendered from the needs |
| [`documentation/benchmark/render/evidence/`](documentation/benchmark/render/evidence/) | `EvidenceTable` | `TestEvidenceTable` | The figures behind the design, in Markdown |
| [`documentation/benchmark/rule/order/`](documentation/benchmark/rule/order/) | `ScoreOrder` | `TestScoreOrder` | The order of the score symbols, and the contenders that top a criterion or rank above the engine |
| [`documentation/benchmark/rule/evidence/`](documentation/benchmark/rule/evidence/) | `CellEvidence` | `TestCellEvidence` | Each cell has its sources and its date, no source is later than the benchmark, and each claimed proof exists |
| [`documentation/benchmark/rule/measure/`](documentation/benchmark/rule/measure/) | `MeasuredRow` | `TestMeasuredRow` | The rows the head-to-head measures match its result |
| [`documentation/benchmark/rule/only/`](documentation/benchmark/rule/only/) | `OnlyClaim` | `TestOnlyClaim` | A claim that the engine alone does something is supported by the data |
| [`documentation/benchmark/rule/fit/`](documentation/benchmark/rule/fit/) | `BetterFit` | `TestBetterFit` | The section "Where others are a better fit" covers each criterion where a contender is better |
| [`documentation/benchmark/rule/link/`](documentation/benchmark/rule/link/) | `PrivateLink` | `TestPrivateLink` | The page links no file a reader cannot open (D64) |
| [`documentation/benchmark/rule/prose/`](documentation/benchmark/rule/prose/) | `HandProse` | `TestHandProse` | The prose written by hand has no em dash and no number |
| [`documentation/benchmark/fixture/`](documentation/benchmark/fixture/) | none (broken fixtures, `*.txt`) | used by the tests above | One clean benchmark and one broken fixture per rule, copied without their `.txt` suffix before a test uses them |
| [`documentation/manual/page/page.py`](documentation/manual/page/page.py) | `ManualPage` | `TestManualPage` | Reads one manual page: its title, its sections, its console blocks, its links and the specification paths it names |
| [`documentation/manual/page/test_page.py`](documentation/manual/page/test_page.py) | `TestManualPage` | the reader, on small pages | The reader keeps the title and the sections, skips the fenced blocks and reports a broken link |
| [`documentation/manual/test_chapter.py`](documentation/manual/test_chapter.py) | `TestManualChapters` | the thirteen pages | Each page starts with a title, links its specification, shows a command with what it prints, and holds no em dash or escape character |
| [`documentation/manual/test_install.py`](documentation/manual/test_install.py) | `TestInstallPage` | the install page | The channels, each with its command, then the check of the install and the signing note |
| [`documentation/manual/test_credential.py`](documentation/manual/test_credential.py) | `TestManualCredentials` | the pages that name a credential | A page naming a credential links its specification, points to the keyring, names an environment variable and shows no token |
| [`documentation/manual/test_navigation.py`](documentation/manual/test_navigation.py) | `TestManualNavigation` | the navigation of `mkdocs.yml` | Each page of the manual is in the navigation, and the navigation lists no other page |
| [`documentation/demo/test_demo.py`](documentation/demo/test_demo.py) | `TestDemoSources` | the committed sources of the screencast | See below |
| [`documentation/demo/check.py`](documentation/demo/check.py) | `DemoCheck` | `TestDemoSources` | Lists every problem of the screencast's sources and outputs, for REQ-T11-09 criteria 1 and 5 to 21 |
| [`documentation/demo/test_check.py`](documentation/demo/test_check.py) | `TestDemoCheck` | the check, on the clean sources and on each broken fixture | The clean sources have no problem, and each broken fixture fails its rule once and names its file |
| [`documentation/demo/storyboard/`](documentation/demo/storyboard/) | `Storyboard`, `Scene`, `Style` | `TestStoryboard` | The script of the screencast, read and validated: its scenes, captions, commands and style |
| [`documentation/demo/tape/`](documentation/demo/tape/) | `RecordingTape` | `TestRecordingTape` | The VHS tape of the terminal scenes, generated from the storyboard |
| [`documentation/demo/caption/`](documentation/demo/caption/) | `CaptionTrack`, `Cue` | `TestCaptionTrack` | The WebVTT captions of the storyboard |
| [`documentation/demo/card/`](documentation/demo/card/) | `TitleCard` | `TestTitleCard` | The title cards, as SVG, with their text and colours |
| [`documentation/demo/contrast/`](documentation/demo/contrast/) | `ColourContrast` | `TestColourContrast` | The contrast of the colour pairs of the film |
| [`documentation/demo/record/`](documentation/demo/record/) | `TextRecord`, `RecordEntry` | `TestTextRecord` | The text record of the terminal scenes |
| [`documentation/demo/scan/`](documentation/demo/scan/) | `RecordScan` | `TestRecordScan` | The scan of the text record |
| [`documentation/demo/page/`](documentation/demo/page/) | `DemoPage` | `TestDemoPage` | The site page of the screencast |
| [`documentation/demo/workflow/`](documentation/demo/workflow/) | none | `TestDemoWorkflow` | The workflow `demo.yml`: its triggers, its pinned tools and its steps |
| [`documentation/demo/probe/`](documentation/demo/probe/) | `CutProbe` | `TestCutProbe`, `TestCutRender` | The probe of the two rendered cuts, with the render's own test of them |
| [`documentation/demo/fixture/`](documentation/demo/fixture/) | none (broken fixtures, `*.txt`) | used by the tests above | One clean set of sources and one broken fixture per rule, copied without their `.txt` suffix before a test uses them |
| [`documentation/manual/transcript/transcript.py`](documentation/manual/transcript/transcript.py) | `ManualTranscript` | none (a reader) | Reads the `console` blocks of one page, each command with its expected output (`commands()`), the other programs of those blocks (`foreign()`) and the `hscaffold` lines of its `shell` blocks (`shell_commands()`) |
| [`documentation/manual/transcript/command.py`](documentation/manual/transcript/command.py) | `TranscriptCommand` | none (a data holder) | One command of a block: its page, its line, its text, its arguments and its expected output |
| [`documentation/manual/transcript/test_transcript.py`](documentation/manual/transcript/test_transcript.py) | `TestManualTranscript` | the reader, on small pages | The blocks come in page order, the commands are split as a shell splits them, a block that is not a `hscaffold` command is reported, and an `hscaffold` line in a shell block is reported |
| [`documentation/manual/mask/mask.py`](documentation/manual/mask/mask.py) | `OutputMask` | none (a helper) | Replaces the project folder, the home folder, the version, the times, dates and durations of an output, and reduces each log record to its level and message |
| [`documentation/manual/mask/test_mask.py`](documentation/manual/mask/test_mask.py) | `TestOutputMask` | the mask | Each volatile part is masked, the longer folder first, a log record is reduced to its level and message, and masking twice gives the same text |
| [`documentation/manual/sandbox/sandbox.py`](documentation/manual/sandbox/sandbox.py) | `ManualSandbox` | none (a helper) | The sample project, its `harness.yaml` and its home folder, and the run of the installed `hscaffold` on them, with the caller's settings named in the sandbox dropped, a closed proxy and no AI tool beside Git |
| [`documentation/manual/sandbox/outcome.py`](documentation/manual/sandbox/outcome.py) | `SandboxOutcome` | none (a data holder) | What one run printed: its return code, its standard output and its standard error |
| [`documentation/manual/sandbox/test_sandbox.py`](documentation/manual/sandbox/test_sandbox.py) | `TestManualSandbox` | the sandbox | The sample commit is made once on `main`, the sample has a `harness.yaml` an offline command reads, a run sees no setting of the caller that the sandbox drops, and the version is printed by the installed script |
| [`documentation/manual/run/test_run.py`](documentation/manual/run/test_run.py) | `TestManualRun` | every command of every page | Every `console` block runs `hscaffold`, no `shell` block holds an `hscaffold` line (`ManualTranscript.shell_commands()`), and each command prints what its page shows |
| [`documentation/manual/help/tree.py`](documentation/manual/help/tree.py) | `CommandTree` | none (a helper) | The commands and options of `hscaffold --help`, sorted by path, with the hidden ones left out |
| [`documentation/manual/help/entry.py`](documentation/manual/help/entry.py) | `HelpEntry` | none (a data holder) | One command or group of the help, with its path and its options |
| [`documentation/manual/help/test_tree.py`](documentation/manual/help/test_tree.py) | `TestCommandTree` | the tree | Every visible command and group is an entry, a hidden command is left out, and the help option is never listed |
| [`documentation/manual/help/test_coverage.py`](documentation/manual/help/test_coverage.py) | `TestManualHelpCoverage` | every command and option of the help | Each command appears in the manual, and each option appears beside its command |

### The user manual

`documentation/manual/` checks the pages of `docs/manual/`, the chapters that tell a person how to install and use the
engine ([REQ-T11-03](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md)). A page
shows a command as a `console` block: a line that starts with `$ hscaffold`, then the lines the command prints.

1. **The transcript format.** A `console` fence holds `$ ` and a command, and the lines below it are its expected output,
   up to the closing fence. A `shell` block or a fence inside another block is not a transcript. A line that starts with
   another program than `hscaffold` is reported, so the manual never shows a command the tests cannot run.
   [`ManualTranscript.shell_commands()`](documentation/manual/transcript/transcript.py) returns each line of a shell block
   that starts with `hscaffold`, and `TestManualRun` requires that list to be empty, so a command is written as a
   `console` transcript or as inline code.
2. **The masks.** The output of a run and the expected output are compared after
   [`OutputMask`](documentation/manual/mask/mask.py) has replaced the project folder by `<project>`, the home folder by
   `<home>`, the installed version by `<version>`, a date-time or clock time by `<time>`, a date by `<date>` and a duration
   by `<duration>`. It also reduces each log record of `conf/logger.yaml` to its level and its message, so that a log
   line the page shows compares with the run. A mask changes nothing else, so an output that differs in a word still fails.
3. **The sandbox.** [`ManualSandbox`](documentation/manual/sandbox/sandbox.py) creates a sample Git project with one
   commit on `main`, a home folder of its own, a `harness.yaml` that names no AI coding tool and a plain Git host, and a
   run of the installed `hscaffold` on it. The run drops the caller's `NO_PROXY`, `FORCE_COLOR`, the `GIT_DIR` family and
   the `HSCAFFOLD_*` and `XDG_*` variables, and keeps the other variables of the caller. It sets its own `PATH`, which
   holds the folder of Git alone, its home folder, `NO_COLOR`, `COLUMNS`, a stand-in `HSCAFFOLD_GITHUB_TOKEN`, a closed
   local proxy for `HTTPS_PROXY` and `https_proxy`, and the author and committer of the commit. No AI coding tool is
   reached, and no run reaches the network.
4. **The help.** [`CommandTree`](documentation/manual/help/tree.py) reads the commands and options of `hscaffold --help`,
   and [`TestManualHelpCoverage`](documentation/manual/help/test_coverage.py) fails for each command or option that the
   manual does not name, beside its command.

The rows of the file table above name each file. The pages are read by [`ManualPage`](documentation/manual/page/page.py),
and the other chapter tests check the install channels, the credentials and the navigation of the site.

### The README check

The root README follows the shape of SimpleERP's, as [REQ-T11-01](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md)
asks (criterion 6). The folder READMEs follow the shape of the readme skill
([`.claude/skills/readme/`](../../.claude/skills/readme/SKILL.md)), which `readmes.py check` of the harness verifies.
[`check/check.py`](documentation/readme/check/check.py) holds `ReadmeCheck`, which reads one README outside its code fences and lists each gap as a sentence, in this order:

1. **the header**: a centred block, the logo of `assets/`, one `# ` title, a badge, and a `> [!NOTE]` status callout;
2. **the sections**: the missing sections of the expected list (Table of contents to Licence), then the unexpected ones
   in file order, then the sections out of order;
3. **the Quick start steps**: Prerequisites, Install and First run, missing or out of order;
4. **the diagram**: a Mermaid fence under Architecture;
5. **the footer**: a centred block after the Licence section, which closes the file;
6. **the links**: every relative link and `src` or `href` that names no file or no heading, in line order;
7. **the Mermaid blocks**: each problem that [`mermaid/mermaid.py`](documentation/readme/mermaid/mermaid.py) finds.

`MermaidBlock` parses one block of a fence. It accepts the diagram types of Mermaid (flowchart, graph, sequence, class,
state, entity-relationship, gantt, pie, journey, mindmap, timeline and git graph), and it checks what the parser of each
type would refuse:

- a flowchart or graph needs a direction (`TB`, `TD`, `BT`, `LR` or `RL`), and every line is a node, an edge or a
  statement (`classDef`, `class`, `style`, `linkStyle`, `click`), with its brackets balanced and its `subgraph` closed by
  `end`;
- a sequence diagram closes its `loop`, `alt`, `opt`, `par`, `critical`, `break`, `rect` and `box` blocks, and `else` or
  `and` belong to an `alt` or a `par`;
- a pie or a gantt is checked for its type and its brackets only;
- an empty block, an unknown type, and a line the parser would refuse are each reported with the line of the fence.

The tests of the check are its proof. [`TestRootReadme`](documentation/readme/test_readme.py) runs the check on the root
README and adds what the check does not: the centred header and the logo with its alternative text, the description of
`.github/repository.yaml` as the pitch with its bold key words, the link to SimpleERP, the engine, the packs and the
adapters in the architecture diagram, the link to the documentation site, one roadmap row per phase page, the Python
badge naming the lowest version of `requires-python`, the library badges that name only dependencies, and no em dash.

[`test_quickstart.py`](documentation/readme/test_quickstart.py) holds `TestQuickStart`, the Quick start of the root README. It
proves that each install command of a channel (PyPI, Homebrew, WinGet, Scoop, the shell and PowerShell scripts) is shown,
that the Scoop bucket is added under the name of the program, that the frozen binaries link to the releases page, that
the first-run commands are shown, that `hscaffold --version` prints the version of the project, and that every
`hscaffold` command of the Quick start exists. The last two run the installed console script, and skip when it is not
installed.

[`test_logo.py`](documentation/readme/test_logo.py) holds `TestLogo`. D23 says the owner provides the logo, so the tests
check what its two files must hold: the mark is square, the wordmark is wider than it is high, each file has a glow and
at least three neon colours, the mark has a painted background that covers it, the wordmark writes both words of the
name, and neither file holds a script or links to an external file.

The tests of the two helpers are [`check/test_check.py`](documentation/readme/check/test_check.py), which builds sample
READMEs in a temporary folder and checks each gap and its order, and
[`mermaid/test_mermaid.py`](documentation/readme/mermaid/test_mermaid.py), which checks the accepted and the refused
blocks, and the line each problem names.

### The documentation site

`TestDocumentationSite` reads `mkdocs.yml` and checks that:

- it loads as plain YAML, the site is named `Harness-Scaffold`, its `repo_url` is `https://github.com/gpbcom/harness-scaffold`
  and its `docs_dir` is `docs`;
- the theme is `material` with the `search` plugin, and the four validation levels (`nav.omitted_files`,
  `nav.not_found`, `links.not_found`, `links.anchors`) are `warn`;
- the navigation is exactly Home, User manual, Technical documentation, Head-to-head and Benchmark, in that order, so it
  ends with Benchmark, with `index.md`, the thirteen
  manual pages, `technical/index.md` followed by the new technical pages, the four concept pages (architecture, layout,
  configuration and coding rules), the four interface pages and the two guides (`technical/guides/pack.md` and
  `technical/guides/adapter.md`), then every `technical/adapters/*.md` found on disk, and the Head-to-head section, which
  holds only `head-to-head/result.md`, and the Benchmark section, which holds only `benchmark/index.md`;
- each navigation page exists and starts with a `# ` title;
- the Head-to-head result is not excluded by `exclude_docs` (a gitignore pattern of `mkdocs.yml` must not match it), and
  the build holds `head-to-head/result/index.html` but no `head-to-head/index.html`, so the method README stays out of
  the site;
- the build exits 0 and prints no `WARNING`, each manual page is built at `manual/<page>/index.html`, and `specs/` and
  `tickets/` are absent from the site;
- the site's logo is a byte copy of `assets/logo-mark.svg`;
- the `dev` dependency group holds `mkdocs` and `mkdocs-material`, and `.gitignore` holds `/site/`.

A page added to the manual or to the technical adapters must be added to the navigation of `mkdocs.yml`, or the
navigation test fails (the manual list is written in the test).

The tests of `documentation/site/` run on the built site (REQ-T11-02, D18), `documentation/conftest.py` builds it once for the
session, and `site/conftest.py` builds one for a release version:

- `TestSiteRender` checks the rendered pages: every page with a Mermaid fence holds a rendered diagram, the footer shows
  the version of the release (or says development version when there is none), the search index lists the manual pages,
  and every image of the home page has a text alternative;
- `TestSiteContent` checks what is published: no internal folder (`specs/`, `tickets/`, `harness/`), no credential in
  any page, and no font fetched from Google;
- `TestHomePage` checks the home page: it starts with a title, links each entry point, holds one Mermaid diagram, and
  names the project version of `pyproject.toml` (`Harness-Scaffold <version>`), and it no longer announces the
  documentation.

`test_site.py` was changed for the release pipeline: the build reads its copyright from `HSCAFFOLD_SITE_COPYRIGHT`,
and the test checks that the default is kept. The link check of the built site is tested with the packaging code, in
[`tests/packaging/site/`](../packaging/site/) (T9.10).

### The published benchmark

`documentation/benchmark/` checks the published benchmark, the page of `docs/benchmark/` that compares the engine with
the other tools, from its data file `docs/benchmark/benchmark.yaml` and the head-to-head result
([REQ-T11-10](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-10-the-published-benchmark.md)). The
page's tables and charts are rendered from that data, and its prose is written by hand.

1. **The rendered blocks and charts.** [`BenchmarkPage`](documentation/benchmark/render/page/page.py) writes the page
   from the data, its tables from [`BenchmarkTable`](documentation/benchmark/render/table/table.py) and its charts from
   [`BenchmarkChart`](documentation/benchmark/render/chart/chart.py). Each chart is one SVG file, drawn on its own light
   background with the colours of [`ScorePalette`](documentation/benchmark/render/palette/palette.py), and the page links
   each chart once, with no copy for another theme. The score grid of each group of criteria is drawn by
   [`ScoreGrid`](documentation/benchmark/render/grid/grid.py), with horizontal headers that wrap. The stacked bars of
   [`ScoreBar`](documentation/benchmark/render/bar/bar.py) are sorted by ✅ and write every count. The text is 14 px or
   more, and the labels are placed by [`LabelLayout`](documentation/benchmark/render/label/label.py), so that no two
   overlap and each one keeps its contrast (NFR-ACC-07). While the head-to-head is pending, the page shows no image of
   its result. The tool sections, the guide, the fits and the evidence are rendered in Markdown by
   [`ToolProfile`](documentation/benchmark/render/profile/profile.py),
   [`ToolGuide`](documentation/benchmark/render/guide/guide.py), [`FitLines`](documentation/benchmark/render/fit/fit.py)
   and [`EvidenceTable`](documentation/benchmark/render/evidence/evidence.py) from the sections of
   [`data/section/`](documentation/benchmark/data/section/) and [`schema/section/`](documentation/benchmark/schema/section/).
   A block that the data no longer matches is stale, and the check reports it. The page's headings must be the expected
   sections, in order. [`test_content.py`](documentation/benchmark/test_content.py) checks the content of the page
   against its data.
2. **The order of the problems.** [`BenchmarkCheck`](documentation/benchmark/check.py) reads the data first, and stops
   there with the schema problem when the file does not validate. Then it lists, in this order: the sources, dates,
   late sources and proofs of each cell; the measured rows, the stale blocks and the headings; the claims that only the
   engine does something and the section of the better fits; the links that a reader cannot open; the hand-written prose;
   and the claims of the other pages: every line of the README and `docs/` that claims the engine beats a contender the
   data names is reported, with no result consulted. Each problem is prefixed by its rule, so the failing test names it.
3. **The broken fixtures.** [`fixture/`](documentation/benchmark/fixture/) holds one clean benchmark and one broken
   fixture per rule. Each broken fixture (`*.txt`, copied without the suffix before a test uses it) fails its rule
   exactly once and names its file, and the clean benchmark has no problem.

The page is rewritten only on request, so that a normal test run never changes a tracked file. The rendering command is also
the one that deletes the leftover charts, the old light and dark copies among them, which the renderer no longer writes:

```bash
HSCAFFOLD_BENCHMARK_RENDER=1 uv run pytest tests/layout/documentation/benchmark/test_render.py
```

### The technical documentation

`documentation/technical/` checks the pages of `docs/technical/`, the design that a person reads to know how the engine
is built ([REQ-T11-04](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md)).
Two helpers do the reading, and the tests use them:

1. **TechnicalPage** ([`page/page.py`](documentation/technical/page/page.py)) reads one Markdown page. Its title is the
   first line, which must be a `# ` heading. Its `##` headings and its tables are read outside the fenced blocks, and
   its links and the names in backticks are listed for the link tests.
2. **InterfaceSignature** ([`signature/signature.py`](documentation/technical/signature/signature.py)) reads the abstract
   class that an interface page names, from the source with the `ast` module. It keeps the public methods, the
   `__init__` and the abstract hooks, and renders each signature without its decorators, docstring or line breaks. Its
   `differences` method lists each signature that the page and the code do not share.

**TestTechnicalPages** ([`test_architecture.py`](documentation/technical/test_architecture.py)) checks the architecture,
layout, configuration and coding rules pages. Each has its title and its diagram. The architecture names its concepts
and its six layers, `command`, `module`, `engine`, `extension`, `core` and `model`. The layout names its folders. The
configuration names `harness.yaml`, and its first YAML block is a valid `HarnessConfig`, with every top-level key
explained. The coding rules link [`AGENT.md`](../../AGENT.md) and name the convention tests.

**TestInterfacePages** ([`test_interface.py`](documentation/technical/test_interface.py)) checks the four interface pages
of `docs/technical/interfaces/`: the language pack, Git host, project-management tool and AI coding tool interfaces. Each
starts with a title and has its six headings in order: Operations, Signatures, Models, Errors, Registration and Contract
tests. The signatures of its block match the class, and the block declares that class. The models are Pydantic models,
the errors are `SE` exceptions, and the registration names its entry-point group. Its contract tests are linked and
exist. A test changes one signature on purpose and checks that the difference is reported, so the comparison does not
pass for every page by accident. A page that changes before its class fails here, and so does a class that changes
before its page.

**TestTechnicalLinks** ([`test_link.py`](documentation/technical/test_link.py)) runs over every Markdown page of
`docs/technical/`, including the adapter and guide pages. Every link has a target, every repository path named in
backticks exists, and every `hscaffold` name named in backticks imports.

The page and signature classes have their own tests, [`test_page.py`](documentation/technical/page/test_page.py) and
[`test_signature.py`](documentation/technical/signature/test_signature.py), which build small pages and small classes in
temporary folders.

## 🕸️ Code graph

![graphify graph of tests/layout](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the tests of this folder. Its most
connected nodes are `TechnicalPage` (21 edges), `TestTechnicalPage` (20), `TestInterfacePages` (20), `TestRootReadme`
(18), `TestDocumentationSite` (16), `TestTechnicalPages` (15) and `TestInterfaceSignature` (13).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder tests/layout
```

## 📁 Structure

```text
tests/layout/
├── README.md                       # This page
├── test_pytest_settings.py         # TestPytestSettings: tests are imported by path
├── test_repository_layout.py       # TestRepositoryLayout: the folders, packages, licence and topics
├── test_ruff_settings.py           # TestRuffSettings: the validators take cls without @classmethod
├── documentation/
│   ├── conftest.py                 # built_site: the strict build of the site, once per session
│   ├── readme/
│   │   ├── test_readme.py          # TestRootReadme: the root README, its links and its pitch
│   │   ├── test_quickstart.py      # TestQuickStart: the install commands and the console script
│   │   ├── test_logo.py            # TestLogo: the two logo files
│   │   ├── check/
│   │   │   ├── check.py            # ReadmeCheck: lists the gaps of a README, in order
│   │   │   └── test_check.py       # TestReadmeCheck: the check, on sample READMEs
│   │   └── mermaid/
│   │       ├── mermaid.py          # MermaidBlock: parses one Mermaid block
│   │       └── test_mermaid.py     # TestMermaidBlock: the parse, on sample blocks
│   ├── test_site.py                # TestDocumentationSite: mkdocs.yml, the navigation, the build and the logo
│   ├── site/
│   │   ├── conftest.py             # versioned_site: a build of the site for a release version, once per session
│   │   ├── test_render.py          # TestSiteRender: the rendered pages, Mermaid diagrams, footer, search index and images
│   │   ├── test_content.py         # TestSiteContent: no internal folder, no credential, no font from Google in the site
│   │   └── test_home.py            # TestHomePage: the home page's title, entry points and diagram
│   ├── manual/
│   │   ├── test_chapter.py         # TestManualChapters: the pages of the manual, their titles, links and commands
│   │   ├── test_credential.py      # TestManualCredentials: the pages that name a credential
│   │   ├── test_install.py         # TestInstallPage: the channels and the check of the install
│   │   ├── test_navigation.py      # TestManualNavigation: every page is in the navigation
│   │   ├── help/
│   │   │   ├── entry.py            # HelpEntry: one command or group of the help
│   │   │   ├── test_coverage.py    # TestManualHelpCoverage: every command and option is in the manual
│   │   │   ├── test_tree.py        # TestCommandTree: the commands and options of the help
│   │   │   └── tree.py             # CommandTree: reads the commands and options of hscaffold --help
│   │   ├── mask/
│   │   │   ├── mask.py             # OutputMask: replaces the volatile parts of an output
│   │   │   └── test_mask.py        # TestOutputMask: the masks, on small outputs of their own
│   │   ├── page/
│   │   │   ├── page.py             # ManualPage: reads one page, its title, sections, blocks and links
│   │   │   └── test_page.py        # TestManualPage: the reader, on small pages of its own
│   │   ├── run/
│   │   │   └── test_run.py         # TestManualRun: each console command prints what its page shows
│   │   ├── sandbox/
│   │   │   ├── outcome.py          # SandboxOutcome: what one run printed
│   │   │   ├── sandbox.py          # ManualSandbox: the sample project and the installed hscaffold run on it
│   │   │   └── test_sandbox.py     # TestManualSandbox: the sandbox, on its own sample project
│   │   └── transcript/
│   │       ├── command.py          # TranscriptCommand: one command of a console block
│   │       ├── test_transcript.py  # TestManualTranscript: the console blocks, on small pages of their own
│   │       └── transcript.py       # ManualTranscript: reads the console blocks of one page
│   ├── demo/
│   │   ├── test_demo.py            # TestDemoSources: the committed sources pass the check, and no MP4 is committed
│   │   ├── test_check.py           # TestDemoCheck: the check, on the clean sources and the broken fixtures
│   │   ├── check.py                # DemoCheck: lists the problems of the screencast, in order
│   │   ├── storyboard/             # Storyboard, Scene, Style: the script of the screencast
│   │   ├── tape/                   # RecordingTape: the VHS tape, generated from the storyboard
│   │   ├── caption/                # CaptionTrack, Cue: the captions
│   │   ├── card/                   # TitleCard: the title cards, as SVG
│   │   ├── contrast/               # ColourContrast: the contrast of the colour pairs
│   │   ├── record/                 # TextRecord, RecordEntry: the text record
│   │   ├── scan/                   # RecordScan: no credential in the record
│   │   ├── page/                   # DemoPage: the site page of the screencast
│   │   ├── workflow/               # TestDemoWorkflow: the workflow of demo.yml
│   │   ├── probe/                  # CutProbe: the two cuts once rendered
│   │   └── fixture/                # one clean set and one broken fixture per rule
│   ├── benchmark/
│   │   ├── check.py                # BenchmarkCheck: lists the problems of the published benchmark, in order
│   │   ├── test_benchmark.py       # TestBenchmarkCheck: the check, on the clean benchmark and the broken fixtures
│   │   ├── test_content.py         # TestPublishedBenchmark: the content of the page against its data
│   │   ├── test_render.py          # TestBenchmarkRender: the page rewritten from the data, the same bytes twice
│   │   ├── data/                   # Benchmark, Cell, Contender, Criterion, Source: the data file's facts
│   │   │   └── section/            # Combination, Context, Figure, Need, Profile: the optional sections
│   │   ├── schema/
│   │   │   ├── field/              # YamlFields: the checks of the raw YAML values
│   │   │   ├── section/            # BenchmarkSections: reads the optional sections of benchmark.yaml
│   │   │   └── schema.py           # BenchmarkFile: reads and validates benchmark.yaml
│   │   ├── result/                 # HeadToHeadResult: reads the head-to-head result page
│   │   ├── render/
│   │   │   ├── bar/                # ScoreBar: one stacked bar per scored tool, sorted by ✅, as SVG
│   │   │   ├── chart/              # BenchmarkChart: the bar charts, one SVG per chart
│   │   │   ├── evidence/           # EvidenceTable: the figures behind the design, in Markdown
│   │   │   ├── fit/                # FitLines: the lines of "Where others are a better fit"
│   │   │   ├── grid/               # ScoreGrid: the score grid of one group of criteria, as SVG
│   │   │   ├── guide/              # ToolGuide: the guide by context and combinations, in Markdown
│   │   │   ├── label/              # LabelLayout: the boxes of the SVG labels, so that none overlap
│   │   │   ├── palette/            # ScorePalette: the colours of the charts, on a light background
│   │   │   ├── page/               # BenchmarkPage: renders the page among its hand-written prose
│   │   │   ├── profile/            # ToolProfile: the section of one tool, in Markdown
│   │   │   └── table/              # BenchmarkTable: the tables and lists of the page
│   │   ├── rule/
│   │   │   ├── evidence/           # CellEvidence: sources, dates and proofs of each cell
│   │   │   ├── fit/                # BetterFit: the section of the better fits
│   │   │   ├── link/               # PrivateLink: links a reader cannot open
│   │   │   ├── measure/            # MeasuredRow: the measured rows of the page
│   │   │   ├── only/               # OnlyClaim: the claims that only the engine does something
│   │   │   ├── order/              # ScoreOrder: the order of the score symbols
│   │   │   └── prose/              # HandProse: the prose written by hand
│   │   └── fixture/                # One clean benchmark and one broken fixture per rule
│   └── technical/
│       ├── test_architecture.py    # TestTechnicalPages: the architecture, layout, configuration and coding rules pages
│       ├── test_interface.py       # TestInterfacePages: the interface pages against their abstract classes
│       ├── test_link.py            # TestTechnicalLinks: the links, paths and names of every technical page
│       ├── page/
│       │   ├── page.py             # TechnicalPage: reads one page, its title, headings, tables and links
│       │   └── test_page.py        # TestTechnicalPage: the reader, on small pages of its own
│       └── signature/
│           ├── signature.py        # InterfaceSignature: compares a page's signatures with the class in the code
│           └── test_signature.py   # TestInterfaceSignature: the comparison, on small classes of its own
```

## ✅ Testing

```bash
uv run pytest tests/layout -n 2
uv run pytest tests/layout/documentation/readme -n 2
uv run pytest tests/layout/documentation/benchmark -n 2
```

The README check is `uv run pytest tests/layout/documentation/readme -q`. It is quiet when the README is clean, and
each failing test names the gap.

The user manual tests alone run with `uv run pytest tests/layout/documentation/manual -n 2`. The run test needs the
installed `hscaffold` console script and Git, since it runs every command of the manual on a sample project.

The technical documentation tests alone run with `uv run pytest tests/layout/documentation/technical -n 2`. They read
the pages of `docs/technical/` and import the engine models that the interface pages name, so `uv sync` must have run.

The site tests need `mkdocs` and `mkdocs-material`, which `uv sync` installs from the `dev` group.
The other layout tests need neither Git nor the network.

## 📖 Related documentation

- [Repository layout](../../docs/specs/03-technical/repository-layout.md) and [D54](../../docs/specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md).
- [`mkdocs.yml`](../../mkdocs.yml) and [`docs/`](../../docs/README.md), which the site tests read.
- [`tests/README.md`](../README.md), the folder above.

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
