# 🎫 T9.09: Technical documentation and guides to write a pack or an adapter

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T11-04 Technical documentation](../../specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md)
- [📌 REQ-T11-05 Guides to write a language pack or an adapter](../../specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md)
- [📌 REQ-T01-05 Packs and adapters found through a registry, third-party ones included](../../specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)
- [📌 REQ-T01-06 The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)
- [🔌 I-T02-01 Language pack interface](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [🔌 I-T04-01 Project-management adapter interface](../../specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T08-01 Credentials in the operating system's keyring](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.09 writes the technical documentation in docs/technical/: architecture, layout, configuration, coding rules, the four interface pages (I-T02-01, I-T03-01, I-T04-01, I-T05-01) and the two guides. It also adds tests that check the pages against the code and run each guide's sample. No source module changes.

Wave 1 has seven test-writer tasks:
- K01: the TechnicalPage helper, plus the page and link tests.
- K02: the InterfaceSignature helper, which reports when a page's signatures differ from the code (criterion 8).
- K03: the GuideScript helper and the fixtures of tests/contract/guide/.
- K04: the navigation test of mkdocs.yml.
- K05: the interface-page tests, which import the helpers of K01 and K02 by their pinned interface.
- K06: the pack-guide test. Its sample pack, taken from the guide's file blocks, must be found by the registry and pass tests/contract/language/pack/ in a child pytest process.
- K07: the adapter-guide test. Its sample is an AI coding tool adapter and must pass tests/contract/ai/.
K05, K06 and K07 import helpers written by other tasks of the same wave, through the interface pinned in their briefs. Until those are integrated, that import is the expected collection error (TKT-4).

Wave 2 has seven doc-writer tasks: K08 and K09 for the four overview pages, K10 and K11 for the interface pages, K12 and K13 for the guides, and K15 for the READMEs of tests/contract and tests/layout. Wave 3 is K14, which writes index.md, the docs/technical README, the mkdocs.yml navigation and any fixes the link test asks of the four adapter pages.

No file of an open ticket is changed. host.py (held by T7.01) and HarnessConfig (held by T3.37) are only read. pyproject.toml and uv.lock are not touched.

The relayed message ("Yes, claim and plan all 15") was addressed to the coordinator. It asks nothing of this planner, and nothing was changed for it (TKT-19).

## 🧐 Assumptions

- The roadmap row names the interfaces I-T02-01, I-T03-01, I-T04-01 and I-T05-01 only, so the pages of I-T06-01, I-T07-01 and I-T12-01 that REQ-T11-04 also lists are left out of this ticket.
- The test that compares the signatures of the pages with the abstract classes is Proposed in REQ-T11-04 (criterion 3), and is built as proposed.
- How to publish a pack and how to propose it for the first-party set is Proposed in REQ-T11-05 (criterion 5), and is written as proposed.
- The review by a person who has not written a pack is Proposed in REQ-T11-05, and is not a condition of this ticket.
- The documentation is written for the interfaces as the code of P2 to P5 has them, which the ticket's prerequisites have merged.
- The roadmap row names the interfaces I-T02-01, I-T03-01, I-T04-01 and I-T05-01 only, so the pages of I-T06-01, I-T07-01 and I-T12-01 that REQ-T11-04 also lists are left out of this ticket.
- The test that compares the signatures of the pages with the abstract classes is Proposed in REQ-T11-04 (criterion 3), and is built as proposed.
- How to publish a pack and how to propose it for the first-party set is Proposed in REQ-T11-05 (criterion 5), and is written as proposed.
- The review by a person who has not written a pack is Proposed in REQ-T11-05, and is not a condition of this ticket.
- The documentation is written for the interfaces as the code of P2 to P5 has them, which the ticket's prerequisites have merged.
- The sample adapter that the test builds from the adapter guide is an AI coding tool adapter. It is the kind whose scopes and lacks are the degradations REQ-T05-07 asks the guide to cover. The guide also covers the Git host and project-management kinds, in prose and short excerpts that the test does not run.
- The sample pack and the sample adapter are written in the guides' fenced blocks, each marked with `<!-- file: <path> -->`. They are not a package of the repository: the test extracts them into a temporary site. This keeps src/ free of third-party code and keeps Markdown out of tests/.
- The guide's install step is reproduced the way an installer does it, with ThrowAwayPackage writing the dist-info and the entry points, with no pip, uv or network. Of the commands the guides show, only the contract run is executed, as `python -m pytest` in a child process. REQ-T11-05 criterion 4, that every command runs with matching output, is not in TICKET.md's acceptance criteria and is covered only this far.
- Each interface page's signatures are compared with the methods its class defines itself: the public ones, `__init__`, and the abstract private hooks an implementer overrides. Inherited methods and ClassVars are left out. This is the test that REQ-T11-04 criterion 3 proposes.
- Site pages link code and tests with absolute `https://github.com/gpbcom/harness-scaffold/blob/develop/...` URLs, as index.md and github.md already do. src/ and tests/ are outside the site's docs_dir, and the strict build must stay free of warnings. The link test resolves those URLs on disk.
- Mermaid rendering and fenced-code extensions in the site are not configured. Publishing the site is T9.10, and the strict build stays free of warnings without them.
- `src/hscaffold/extension/adapter/git/host.py` (held by T7.01) and HarnessConfig (held by T3.37) are read and never changed. The pages describe the code as it is when the tasks run. If either ticket later changes a signature or a section, the signature or configuration test fails until the page is updated, which is the behaviour of criterion 8.
- Following TICKET.md, the pages of I-T06-01, I-T07-01 and I-T12-01 are left out. So are the review by a person who has not written a pack and the guides for later languages.
- How to publish on PyPI and how to propose a pack or adapter for the first-party set are written as REQ-T11-05 criterion 5 proposes them.
- New documentation folders under docs/technical/ follow the existing `adapters/` naming: `interfaces/` and `guides/`, with kebab-case page names. The singular-folder rule applies only to src/ and tests/.
- docs/technical/ holds no code, so its README keeps `> No code graph`, and `docs/technical/.graphify/` is created only if `readmes.py check` asks for it.
- The relayed user message ("Yes, claim and plan all 15") was addressed to the coordinator and asks nothing of this planner. Nothing was changed for it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K15](#k15) | 7 of 7 |
| 3 | [K14](#k14) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the technical overview pages and every link of docs/technical | 🧪 test-writer | none | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K15](#k15) |
| 1 | [K02](#k02) Tests: the signature comparison of an interface page with its class | 🧪 test-writer | none | [K10](#k10), [K11](#k11), [K15](#k15) |
| 1 | [K03](#k03) Tests: the guide script that reads a guide's sample files and installs them | 🧪 test-writer | none | [K12](#k12), [K13](#k13), [K15](#k15) |
| 1 | [K04](#k04) Tests: the site navigation lists every technical page | 🧪 test-writer | none | [K15](#k15), [K14](#k14) |
| 1 | [K05](#k05) Tests: each interface page lists the operations, signatures, models, errors, registration and contract tests of its class | 🧪 test-writer | none | [K10](#k10), [K11](#k11), [K15](#k15) |
| 1 | [K06](#k06) Tests: the sample pack built from the pack guide is registered and passes the language pack contract | 🧪 test-writer | none | [K12](#k12), [K15](#k15) |
| 1 | [K07](#k07) Tests: the sample adapter built from the adapter guide is registered and passes the AI coding tool contract | 🧪 test-writer | none | [K13](#k13), [K15](#k15) |
| 2 | [K08](#k08) Docs: the architecture and the repository layout pages | 📝 doc-writer | [K01](#k01) | [K14](#k14) |
| 2 | [K09](#k09) Docs: the configuration and the coding rules pages | 📝 doc-writer | [K01](#k01) | [K14](#k14) |
| 2 | [K10](#k10) Docs: the language pack and Git host interface pages | 📝 doc-writer | [K01](#k01), [K02](#k02), [K05](#k05) | [K14](#k14) |
| 2 | [K11](#k11) Docs: the project-management and AI coding tool interface pages | 📝 doc-writer | [K01](#k01), [K02](#k02), [K05](#k05) | [K14](#k14) |
| 2 | [K12](#k12) Docs: the guide to write a language pack, with its tested sample pack | 📝 doc-writer | [K03](#k03), [K06](#k06) | [K14](#k14) |
| 2 | [K13](#k13) Docs: the guide to write an adapter, with its tested sample AI coding tool adapter | 📝 doc-writer | [K03](#k03), [K07](#k07) | [K14](#k14) |
| 2 | [K15](#k15) Docs: the READMEs of tests/contract and tests/layout for the new test folders | 📝 doc-writer | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | none |
| 3 | [K14](#k14) Docs: the technical entry page, its README and the site navigation | 📝 doc-writer | [K04](#k04), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the technical overview pages and every link of docs/technical"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the signature comparison of an interface page with its class"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the guide script that reads a guide's sample files and installs them"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the site navigation lists every technical page"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: each interface page lists the operations, signatures, models, errors, registration and contract tests of its class"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the sample pack built from the pack guide is registered and passes the language pack contract"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the sample adapter built from the adapter guide is registered and passes the AI coding tool contract"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 📝 doc-writer<br/>Docs: the architecture and the repository layout pages"]:::doc_writer
    K09["K09 · 📝 doc-writer<br/>Docs: the configuration and the coding rules pages"]:::doc_writer
    K10["K10 · 📝 doc-writer<br/>Docs: the language pack and Git host interface pages"]:::doc_writer
    K11["K11 · 📝 doc-writer<br/>Docs: the project-management and AI coding tool interface pages"]:::doc_writer
    K12["K12 · 📝 doc-writer<br/>Docs: the guide to write a language pack, with its tested sample pack"]:::doc_writer
    K13["K13 · 📝 doc-writer<br/>Docs: the guide to write an adapter, with its tested sample AI coding tool adapter"]:::doc_writer
    K15["K15 · 📝 doc-writer<br/>Docs: the READMEs of tests/contract and tests/layout for the new test folders"]:::doc_writer
  end
  subgraph W3["Wave 3"]
    direction TB
    K14["K14 · 📝 doc-writer<br/>Docs: the technical entry page, its README and the site navigation"]:::doc_writer
  end
  K01 --> K08
  K01 --> K09
  K01 --> K10
  K02 --> K10
  K05 --> K10
  K01 --> K11
  K02 --> K11
  K05 --> K11
  K03 --> K12
  K06 --> K12
  K03 --> K13
  K07 --> K13
  K01 --> K15
  K02 --> K15
  K03 --> K15
  K04 --> K15
  K05 --> K15
  K06 --> K15
  K07 --> K15
  K04 --> K14
  K08 --> K14
  K09 --> K14
  K10 --> K14
  K11 --> K14
  K12 --> K14
  K13 --> K14
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the technical overview pages and every link of docs/technical

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/technical/page/page.py`
- `tests/layout/documentation/technical/page/test_page.py`
- `tests/layout/documentation/technical/test_architecture.py`
- `tests/layout/documentation/technical/test_link.py`

**Done when:** `uv run pytest tests/layout/documentation/technical/page -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_architecture.py tests/layout/documentation/technical/test_link.py -n 2` collects without error, and its only failures come from the pages that are not written yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the four files.

**Brief:**

Write the tests that fix the overview pages of the technical documentation and the link rule of every page of `docs/technical/`, before the pages are written.

What you build:
1. The helper `TechnicalPage` in `tests/layout/documentation/technical/page/page.py`, exactly as pinned in the interface. It is a test helper: one class, no module-level code, `from __future__ import annotations` first, standard library only (plus `yaml` if you need it).
2. `tests/layout/documentation/technical/page/test_page.py` (`TestTechnicalPage`). It writes small Markdown pages under `tmp_path` and checks each method: title, headings outside fenced blocks, section, fenced blocks by language and by section, the first pipe table of a section, links and code names outside fences, and `missing_targets`. For `missing_targets`, check a broken relative link, a broken repository URL and an ignored external URL.
3. `tests/layout/documentation/technical/test_architecture.py` (`TestTechnicalPages`). It checks `architecture.md`, `layout.md`, `configuration.md` and `coding-rules.md` as the interface pins. Every test is parametrised by page, with the page file name as its id (`architecture.md`...), so `-k architecture` selects one page. For `configuration.md`, the first &#96;&#96;&#96;yaml block must validate with `HarnessConfig.model_validate` (read the model at `src/hscaffold/model/core/config/harness/config/config.py` without changing it: T3.37 holds it).
4. `tests/layout/documentation/technical/test_link.py` (`TestTechnicalLinks`). It is parametrised over every `*.md` under `docs/technical/`, `README.md` and sub-folders included, with the path relative to `docs/technical/` as its id (`interfaces/ai-tool.md`). Check that `missing_targets()` is empty, that each backticked repository path exists and that each backticked dotted `hscaffold` name imports, by the rules of the interface.

Specifications:
- [📌 REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criteria 1 and 4.
- [📌 REQ-T01-06](docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md), the coding rules page.
- [⚙️ T11 Documentation](docs/specs/03-technical/t11-documentation/README.md).

Follow AGENT.md's Tests section and the convention rules: one `Test<Subject>` class per file, test names as sentences, `typing` generics, no `|` unions, no `Any`, and no `__init__.py`.

The pages do not exist yet, so `test_architecture.py` fails, and so may `test_link.py` on the pages that are missing. That is expected. Change no file outside your list.

Interface (the tests and the code meet on it): Test helper, tests/layout/documentation/technical/page/page.py:
class TechnicalPage (no base class)
  ROOT: ClassVar[Path]  # the repository root: Path(__file__).resolve().parents[5]
  REPOSITORY_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/"
  def __init__(self, path: Path) -> None  # path: absolute path of one Markdown page
  def title(self) -> str  # the first line without its leading "# "; raises AssertionError naming the page when the first line is no "# " title
  def headings(self) -> List[str]  # the text of each "## " line outside fenced blocks, in order
  def section(self, heading: str) -> str  # the text from the line "## &lt;heading>" to the next "## " line or the end; raises AssertionError naming the page and the heading when it is missing
  def blocks(self, language: str, heading: Optional[str] = None) -> List[str]  # the contents of the fenced blocks whose info string's first word is language, in order, in the whole page or only in that section
  def table(self, heading: str) -> List[Dict[str, str]]  # the rows of the first pipe table of the section, keyed by the header cells, with backticks and surrounding spaces stripped from every cell
  def links(self) -> List[str]  # the target of every inline Markdown link [text](target) outside fenced blocks, in order
  def code_names(self) -> List[str]  # every backticked token outside fenced blocks, in order
  def missing_targets(self) -> List[str]  # each link target whose file or folder does not exist. Checked: a relative target, with any '#fragment' dropped, resolved from the page's folder; a repository URL REPOSITORY_URL + "blob/develop/&lt;path>" or REPOSITORY_URL + "tree/develop/&lt;path>", resolved from ROOT. Ignored: any other http(s) URL, mailto:, and a pure '#anchor'.

Tests:
- tests/layout/documentation/technical/page/test_page.py: class TestTechnicalPage, on pages written under tmp_path.
- tests/layout/documentation/technical/test_architecture.py: class TestTechnicalPages, parametrised by page file name.
- tests/layout/documentation/technical/test_link.py: class TestTechnicalLinks, parametrised by the page path relative to docs/technical/.

What the pages hold, which the doc-writers write and the tests check:
- docs/technical/architecture.md: the first line is "# Architecture". It has at least one &#96;&#96;&#96;mermaid block. Its text, lower-cased, names "engine", "language pack", "adapter", "managed file", "orchestrator" and "registry". It names each of the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.
- docs/technical/layout.md: the first line is "# Repository layout". It has a &#96;&#96;&#96;text block (the tree). It names, in backticks, `src/hscaffold/`, `src/hscaffold/conf/`, `tests/`, `tests/contract/`, `tests/convention/` and `docs/`.
- docs/technical/configuration.md: the first line is "# Configuration". It names `harness.yaml` in backticks. Its first &#96;&#96;&#96;yaml block loads with yaml.safe_load and validates with HarnessConfig.model_validate (module hscaffold.model.core.config.harness.config.config). Every top-level key of that block appears in backticks outside the block.
- docs/technical/coding-rules.md: the first line is "# Coding rules". It links REPOSITORY_URL + "blob/develop/AGENT.md". It names `tests/convention/` in backticks, and the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.
- Every *.md under docs/technical/, README.md and sub-folders included, follows three rules. missing_targets() == []. Each backticked token that starts with "src/", "tests/" or "docs/" and holds no space, "&lt;", "*" or "..." exists from ROOT. Each backticked token that starts with "hscaffold.", has at least two dots and holds no space, "&lt;", "*" or "..." is an importable module, or an importable module followed by one attribute of it.
- Site pages (every page but README.md) link code, tests and root files with REPOSITORY_URL + "blob/develop/&lt;path>" for a file or REPOSITORY_URL + "tree/develop/&lt;path>" for a folder. Links between technical pages, and to docs/specs/ pages, are relative.

### <a id="k02"></a>K02: Tests: the signature comparison of an interface page with its class

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/technical/signature/signature.py`
- `tests/layout/documentation/technical/signature/test_signature.py`

**Done when:** `uv run pytest tests/layout/documentation/technical/signature -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the two files.

**Brief:**

Write the helper that compares the signatures listed on an interface page with the abstract class in the code, and its tests. It is the test of [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criterion 3 (Proposed, built as proposed), and the means of TICKET.md criterion 8: a signature that changes fails a test until the page is updated. It also serves [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criterion 6.

What you build:
1. `InterfaceSignature` in `tests/layout/documentation/technical/signature/signature.py`, exactly as the interface pins it. Use `ast` from the standard library only: one class, no module-level code.
2. `tests/layout/documentation/technical/signature/test_signature.py` (`TestInterfaceSignature`), on small source and block strings written in the tests. Cover these cases:
   - a block that copies the source gives no difference;
   - a parameter renamed, an annotation changed, a default changed, or `async` added or removed gives one `differs` line;
   - a public method left off the page gives `missing on the page`;
   - an extra def on the page gives `not in the code`;
   - private helpers are left out, but `__init__` and abstract private hooks (`@abstractmethod def _version`) are kept;
   - decorators, docstrings and line breaks inside a signature make no difference;
   - a missing class raises `AssertionError` naming it.
   Add one test that reads the real source of `src/hscaffold/extension/pack/pack.py` and finds `describe` and `scan` among the methods of `LanguagePack`.

Follow AGENT.md's Tests section and the convention rules: one `Test<Subject>` class per file, test names as sentences, `typing` generics, no `|` unions, no `Any`, and no `__init__.py`. Change no file outside your list.

Interface (the tests and the code meet on it): Test helper, tests/layout/documentation/technical/signature/signature.py:
class InterfaceSignature (no base class)
  def __init__(self, class_name: str) -> None
  def from_source(self, source: str) -> Dict[str, str]
    # Parse the Python source with ast and find the top-level `class <class_name>`. Return {method name: rendered signature} for each FunctionDef or AsyncFunctionDef directly in its body whose name does not start with "_", or is "__init__", or carries an abstractmethod decorator (`@abstractmethod` or `@abc.abstractmethod`), whatever its name.
    # The rendered signature is ast.unparse of a copy of the def, with decorator_list emptied, any docstring dropped and the body replaced by a single `...`. So `async def` stays `async def`, and line breaks and spacing do not matter.
    # Raises AssertionError naming class_name when the class is not in the source.
  def from_block(self, block: str) -> Dict[str, str]
    # The same rendering, for the text of the &#96;&#96;&#96;python block of a page's "## Signatures" section: a `class <class_name>(<bases>):` holding the defs, each with the body `...`. On a page every def of that class counts, and decorators are ignored.
    # Raises AssertionError naming class_name when the block holds no such class.
  def differences(self, page: Dict[str, str], code: Dict[str, str]) -> List[str]
    # One line per method, sorted by name: "missing on the page: &lt;name>", "not in the code: &lt;name>", or "differs: &lt;name>: page &lt;page text> != code &lt;code text>". Empty when the page and the code agree.

Tests: tests/layout/documentation/technical/signature/test_signature.py, class TestInterfaceSignature.

### <a id="k03"></a>K03: Tests: the guide script that reads a guide's sample files and installs them

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/contract/guide/script.py`
- `tests/contract/guide/conftest.py`
- `tests/contract/guide/test_script.py`

**Done when:** `uv run pytest tests/contract/guide/test_script.py -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the three files.

**Brief:**

Write the helper that follows a guide of `docs/technical/guides/` step by step. It reads the sample package written in the guide's fenced blocks, writes it into a site folder the way an installer does, and declares its entry points. It is the base of the tests of [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criterion 3 and its Tests section ("a test that follows the guide with a script"). The registration it reproduces is [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).

What you build:
1. `GuideScript` in `tests/contract/guide/script.py`, exactly as the interface pins it. Reuse `ThrowAwayPackage` of `tests/extension/registry/throw_away_package.py` (`declare(group, name, target)`, `install()`) for the dist-info and its `entry_points.txt`; never copy it. Use `tomllib` to read the guide's `pyproject.toml`.
2. `tests/contract/guide/conftest.py`, with the fixtures pinned in the interface. Copy the shapes of `tests/contract/language/pack/conftest.py` (`site`, `install_package`) and `tests/contract/ai/conftest.py` (`harness_config`, `an_agent_request`, `project_folder`, `home_folder`). Define no `pytest_generate_tests`.
3. `tests/contract/guide/test_script.py` (`TestGuideScript`), on a small guide written under `tmp_path`. Check:
   - the headings and sections;
   - files read from their markers, in page order;
   - a path given twice is refused;
   - a fence with no marker is not a file;
   - the bash commands;
   - the entry points of a `pyproject.toml` with two groups;
   - a guide with no `pyproject.toml` is refused;
   - `install` writes `site/<package>/...` without the `src/` prefix, skips files outside `src/`, and makes the declared class loadable through `Registry(paths=[str(site)])` (`hscaffold.extension.registry.registry`), with `RegistryKind` from `hscaffold.model.extension.registry.enums`.

Follow AGENT.md's Tests section and the convention rules (one class per file, no module-level code, `typing` generics, no `|` unions, no `Any`). Platforms: build every path with `pathlib`, and write `/` in the file markers on every system ([Platforms](docs/specs/05-non-functional/platforms.md)). Change no file outside your list.

Interface (the tests and the code meet on it): Test helper, tests/contract/guide/script.py:
class GuideScript (no base class)
  FILE_MARKER: ClassVar[str] = "&lt;!-- file: "  # a line "&lt;!-- file: &lt;path> -->" right before a fenced block (blank lines allowed between) makes that block the file &lt;path>
  SOURCE_FOLDER: ClassVar[str] = "src/"
  def __init__(self, page: Path) -> None  # page: absolute path of the guide's Markdown
  def headings(self) -> List[str]  # the text of each "## " line outside fenced blocks, in order
  def section(self, heading: str) -> str  # the text from "## &lt;heading>" to the next "## " line; raises AssertionError naming the heading when it is missing
  def files(self) -> Dict[str, str]  # {posix path: block content} for each fenced block preceded by a file marker, in page order; raises AssertionError naming the path when one path is given twice
  def commands(self) -> List[str]  # each non-empty line of the &#96;&#96;&#96;bash blocks, in order
  def entry_points(self) -> List[Tuple[str, str, str]]  # (group, name, target) of each [project.entry-points."&lt;group>"] table of the file "pyproject.toml"; raises AssertionError when the guide has no "pyproject.toml" file
  def install(self, site: Path, package: str) -> ThrowAwayPackage  # writes each file whose path starts with SOURCE_FOLDER to site/&lt;path without SOURCE_FOLDER>, creating its folders (encoding utf-8), then declares every entry point on ThrowAwayPackage(site, package) (tests.extension.registry.throw_away_package), installs it, and returns it

Fixtures, tests/contract/guide/conftest.py:
- site(tmp_path, monkeypatch) -> Iterator[Path]: prepends tmp_path to sys.path, yields it, then drops every module loaded from it (as in tests/contract/language/pack/conftest.py)
- install_package(site) -> Callable[[str], ThrowAwayPackage]
- harness_config() -> HarnessConfig: project demo, languages ["python"], git host github, project-management tool none, ai-tools [{id: claude-code, scope: project}]
- an_agent_request() -> Callable[[AgentTier, List[AgentTool]], AgentRequest]: as tests/contract/ai/conftest.py
- project_folder(tmp_path) -> Path and home_folder(tmp_path) -> Path: empty folders

Tests: tests/contract/guide/test_script.py, class TestGuideScript.

### <a id="k04"></a>K04: Tests: the site navigation lists every technical page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15), [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/test_site.py`

**Done when:** `uv run pytest tests/layout/documentation/test_site.py -n 2` collects without error. Its only failures are the navigation and page tests, which wait for the new pages and `mkdocs.yml`. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the file.

**Brief:**

Change `TestDocumentationSite` in `tests/layout/documentation/test_site.py` so that the planned navigation of the "Technical documentation" section lists the new pages of this ticket. Add `TECHNICAL_PAGES` and change `test_the_navigation_is_exactly_the_planned_one` exactly as the interface pins. Keep every other test as it is. `test_every_navigation_page_exists_and_starts_with_a_title` and the strict build test then cover the new pages too.

Specifications:
- [📌 REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md): criterion 6 (the documentation is part of the site) and criterion 4 (links resolve).
- [⚙️ T11 Documentation](docs/specs/03-technical/t11-documentation/README.md).

The pages and `mkdocs.yml` are written later by other tasks, so the navigation test and the page-title test fail until then, which is expected. Follow AGENT.md's Tests section and the convention rules (`ClassVar` constant above the methods, `typing` generics). Change no file outside your list.

Interface (the tests and the code meet on it): tests/layout/documentation/test_site.py, class TestDocumentationSite (existing):
- New ClassVar, below MANUAL_PAGES:
  TECHNICAL_PAGES: ClassVar[List[str]] = ["technical/architecture.md", "technical/layout.md", "technical/configuration.md", "technical/coding-rules.md", "technical/interfaces/language-pack.md", "technical/interfaces/git-host.md", "technical/interfaces/pm-tool.md", "technical/interfaces/ai-tool.md", "technical/guides/pack.md", "technical/guides/adapter.md"]
- test_the_navigation_is_exactly_the_planned_one asserts self._paths(nav[2]) == ["technical/index.md", *self.TECHNICAL_PAGES, *adapters], where adapters is the sorted glob of docs/technical/adapters/*.md, as today.

mkdocs.yml, the nav entry "Technical documentation", exactly:
  - Technical documentation:
      - technical/index.md
      - technical/architecture.md
      - technical/layout.md
      - technical/configuration.md
      - technical/coding-rules.md
      - Interfaces:
          - technical/interfaces/language-pack.md
          - technical/interfaces/git-host.md
          - technical/interfaces/pm-tool.md
          - technical/interfaces/ai-tool.md
      - Guides:
          - technical/guides/pack.md
          - technical/guides/adapter.md
      - Adapters: (the four adapter pages, unchanged and sorted)
The sections Home and User manual are unchanged. Every page of the nav starts with a "# " title line, and `mkdocs build --strict` prints no WARNING.

The link rules of the technical pages are checked by tests/layout/documentation/technical/test_link.py (TestTechnicalLinks, parametrised by the page path relative to docs/technical/):
- missing_targets() is empty. A relative link, with any '#fragment' dropped, resolves from the page's folder. A link https://github.com/gpbcom/harness-scaffold/blob/develop/&lt;path> or .../tree/develop/&lt;path> resolves from the repository root.
- Each backticked token starting with src/, tests/ or docs/ (with no space, '&lt;', '*' or '...') exists.
- Each backticked token starting with hscaffold. with at least two dots imports as a module, or as a module and one attribute.
- Site pages link code and root files with the absolute develop URLs above. Links between technical pages, and to docs/specs/, are relative.

### <a id="k05"></a>K05: Tests: each interface page lists the operations, signatures, models, errors, registration and contract tests of its class

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/layout/documentation/technical/test_interface.py`

**Done when:** `uv run pytest --collect-only -q tests/layout/documentation/technical/test_interface.py` reports no collection error but the import of `TechnicalPage` or `InterfaceSignature` while those same-wave helpers are not integrated. Once they are, the file collects and its only failures come from the four interface pages, which are not written yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the file.

**Brief:**

Write `tests/layout/documentation/technical/test_interface.py` (`TestInterfacePages`). It checks the four interface pages of `docs/technical/interfaces/` against the code, as the interface pins: page, class, group and contract folder, the headings in order, the signatures (no difference reported by `InterfaceSignature.differences`), operations, models, errors, registration and contract tests. Parametrise every test over the four pages, with the page file name as the id (`language-pack.md`, `git-host.md`, `pm-tool.md`, `ai-tool.md`), so `-k git-host` selects one page.

Use `TechnicalPage` (tests/layout/documentation/technical/page/page.py) and `InterfaceSignature` (tests/layout/documentation/technical/signature/signature.py), imported by their full path. Other tasks of this same wave write those two helpers, exactly as the interface pins them, so they may not be in your worktree yet: code against the pinned interface, and never write or change them. Until they are integrated, the import of those two modules is the one expected collection error, which you report (TKT-4). Read each class's source with `Path(module.__file__).read_text(encoding="utf-8")` after `importlib.import_module`.

Also add one test showing that a signature change fails (TICKET.md criterion 8). Copy the real page's Signatures block, change one annotation in the copy, and assert that `differences` is not empty for it.

Specifications:
- [📌 REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criteria 2, 3 and 5.
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- [🔌 I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).

Read, and never change, `src/hscaffold/extension/adapter/git/host.py`: T7.01 holds it. The pages are not written yet, so the tests fail on them; that is expected. Follow AGENT.md's Tests section and the convention rules. Change no file outside your list.

Interface (the tests and the code meet on it): Helpers used (written by other test tasks, imported by full path):
- tests.layout.documentation.technical.page.page.TechnicalPage(path: Path)
  - ROOT: ClassVar[Path]
  - REPOSITORY_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/"
  - title() -> str
  - headings() -> List[str]
  - section(heading: str) -> str
  - blocks(language: str, heading: Optional[str] = None) -> List[str]
  - table(heading: str) -> List[Dict[str, str]], with backticks stripped from the cells
  - links() -> List[str]
  - code_names() -> List[str]
  - missing_targets() -> List[str]
- tests.layout.documentation.technical.signature.signature.InterfaceSignature(class_name: str)
  - from_source(source: str) -> Dict[str, str]
  - from_block(block: str) -> Dict[str, str]
  - differences(page: Dict[str, str], code: Dict[str, str]) -> List[str]
  - Compared methods: every def directly in the class body whose name does not start with "_", plus "__init__", plus every def with an abstractmethod decorator. Each is rendered as ast.unparse of the def with no decorators, no docstring and the body `...`.

Test: tests/layout/documentation/technical/test_interface.py, class TestInterfacePages, parametrised by page file name.

The four pages, each with its class, group and contract folder:
| Page | Module | Class | Entry-point group | Contract folder | Specification |
| docs/technical/interfaces/language-pack.md | hscaffold.extension.pack.pack | LanguagePack | hscaffold.language_packs | tests/contract/language/pack/ | I-T02-01 |
| docs/technical/interfaces/git-host.md | hscaffold.extension.adapter.git.host | GitHostAdapter | hscaffold.git_hosts | tests/contract/git/host/ | I-T03-01 |
| docs/technical/interfaces/pm-tool.md | hscaffold.extension.adapter.pm.tool | ProjectToolAdapter | hscaffold.pm_tools | tests/contract/pm/ | I-T04-01 |
| docs/technical/interfaces/ai-tool.md | hscaffold.extension.adapter.ai.tool | AiToolAdapter | hscaffold.ai_tools | tests/contract/ai/ | I-T05-01 |
(The group of each is RegistryKind.&lt;KIND>.group of hscaffold.model.extension.registry.enums.)

What each page holds:
- The first line is a "# " title.
- Its "## " headings include, in this order: "Operations", "Signatures", "Models", "Errors", "Registration", "Contract tests". Other headings may come before, between or after them.
- "## Signatures" holds exactly one &#96;&#96;&#96;python block: `class <Class>(<its bases as in the source>):`, then one def per compared method, decorators and docstrings left out, each body `...`. InterfaceSignature(&lt;Class>).differences(from_block(block), from_source(source of the module)) == [].
- "## Operations" holds a table with the header "| Operation | What it does |". Every Operation cell is the name of a method of the Signatures block. When the class has OPERATIONS, the set of Operation cells equals set(&lt;Class>.OPERATIONS).
- "## Models" holds a table with the header "| Model | Module |" and at least one row. Each Module imports with importlib, and Model is an attribute of it that is a subclass of pydantic.BaseModel.
- "## Errors" holds a table with the header "| Error | Module |" and at least one row. Each Module imports, and Error is an attribute of it that is a subclass of Exception and whose name starts with "SE".
- "## Registration" names the entry-point group in backticks and holds a &#96;&#96;&#96;toml block that contains the line [project.entry-points."&lt;group>"].
- "## Contract tests" holds at least one link https://github.com/gpbcom/harness-scaffold/blob/develop/&lt;path> or .../tree/develop/&lt;path> whose &lt;path> starts with the page's contract folder (trailing "/" optional for a folder) and exists.
- Links: site pages link code and tests with those absolute develop URLs, and other technical pages and docs/specs/ pages relatively. TechnicalPage(page).missing_targets() == [].

### <a id="k06"></a>K06: Tests: the sample pack built from the pack guide is registered and passes the language pack contract

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/contract/guide/test_pack.py`

**Done when:** `uv run pytest --collect-only -q tests/contract/guide/test_pack.py` reports no collection error but the import of `tests.contract.guide.script` while that same-wave helper is not integrated. Once it is, the file collects and its only failures come from `docs/technical/guides/pack.md`, which is not written yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the file.

**Brief:**

Write `tests/contract/guide/test_pack.py` (`TestPackGuide`), which follows `docs/technical/guides/pack.md` step by step through `GuideScript` (tests/contract/guide/script.py) and the fixtures of `tests/contract/guide/conftest.py`. Another task of this same wave writes that helper and those fixtures, exactly as the interface pins them, so they may not be in your worktree yet: code against the pinned interface, and never write or change them. Until they are integrated, the import of `tests.contract.guide.script` and the missing fixtures are the expected errors, which you report (TKT-4).

It checks:
- the guide's headings, in order;
- that it names the group `hscaffold.language_packs` and shows the contract command;
- that the sample pack it builds is listed and loaded by `Registry(contracts=[LanguagePack.CONTRACT], paths=[str(site)])` under the name `sample`, as `SamplePack`;
- that the sample pack passes every check of `LanguagePackContract` in process: `check_operations`, `check_interface_version`, `check_comment_styles`, `check_return_models`, `check_skeleton`, `check_commands`, `check_repeatable`, `check_agent_instructions` and `check_recognise`, called with the arguments `tests/contract/language/pack/test_contract.py` uses;
- that the contract suite itself passes on it: a child process runs `sys.executable -m pytest tests/contract/language/pack/test_contract.py -k SamplePack -p no:cacheprovider -q` from the repository root, with `PYTHONPATH` set to the site and the repository root joined by `os.pathsep`. It exits 0 and reports passed tests and no failures;
- that the last section, "8. Publish the pack", names PyPI.

A signature change of `LanguagePack` then breaks the sample of the guide, and this test fails until the guide is updated ([REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criterion 6).

Specifications:
- [📌 REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criteria 1, 3, 5 and 6.
- [🔌 I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- [📌 REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md) (toolchain defaults).
- [Platforms](docs/specs/05-non-functional/platforms.md): no shell, `pathlib` paths, `os.pathsep`.

The guide is written later, so the tests fail on its absence; that is expected. Follow AGENT.md's Tests section and the convention rules. Change no file outside your list.

Interface (the tests and the code meet on it): Helper used: tests.contract.guide.script.GuideScript(page: Path)
- FILE_MARKER = "&lt;!-- file: "
- headings() -> List[str]
- section(heading: str) -> str
- files() -> Dict[str, str]
- commands() -> List[str]
- entry_points() -> List[Tuple[str, str, str]]
- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under "src/" to site/&lt;path without src/>, then declares and installs the entry points of the guide's pyproject.toml.
Fixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.

Test: tests/contract/guide/test_pack.py, class TestPackGuide.

The pack guide, docs/technical/guides/pack.md:
- The first line is "# Write a language pack".
- Its "## " headings are exactly, in this order: "1. Package layout", "2. The entry point", "3. The interface", "4. What a pack holds", "5. Templates", "6. Toolchain defaults", "7. Contract tests", "8. Publish the pack".
- Each file of the sample is a fenced block preceded by the line "&lt;!-- file: &lt;path> -->" (blank lines allowed between). The files include at least "pyproject.toml", "src/hscaffold_sample_pack/__init__.py" and "src/hscaffold_sample_pack/pack.py". More files under src/hscaffold_sample_pack/ (templates) are allowed. No other fenced block carries a file marker.
- pyproject.toml declares [project.entry-points."hscaffold.language_packs"] with sample = "hscaffold_sample_pack.pack:SamplePack" and no other entry point.
- hscaffold_sample_pack.pack.SamplePack subclasses LanguagePack (hscaffold.extension.pack.pack). describe().id == "sample", and describe().interface_version == LanguagePack.INTERFACE_VERSION. It passes every check_* of tests.contract.language.pack.contract.LanguagePackContract, and tests/contract/language/pack/test_contract.py -k SamplePack passes in a child process with the site on PYTHONPATH. It writes no file and runs no process.
- The page names `hscaffold.language_packs` in backticks. A &#96;&#96;&#96;bash block of "7. Contract tests" holds the line "uv run pytest tests/contract/language/pack -n 2".
- "4. What a pack holds" names the rules, skills, agents' instructions, checks and skeleton (`rules`, `agent_instructions`, `checks`, `skeleton`). "6. Toolchain defaults" names `commands` and `COMMAND_NAMES`. "8. Publish the pack" names PyPI and how to propose the pack for the first-party set.
- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/&lt;path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.

### <a id="k07"></a>K07: Tests: the sample adapter built from the adapter guide is registered and passes the AI coding tool contract

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/contract/guide/test_adapter.py`

**Done when:** `uv run pytest --collect-only -q tests/contract/guide/test_adapter.py` reports no collection error but the import of `tests.contract.guide.script` while that same-wave helper is not integrated. Once it is, the file collects and its only failures come from `docs/technical/guides/adapter.md`, which is not written yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the file.

**Brief:**

Write `tests/contract/guide/test_adapter.py` (`TestAdapterGuide`), which follows `docs/technical/guides/adapter.md` step by step through `GuideScript` (tests/contract/guide/script.py) and the fixtures of `tests/contract/guide/conftest.py`. Another task of this same wave writes that helper and those fixtures, exactly as the interface pins them, so they may not be in your worktree yet: code against the pinned interface, and never write or change them. Until they are integrated, the import of `tests.contract.guide.script` and the missing fixtures are the expected errors, which you report (TKT-4).

The sample adapter of the guide is an AI coding tool adapter. It is the kind with scopes and lacks, the degradations of REQ-T05-07, and the guide also covers the Git host and project-management kinds in prose.

It checks:
- the guide's headings, in order;
- the "1. Choose the kind" table: its three rows, their base classes and groups;
- that "5. Scopes and degradations" names `scopes`, `lacks`, `Lack` and `Degradation`;
- that "6. Credentials in the keyring" names `CredentialStore`, `hscaffold credentials set` and an `HSCAFFOLD_` variable;
- that the sample adapter is listed and loaded by `Registry(paths=[str(site)])` under `RegistryKind.AI_TOOL` with the name `sample`, as `SampleToolAdapter`;
- that it passes every check of `AiAdapterContract` (tests/contract/ai/contract.py) in process, called as `tests/contract/ai/test_contract.py` calls them;
- that the contract suite itself passes on it: a child process runs `sys.executable -m pytest tests/contract/ai/test_contract.py -k SampleToolAdapter -p no:cacheprovider -q` from the repository root, with `PYTHONPATH` set to the site and the repository root joined by `os.pathsep`. It exits 0 and reports passed tests and no failures;
- that the last section names PyPI.

A signature change of `AiToolAdapter` then breaks the guide's sample, and this test fails until the guide is updated.

Specifications:
- [📌 REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criteria 2, 3, 5 and 6.
- [🔌 I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).
- [📌 REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- [📌 REQ-T08-01](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md).
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- [Platforms](docs/specs/05-non-functional/platforms.md).

The guide is written later, so the tests fail on its absence; that is expected. Follow AGENT.md's Tests section and the convention rules. Change no file outside your list.

Interface (the tests and the code meet on it): Helper used: tests.contract.guide.script.GuideScript(page: Path)
- FILE_MARKER = "&lt;!-- file: "
- headings() -> List[str]
- section(heading: str) -> str
- files() -> Dict[str, str]
- commands() -> List[str]
- entry_points() -> List[Tuple[str, str, str]]
- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under "src/" to site/&lt;path without src/>, then declares and installs the entry points of the guide's pyproject.toml.
Fixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.

Test: tests/contract/guide/test_adapter.py, class TestAdapterGuide.

The adapter guide, docs/technical/guides/adapter.md:
- The first line is "# Write an adapter".
- Its "## " headings are exactly, in this order: "1. Choose the kind", "2. Package layout", "3. The entry point", "4. The interface", "5. Scopes and degradations", "6. Credentials in the keyring", "7. Contract tests", "8. Publish the adapter".
- "1. Choose the kind" holds a table with the header "| Kind | Interface | Base class | Entry-point group |" and three rows: base class GitHostAdapter with group hscaffold.git_hosts; ProjectToolAdapter with hscaffold.pm_tools; AiToolAdapter with hscaffold.ai_tools. Base classes and groups are in backticks, and backticks are stripped when the cells are compared. The Interface cell links the interface page of the kind (../interfaces/git-host.md, ../interfaces/pm-tool.md, ../interfaces/ai-tool.md).
- "5. Scopes and degradations" names `scopes`, `lacks`, `Lack` and `Degradation`. "6. Credentials in the keyring" names `CredentialStore`, `hscaffold credentials set` and a variable starting with `HSCAFFOLD_`, in backticks. "8. Publish the adapter" names PyPI and how to propose the adapter for the first-party set.
- Each file of the sample is a fenced block preceded by the line "&lt;!-- file: &lt;path> -->" (blank lines allowed between). The files include at least "pyproject.toml", "src/hscaffold_sample_tool/__init__.py" and "src/hscaffold_sample_tool/tool.py". No other fenced block carries a file marker.
- pyproject.toml declares [project.entry-points."hscaffold.ai_tools"] with sample = "hscaffold_sample_tool.tool:SampleToolAdapter" and no other entry point.
- hscaffold_sample_tool.tool.SampleToolAdapter subclasses AiToolAdapter (hscaffold.extension.adapter.ai.tool), with ID "sample". It passes every check_* of tests.contract.ai.contract.AiAdapterContract, and tests/contract/ai/test_contract.py -k SampleToolAdapter passes in a child process with the site on PYTHONPATH. Its executable does not exist on the machine, and it lists in lacks() each capability it does not implement.
- The page names `hscaffold.ai_tools`, `hscaffold.git_hosts` and `hscaffold.pm_tools` in backticks. A &#96;&#96;&#96;bash block of "7. Contract tests" holds the line "uv run pytest tests/contract/ai -n 2".
- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/&lt;path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.

### <a id="k08"></a>K08: Docs: the architecture and the repository layout pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K01](#k01) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `docs/technical/architecture.md`
- `docs/technical/layout.md`

**Done when:** `uv run pytest tests/layout/documentation/technical/test_architecture.py -k "architecture or layout" -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k "architecture.md or layout.md" -n 2` passes, but for links to the interface and guide pages that other tasks of this wave write.

**Brief:**

Write two pages of the technical documentation.

`docs/technical/architecture.md` describes the engine, the packs, the adapters, the managed files, the orchestrator and the registry. It includes:
- a Mermaid flowchart of how they fit;
- the six layers of D54 (`command` → `module` → `engine` → `extension` → `core` → `model`, each using only those below), read from the root `AGENT.md` section written for Harness-Scaffold;
- how packs and adapters are found through the registry and its entry-point groups (`RegistryKind` of `src/hscaffold/model/extension/registry/enums.py`);
- links to the four interface pages (`interfaces/language-pack.md`, `interfaces/git-host.md`, `interfaces/pm-tool.md`, `interfaces/ai-tool.md`) and the two guides (`guides/pack.md`, `guides/adapter.md`), which other tasks write at the same time.

`docs/technical/layout.md` describes the repository's layout as `docs/specs/03-technical/repository-layout.md` and AGENT.md give it: a `text` tree, then what each folder holds.

Specifications:
- [📌 REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criterion 1.
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- [📌 REQ-T01-06](docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md).
- [docs/specs/03-technical/repository-layout.md](docs/specs/03-technical/repository-layout.md).
- [⚙️ T11 Documentation](docs/specs/03-technical/t11-documentation/README.md).

Write only what the specifications and the code state (TKT-8), in plain British English with no em dash, and name only files and classes that exist. Follow the page and link rules of the interface: absolute develop URLs for code, relative links for technical pages and specs. Change no other file.

Interface (the tests and the code meet on it): Test helper, tests/layout/documentation/technical/page/page.py:
class TechnicalPage (no base class)
  ROOT: ClassVar[Path]  # the repository root: Path(__file__).resolve().parents[5]
  REPOSITORY_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/"
  def __init__(self, path: Path) -> None  # path: absolute path of one Markdown page
  def title(self) -> str  # the first line without its leading "# "; raises AssertionError naming the page when the first line is no "# " title
  def headings(self) -> List[str]  # the text of each "## " line outside fenced blocks, in order
  def section(self, heading: str) -> str  # the text from the line "## &lt;heading>" to the next "## " line or the end; raises AssertionError naming the page and the heading when it is missing
  def blocks(self, language: str, heading: Optional[str] = None) -> List[str]  # the contents of the fenced blocks whose info string's first word is language, in order, in the whole page or only in that section
  def table(self, heading: str) -> List[Dict[str, str]]  # the rows of the first pipe table of the section, keyed by the header cells, with backticks and surrounding spaces stripped from every cell
  def links(self) -> List[str]  # the target of every inline Markdown link [text](target) outside fenced blocks, in order
  def code_names(self) -> List[str]  # every backticked token outside fenced blocks, in order
  def missing_targets(self) -> List[str]  # each link target whose file or folder does not exist. Checked: a relative target, with any '#fragment' dropped, resolved from the page's folder; a repository URL REPOSITORY_URL + "blob/develop/&lt;path>" or REPOSITORY_URL + "tree/develop/&lt;path>", resolved from ROOT. Ignored: any other http(s) URL, mailto:, and a pure '#anchor'.

Tests:
- tests/layout/documentation/technical/page/test_page.py: class TestTechnicalPage, on pages written under tmp_path.
- tests/layout/documentation/technical/test_architecture.py: class TestTechnicalPages, parametrised by page file name.
- tests/layout/documentation/technical/test_link.py: class TestTechnicalLinks, parametrised by the page path relative to docs/technical/.

What the pages hold, which the doc-writers write and the tests check:
- docs/technical/architecture.md: the first line is "# Architecture". It has at least one &#96;&#96;&#96;mermaid block. Its text, lower-cased, names "engine", "language pack", "adapter", "managed file", "orchestrator" and "registry". It names each of the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.
- docs/technical/layout.md: the first line is "# Repository layout". It has a &#96;&#96;&#96;text block (the tree). It names, in backticks, `src/hscaffold/`, `src/hscaffold/conf/`, `tests/`, `tests/contract/`, `tests/convention/` and `docs/`.
- docs/technical/configuration.md: the first line is "# Configuration". It names `harness.yaml` in backticks. Its first &#96;&#96;&#96;yaml block loads with yaml.safe_load and validates with HarnessConfig.model_validate (module hscaffold.model.core.config.harness.config.config). Every top-level key of that block appears in backticks outside the block.
- docs/technical/coding-rules.md: the first line is "# Coding rules". It links REPOSITORY_URL + "blob/develop/AGENT.md". It names `tests/convention/` in backticks, and the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.
- Every *.md under docs/technical/, README.md and sub-folders included, follows three rules. missing_targets() == []. Each backticked token that starts with "src/", "tests/" or "docs/" and holds no space, "&lt;", "*" or "..." exists from ROOT. Each backticked token that starts with "hscaffold.", has at least two dots and holds no space, "&lt;", "*" or "..." is an importable module, or an importable module followed by one attribute of it.
- Site pages (every page but README.md) link code, tests and root files with REPOSITORY_URL + "blob/develop/&lt;path>" for a file or REPOSITORY_URL + "tree/develop/&lt;path>" for a folder. Links between technical pages, and to docs/specs/ pages, are relative.

### <a id="k09"></a>K09: Docs: the configuration and the coding rules pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K01](#k01) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `docs/technical/configuration.md`
- `docs/technical/coding-rules.md`

**Done when:** `uv run pytest tests/layout/documentation/technical/test_architecture.py -k "configuration or coding-rules" -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k "configuration.md or coding-rules.md" -n 2` passes, but for links to pages that other tasks of this wave write.

**Brief:**

Write two pages of the technical documentation.

`docs/technical/configuration.md` documents `harness.yaml`. Give one complete example in a `yaml` block that validates with `HarnessConfig` (`src/hscaffold/model/core/config/harness/config/config.py` and the section models it uses). Then give one part per top-level key, saying what it holds, its default and the model that reads it. Read `HarnessConfig` as it is when you run, and never change it: T3.37 holds it.

`docs/technical/coding-rules.md` summarises the coding rules the code follows. Base it on the section of the root `AGENT.md` written for Harness-Scaffold, which is the source project's AGENT.md with its differences (D21):
- the six layers of D54;
- the command-line rules (Typer only in `command/`);
- models (D37) and data names (D38);
- one class and one file per entity, folder and file names, loggers and exceptions;
- the convention tests of `tests/convention/` and how to run them.
Link AGENT.md at its absolute develop URL rather than copying it.

Specifications:
- [📌 REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criterion 1.
- [📌 REQ-T01-06](docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md).
- [⚙️ T11 Documentation](docs/specs/03-technical/t11-documentation/README.md).

Write only what the specifications and the code state (TKT-8), in plain British English with no em dash. Follow the page and link rules of the interface. Change no other file.

Interface (the tests and the code meet on it): Test helper, tests/layout/documentation/technical/page/page.py:
class TechnicalPage (no base class)
  ROOT: ClassVar[Path]  # the repository root: Path(__file__).resolve().parents[5]
  REPOSITORY_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/"
  def __init__(self, path: Path) -> None  # path: absolute path of one Markdown page
  def title(self) -> str  # the first line without its leading "# "; raises AssertionError naming the page when the first line is no "# " title
  def headings(self) -> List[str]  # the text of each "## " line outside fenced blocks, in order
  def section(self, heading: str) -> str  # the text from the line "## &lt;heading>" to the next "## " line or the end; raises AssertionError naming the page and the heading when it is missing
  def blocks(self, language: str, heading: Optional[str] = None) -> List[str]  # the contents of the fenced blocks whose info string's first word is language, in order, in the whole page or only in that section
  def table(self, heading: str) -> List[Dict[str, str]]  # the rows of the first pipe table of the section, keyed by the header cells, with backticks and surrounding spaces stripped from every cell
  def links(self) -> List[str]  # the target of every inline Markdown link [text](target) outside fenced blocks, in order
  def code_names(self) -> List[str]  # every backticked token outside fenced blocks, in order
  def missing_targets(self) -> List[str]  # each link target whose file or folder does not exist. Checked: a relative target, with any '#fragment' dropped, resolved from the page's folder; a repository URL REPOSITORY_URL + "blob/develop/&lt;path>" or REPOSITORY_URL + "tree/develop/&lt;path>", resolved from ROOT. Ignored: any other http(s) URL, mailto:, and a pure '#anchor'.

Tests:
- tests/layout/documentation/technical/page/test_page.py: class TestTechnicalPage, on pages written under tmp_path.
- tests/layout/documentation/technical/test_architecture.py: class TestTechnicalPages, parametrised by page file name.
- tests/layout/documentation/technical/test_link.py: class TestTechnicalLinks, parametrised by the page path relative to docs/technical/.

What the pages hold, which the doc-writers write and the tests check:
- docs/technical/architecture.md: the first line is "# Architecture". It has at least one &#96;&#96;&#96;mermaid block. Its text, lower-cased, names "engine", "language pack", "adapter", "managed file", "orchestrator" and "registry". It names each of the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.
- docs/technical/layout.md: the first line is "# Repository layout". It has a &#96;&#96;&#96;text block (the tree). It names, in backticks, `src/hscaffold/`, `src/hscaffold/conf/`, `tests/`, `tests/contract/`, `tests/convention/` and `docs/`.
- docs/technical/configuration.md: the first line is "# Configuration". It names `harness.yaml` in backticks. Its first &#96;&#96;&#96;yaml block loads with yaml.safe_load and validates with HarnessConfig.model_validate (module hscaffold.model.core.config.harness.config.config). Every top-level key of that block appears in backticks outside the block.
- docs/technical/coding-rules.md: the first line is "# Coding rules". It links REPOSITORY_URL + "blob/develop/AGENT.md". It names `tests/convention/` in backticks, and the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.
- Every *.md under docs/technical/, README.md and sub-folders included, follows three rules. missing_targets() == []. Each backticked token that starts with "src/", "tests/" or "docs/" and holds no space, "&lt;", "*" or "..." exists from ROOT. Each backticked token that starts with "hscaffold.", has at least two dots and holds no space, "&lt;", "*" or "..." is an importable module, or an importable module followed by one attribute of it.
- Site pages (every page but README.md) link code, tests and root files with REPOSITORY_URL + "blob/develop/&lt;path>" for a file or REPOSITORY_URL + "tree/develop/&lt;path>" for a folder. Links between technical pages, and to docs/specs/ pages, are relative.

### <a id="k10"></a>K10: Docs: the language pack and Git host interface pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K01](#k01), [K02](#k02), [K05](#k05) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `docs/technical/interfaces/language-pack.md`
- `docs/technical/interfaces/git-host.md`

**Done when:** `uv run pytest tests/layout/documentation/technical/test_interface.py -k "language-pack or git-host" -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k "interfaces/language-pack.md or interfaces/git-host.md" -n 2` passes, but for links to pages that other tasks of this wave write.

**Brief:**

Write the interface pages of `LanguagePack` and `GitHostAdapter`, each with the sections the interface pins:
- Operations: every operation of `OPERATIONS`, with what it does;
- Signatures: the class line and each compared def copied from the source, decorators and docstrings left out, body `...`;
- Models: the Pydantic models the operations take and return, with their modules;
- Errors: the `SE` errors they raise, with their modules;
- Registration: the entry-point group and a `toml` example of `[project.entry-points."<group>"]`;
- Contract tests: what `tests/contract/language/pack/` and `tests/contract/git/host/` check, and how to run them.

The Git host page also states the reserved operations and the degradations of a missing capability. Read the code as it is when you run: `src/hscaffold/extension/pack/pack.py` and `src/hscaffold/extension/adapter/git/host.py`. Read host.py without changing it: T7.01 holds it.

Specifications:
- [🔌 I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).
- [📌 REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criteria 2 to 5.
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- [📌 REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) (degradations applied to hosts).

Write only what the specifications and the code state (TKT-8), in plain British English with no em dash. Link the code with absolute develop URLs, and the specifications and other technical pages relatively. Change no other file.

Interface (the tests and the code meet on it): Helpers used (written by other test tasks, imported by full path):
- tests.layout.documentation.technical.page.page.TechnicalPage(path: Path)
  - ROOT: ClassVar[Path]
  - REPOSITORY_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/"
  - title() -> str
  - headings() -> List[str]
  - section(heading: str) -> str
  - blocks(language: str, heading: Optional[str] = None) -> List[str]
  - table(heading: str) -> List[Dict[str, str]], with backticks stripped from the cells
  - links() -> List[str]
  - code_names() -> List[str]
  - missing_targets() -> List[str]
- tests.layout.documentation.technical.signature.signature.InterfaceSignature(class_name: str)
  - from_source(source: str) -> Dict[str, str]
  - from_block(block: str) -> Dict[str, str]
  - differences(page: Dict[str, str], code: Dict[str, str]) -> List[str]
  - Compared methods: every def directly in the class body whose name does not start with "_", plus "__init__", plus every def with an abstractmethod decorator. Each is rendered as ast.unparse of the def with no decorators, no docstring and the body `...`.

Test: tests/layout/documentation/technical/test_interface.py, class TestInterfacePages, parametrised by page file name.

The four pages, each with its class, group and contract folder:
| Page | Module | Class | Entry-point group | Contract folder | Specification |
| docs/technical/interfaces/language-pack.md | hscaffold.extension.pack.pack | LanguagePack | hscaffold.language_packs | tests/contract/language/pack/ | I-T02-01 |
| docs/technical/interfaces/git-host.md | hscaffold.extension.adapter.git.host | GitHostAdapter | hscaffold.git_hosts | tests/contract/git/host/ | I-T03-01 |
| docs/technical/interfaces/pm-tool.md | hscaffold.extension.adapter.pm.tool | ProjectToolAdapter | hscaffold.pm_tools | tests/contract/pm/ | I-T04-01 |
| docs/technical/interfaces/ai-tool.md | hscaffold.extension.adapter.ai.tool | AiToolAdapter | hscaffold.ai_tools | tests/contract/ai/ | I-T05-01 |
(The group of each is RegistryKind.&lt;KIND>.group of hscaffold.model.extension.registry.enums.)

What each page holds:
- The first line is a "# " title.
- Its "## " headings include, in this order: "Operations", "Signatures", "Models", "Errors", "Registration", "Contract tests". Other headings may come before, between or after them.
- "## Signatures" holds exactly one &#96;&#96;&#96;python block: `class <Class>(<its bases as in the source>):`, then one def per compared method, decorators and docstrings left out, each body `...`. InterfaceSignature(&lt;Class>).differences(from_block(block), from_source(source of the module)) == [].
- "## Operations" holds a table with the header "| Operation | What it does |". Every Operation cell is the name of a method of the Signatures block. When the class has OPERATIONS, the set of Operation cells equals set(&lt;Class>.OPERATIONS).
- "## Models" holds a table with the header "| Model | Module |" and at least one row. Each Module imports with importlib, and Model is an attribute of it that is a subclass of pydantic.BaseModel.
- "## Errors" holds a table with the header "| Error | Module |" and at least one row. Each Module imports, and Error is an attribute of it that is a subclass of Exception and whose name starts with "SE".
- "## Registration" names the entry-point group in backticks and holds a &#96;&#96;&#96;toml block that contains the line [project.entry-points."&lt;group>"].
- "## Contract tests" holds at least one link https://github.com/gpbcom/harness-scaffold/blob/develop/&lt;path> or .../tree/develop/&lt;path> whose &lt;path> starts with the page's contract folder (trailing "/" optional for a folder) and exists.
- Links: site pages link code and tests with those absolute develop URLs, and other technical pages and docs/specs/ pages relatively. TechnicalPage(page).missing_targets() == [].

### <a id="k11"></a>K11: Docs: the project-management and AI coding tool interface pages

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K01](#k01), [K02](#k02), [K05](#k05) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `docs/technical/interfaces/pm-tool.md`
- `docs/technical/interfaces/ai-tool.md`

**Done when:** `uv run pytest tests/layout/documentation/technical/test_interface.py -k "pm-tool or ai-tool" -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k "interfaces/pm-tool.md or interfaces/ai-tool.md" -n 2` passes, but for links to pages that other tasks of this wave write.

**Brief:**

Write the interface pages of `ProjectToolAdapter` and `AiToolAdapter`, each with the sections the interface pins:
- Operations: for ProjectToolAdapter every operation of `OPERATIONS`; for AiToolAdapter the public operations an adapter provides or overrides;
- Signatures: the class line and each compared def copied from the source, the abstract private hooks of AiToolAdapter included, decorators and docstrings left out, body `...`;
- Models: with their modules;
- Errors: the `SE` errors, with their modules;
- Registration: the entry-point group and a `toml` example;
- Contract tests: what `tests/contract/pm/` and `tests/contract/ai/` check, and how to run them.

The AI coding tool page also states the project and global scopes and the lacks that replace a missing capability (REQ-T05-07). The project-management page states the degradations and the claimed-item and transition errors. Read the code as it is when you run: `src/hscaffold/extension/adapter/pm/tool.py` and `src/hscaffold/extension/adapter/ai/tool.py`.

Specifications:
- [🔌 I-T04-01](docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- [📌 REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- [📌 REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criteria 2 to 5.
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).

Write only what the specifications and the code state (TKT-8), in plain British English with no em dash. Link the code with absolute develop URLs, and the specifications and other technical pages relatively. Change no other file.

Interface (the tests and the code meet on it): Helpers used (written by other test tasks, imported by full path):
- tests.layout.documentation.technical.page.page.TechnicalPage(path: Path)
  - ROOT: ClassVar[Path]
  - REPOSITORY_URL: ClassVar[str] = "https://github.com/gpbcom/harness-scaffold/"
  - title() -> str
  - headings() -> List[str]
  - section(heading: str) -> str
  - blocks(language: str, heading: Optional[str] = None) -> List[str]
  - table(heading: str) -> List[Dict[str, str]], with backticks stripped from the cells
  - links() -> List[str]
  - code_names() -> List[str]
  - missing_targets() -> List[str]
- tests.layout.documentation.technical.signature.signature.InterfaceSignature(class_name: str)
  - from_source(source: str) -> Dict[str, str]
  - from_block(block: str) -> Dict[str, str]
  - differences(page: Dict[str, str], code: Dict[str, str]) -> List[str]
  - Compared methods: every def directly in the class body whose name does not start with "_", plus "__init__", plus every def with an abstractmethod decorator. Each is rendered as ast.unparse of the def with no decorators, no docstring and the body `...`.

Test: tests/layout/documentation/technical/test_interface.py, class TestInterfacePages, parametrised by page file name.

The four pages, each with its class, group and contract folder:
| Page | Module | Class | Entry-point group | Contract folder | Specification |
| docs/technical/interfaces/language-pack.md | hscaffold.extension.pack.pack | LanguagePack | hscaffold.language_packs | tests/contract/language/pack/ | I-T02-01 |
| docs/technical/interfaces/git-host.md | hscaffold.extension.adapter.git.host | GitHostAdapter | hscaffold.git_hosts | tests/contract/git/host/ | I-T03-01 |
| docs/technical/interfaces/pm-tool.md | hscaffold.extension.adapter.pm.tool | ProjectToolAdapter | hscaffold.pm_tools | tests/contract/pm/ | I-T04-01 |
| docs/technical/interfaces/ai-tool.md | hscaffold.extension.adapter.ai.tool | AiToolAdapter | hscaffold.ai_tools | tests/contract/ai/ | I-T05-01 |
(The group of each is RegistryKind.&lt;KIND>.group of hscaffold.model.extension.registry.enums.)

What each page holds:
- The first line is a "# " title.
- Its "## " headings include, in this order: "Operations", "Signatures", "Models", "Errors", "Registration", "Contract tests". Other headings may come before, between or after them.
- "## Signatures" holds exactly one &#96;&#96;&#96;python block: `class <Class>(<its bases as in the source>):`, then one def per compared method, decorators and docstrings left out, each body `...`. InterfaceSignature(&lt;Class>).differences(from_block(block), from_source(source of the module)) == [].
- "## Operations" holds a table with the header "| Operation | What it does |". Every Operation cell is the name of a method of the Signatures block. When the class has OPERATIONS, the set of Operation cells equals set(&lt;Class>.OPERATIONS).
- "## Models" holds a table with the header "| Model | Module |" and at least one row. Each Module imports with importlib, and Model is an attribute of it that is a subclass of pydantic.BaseModel.
- "## Errors" holds a table with the header "| Error | Module |" and at least one row. Each Module imports, and Error is an attribute of it that is a subclass of Exception and whose name starts with "SE".
- "## Registration" names the entry-point group in backticks and holds a &#96;&#96;&#96;toml block that contains the line [project.entry-points."&lt;group>"].
- "## Contract tests" holds at least one link https://github.com/gpbcom/harness-scaffold/blob/develop/&lt;path> or .../tree/develop/&lt;path> whose &lt;path> starts with the page's contract folder (trailing "/" optional for a folder) and exists.
- Links: site pages link code and tests with those absolute develop URLs, and other technical pages and docs/specs/ pages relatively. TechnicalPage(page).missing_targets() == [].

### <a id="k12"></a>K12: Docs: the guide to write a language pack, with its tested sample pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K03](#k03), [K06](#k06) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `docs/technical/guides/pack.md`

**Done when:** `uv run pytest tests/contract/guide/test_pack.py -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k "guides/pack.md" -n 2` passes, but for links to pages that other tasks of this wave write.

**Brief:**

Write `docs/technical/guides/pack.md`. It walks a pack author from an empty package to a registered pack that passes its contract tests, in the eight sections the interface pins:
- the package layout;
- the `pyproject.toml` entry point in `hscaffold.language_packs`;
- the interface of `LanguagePack`, linking `../interfaces/language-pack.md`;
- what a pack holds: rules, skills, agents' instructions, checks and skeleton;
- the templates;
- the toolchain defaults (REQ-T02-02 shows the Python pack's uv, ruff, mypy and pytest as the example);
- the contract tests: install the pack in the environment of a Harness-Scaffold checkout, then run the suite, which picks it up through the registry;
- publishing on PyPI, and how to propose the pack for the first-party set (Proposed in REQ-T11-05).

The sample pack is written in the guide itself, one fenced block per file, each preceded by its file marker. A test extracts those files, installs them and runs the contract on them, so the code must be complete and correct: `SamplePack` must pass every check of `tests/contract/language/pack/contract.py`. Study `tests/contract/language/pack/fake/pack.py` (`FakeLanguagePack`) and `src/hscaffold/extension/pack/pack.py` to see what the contract requires: comment styles for each extension, `SELanguagePackToolchainUnknownError` for an unknown toolchain, nothing written to disk, and equal answers on repeated calls. Do not copy the fake: write a small pack for a made-up language.

Specifications:
- [📌 REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criteria 1, 3, 5 and 6.
- [🔌 I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).
- [📌 REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md).
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- [Platforms](docs/specs/05-non-functional/platforms.md).

Plain British English, no em dash, no invented facts (TKT-8). Change no other file.

Interface (the tests and the code meet on it): Helper used: tests.contract.guide.script.GuideScript(page: Path)
- FILE_MARKER = "&lt;!-- file: "
- headings() -> List[str]
- section(heading: str) -> str
- files() -> Dict[str, str]
- commands() -> List[str]
- entry_points() -> List[Tuple[str, str, str]]
- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under "src/" to site/&lt;path without src/>, then declares and installs the entry points of the guide's pyproject.toml.
Fixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.

Test: tests/contract/guide/test_pack.py, class TestPackGuide.

The pack guide, docs/technical/guides/pack.md:
- The first line is "# Write a language pack".
- Its "## " headings are exactly, in this order: "1. Package layout", "2. The entry point", "3. The interface", "4. What a pack holds", "5. Templates", "6. Toolchain defaults", "7. Contract tests", "8. Publish the pack".
- Each file of the sample is a fenced block preceded by the line "&lt;!-- file: &lt;path> -->" (blank lines allowed between). The files include at least "pyproject.toml", "src/hscaffold_sample_pack/__init__.py" and "src/hscaffold_sample_pack/pack.py". More files under src/hscaffold_sample_pack/ (templates) are allowed. No other fenced block carries a file marker.
- pyproject.toml declares [project.entry-points."hscaffold.language_packs"] with sample = "hscaffold_sample_pack.pack:SamplePack" and no other entry point.
- hscaffold_sample_pack.pack.SamplePack subclasses LanguagePack (hscaffold.extension.pack.pack). describe().id == "sample", and describe().interface_version == LanguagePack.INTERFACE_VERSION. It passes every check_* of tests.contract.language.pack.contract.LanguagePackContract, and tests/contract/language/pack/test_contract.py -k SamplePack passes in a child process with the site on PYTHONPATH. It writes no file and runs no process.
- The page names `hscaffold.language_packs` in backticks. A &#96;&#96;&#96;bash block of "7. Contract tests" holds the line "uv run pytest tests/contract/language/pack -n 2".
- "4. What a pack holds" names the rules, skills, agents' instructions, checks and skeleton (`rules`, `agent_instructions`, `checks`, `skeleton`). "6. Toolchain defaults" names `commands` and `COMMAND_NAMES`. "8. Publish the pack" names PyPI and how to propose the pack for the first-party set.
- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/&lt;path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.

### <a id="k13"></a>K13: Docs: the guide to write an adapter, with its tested sample AI coding tool adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K03](#k03), [K07](#k07) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `docs/technical/guides/adapter.md`

**Done when:** `uv run pytest tests/contract/guide/test_adapter.py -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k "guides/adapter.md" -n 2` passes, but for links to pages that other tasks of this wave write.

**Brief:**

Write `docs/technical/guides/adapter.md`. It walks an adapter author from an empty package to a registered adapter that passes its contract tests, in the eight sections the interface pins:
- choosing the kind: Git host, project management or AI coding tool, in the pinned table with each base class, entry-point group and interface page;
- the package layout;
- the entry point;
- the interface;
- the scopes and the degradations: the `lacks()` of an AI coding tool, and the `Degradation` of a Git host or project-management operation (REQ-T05-07);
- the credentials through the keyring: `CredentialStore` of `src/hscaffold/core/credential/store.py`, `hscaffold credentials set <name>` and the `HSCAFFOLD_<NAME>_TOKEN` override (REQ-T08-01). Read `docs/technical/adapters/github.md` for the wording already used;
- the contract tests;
- publishing on PyPI, and how to propose the adapter for the first-party set (Proposed).

The worked sample is an AI coding tool adapter, `SampleToolAdapter`, written in the guide's file blocks. A test extracts the files, installs them and runs `AiAdapterContract` and `tests/contract/ai/test_contract.py` on it, so the code must be complete and correct. Study `tests/contract/ai/fake/tool.py` (`FakeAiToolAdapter`), `tests/contract/ai/contract.py` and `src/hscaffold/extension/adapter/ai/tool.py`; do not copy the fake. For the Git host and project-management kinds, show what differs (base class, group, contract folder, degradations, reserved operations) in prose and short excerpts with no file marker.

Specifications:
- [📌 REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criteria 2, 3, 5 and 6.
- [🔌 I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- [📌 REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- [📌 REQ-T08-01](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md).
- [📌 REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).
- [Platforms](docs/specs/05-non-functional/platforms.md).

Plain British English, no em dash, no invented facts (TKT-8). Change no other file.

Interface (the tests and the code meet on it): Helper used: tests.contract.guide.script.GuideScript(page: Path)
- FILE_MARKER = "&lt;!-- file: "
- headings() -> List[str]
- section(heading: str) -> str
- files() -> Dict[str, str]
- commands() -> List[str]
- entry_points() -> List[Tuple[str, str, str]]
- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under "src/" to site/&lt;path without src/>, then declares and installs the entry points of the guide's pyproject.toml.
Fixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.

Test: tests/contract/guide/test_adapter.py, class TestAdapterGuide.

The adapter guide, docs/technical/guides/adapter.md:
- The first line is "# Write an adapter".
- Its "## " headings are exactly, in this order: "1. Choose the kind", "2. Package layout", "3. The entry point", "4. The interface", "5. Scopes and degradations", "6. Credentials in the keyring", "7. Contract tests", "8. Publish the adapter".
- "1. Choose the kind" holds a table with the header "| Kind | Interface | Base class | Entry-point group |" and three rows: base class GitHostAdapter with group hscaffold.git_hosts; ProjectToolAdapter with hscaffold.pm_tools; AiToolAdapter with hscaffold.ai_tools. Base classes and groups are in backticks, and backticks are stripped when the cells are compared. The Interface cell links the interface page of the kind (../interfaces/git-host.md, ../interfaces/pm-tool.md, ../interfaces/ai-tool.md).
- "5. Scopes and degradations" names `scopes`, `lacks`, `Lack` and `Degradation`. "6. Credentials in the keyring" names `CredentialStore`, `hscaffold credentials set` and a variable starting with `HSCAFFOLD_`, in backticks. "8. Publish the adapter" names PyPI and how to propose the adapter for the first-party set.
- Each file of the sample is a fenced block preceded by the line "&lt;!-- file: &lt;path> -->" (blank lines allowed between). The files include at least "pyproject.toml", "src/hscaffold_sample_tool/__init__.py" and "src/hscaffold_sample_tool/tool.py". No other fenced block carries a file marker.
- pyproject.toml declares [project.entry-points."hscaffold.ai_tools"] with sample = "hscaffold_sample_tool.tool:SampleToolAdapter" and no other entry point.
- hscaffold_sample_tool.tool.SampleToolAdapter subclasses AiToolAdapter (hscaffold.extension.adapter.ai.tool), with ID "sample". It passes every check_* of tests.contract.ai.contract.AiAdapterContract, and tests/contract/ai/test_contract.py -k SampleToolAdapter passes in a child process with the site on PYTHONPATH. Its executable does not exist on the machine, and it lists in lacks() each capability it does not implement.
- The page names `hscaffold.ai_tools`, `hscaffold.git_hosts` and `hscaffold.pm_tools` in backticks. A &#96;&#96;&#96;bash block of "7. Contract tests" holds the line "uv run pytest tests/contract/ai -n 2".
- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/&lt;path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.

### <a id="k15"></a>K15: Docs: the READMEs of tests/contract and tests/layout for the new test folders

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | none |

**Files** (only this task may change them in its wave):

- `tests/contract/README.md`
- `tests/contract/.graphify/`
- `tests/layout/README.md`
- `tests/layout/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/contract` prints nothing, and so does `python3 .claude/scripts/docs/readmes.py check --folder tests/layout`.

**Brief:**

Update two READMEs for the test folders this ticket adds, following the readme skill (`.claude/skills/readme/`) and TKT-29 (`docs/harness/rules/tkt-29.md`).

`tests/contract/README.md` gets the guide suite (`guide/`, built by T9.09):
- the status note;
- a row in the Delivers table for [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md);
- what `GuideScript` does;
- how `test_pack.py` and `test_adapter.py` build the sample pack and the sample adapter from the guides, find them through the registry ([REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)) and run the contract suites on them in a child process;
- the Structure tree and a Testing command (`uv run pytest tests/contract/guide -n 2`).

`tests/layout/README.md` gets `documentation/technical/`:
- the `TechnicalPage` and `InterfaceSignature` helpers;
- the overview, interface and link tests, and the signature comparison that fails when an interface changes before its page ([REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md));
- the new pages of the site navigation test.

Redraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/contract` and `--folder tests/layout`, then update the graph paragraph's figures. Describe what the code does, as read from the files. Plain British English, no em dash. Change no other file.

### <a id="k14"></a>K14: Docs: the technical entry page, its README and the site navigation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K04](#k04), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/index.md`
- `docs/technical/README.md`
- `docs/technical/.graphify/`
- `mkdocs.yml`
- `docs/technical/adapters/github.md`
- `docs/technical/adapters/github-projects.md`
- `docs/technical/adapters/gitlab.md`
- `docs/technical/adapters/gitlab-issues.md`

**Done when:** `uv run pytest tests/layout/documentation -n 2` passes: the strict site build, the navigation, the technical pages, the interface pages and every link. `uv run pytest tests/contract/guide -n 2` passes. `python3 .claude/scripts/docs/readmes.py check --folder docs/technical` prints nothing.

**Brief:**

Finish the technical documentation once every page exists.

1. Rewrite `docs/technical/index.md` as the entry page. Keep its `# ` title. Add the parts Architecture (architecture, layout, configuration, coding rules), Interfaces (the four interface pages), Guides (pack and adapter) and Adapters (the four existing pages), with a one-line description per page and relative links.
2. Change the "Technical documentation" entry of `mkdocs.yml` exactly as the interface pins. Leave the rest of the file as it is.
3. Update `docs/technical/README.md` to the readme skill's shape (`.claude/skills/readme/`): status, overview table of every page with its specification, business logic, How it works with its Mermaid diagram (add the interface pages, the guides and the tests that check them: `tests/layout/documentation/technical/` and `tests/contract/guide/`), Structure tree and Pages. Keep the line `> No code graph: this folder holds documentation pages and no code.`, and create `docs/technical/.graphify/` only if `readmes.py check` asks for it.
4. Run the link test on the four adapter pages. Change them only to fix what `tests/layout/documentation/technical/test_link.py` reports.

Specifications:
- [📌 REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criteria 1, 4 and 6.
- [📌 REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md).
- [⚙️ T11 Documentation](docs/specs/03-technical/t11-documentation/README.md).
- TKT-29 (`docs/harness/rules/tkt-29.md`).

If a page another task wrote fails a test, report it in `blocked_by`: never change it (TKT-19). Plain British English, no em dash. Change no other file.

Interface (the tests and the code meet on it): tests/layout/documentation/test_site.py, class TestDocumentationSite (existing):
- New ClassVar, below MANUAL_PAGES:
  TECHNICAL_PAGES: ClassVar[List[str]] = ["technical/architecture.md", "technical/layout.md", "technical/configuration.md", "technical/coding-rules.md", "technical/interfaces/language-pack.md", "technical/interfaces/git-host.md", "technical/interfaces/pm-tool.md", "technical/interfaces/ai-tool.md", "technical/guides/pack.md", "technical/guides/adapter.md"]
- test_the_navigation_is_exactly_the_planned_one asserts self._paths(nav[2]) == ["technical/index.md", *self.TECHNICAL_PAGES, *adapters], where adapters is the sorted glob of docs/technical/adapters/*.md, as today.

mkdocs.yml, the nav entry "Technical documentation", exactly:
  - Technical documentation:
      - technical/index.md
      - technical/architecture.md
      - technical/layout.md
      - technical/configuration.md
      - technical/coding-rules.md
      - Interfaces:
          - technical/interfaces/language-pack.md
          - technical/interfaces/git-host.md
          - technical/interfaces/pm-tool.md
          - technical/interfaces/ai-tool.md
      - Guides:
          - technical/guides/pack.md
          - technical/guides/adapter.md
      - Adapters: (the four adapter pages, unchanged and sorted)
The sections Home and User manual are unchanged. Every page of the nav starts with a "# " title line, and `mkdocs build --strict` prints no WARNING.

The link rules of the technical pages are checked by tests/layout/documentation/technical/test_link.py (TestTechnicalLinks, parametrised by the page path relative to docs/technical/):
- missing_targets() is empty. A relative link, with any '#fragment' dropped, resolves from the page's folder. A link https://github.com/gpbcom/harness-scaffold/blob/develop/&lt;path> or .../tree/develop/&lt;path> resolves from the repository root.
- Each backticked token starting with src/, tests/ or docs/ (with no space, '&lt;', '*' or '...') exists.
- Each backticked token starting with hscaffold. with at least two dots imports as a module, or as a module and one attribute.
- Site pages link code and root files with the absolute develop URLs above. Links between technical pages, and to docs/specs/, are relative.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the technical overview pages and every link of docs/technical",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/technical/page/page.py",
      "tests/layout/documentation/technical/page/test_page.py",
      "tests/layout/documentation/technical/test_architecture.py",
      "tests/layout/documentation/technical/test_link.py"
    ],
    "brief": "Write the tests that fix the overview pages of the technical documentation and the link rule of every page of `docs/technical/`, before the pages are written.\n\nWhat you build:\n1. The helper `TechnicalPage` in `tests/layout/documentation/technical/page/page.py`, exactly as pinned in the interface. It is a test helper: one class, no module-level code, `from __future__ import annotations` first, standard library only (plus `yaml` if you need it).\n2. `tests/layout/documentation/technical/page/test_page.py` (`TestTechnicalPage`). It writes small Markdown pages under `tmp_path` and checks each method: title, headings outside fenced blocks, section, fenced blocks by language and by section, the first pipe table of a section, links and code names outside fences, and `missing_targets`. For `missing_targets`, check a broken relative link, a broken repository URL and an ignored external URL.\n3. `tests/layout/documentation/technical/test_architecture.py` (`TestTechnicalPages`). It checks `architecture.md`, `layout.md`, `configuration.md` and `coding-rules.md` as the interface pins. Every test is parametrised by page, with the page file name as its id (`architecture.md`...), so `-k architecture` selects one page. For `configuration.md`, the first ```yaml block must validate with `HarnessConfig.model_validate` (read the model at `src/hscaffold/model/core/config/harness/config/config.py` without changing it: T3.37 holds it).\n4. `tests/layout/documentation/technical/test_link.py` (`TestTechnicalLinks`). It is parametrised over every `*.md` under `docs/technical/`, `README.md` and sub-folders included, with the path relative to `docs/technical/` as its id (`interfaces/ai-tool.md`). Check that `missing_targets()` is empty, that each backticked repository path exists and that each backticked dotted `hscaffold` name imports, by the rules of the interface.\n\nSpecifications:\n- [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criteria 1 and 4.\n- [REQ-T01-06](docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md), the coding rules page.\n- [T11 Documentation](docs/specs/03-technical/t11-documentation/README.md).\n\nFollow AGENT.md's Tests section and the convention rules: one `Test<Subject>` class per file, test names as sentences, `typing` generics, no `|` unions, no `Any`, and no `__init__.py`.\n\nThe pages do not exist yet, so `test_architecture.py` fails, and so may `test_link.py` on the pages that are missing. That is expected. Change no file outside your list.\n\nInterface (the tests and the code meet on it): Test helper, tests/layout/documentation/technical/page/page.py:\nclass TechnicalPage (no base class)\n  ROOT: ClassVar[Path]  # the repository root: Path(__file__).resolve().parents[5]\n  REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  def __init__(self, path: Path) -> None  # path: absolute path of one Markdown page\n  def title(self) -> str  # the first line without its leading \"# \"; raises AssertionError naming the page when the first line is no \"# \" title\n  def headings(self) -> List[str]  # the text of each \"## \" line outside fenced blocks, in order\n  def section(self, heading: str) -> str  # the text from the line \"## <heading>\" to the next \"## \" line or the end; raises AssertionError naming the page and the heading when it is missing\n  def blocks(self, language: str, heading: Optional[str] = None) -> List[str]  # the contents of the fenced blocks whose info string's first word is language, in order, in the whole page or only in that section\n  def table(self, heading: str) -> List[Dict[str, str]]  # the rows of the first pipe table of the section, keyed by the header cells, with backticks and surrounding spaces stripped from every cell\n  def links(self) -> List[str]  # the target of every inline Markdown link [text](target) outside fenced blocks, in order\n  def code_names(self) -> List[str]  # every backticked token outside fenced blocks, in order\n  def missing_targets(self) -> List[str]  # each link target whose file or folder does not exist. Checked: a relative target, with any '#fragment' dropped, resolved from the page's folder; a repository URL REPOSITORY_URL + \"blob/develop/<path>\" or REPOSITORY_URL + \"tree/develop/<path>\", resolved from ROOT. Ignored: any other http(s) URL, mailto:, and a pure '#anchor'.\n\nTests:\n- tests/layout/documentation/technical/page/test_page.py: class TestTechnicalPage, on pages written under tmp_path.\n- tests/layout/documentation/technical/test_architecture.py: class TestTechnicalPages, parametrised by page file name.\n- tests/layout/documentation/technical/test_link.py: class TestTechnicalLinks, parametrised by the page path relative to docs/technical/.\n\nWhat the pages hold, which the doc-writers write and the tests check:\n- docs/technical/architecture.md: the first line is \"# Architecture\". It has at least one ```mermaid block. Its text, lower-cased, names \"engine\", \"language pack\", \"adapter\", \"managed file\", \"orchestrator\" and \"registry\". It names each of the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- docs/technical/layout.md: the first line is \"# Repository layout\". It has a ```text block (the tree). It names, in backticks, `src/hscaffold/`, `src/hscaffold/conf/`, `tests/`, `tests/contract/`, `tests/convention/` and `docs/`.\n- docs/technical/configuration.md: the first line is \"# Configuration\". It names `harness.yaml` in backticks. Its first ```yaml block loads with yaml.safe_load and validates with HarnessConfig.model_validate (module hscaffold.model.core.config.harness.config.config). Every top-level key of that block appears in backticks outside the block.\n- docs/technical/coding-rules.md: the first line is \"# Coding rules\". It links REPOSITORY_URL + \"blob/develop/AGENT.md\". It names `tests/convention/` in backticks, and the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- Every *.md under docs/technical/, README.md and sub-folders included, follows three rules. missing_targets() == []. Each backticked token that starts with \"src/\", \"tests/\" or \"docs/\" and holds no space, \"<\", \"*\" or \"...\" exists from ROOT. Each backticked token that starts with \"hscaffold.\", has at least two dots and holds no space, \"<\", \"*\" or \"...\" is an importable module, or an importable module followed by one attribute of it.\n- Site pages (every page but README.md) link code, tests and root files with REPOSITORY_URL + \"blob/develop/<path>\" for a file or REPOSITORY_URL + \"tree/develop/<path>\" for a folder. Links between technical pages, and to docs/specs/ pages, are relative.",
    "done_when": "`uv run pytest tests/layout/documentation/technical/page -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_architecture.py tests/layout/documentation/technical/test_link.py -n 2` collects without error, and its only failures come from the pages that are not written yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the four files.",
    "interface": "Test helper, tests/layout/documentation/technical/page/page.py:\nclass TechnicalPage (no base class)\n  ROOT: ClassVar[Path]  # the repository root: Path(__file__).resolve().parents[5]\n  REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  def __init__(self, path: Path) -> None  # path: absolute path of one Markdown page\n  def title(self) -> str  # the first line without its leading \"# \"; raises AssertionError naming the page when the first line is no \"# \" title\n  def headings(self) -> List[str]  # the text of each \"## \" line outside fenced blocks, in order\n  def section(self, heading: str) -> str  # the text from the line \"## <heading>\" to the next \"## \" line or the end; raises AssertionError naming the page and the heading when it is missing\n  def blocks(self, language: str, heading: Optional[str] = None) -> List[str]  # the contents of the fenced blocks whose info string's first word is language, in order, in the whole page or only in that section\n  def table(self, heading: str) -> List[Dict[str, str]]  # the rows of the first pipe table of the section, keyed by the header cells, with backticks and surrounding spaces stripped from every cell\n  def links(self) -> List[str]  # the target of every inline Markdown link [text](target) outside fenced blocks, in order\n  def code_names(self) -> List[str]  # every backticked token outside fenced blocks, in order\n  def missing_targets(self) -> List[str]  # each link target whose file or folder does not exist. Checked: a relative target, with any '#fragment' dropped, resolved from the page's folder; a repository URL REPOSITORY_URL + \"blob/develop/<path>\" or REPOSITORY_URL + \"tree/develop/<path>\", resolved from ROOT. Ignored: any other http(s) URL, mailto:, and a pure '#anchor'.\n\nTests:\n- tests/layout/documentation/technical/page/test_page.py: class TestTechnicalPage, on pages written under tmp_path.\n- tests/layout/documentation/technical/test_architecture.py: class TestTechnicalPages, parametrised by page file name.\n- tests/layout/documentation/technical/test_link.py: class TestTechnicalLinks, parametrised by the page path relative to docs/technical/.\n\nWhat the pages hold, which the doc-writers write and the tests check:\n- docs/technical/architecture.md: the first line is \"# Architecture\". It has at least one ```mermaid block. Its text, lower-cased, names \"engine\", \"language pack\", \"adapter\", \"managed file\", \"orchestrator\" and \"registry\". It names each of the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- docs/technical/layout.md: the first line is \"# Repository layout\". It has a ```text block (the tree). It names, in backticks, `src/hscaffold/`, `src/hscaffold/conf/`, `tests/`, `tests/contract/`, `tests/convention/` and `docs/`.\n- docs/technical/configuration.md: the first line is \"# Configuration\". It names `harness.yaml` in backticks. Its first ```yaml block loads with yaml.safe_load and validates with HarnessConfig.model_validate (module hscaffold.model.core.config.harness.config.config). Every top-level key of that block appears in backticks outside the block.\n- docs/technical/coding-rules.md: the first line is \"# Coding rules\". It links REPOSITORY_URL + \"blob/develop/AGENT.md\". It names `tests/convention/` in backticks, and the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- Every *.md under docs/technical/, README.md and sub-folders included, follows three rules. missing_targets() == []. Each backticked token that starts with \"src/\", \"tests/\" or \"docs/\" and holds no space, \"<\", \"*\" or \"...\" exists from ROOT. Each backticked token that starts with \"hscaffold.\", has at least two dots and holds no space, \"<\", \"*\" or \"...\" is an importable module, or an importable module followed by one attribute of it.\n- Site pages (every page but README.md) link code, tests and root files with REPOSITORY_URL + \"blob/develop/<path>\" for a file or REPOSITORY_URL + \"tree/develop/<path>\" for a folder. Links between technical pages, and to docs/specs/ pages, are relative.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the signature comparison of an interface page with its class",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/technical/signature/signature.py",
      "tests/layout/documentation/technical/signature/test_signature.py"
    ],
    "brief": "Write the helper that compares the signatures listed on an interface page with the abstract class in the code, and its tests. It is the test of [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criterion 3 (Proposed, built as proposed), and the means of TICKET.md criterion 8: a signature that changes fails a test until the page is updated. It also serves [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criterion 6.\n\nWhat you build:\n1. `InterfaceSignature` in `tests/layout/documentation/technical/signature/signature.py`, exactly as the interface pins it. Use `ast` from the standard library only: one class, no module-level code.\n2. `tests/layout/documentation/technical/signature/test_signature.py` (`TestInterfaceSignature`), on small source and block strings written in the tests. Cover these cases:\n   - a block that copies the source gives no difference;\n   - a parameter renamed, an annotation changed, a default changed, or `async` added or removed gives one `differs` line;\n   - a public method left off the page gives `missing on the page`;\n   - an extra def on the page gives `not in the code`;\n   - private helpers are left out, but `__init__` and abstract private hooks (`@abstractmethod def _version`) are kept;\n   - decorators, docstrings and line breaks inside a signature make no difference;\n   - a missing class raises `AssertionError` naming it.\n   Add one test that reads the real source of `src/hscaffold/extension/pack/pack.py` and finds `describe` and `scan` among the methods of `LanguagePack`.\n\nFollow AGENT.md's Tests section and the convention rules: one `Test<Subject>` class per file, test names as sentences, `typing` generics, no `|` unions, no `Any`, and no `__init__.py`. Change no file outside your list.\n\nInterface (the tests and the code meet on it): Test helper, tests/layout/documentation/technical/signature/signature.py:\nclass InterfaceSignature (no base class)\n  def __init__(self, class_name: str) -> None\n  def from_source(self, source: str) -> Dict[str, str]\n    # Parse the Python source with ast and find the top-level `class <class_name>`. Return {method name: rendered signature} for each FunctionDef or AsyncFunctionDef directly in its body whose name does not start with \"_\", or is \"__init__\", or carries an abstractmethod decorator (`@abstractmethod` or `@abc.abstractmethod`), whatever its name.\n    # The rendered signature is ast.unparse of a copy of the def, with decorator_list emptied, any docstring dropped and the body replaced by a single `...`. So `async def` stays `async def`, and line breaks and spacing do not matter.\n    # Raises AssertionError naming class_name when the class is not in the source.\n  def from_block(self, block: str) -> Dict[str, str]\n    # The same rendering, for the text of the ```python block of a page's \"## Signatures\" section: a `class <class_name>(<bases>):` holding the defs, each with the body `...`. On a page every def of that class counts, and decorators are ignored.\n    # Raises AssertionError naming class_name when the block holds no such class.\n  def differences(self, page: Dict[str, str], code: Dict[str, str]) -> List[str]\n    # One line per method, sorted by name: \"missing on the page: <name>\", \"not in the code: <name>\", or \"differs: <name>: page <page text> != code <code text>\". Empty when the page and the code agree.\n\nTests: tests/layout/documentation/technical/signature/test_signature.py, class TestInterfaceSignature.",
    "done_when": "`uv run pytest tests/layout/documentation/technical/signature -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the two files.",
    "interface": "Test helper, tests/layout/documentation/technical/signature/signature.py:\nclass InterfaceSignature (no base class)\n  def __init__(self, class_name: str) -> None\n  def from_source(self, source: str) -> Dict[str, str]\n    # Parse the Python source with ast and find the top-level `class <class_name>`. Return {method name: rendered signature} for each FunctionDef or AsyncFunctionDef directly in its body whose name does not start with \"_\", or is \"__init__\", or carries an abstractmethod decorator (`@abstractmethod` or `@abc.abstractmethod`), whatever its name.\n    # The rendered signature is ast.unparse of a copy of the def, with decorator_list emptied, any docstring dropped and the body replaced by a single `...`. So `async def` stays `async def`, and line breaks and spacing do not matter.\n    # Raises AssertionError naming class_name when the class is not in the source.\n  def from_block(self, block: str) -> Dict[str, str]\n    # The same rendering, for the text of the ```python block of a page's \"## Signatures\" section: a `class <class_name>(<bases>):` holding the defs, each with the body `...`. On a page every def of that class counts, and decorators are ignored.\n    # Raises AssertionError naming class_name when the block holds no such class.\n  def differences(self, page: Dict[str, str], code: Dict[str, str]) -> List[str]\n    # One line per method, sorted by name: \"missing on the page: <name>\", \"not in the code: <name>\", or \"differs: <name>: page <page text> != code <code text>\". Empty when the page and the code agree.\n\nTests: tests/layout/documentation/technical/signature/test_signature.py, class TestInterfaceSignature.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the guide script that reads a guide's sample files and installs them",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/guide/script.py",
      "tests/contract/guide/conftest.py",
      "tests/contract/guide/test_script.py"
    ],
    "brief": "Write the helper that follows a guide of `docs/technical/guides/` step by step. It reads the sample package written in the guide's fenced blocks, writes it into a site folder the way an installer does, and declares its entry points. It is the base of the tests of [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criterion 3 and its Tests section (\"a test that follows the guide with a script\"). The registration it reproduces is [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n\nWhat you build:\n1. `GuideScript` in `tests/contract/guide/script.py`, exactly as the interface pins it. Reuse `ThrowAwayPackage` of `tests/extension/registry/throw_away_package.py` (`declare(group, name, target)`, `install()`) for the dist-info and its `entry_points.txt`; never copy it. Use `tomllib` to read the guide's `pyproject.toml`.\n2. `tests/contract/guide/conftest.py`, with the fixtures pinned in the interface. Copy the shapes of `tests/contract/language/pack/conftest.py` (`site`, `install_package`) and `tests/contract/ai/conftest.py` (`harness_config`, `an_agent_request`, `project_folder`, `home_folder`). Define no `pytest_generate_tests`.\n3. `tests/contract/guide/test_script.py` (`TestGuideScript`), on a small guide written under `tmp_path`. Check:\n   - the headings and sections;\n   - files read from their markers, in page order;\n   - a path given twice is refused;\n   - a fence with no marker is not a file;\n   - the bash commands;\n   - the entry points of a `pyproject.toml` with two groups;\n   - a guide with no `pyproject.toml` is refused;\n   - `install` writes `site/<package>/...` without the `src/` prefix, skips files outside `src/`, and makes the declared class loadable through `Registry(paths=[str(site)])` (`hscaffold.extension.registry.registry`), with `RegistryKind` from `hscaffold.model.extension.registry.enums`.\n\nFollow AGENT.md's Tests section and the convention rules (one class per file, no module-level code, `typing` generics, no `|` unions, no `Any`). Platforms: build every path with `pathlib`, and write `/` in the file markers on every system ([Platforms](docs/specs/05-non-functional/platforms.md)). Change no file outside your list.\n\nInterface (the tests and the code meet on it): Test helper, tests/contract/guide/script.py:\nclass GuideScript (no base class)\n  FILE_MARKER: ClassVar[str] = \"<!-- file: \"  # a line \"<!-- file: <path> -->\" right before a fenced block (blank lines allowed between) makes that block the file <path>\n  SOURCE_FOLDER: ClassVar[str] = \"src/\"\n  def __init__(self, page: Path) -> None  # page: absolute path of the guide's Markdown\n  def headings(self) -> List[str]  # the text of each \"## \" line outside fenced blocks, in order\n  def section(self, heading: str) -> str  # the text from \"## <heading>\" to the next \"## \" line; raises AssertionError naming the heading when it is missing\n  def files(self) -> Dict[str, str]  # {posix path: block content} for each fenced block preceded by a file marker, in page order; raises AssertionError naming the path when one path is given twice\n  def commands(self) -> List[str]  # each non-empty line of the ```bash blocks, in order\n  def entry_points(self) -> List[Tuple[str, str, str]]  # (group, name, target) of each [project.entry-points.\"<group>\"] table of the file \"pyproject.toml\"; raises AssertionError when the guide has no \"pyproject.toml\" file\n  def install(self, site: Path, package: str) -> ThrowAwayPackage  # writes each file whose path starts with SOURCE_FOLDER to site/<path without SOURCE_FOLDER>, creating its folders (encoding utf-8), then declares every entry point on ThrowAwayPackage(site, package) (tests.extension.registry.throw_away_package), installs it, and returns it\n\nFixtures, tests/contract/guide/conftest.py:\n- site(tmp_path, monkeypatch) -> Iterator[Path]: prepends tmp_path to sys.path, yields it, then drops every module loaded from it (as in tests/contract/language/pack/conftest.py)\n- install_package(site) -> Callable[[str], ThrowAwayPackage]\n- harness_config() -> HarnessConfig: project demo, languages [\"python\"], git host github, project-management tool none, ai-tools [{id: claude-code, scope: project}]\n- an_agent_request() -> Callable[[AgentTier, List[AgentTool]], AgentRequest]: as tests/contract/ai/conftest.py\n- project_folder(tmp_path) -> Path and home_folder(tmp_path) -> Path: empty folders\n\nTests: tests/contract/guide/test_script.py, class TestGuideScript.",
    "done_when": "`uv run pytest tests/contract/guide/test_script.py -n 2` passes. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the three files.",
    "interface": "Test helper, tests/contract/guide/script.py:\nclass GuideScript (no base class)\n  FILE_MARKER: ClassVar[str] = \"<!-- file: \"  # a line \"<!-- file: <path> -->\" right before a fenced block (blank lines allowed between) makes that block the file <path>\n  SOURCE_FOLDER: ClassVar[str] = \"src/\"\n  def __init__(self, page: Path) -> None  # page: absolute path of the guide's Markdown\n  def headings(self) -> List[str]  # the text of each \"## \" line outside fenced blocks, in order\n  def section(self, heading: str) -> str  # the text from \"## <heading>\" to the next \"## \" line; raises AssertionError naming the heading when it is missing\n  def files(self) -> Dict[str, str]  # {posix path: block content} for each fenced block preceded by a file marker, in page order; raises AssertionError naming the path when one path is given twice\n  def commands(self) -> List[str]  # each non-empty line of the ```bash blocks, in order\n  def entry_points(self) -> List[Tuple[str, str, str]]  # (group, name, target) of each [project.entry-points.\"<group>\"] table of the file \"pyproject.toml\"; raises AssertionError when the guide has no \"pyproject.toml\" file\n  def install(self, site: Path, package: str) -> ThrowAwayPackage  # writes each file whose path starts with SOURCE_FOLDER to site/<path without SOURCE_FOLDER>, creating its folders (encoding utf-8), then declares every entry point on ThrowAwayPackage(site, package) (tests.extension.registry.throw_away_package), installs it, and returns it\n\nFixtures, tests/contract/guide/conftest.py:\n- site(tmp_path, monkeypatch) -> Iterator[Path]: prepends tmp_path to sys.path, yields it, then drops every module loaded from it (as in tests/contract/language/pack/conftest.py)\n- install_package(site) -> Callable[[str], ThrowAwayPackage]\n- harness_config() -> HarnessConfig: project demo, languages [\"python\"], git host github, project-management tool none, ai-tools [{id: claude-code, scope: project}]\n- an_agent_request() -> Callable[[AgentTier, List[AgentTool]], AgentRequest]: as tests/contract/ai/conftest.py\n- project_folder(tmp_path) -> Path and home_folder(tmp_path) -> Path: empty folders\n\nTests: tests/contract/guide/test_script.py, class TestGuideScript.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the site navigation lists every technical page",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/test_site.py"
    ],
    "brief": "Change `TestDocumentationSite` in `tests/layout/documentation/test_site.py` so that the planned navigation of the \"Technical documentation\" section lists the new pages of this ticket. Add `TECHNICAL_PAGES` and change `test_the_navigation_is_exactly_the_planned_one` exactly as the interface pins. Keep every other test as it is. `test_every_navigation_page_exists_and_starts_with_a_title` and the strict build test then cover the new pages too.\n\nSpecifications:\n- [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md): criterion 6 (the documentation is part of the site) and criterion 4 (links resolve).\n- [T11 Documentation](docs/specs/03-technical/t11-documentation/README.md).\n\nThe pages and `mkdocs.yml` are written later by other tasks, so the navigation test and the page-title test fail until then, which is expected. Follow AGENT.md's Tests section and the convention rules (`ClassVar` constant above the methods, `typing` generics). Change no file outside your list.\n\nInterface (the tests and the code meet on it): tests/layout/documentation/test_site.py, class TestDocumentationSite (existing):\n- New ClassVar, below MANUAL_PAGES:\n  TECHNICAL_PAGES: ClassVar[List[str]] = [\"technical/architecture.md\", \"technical/layout.md\", \"technical/configuration.md\", \"technical/coding-rules.md\", \"technical/interfaces/language-pack.md\", \"technical/interfaces/git-host.md\", \"technical/interfaces/pm-tool.md\", \"technical/interfaces/ai-tool.md\", \"technical/guides/pack.md\", \"technical/guides/adapter.md\"]\n- test_the_navigation_is_exactly_the_planned_one asserts self._paths(nav[2]) == [\"technical/index.md\", *self.TECHNICAL_PAGES, *adapters], where adapters is the sorted glob of docs/technical/adapters/*.md, as today.\n\nmkdocs.yml, the nav entry \"Technical documentation\", exactly:\n  - Technical documentation:\n      - technical/index.md\n      - technical/architecture.md\n      - technical/layout.md\n      - technical/configuration.md\n      - technical/coding-rules.md\n      - Interfaces:\n          - technical/interfaces/language-pack.md\n          - technical/interfaces/git-host.md\n          - technical/interfaces/pm-tool.md\n          - technical/interfaces/ai-tool.md\n      - Guides:\n          - technical/guides/pack.md\n          - technical/guides/adapter.md\n      - Adapters: (the four adapter pages, unchanged and sorted)\nThe sections Home and User manual are unchanged. Every page of the nav starts with a \"# \" title line, and `mkdocs build --strict` prints no WARNING.\n\nThe link rules of the technical pages are checked by tests/layout/documentation/technical/test_link.py (TestTechnicalLinks, parametrised by the page path relative to docs/technical/):\n- missing_targets() is empty. A relative link, with any '#fragment' dropped, resolves from the page's folder. A link https://github.com/gpbcom/harness-scaffold/blob/develop/<path> or .../tree/develop/<path> resolves from the repository root.\n- Each backticked token starting with src/, tests/ or docs/ (with no space, '<', '*' or '...') exists.\n- Each backticked token starting with hscaffold. with at least two dots imports as a module, or as a module and one attribute.\n- Site pages link code and root files with the absolute develop URLs above. Links between technical pages, and to docs/specs/, are relative.",
    "done_when": "`uv run pytest tests/layout/documentation/test_site.py -n 2` collects without error. Its only failures are the navigation and page tests, which wait for the new pages and `mkdocs.yml`. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the file.",
    "interface": "tests/layout/documentation/test_site.py, class TestDocumentationSite (existing):\n- New ClassVar, below MANUAL_PAGES:\n  TECHNICAL_PAGES: ClassVar[List[str]] = [\"technical/architecture.md\", \"technical/layout.md\", \"technical/configuration.md\", \"technical/coding-rules.md\", \"technical/interfaces/language-pack.md\", \"technical/interfaces/git-host.md\", \"technical/interfaces/pm-tool.md\", \"technical/interfaces/ai-tool.md\", \"technical/guides/pack.md\", \"technical/guides/adapter.md\"]\n- test_the_navigation_is_exactly_the_planned_one asserts self._paths(nav[2]) == [\"technical/index.md\", *self.TECHNICAL_PAGES, *adapters], where adapters is the sorted glob of docs/technical/adapters/*.md, as today.\n\nmkdocs.yml, the nav entry \"Technical documentation\", exactly:\n  - Technical documentation:\n      - technical/index.md\n      - technical/architecture.md\n      - technical/layout.md\n      - technical/configuration.md\n      - technical/coding-rules.md\n      - Interfaces:\n          - technical/interfaces/language-pack.md\n          - technical/interfaces/git-host.md\n          - technical/interfaces/pm-tool.md\n          - technical/interfaces/ai-tool.md\n      - Guides:\n          - technical/guides/pack.md\n          - technical/guides/adapter.md\n      - Adapters: (the four adapter pages, unchanged and sorted)\nThe sections Home and User manual are unchanged. Every page of the nav starts with a \"# \" title line, and `mkdocs build --strict` prints no WARNING.\n\nThe link rules of the technical pages are checked by tests/layout/documentation/technical/test_link.py (TestTechnicalLinks, parametrised by the page path relative to docs/technical/):\n- missing_targets() is empty. A relative link, with any '#fragment' dropped, resolves from the page's folder. A link https://github.com/gpbcom/harness-scaffold/blob/develop/<path> or .../tree/develop/<path> resolves from the repository root.\n- Each backticked token starting with src/, tests/ or docs/ (with no space, '<', '*' or '...') exists.\n- Each backticked token starting with hscaffold. with at least two dots imports as a module, or as a module and one attribute.\n- Site pages link code and root files with the absolute develop URLs above. Links between technical pages, and to docs/specs/, are relative.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: each interface page lists the operations, signatures, models, errors, registration and contract tests of its class",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/layout/documentation/technical/test_interface.py"
    ],
    "brief": "Write `tests/layout/documentation/technical/test_interface.py` (`TestInterfacePages`). It checks the four interface pages of `docs/technical/interfaces/` against the code, as the interface pins: page, class, group and contract folder, the headings in order, the signatures (no difference reported by `InterfaceSignature.differences`), operations, models, errors, registration and contract tests. Parametrise every test over the four pages, with the page file name as the id (`language-pack.md`, `git-host.md`, `pm-tool.md`, `ai-tool.md`), so `-k git-host` selects one page.\n\nUse `TechnicalPage` (tests/layout/documentation/technical/page/page.py) and `InterfaceSignature` (tests/layout/documentation/technical/signature/signature.py), imported by their full path. Other tasks of this same wave write those two helpers, exactly as the interface pins them, so they may not be in your worktree yet: code against the pinned interface, and never write or change them. Until they are integrated, the import of those two modules is the one expected collection error, which you report (TKT-4). Read each class's source with `Path(module.__file__).read_text(encoding=\"utf-8\")` after `importlib.import_module`.\n\nAlso add one test showing that a signature change fails (TICKET.md criterion 8). Copy the real page's Signatures block, change one annotation in the copy, and assert that `differences` is not empty for it.\n\nSpecifications:\n- [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criteria 2, 3 and 5.\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n- [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).\n\nRead, and never change, `src/hscaffold/extension/adapter/git/host.py`: T7.01 holds it. The pages are not written yet, so the tests fail on them; that is expected. Follow AGENT.md's Tests section and the convention rules. Change no file outside your list.\n\nInterface (the tests and the code meet on it): Helpers used (written by other test tasks, imported by full path):\n- tests.layout.documentation.technical.page.page.TechnicalPage(path: Path)\n  - ROOT: ClassVar[Path]\n  - REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  - title() -> str\n  - headings() -> List[str]\n  - section(heading: str) -> str\n  - blocks(language: str, heading: Optional[str] = None) -> List[str]\n  - table(heading: str) -> List[Dict[str, str]], with backticks stripped from the cells\n  - links() -> List[str]\n  - code_names() -> List[str]\n  - missing_targets() -> List[str]\n- tests.layout.documentation.technical.signature.signature.InterfaceSignature(class_name: str)\n  - from_source(source: str) -> Dict[str, str]\n  - from_block(block: str) -> Dict[str, str]\n  - differences(page: Dict[str, str], code: Dict[str, str]) -> List[str]\n  - Compared methods: every def directly in the class body whose name does not start with \"_\", plus \"__init__\", plus every def with an abstractmethod decorator. Each is rendered as ast.unparse of the def with no decorators, no docstring and the body `...`.\n\nTest: tests/layout/documentation/technical/test_interface.py, class TestInterfacePages, parametrised by page file name.\n\nThe four pages, each with its class, group and contract folder:\n| Page | Module | Class | Entry-point group | Contract folder | Specification |\n| docs/technical/interfaces/language-pack.md | hscaffold.extension.pack.pack | LanguagePack | hscaffold.language_packs | tests/contract/language/pack/ | I-T02-01 |\n| docs/technical/interfaces/git-host.md | hscaffold.extension.adapter.git.host | GitHostAdapter | hscaffold.git_hosts | tests/contract/git/host/ | I-T03-01 |\n| docs/technical/interfaces/pm-tool.md | hscaffold.extension.adapter.pm.tool | ProjectToolAdapter | hscaffold.pm_tools | tests/contract/pm/ | I-T04-01 |\n| docs/technical/interfaces/ai-tool.md | hscaffold.extension.adapter.ai.tool | AiToolAdapter | hscaffold.ai_tools | tests/contract/ai/ | I-T05-01 |\n(The group of each is RegistryKind.<KIND>.group of hscaffold.model.extension.registry.enums.)\n\nWhat each page holds:\n- The first line is a \"# \" title.\n- Its \"## \" headings include, in this order: \"Operations\", \"Signatures\", \"Models\", \"Errors\", \"Registration\", \"Contract tests\". Other headings may come before, between or after them.\n- \"## Signatures\" holds exactly one ```python block: `class <Class>(<its bases as in the source>):`, then one def per compared method, decorators and docstrings left out, each body `...`. InterfaceSignature(<Class>).differences(from_block(block), from_source(source of the module)) == [].\n- \"## Operations\" holds a table with the header \"| Operation | What it does |\". Every Operation cell is the name of a method of the Signatures block. When the class has OPERATIONS, the set of Operation cells equals set(<Class>.OPERATIONS).\n- \"## Models\" holds a table with the header \"| Model | Module |\" and at least one row. Each Module imports with importlib, and Model is an attribute of it that is a subclass of pydantic.BaseModel.\n- \"## Errors\" holds a table with the header \"| Error | Module |\" and at least one row. Each Module imports, and Error is an attribute of it that is a subclass of Exception and whose name starts with \"SE\".\n- \"## Registration\" names the entry-point group in backticks and holds a ```toml block that contains the line [project.entry-points.\"<group>\"].\n- \"## Contract tests\" holds at least one link https://github.com/gpbcom/harness-scaffold/blob/develop/<path> or .../tree/develop/<path> whose <path> starts with the page's contract folder (trailing \"/\" optional for a folder) and exists.\n- Links: site pages link code and tests with those absolute develop URLs, and other technical pages and docs/specs/ pages relatively. TechnicalPage(page).missing_targets() == [].",
    "done_when": "`uv run pytest --collect-only -q tests/layout/documentation/technical/test_interface.py` reports no collection error but the import of `TechnicalPage` or `InterfaceSignature` while those same-wave helpers are not integrated. Once they are, the file collects and its only failures come from the four interface pages, which are not written yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the file.",
    "interface": "Helpers used (written by other test tasks, imported by full path):\n- tests.layout.documentation.technical.page.page.TechnicalPage(path: Path)\n  - ROOT: ClassVar[Path]\n  - REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  - title() -> str\n  - headings() -> List[str]\n  - section(heading: str) -> str\n  - blocks(language: str, heading: Optional[str] = None) -> List[str]\n  - table(heading: str) -> List[Dict[str, str]], with backticks stripped from the cells\n  - links() -> List[str]\n  - code_names() -> List[str]\n  - missing_targets() -> List[str]\n- tests.layout.documentation.technical.signature.signature.InterfaceSignature(class_name: str)\n  - from_source(source: str) -> Dict[str, str]\n  - from_block(block: str) -> Dict[str, str]\n  - differences(page: Dict[str, str], code: Dict[str, str]) -> List[str]\n  - Compared methods: every def directly in the class body whose name does not start with \"_\", plus \"__init__\", plus every def with an abstractmethod decorator. Each is rendered as ast.unparse of the def with no decorators, no docstring and the body `...`.\n\nTest: tests/layout/documentation/technical/test_interface.py, class TestInterfacePages, parametrised by page file name.\n\nThe four pages, each with its class, group and contract folder:\n| Page | Module | Class | Entry-point group | Contract folder | Specification |\n| docs/technical/interfaces/language-pack.md | hscaffold.extension.pack.pack | LanguagePack | hscaffold.language_packs | tests/contract/language/pack/ | I-T02-01 |\n| docs/technical/interfaces/git-host.md | hscaffold.extension.adapter.git.host | GitHostAdapter | hscaffold.git_hosts | tests/contract/git/host/ | I-T03-01 |\n| docs/technical/interfaces/pm-tool.md | hscaffold.extension.adapter.pm.tool | ProjectToolAdapter | hscaffold.pm_tools | tests/contract/pm/ | I-T04-01 |\n| docs/technical/interfaces/ai-tool.md | hscaffold.extension.adapter.ai.tool | AiToolAdapter | hscaffold.ai_tools | tests/contract/ai/ | I-T05-01 |\n(The group of each is RegistryKind.<KIND>.group of hscaffold.model.extension.registry.enums.)\n\nWhat each page holds:\n- The first line is a \"# \" title.\n- Its \"## \" headings include, in this order: \"Operations\", \"Signatures\", \"Models\", \"Errors\", \"Registration\", \"Contract tests\". Other headings may come before, between or after them.\n- \"## Signatures\" holds exactly one ```python block: `class <Class>(<its bases as in the source>):`, then one def per compared method, decorators and docstrings left out, each body `...`. InterfaceSignature(<Class>).differences(from_block(block), from_source(source of the module)) == [].\n- \"## Operations\" holds a table with the header \"| Operation | What it does |\". Every Operation cell is the name of a method of the Signatures block. When the class has OPERATIONS, the set of Operation cells equals set(<Class>.OPERATIONS).\n- \"## Models\" holds a table with the header \"| Model | Module |\" and at least one row. Each Module imports with importlib, and Model is an attribute of it that is a subclass of pydantic.BaseModel.\n- \"## Errors\" holds a table with the header \"| Error | Module |\" and at least one row. Each Module imports, and Error is an attribute of it that is a subclass of Exception and whose name starts with \"SE\".\n- \"## Registration\" names the entry-point group in backticks and holds a ```toml block that contains the line [project.entry-points.\"<group>\"].\n- \"## Contract tests\" holds at least one link https://github.com/gpbcom/harness-scaffold/blob/develop/<path> or .../tree/develop/<path> whose <path> starts with the page's contract folder (trailing \"/\" optional for a folder) and exists.\n- Links: site pages link code and tests with those absolute develop URLs, and other technical pages and docs/specs/ pages relatively. TechnicalPage(page).missing_targets() == [].",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the sample pack built from the pack guide is registered and passes the language pack contract",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/guide/test_pack.py"
    ],
    "brief": "Write `tests/contract/guide/test_pack.py` (`TestPackGuide`), which follows `docs/technical/guides/pack.md` step by step through `GuideScript` (tests/contract/guide/script.py) and the fixtures of `tests/contract/guide/conftest.py`. Another task of this same wave writes that helper and those fixtures, exactly as the interface pins them, so they may not be in your worktree yet: code against the pinned interface, and never write or change them. Until they are integrated, the import of `tests.contract.guide.script` and the missing fixtures are the expected errors, which you report (TKT-4).\n\nIt checks:\n- the guide's headings, in order;\n- that it names the group `hscaffold.language_packs` and shows the contract command;\n- that the sample pack it builds is listed and loaded by `Registry(contracts=[LanguagePack.CONTRACT], paths=[str(site)])` under the name `sample`, as `SamplePack`;\n- that the sample pack passes every check of `LanguagePackContract` in process: `check_operations`, `check_interface_version`, `check_comment_styles`, `check_return_models`, `check_skeleton`, `check_commands`, `check_repeatable`, `check_agent_instructions` and `check_recognise`, called with the arguments `tests/contract/language/pack/test_contract.py` uses;\n- that the contract suite itself passes on it: a child process runs `sys.executable -m pytest tests/contract/language/pack/test_contract.py -k SamplePack -p no:cacheprovider -q` from the repository root, with `PYTHONPATH` set to the site and the repository root joined by `os.pathsep`. It exits 0 and reports passed tests and no failures;\n- that the last section, \"8. Publish the pack\", names PyPI.\n\nA signature change of `LanguagePack` then breaks the sample of the guide, and this test fails until the guide is updated ([REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criterion 6).\n\nSpecifications:\n- [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criteria 1, 3, 5 and 6.\n- [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n- [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md) (toolchain defaults).\n- [Platforms](docs/specs/05-non-functional/platforms.md): no shell, `pathlib` paths, `os.pathsep`.\n\nThe guide is written later, so the tests fail on its absence; that is expected. Follow AGENT.md's Tests section and the convention rules. Change no file outside your list.\n\nInterface (the tests and the code meet on it): Helper used: tests.contract.guide.script.GuideScript(page: Path)\n- FILE_MARKER = \"<!-- file: \"\n- headings() -> List[str]\n- section(heading: str) -> str\n- files() -> Dict[str, str]\n- commands() -> List[str]\n- entry_points() -> List[Tuple[str, str, str]]\n- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under \"src/\" to site/<path without src/>, then declares and installs the entry points of the guide's pyproject.toml.\nFixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.\n\nTest: tests/contract/guide/test_pack.py, class TestPackGuide.\n\nThe pack guide, docs/technical/guides/pack.md:\n- The first line is \"# Write a language pack\".\n- Its \"## \" headings are exactly, in this order: \"1. Package layout\", \"2. The entry point\", \"3. The interface\", \"4. What a pack holds\", \"5. Templates\", \"6. Toolchain defaults\", \"7. Contract tests\", \"8. Publish the pack\".\n- Each file of the sample is a fenced block preceded by the line \"<!-- file: <path> -->\" (blank lines allowed between). The files include at least \"pyproject.toml\", \"src/hscaffold_sample_pack/__init__.py\" and \"src/hscaffold_sample_pack/pack.py\". More files under src/hscaffold_sample_pack/ (templates) are allowed. No other fenced block carries a file marker.\n- pyproject.toml declares [project.entry-points.\"hscaffold.language_packs\"] with sample = \"hscaffold_sample_pack.pack:SamplePack\" and no other entry point.\n- hscaffold_sample_pack.pack.SamplePack subclasses LanguagePack (hscaffold.extension.pack.pack). describe().id == \"sample\", and describe().interface_version == LanguagePack.INTERFACE_VERSION. It passes every check_* of tests.contract.language.pack.contract.LanguagePackContract, and tests/contract/language/pack/test_contract.py -k SamplePack passes in a child process with the site on PYTHONPATH. It writes no file and runs no process.\n- The page names `hscaffold.language_packs` in backticks. A ```bash block of \"7. Contract tests\" holds the line \"uv run pytest tests/contract/language/pack -n 2\".\n- \"4. What a pack holds\" names the rules, skills, agents' instructions, checks and skeleton (`rules`, `agent_instructions`, `checks`, `skeleton`). \"6. Toolchain defaults\" names `commands` and `COMMAND_NAMES`. \"8. Publish the pack\" names PyPI and how to propose the pack for the first-party set.\n- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/<path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.",
    "done_when": "`uv run pytest --collect-only -q tests/contract/guide/test_pack.py` reports no collection error but the import of `tests.contract.guide.script` while that same-wave helper is not integrated. Once it is, the file collects and its only failures come from `docs/technical/guides/pack.md`, which is not written yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the file.",
    "interface": "Helper used: tests.contract.guide.script.GuideScript(page: Path)\n- FILE_MARKER = \"<!-- file: \"\n- headings() -> List[str]\n- section(heading: str) -> str\n- files() -> Dict[str, str]\n- commands() -> List[str]\n- entry_points() -> List[Tuple[str, str, str]]\n- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under \"src/\" to site/<path without src/>, then declares and installs the entry points of the guide's pyproject.toml.\nFixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.\n\nTest: tests/contract/guide/test_pack.py, class TestPackGuide.\n\nThe pack guide, docs/technical/guides/pack.md:\n- The first line is \"# Write a language pack\".\n- Its \"## \" headings are exactly, in this order: \"1. Package layout\", \"2. The entry point\", \"3. The interface\", \"4. What a pack holds\", \"5. Templates\", \"6. Toolchain defaults\", \"7. Contract tests\", \"8. Publish the pack\".\n- Each file of the sample is a fenced block preceded by the line \"<!-- file: <path> -->\" (blank lines allowed between). The files include at least \"pyproject.toml\", \"src/hscaffold_sample_pack/__init__.py\" and \"src/hscaffold_sample_pack/pack.py\". More files under src/hscaffold_sample_pack/ (templates) are allowed. No other fenced block carries a file marker.\n- pyproject.toml declares [project.entry-points.\"hscaffold.language_packs\"] with sample = \"hscaffold_sample_pack.pack:SamplePack\" and no other entry point.\n- hscaffold_sample_pack.pack.SamplePack subclasses LanguagePack (hscaffold.extension.pack.pack). describe().id == \"sample\", and describe().interface_version == LanguagePack.INTERFACE_VERSION. It passes every check_* of tests.contract.language.pack.contract.LanguagePackContract, and tests/contract/language/pack/test_contract.py -k SamplePack passes in a child process with the site on PYTHONPATH. It writes no file and runs no process.\n- The page names `hscaffold.language_packs` in backticks. A ```bash block of \"7. Contract tests\" holds the line \"uv run pytest tests/contract/language/pack -n 2\".\n- \"4. What a pack holds\" names the rules, skills, agents' instructions, checks and skeleton (`rules`, `agent_instructions`, `checks`, `skeleton`). \"6. Toolchain defaults\" names `commands` and `COMMAND_NAMES`. \"8. Publish the pack\" names PyPI and how to propose the pack for the first-party set.\n- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/<path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the sample adapter built from the adapter guide is registered and passes the AI coding tool contract",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/guide/test_adapter.py"
    ],
    "brief": "Write `tests/contract/guide/test_adapter.py` (`TestAdapterGuide`), which follows `docs/technical/guides/adapter.md` step by step through `GuideScript` (tests/contract/guide/script.py) and the fixtures of `tests/contract/guide/conftest.py`. Another task of this same wave writes that helper and those fixtures, exactly as the interface pins them, so they may not be in your worktree yet: code against the pinned interface, and never write or change them. Until they are integrated, the import of `tests.contract.guide.script` and the missing fixtures are the expected errors, which you report (TKT-4).\n\nThe sample adapter of the guide is an AI coding tool adapter. It is the kind with scopes and lacks, the degradations of REQ-T05-07, and the guide also covers the Git host and project-management kinds in prose.\n\nIt checks:\n- the guide's headings, in order;\n- the \"1. Choose the kind\" table: its three rows, their base classes and groups;\n- that \"5. Scopes and degradations\" names `scopes`, `lacks`, `Lack` and `Degradation`;\n- that \"6. Credentials in the keyring\" names `CredentialStore`, `hscaffold credentials set` and an `HSCAFFOLD_` variable;\n- that the sample adapter is listed and loaded by `Registry(paths=[str(site)])` under `RegistryKind.AI_TOOL` with the name `sample`, as `SampleToolAdapter`;\n- that it passes every check of `AiAdapterContract` (tests/contract/ai/contract.py) in process, called as `tests/contract/ai/test_contract.py` calls them;\n- that the contract suite itself passes on it: a child process runs `sys.executable -m pytest tests/contract/ai/test_contract.py -k SampleToolAdapter -p no:cacheprovider -q` from the repository root, with `PYTHONPATH` set to the site and the repository root joined by `os.pathsep`. It exits 0 and reports passed tests and no failures;\n- that the last section names PyPI.\n\nA signature change of `AiToolAdapter` then breaks the guide's sample, and this test fails until the guide is updated.\n\nSpecifications:\n- [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criteria 2, 3, 5 and 6.\n- [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md).\n- [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n- [REQ-T08-01](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md).\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n- [Platforms](docs/specs/05-non-functional/platforms.md).\n\nThe guide is written later, so the tests fail on its absence; that is expected. Follow AGENT.md's Tests section and the convention rules. Change no file outside your list.\n\nInterface (the tests and the code meet on it): Helper used: tests.contract.guide.script.GuideScript(page: Path)\n- FILE_MARKER = \"<!-- file: \"\n- headings() -> List[str]\n- section(heading: str) -> str\n- files() -> Dict[str, str]\n- commands() -> List[str]\n- entry_points() -> List[Tuple[str, str, str]]\n- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under \"src/\" to site/<path without src/>, then declares and installs the entry points of the guide's pyproject.toml.\nFixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.\n\nTest: tests/contract/guide/test_adapter.py, class TestAdapterGuide.\n\nThe adapter guide, docs/technical/guides/adapter.md:\n- The first line is \"# Write an adapter\".\n- Its \"## \" headings are exactly, in this order: \"1. Choose the kind\", \"2. Package layout\", \"3. The entry point\", \"4. The interface\", \"5. Scopes and degradations\", \"6. Credentials in the keyring\", \"7. Contract tests\", \"8. Publish the adapter\".\n- \"1. Choose the kind\" holds a table with the header \"| Kind | Interface | Base class | Entry-point group |\" and three rows: base class GitHostAdapter with group hscaffold.git_hosts; ProjectToolAdapter with hscaffold.pm_tools; AiToolAdapter with hscaffold.ai_tools. Base classes and groups are in backticks, and backticks are stripped when the cells are compared. The Interface cell links the interface page of the kind (../interfaces/git-host.md, ../interfaces/pm-tool.md, ../interfaces/ai-tool.md).\n- \"5. Scopes and degradations\" names `scopes`, `lacks`, `Lack` and `Degradation`. \"6. Credentials in the keyring\" names `CredentialStore`, `hscaffold credentials set` and a variable starting with `HSCAFFOLD_`, in backticks. \"8. Publish the adapter\" names PyPI and how to propose the adapter for the first-party set.\n- Each file of the sample is a fenced block preceded by the line \"<!-- file: <path> -->\" (blank lines allowed between). The files include at least \"pyproject.toml\", \"src/hscaffold_sample_tool/__init__.py\" and \"src/hscaffold_sample_tool/tool.py\". No other fenced block carries a file marker.\n- pyproject.toml declares [project.entry-points.\"hscaffold.ai_tools\"] with sample = \"hscaffold_sample_tool.tool:SampleToolAdapter\" and no other entry point.\n- hscaffold_sample_tool.tool.SampleToolAdapter subclasses AiToolAdapter (hscaffold.extension.adapter.ai.tool), with ID \"sample\". It passes every check_* of tests.contract.ai.contract.AiAdapterContract, and tests/contract/ai/test_contract.py -k SampleToolAdapter passes in a child process with the site on PYTHONPATH. Its executable does not exist on the machine, and it lists in lacks() each capability it does not implement.\n- The page names `hscaffold.ai_tools`, `hscaffold.git_hosts` and `hscaffold.pm_tools` in backticks. A ```bash block of \"7. Contract tests\" holds the line \"uv run pytest tests/contract/ai -n 2\".\n- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/<path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.",
    "done_when": "`uv run pytest --collect-only -q tests/contract/guide/test_adapter.py` reports no collection error but the import of `tests.contract.guide.script` while that same-wave helper is not integrated. Once it is, the file collects and its only failures come from `docs/technical/guides/adapter.md`, which is not written yet. `uv run pytest tests/convention -n 2` passes. `uv run ruff check` and `uv run ruff format --check` pass on the file.",
    "interface": "Helper used: tests.contract.guide.script.GuideScript(page: Path)\n- FILE_MARKER = \"<!-- file: \"\n- headings() -> List[str]\n- section(heading: str) -> str\n- files() -> Dict[str, str]\n- commands() -> List[str]\n- entry_points() -> List[Tuple[str, str, str]]\n- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under \"src/\" to site/<path without src/>, then declares and installs the entry points of the guide's pyproject.toml.\nFixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.\n\nTest: tests/contract/guide/test_adapter.py, class TestAdapterGuide.\n\nThe adapter guide, docs/technical/guides/adapter.md:\n- The first line is \"# Write an adapter\".\n- Its \"## \" headings are exactly, in this order: \"1. Choose the kind\", \"2. Package layout\", \"3. The entry point\", \"4. The interface\", \"5. Scopes and degradations\", \"6. Credentials in the keyring\", \"7. Contract tests\", \"8. Publish the adapter\".\n- \"1. Choose the kind\" holds a table with the header \"| Kind | Interface | Base class | Entry-point group |\" and three rows: base class GitHostAdapter with group hscaffold.git_hosts; ProjectToolAdapter with hscaffold.pm_tools; AiToolAdapter with hscaffold.ai_tools. Base classes and groups are in backticks, and backticks are stripped when the cells are compared. The Interface cell links the interface page of the kind (../interfaces/git-host.md, ../interfaces/pm-tool.md, ../interfaces/ai-tool.md).\n- \"5. Scopes and degradations\" names `scopes`, `lacks`, `Lack` and `Degradation`. \"6. Credentials in the keyring\" names `CredentialStore`, `hscaffold credentials set` and a variable starting with `HSCAFFOLD_`, in backticks. \"8. Publish the adapter\" names PyPI and how to propose the adapter for the first-party set.\n- Each file of the sample is a fenced block preceded by the line \"<!-- file: <path> -->\" (blank lines allowed between). The files include at least \"pyproject.toml\", \"src/hscaffold_sample_tool/__init__.py\" and \"src/hscaffold_sample_tool/tool.py\". No other fenced block carries a file marker.\n- pyproject.toml declares [project.entry-points.\"hscaffold.ai_tools\"] with sample = \"hscaffold_sample_tool.tool:SampleToolAdapter\" and no other entry point.\n- hscaffold_sample_tool.tool.SampleToolAdapter subclasses AiToolAdapter (hscaffold.extension.adapter.ai.tool), with ID \"sample\". It passes every check_* of tests.contract.ai.contract.AiAdapterContract, and tests/contract/ai/test_contract.py -k SampleToolAdapter passes in a child process with the site on PYTHONPATH. Its executable does not exist on the machine, and it lists in lacks() each capability it does not implement.\n- The page names `hscaffold.ai_tools`, `hscaffold.git_hosts` and `hscaffold.pm_tools` in backticks. A ```bash block of \"7. Contract tests\" holds the line \"uv run pytest tests/contract/ai -n 2\".\n- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/<path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Docs: the architecture and the repository layout pages",
    "agent": "doc-writer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "docs/technical/architecture.md",
      "docs/technical/layout.md"
    ],
    "brief": "Write two pages of the technical documentation.\n\n`docs/technical/architecture.md` describes the engine, the packs, the adapters, the managed files, the orchestrator and the registry. It includes:\n- a Mermaid flowchart of how they fit;\n- the six layers of D54 (`command` → `module` → `engine` → `extension` → `core` → `model`, each using only those below), read from the root `AGENT.md` section written for Harness-Scaffold;\n- how packs and adapters are found through the registry and its entry-point groups (`RegistryKind` of `src/hscaffold/model/extension/registry/enums.py`);\n- links to the four interface pages (`interfaces/language-pack.md`, `interfaces/git-host.md`, `interfaces/pm-tool.md`, `interfaces/ai-tool.md`) and the two guides (`guides/pack.md`, `guides/adapter.md`), which other tasks write at the same time.\n\n`docs/technical/layout.md` describes the repository's layout as `docs/specs/03-technical/repository-layout.md` and AGENT.md give it: a `text` tree, then what each folder holds.\n\nSpecifications:\n- [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criterion 1.\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n- [REQ-T01-06](docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md).\n- [docs/specs/03-technical/repository-layout.md](docs/specs/03-technical/repository-layout.md).\n- [T11 Documentation](docs/specs/03-technical/t11-documentation/README.md).\n\nWrite only what the specifications and the code state (TKT-8), in plain British English with no em dash, and name only files and classes that exist. Follow the page and link rules of the interface: absolute develop URLs for code, relative links for technical pages and specs. Change no other file.\n\nInterface (the tests and the code meet on it): Test helper, tests/layout/documentation/technical/page/page.py:\nclass TechnicalPage (no base class)\n  ROOT: ClassVar[Path]  # the repository root: Path(__file__).resolve().parents[5]\n  REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  def __init__(self, path: Path) -> None  # path: absolute path of one Markdown page\n  def title(self) -> str  # the first line without its leading \"# \"; raises AssertionError naming the page when the first line is no \"# \" title\n  def headings(self) -> List[str]  # the text of each \"## \" line outside fenced blocks, in order\n  def section(self, heading: str) -> str  # the text from the line \"## <heading>\" to the next \"## \" line or the end; raises AssertionError naming the page and the heading when it is missing\n  def blocks(self, language: str, heading: Optional[str] = None) -> List[str]  # the contents of the fenced blocks whose info string's first word is language, in order, in the whole page or only in that section\n  def table(self, heading: str) -> List[Dict[str, str]]  # the rows of the first pipe table of the section, keyed by the header cells, with backticks and surrounding spaces stripped from every cell\n  def links(self) -> List[str]  # the target of every inline Markdown link [text](target) outside fenced blocks, in order\n  def code_names(self) -> List[str]  # every backticked token outside fenced blocks, in order\n  def missing_targets(self) -> List[str]  # each link target whose file or folder does not exist. Checked: a relative target, with any '#fragment' dropped, resolved from the page's folder; a repository URL REPOSITORY_URL + \"blob/develop/<path>\" or REPOSITORY_URL + \"tree/develop/<path>\", resolved from ROOT. Ignored: any other http(s) URL, mailto:, and a pure '#anchor'.\n\nTests:\n- tests/layout/documentation/technical/page/test_page.py: class TestTechnicalPage, on pages written under tmp_path.\n- tests/layout/documentation/technical/test_architecture.py: class TestTechnicalPages, parametrised by page file name.\n- tests/layout/documentation/technical/test_link.py: class TestTechnicalLinks, parametrised by the page path relative to docs/technical/.\n\nWhat the pages hold, which the doc-writers write and the tests check:\n- docs/technical/architecture.md: the first line is \"# Architecture\". It has at least one ```mermaid block. Its text, lower-cased, names \"engine\", \"language pack\", \"adapter\", \"managed file\", \"orchestrator\" and \"registry\". It names each of the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- docs/technical/layout.md: the first line is \"# Repository layout\". It has a ```text block (the tree). It names, in backticks, `src/hscaffold/`, `src/hscaffold/conf/`, `tests/`, `tests/contract/`, `tests/convention/` and `docs/`.\n- docs/technical/configuration.md: the first line is \"# Configuration\". It names `harness.yaml` in backticks. Its first ```yaml block loads with yaml.safe_load and validates with HarnessConfig.model_validate (module hscaffold.model.core.config.harness.config.config). Every top-level key of that block appears in backticks outside the block.\n- docs/technical/coding-rules.md: the first line is \"# Coding rules\". It links REPOSITORY_URL + \"blob/develop/AGENT.md\". It names `tests/convention/` in backticks, and the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- Every *.md under docs/technical/, README.md and sub-folders included, follows three rules. missing_targets() == []. Each backticked token that starts with \"src/\", \"tests/\" or \"docs/\" and holds no space, \"<\", \"*\" or \"...\" exists from ROOT. Each backticked token that starts with \"hscaffold.\", has at least two dots and holds no space, \"<\", \"*\" or \"...\" is an importable module, or an importable module followed by one attribute of it.\n- Site pages (every page but README.md) link code, tests and root files with REPOSITORY_URL + \"blob/develop/<path>\" for a file or REPOSITORY_URL + \"tree/develop/<path>\" for a folder. Links between technical pages, and to docs/specs/ pages, are relative.",
    "done_when": "`uv run pytest tests/layout/documentation/technical/test_architecture.py -k \"architecture or layout\" -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k \"architecture.md or layout.md\" -n 2` passes, but for links to the interface and guide pages that other tasks of this wave write.",
    "interface": "Test helper, tests/layout/documentation/technical/page/page.py:\nclass TechnicalPage (no base class)\n  ROOT: ClassVar[Path]  # the repository root: Path(__file__).resolve().parents[5]\n  REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  def __init__(self, path: Path) -> None  # path: absolute path of one Markdown page\n  def title(self) -> str  # the first line without its leading \"# \"; raises AssertionError naming the page when the first line is no \"# \" title\n  def headings(self) -> List[str]  # the text of each \"## \" line outside fenced blocks, in order\n  def section(self, heading: str) -> str  # the text from the line \"## <heading>\" to the next \"## \" line or the end; raises AssertionError naming the page and the heading when it is missing\n  def blocks(self, language: str, heading: Optional[str] = None) -> List[str]  # the contents of the fenced blocks whose info string's first word is language, in order, in the whole page or only in that section\n  def table(self, heading: str) -> List[Dict[str, str]]  # the rows of the first pipe table of the section, keyed by the header cells, with backticks and surrounding spaces stripped from every cell\n  def links(self) -> List[str]  # the target of every inline Markdown link [text](target) outside fenced blocks, in order\n  def code_names(self) -> List[str]  # every backticked token outside fenced blocks, in order\n  def missing_targets(self) -> List[str]  # each link target whose file or folder does not exist. Checked: a relative target, with any '#fragment' dropped, resolved from the page's folder; a repository URL REPOSITORY_URL + \"blob/develop/<path>\" or REPOSITORY_URL + \"tree/develop/<path>\", resolved from ROOT. Ignored: any other http(s) URL, mailto:, and a pure '#anchor'.\n\nTests:\n- tests/layout/documentation/technical/page/test_page.py: class TestTechnicalPage, on pages written under tmp_path.\n- tests/layout/documentation/technical/test_architecture.py: class TestTechnicalPages, parametrised by page file name.\n- tests/layout/documentation/technical/test_link.py: class TestTechnicalLinks, parametrised by the page path relative to docs/technical/.\n\nWhat the pages hold, which the doc-writers write and the tests check:\n- docs/technical/architecture.md: the first line is \"# Architecture\". It has at least one ```mermaid block. Its text, lower-cased, names \"engine\", \"language pack\", \"adapter\", \"managed file\", \"orchestrator\" and \"registry\". It names each of the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- docs/technical/layout.md: the first line is \"# Repository layout\". It has a ```text block (the tree). It names, in backticks, `src/hscaffold/`, `src/hscaffold/conf/`, `tests/`, `tests/contract/`, `tests/convention/` and `docs/`.\n- docs/technical/configuration.md: the first line is \"# Configuration\". It names `harness.yaml` in backticks. Its first ```yaml block loads with yaml.safe_load and validates with HarnessConfig.model_validate (module hscaffold.model.core.config.harness.config.config). Every top-level key of that block appears in backticks outside the block.\n- docs/technical/coding-rules.md: the first line is \"# Coding rules\". It links REPOSITORY_URL + \"blob/develop/AGENT.md\". It names `tests/convention/` in backticks, and the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- Every *.md under docs/technical/, README.md and sub-folders included, follows three rules. missing_targets() == []. Each backticked token that starts with \"src/\", \"tests/\" or \"docs/\" and holds no space, \"<\", \"*\" or \"...\" exists from ROOT. Each backticked token that starts with \"hscaffold.\", has at least two dots and holds no space, \"<\", \"*\" or \"...\" is an importable module, or an importable module followed by one attribute of it.\n- Site pages (every page but README.md) link code, tests and root files with REPOSITORY_URL + \"blob/develop/<path>\" for a file or REPOSITORY_URL + \"tree/develop/<path>\" for a folder. Links between technical pages, and to docs/specs/ pages, are relative.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Docs: the configuration and the coding rules pages",
    "agent": "doc-writer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "docs/technical/configuration.md",
      "docs/technical/coding-rules.md"
    ],
    "brief": "Write two pages of the technical documentation.\n\n`docs/technical/configuration.md` documents `harness.yaml`. Give one complete example in a `yaml` block that validates with `HarnessConfig` (`src/hscaffold/model/core/config/harness/config/config.py` and the section models it uses). Then give one part per top-level key, saying what it holds, its default and the model that reads it. Read `HarnessConfig` as it is when you run, and never change it: T3.37 holds it.\n\n`docs/technical/coding-rules.md` summarises the coding rules the code follows. Base it on the section of the root `AGENT.md` written for Harness-Scaffold, which is the source project's AGENT.md with its differences (D21):\n- the six layers of D54;\n- the command-line rules (Typer only in `command/`);\n- models (D37) and data names (D38);\n- one class and one file per entity, folder and file names, loggers and exceptions;\n- the convention tests of `tests/convention/` and how to run them.\nLink AGENT.md at its absolute develop URL rather than copying it.\n\nSpecifications:\n- [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criterion 1.\n- [REQ-T01-06](docs/specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md).\n- [T11 Documentation](docs/specs/03-technical/t11-documentation/README.md).\n\nWrite only what the specifications and the code state (TKT-8), in plain British English with no em dash. Follow the page and link rules of the interface. Change no other file.\n\nInterface (the tests and the code meet on it): Test helper, tests/layout/documentation/technical/page/page.py:\nclass TechnicalPage (no base class)\n  ROOT: ClassVar[Path]  # the repository root: Path(__file__).resolve().parents[5]\n  REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  def __init__(self, path: Path) -> None  # path: absolute path of one Markdown page\n  def title(self) -> str  # the first line without its leading \"# \"; raises AssertionError naming the page when the first line is no \"# \" title\n  def headings(self) -> List[str]  # the text of each \"## \" line outside fenced blocks, in order\n  def section(self, heading: str) -> str  # the text from the line \"## <heading>\" to the next \"## \" line or the end; raises AssertionError naming the page and the heading when it is missing\n  def blocks(self, language: str, heading: Optional[str] = None) -> List[str]  # the contents of the fenced blocks whose info string's first word is language, in order, in the whole page or only in that section\n  def table(self, heading: str) -> List[Dict[str, str]]  # the rows of the first pipe table of the section, keyed by the header cells, with backticks and surrounding spaces stripped from every cell\n  def links(self) -> List[str]  # the target of every inline Markdown link [text](target) outside fenced blocks, in order\n  def code_names(self) -> List[str]  # every backticked token outside fenced blocks, in order\n  def missing_targets(self) -> List[str]  # each link target whose file or folder does not exist. Checked: a relative target, with any '#fragment' dropped, resolved from the page's folder; a repository URL REPOSITORY_URL + \"blob/develop/<path>\" or REPOSITORY_URL + \"tree/develop/<path>\", resolved from ROOT. Ignored: any other http(s) URL, mailto:, and a pure '#anchor'.\n\nTests:\n- tests/layout/documentation/technical/page/test_page.py: class TestTechnicalPage, on pages written under tmp_path.\n- tests/layout/documentation/technical/test_architecture.py: class TestTechnicalPages, parametrised by page file name.\n- tests/layout/documentation/technical/test_link.py: class TestTechnicalLinks, parametrised by the page path relative to docs/technical/.\n\nWhat the pages hold, which the doc-writers write and the tests check:\n- docs/technical/architecture.md: the first line is \"# Architecture\". It has at least one ```mermaid block. Its text, lower-cased, names \"engine\", \"language pack\", \"adapter\", \"managed file\", \"orchestrator\" and \"registry\". It names each of the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- docs/technical/layout.md: the first line is \"# Repository layout\". It has a ```text block (the tree). It names, in backticks, `src/hscaffold/`, `src/hscaffold/conf/`, `tests/`, `tests/contract/`, `tests/convention/` and `docs/`.\n- docs/technical/configuration.md: the first line is \"# Configuration\". It names `harness.yaml` in backticks. Its first ```yaml block loads with yaml.safe_load and validates with HarnessConfig.model_validate (module hscaffold.model.core.config.harness.config.config). Every top-level key of that block appears in backticks outside the block.\n- docs/technical/coding-rules.md: the first line is \"# Coding rules\". It links REPOSITORY_URL + \"blob/develop/AGENT.md\". It names `tests/convention/` in backticks, and the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- Every *.md under docs/technical/, README.md and sub-folders included, follows three rules. missing_targets() == []. Each backticked token that starts with \"src/\", \"tests/\" or \"docs/\" and holds no space, \"<\", \"*\" or \"...\" exists from ROOT. Each backticked token that starts with \"hscaffold.\", has at least two dots and holds no space, \"<\", \"*\" or \"...\" is an importable module, or an importable module followed by one attribute of it.\n- Site pages (every page but README.md) link code, tests and root files with REPOSITORY_URL + \"blob/develop/<path>\" for a file or REPOSITORY_URL + \"tree/develop/<path>\" for a folder. Links between technical pages, and to docs/specs/ pages, are relative.",
    "done_when": "`uv run pytest tests/layout/documentation/technical/test_architecture.py -k \"configuration or coding-rules\" -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k \"configuration.md or coding-rules.md\" -n 2` passes, but for links to pages that other tasks of this wave write.",
    "interface": "Test helper, tests/layout/documentation/technical/page/page.py:\nclass TechnicalPage (no base class)\n  ROOT: ClassVar[Path]  # the repository root: Path(__file__).resolve().parents[5]\n  REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  def __init__(self, path: Path) -> None  # path: absolute path of one Markdown page\n  def title(self) -> str  # the first line without its leading \"# \"; raises AssertionError naming the page when the first line is no \"# \" title\n  def headings(self) -> List[str]  # the text of each \"## \" line outside fenced blocks, in order\n  def section(self, heading: str) -> str  # the text from the line \"## <heading>\" to the next \"## \" line or the end; raises AssertionError naming the page and the heading when it is missing\n  def blocks(self, language: str, heading: Optional[str] = None) -> List[str]  # the contents of the fenced blocks whose info string's first word is language, in order, in the whole page or only in that section\n  def table(self, heading: str) -> List[Dict[str, str]]  # the rows of the first pipe table of the section, keyed by the header cells, with backticks and surrounding spaces stripped from every cell\n  def links(self) -> List[str]  # the target of every inline Markdown link [text](target) outside fenced blocks, in order\n  def code_names(self) -> List[str]  # every backticked token outside fenced blocks, in order\n  def missing_targets(self) -> List[str]  # each link target whose file or folder does not exist. Checked: a relative target, with any '#fragment' dropped, resolved from the page's folder; a repository URL REPOSITORY_URL + \"blob/develop/<path>\" or REPOSITORY_URL + \"tree/develop/<path>\", resolved from ROOT. Ignored: any other http(s) URL, mailto:, and a pure '#anchor'.\n\nTests:\n- tests/layout/documentation/technical/page/test_page.py: class TestTechnicalPage, on pages written under tmp_path.\n- tests/layout/documentation/technical/test_architecture.py: class TestTechnicalPages, parametrised by page file name.\n- tests/layout/documentation/technical/test_link.py: class TestTechnicalLinks, parametrised by the page path relative to docs/technical/.\n\nWhat the pages hold, which the doc-writers write and the tests check:\n- docs/technical/architecture.md: the first line is \"# Architecture\". It has at least one ```mermaid block. Its text, lower-cased, names \"engine\", \"language pack\", \"adapter\", \"managed file\", \"orchestrator\" and \"registry\". It names each of the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- docs/technical/layout.md: the first line is \"# Repository layout\". It has a ```text block (the tree). It names, in backticks, `src/hscaffold/`, `src/hscaffold/conf/`, `tests/`, `tests/contract/`, `tests/convention/` and `docs/`.\n- docs/technical/configuration.md: the first line is \"# Configuration\". It names `harness.yaml` in backticks. Its first ```yaml block loads with yaml.safe_load and validates with HarnessConfig.model_validate (module hscaffold.model.core.config.harness.config.config). Every top-level key of that block appears in backticks outside the block.\n- docs/technical/coding-rules.md: the first line is \"# Coding rules\". It links REPOSITORY_URL + \"blob/develop/AGENT.md\". It names `tests/convention/` in backticks, and the six layers `command`, `module`, `engine`, `extension`, `core` and `model` in backticks.\n- Every *.md under docs/technical/, README.md and sub-folders included, follows three rules. missing_targets() == []. Each backticked token that starts with \"src/\", \"tests/\" or \"docs/\" and holds no space, \"<\", \"*\" or \"...\" exists from ROOT. Each backticked token that starts with \"hscaffold.\", has at least two dots and holds no space, \"<\", \"*\" or \"...\" is an importable module, or an importable module followed by one attribute of it.\n- Site pages (every page but README.md) link code, tests and root files with REPOSITORY_URL + \"blob/develop/<path>\" for a file or REPOSITORY_URL + \"tree/develop/<path>\" for a folder. Links between technical pages, and to docs/specs/ pages, are relative.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Docs: the language pack and Git host interface pages",
    "agent": "doc-writer",
    "depends_on": [
      "K01",
      "K02",
      "K05"
    ],
    "files": [
      "docs/technical/interfaces/language-pack.md",
      "docs/technical/interfaces/git-host.md"
    ],
    "brief": "Write the interface pages of `LanguagePack` and `GitHostAdapter`, each with the sections the interface pins:\n- Operations: every operation of `OPERATIONS`, with what it does;\n- Signatures: the class line and each compared def copied from the source, decorators and docstrings left out, body `...`;\n- Models: the Pydantic models the operations take and return, with their modules;\n- Errors: the `SE` errors they raise, with their modules;\n- Registration: the entry-point group and a `toml` example of `[project.entry-points.\"<group>\"]`;\n- Contract tests: what `tests/contract/language/pack/` and `tests/contract/git/host/` check, and how to run them.\n\nThe Git host page also states the reserved operations and the degradations of a missing capability. Read the code as it is when you run: `src/hscaffold/extension/pack/pack.py` and `src/hscaffold/extension/adapter/git/host.py`. Read host.py without changing it: T7.01 holds it.\n\nSpecifications:\n- [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md).\n- [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criteria 2 to 5.\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n- [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) (degradations applied to hosts).\n\nWrite only what the specifications and the code state (TKT-8), in plain British English with no em dash. Link the code with absolute develop URLs, and the specifications and other technical pages relatively. Change no other file.\n\nInterface (the tests and the code meet on it): Helpers used (written by other test tasks, imported by full path):\n- tests.layout.documentation.technical.page.page.TechnicalPage(path: Path)\n  - ROOT: ClassVar[Path]\n  - REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  - title() -> str\n  - headings() -> List[str]\n  - section(heading: str) -> str\n  - blocks(language: str, heading: Optional[str] = None) -> List[str]\n  - table(heading: str) -> List[Dict[str, str]], with backticks stripped from the cells\n  - links() -> List[str]\n  - code_names() -> List[str]\n  - missing_targets() -> List[str]\n- tests.layout.documentation.technical.signature.signature.InterfaceSignature(class_name: str)\n  - from_source(source: str) -> Dict[str, str]\n  - from_block(block: str) -> Dict[str, str]\n  - differences(page: Dict[str, str], code: Dict[str, str]) -> List[str]\n  - Compared methods: every def directly in the class body whose name does not start with \"_\", plus \"__init__\", plus every def with an abstractmethod decorator. Each is rendered as ast.unparse of the def with no decorators, no docstring and the body `...`.\n\nTest: tests/layout/documentation/technical/test_interface.py, class TestInterfacePages, parametrised by page file name.\n\nThe four pages, each with its class, group and contract folder:\n| Page | Module | Class | Entry-point group | Contract folder | Specification |\n| docs/technical/interfaces/language-pack.md | hscaffold.extension.pack.pack | LanguagePack | hscaffold.language_packs | tests/contract/language/pack/ | I-T02-01 |\n| docs/technical/interfaces/git-host.md | hscaffold.extension.adapter.git.host | GitHostAdapter | hscaffold.git_hosts | tests/contract/git/host/ | I-T03-01 |\n| docs/technical/interfaces/pm-tool.md | hscaffold.extension.adapter.pm.tool | ProjectToolAdapter | hscaffold.pm_tools | tests/contract/pm/ | I-T04-01 |\n| docs/technical/interfaces/ai-tool.md | hscaffold.extension.adapter.ai.tool | AiToolAdapter | hscaffold.ai_tools | tests/contract/ai/ | I-T05-01 |\n(The group of each is RegistryKind.<KIND>.group of hscaffold.model.extension.registry.enums.)\n\nWhat each page holds:\n- The first line is a \"# \" title.\n- Its \"## \" headings include, in this order: \"Operations\", \"Signatures\", \"Models\", \"Errors\", \"Registration\", \"Contract tests\". Other headings may come before, between or after them.\n- \"## Signatures\" holds exactly one ```python block: `class <Class>(<its bases as in the source>):`, then one def per compared method, decorators and docstrings left out, each body `...`. InterfaceSignature(<Class>).differences(from_block(block), from_source(source of the module)) == [].\n- \"## Operations\" holds a table with the header \"| Operation | What it does |\". Every Operation cell is the name of a method of the Signatures block. When the class has OPERATIONS, the set of Operation cells equals set(<Class>.OPERATIONS).\n- \"## Models\" holds a table with the header \"| Model | Module |\" and at least one row. Each Module imports with importlib, and Model is an attribute of it that is a subclass of pydantic.BaseModel.\n- \"## Errors\" holds a table with the header \"| Error | Module |\" and at least one row. Each Module imports, and Error is an attribute of it that is a subclass of Exception and whose name starts with \"SE\".\n- \"## Registration\" names the entry-point group in backticks and holds a ```toml block that contains the line [project.entry-points.\"<group>\"].\n- \"## Contract tests\" holds at least one link https://github.com/gpbcom/harness-scaffold/blob/develop/<path> or .../tree/develop/<path> whose <path> starts with the page's contract folder (trailing \"/\" optional for a folder) and exists.\n- Links: site pages link code and tests with those absolute develop URLs, and other technical pages and docs/specs/ pages relatively. TechnicalPage(page).missing_targets() == [].",
    "done_when": "`uv run pytest tests/layout/documentation/technical/test_interface.py -k \"language-pack or git-host\" -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k \"interfaces/language-pack.md or interfaces/git-host.md\" -n 2` passes, but for links to pages that other tasks of this wave write.",
    "interface": "Helpers used (written by other test tasks, imported by full path):\n- tests.layout.documentation.technical.page.page.TechnicalPage(path: Path)\n  - ROOT: ClassVar[Path]\n  - REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  - title() -> str\n  - headings() -> List[str]\n  - section(heading: str) -> str\n  - blocks(language: str, heading: Optional[str] = None) -> List[str]\n  - table(heading: str) -> List[Dict[str, str]], with backticks stripped from the cells\n  - links() -> List[str]\n  - code_names() -> List[str]\n  - missing_targets() -> List[str]\n- tests.layout.documentation.technical.signature.signature.InterfaceSignature(class_name: str)\n  - from_source(source: str) -> Dict[str, str]\n  - from_block(block: str) -> Dict[str, str]\n  - differences(page: Dict[str, str], code: Dict[str, str]) -> List[str]\n  - Compared methods: every def directly in the class body whose name does not start with \"_\", plus \"__init__\", plus every def with an abstractmethod decorator. Each is rendered as ast.unparse of the def with no decorators, no docstring and the body `...`.\n\nTest: tests/layout/documentation/technical/test_interface.py, class TestInterfacePages, parametrised by page file name.\n\nThe four pages, each with its class, group and contract folder:\n| Page | Module | Class | Entry-point group | Contract folder | Specification |\n| docs/technical/interfaces/language-pack.md | hscaffold.extension.pack.pack | LanguagePack | hscaffold.language_packs | tests/contract/language/pack/ | I-T02-01 |\n| docs/technical/interfaces/git-host.md | hscaffold.extension.adapter.git.host | GitHostAdapter | hscaffold.git_hosts | tests/contract/git/host/ | I-T03-01 |\n| docs/technical/interfaces/pm-tool.md | hscaffold.extension.adapter.pm.tool | ProjectToolAdapter | hscaffold.pm_tools | tests/contract/pm/ | I-T04-01 |\n| docs/technical/interfaces/ai-tool.md | hscaffold.extension.adapter.ai.tool | AiToolAdapter | hscaffold.ai_tools | tests/contract/ai/ | I-T05-01 |\n(The group of each is RegistryKind.<KIND>.group of hscaffold.model.extension.registry.enums.)\n\nWhat each page holds:\n- The first line is a \"# \" title.\n- Its \"## \" headings include, in this order: \"Operations\", \"Signatures\", \"Models\", \"Errors\", \"Registration\", \"Contract tests\". Other headings may come before, between or after them.\n- \"## Signatures\" holds exactly one ```python block: `class <Class>(<its bases as in the source>):`, then one def per compared method, decorators and docstrings left out, each body `...`. InterfaceSignature(<Class>).differences(from_block(block), from_source(source of the module)) == [].\n- \"## Operations\" holds a table with the header \"| Operation | What it does |\". Every Operation cell is the name of a method of the Signatures block. When the class has OPERATIONS, the set of Operation cells equals set(<Class>.OPERATIONS).\n- \"## Models\" holds a table with the header \"| Model | Module |\" and at least one row. Each Module imports with importlib, and Model is an attribute of it that is a subclass of pydantic.BaseModel.\n- \"## Errors\" holds a table with the header \"| Error | Module |\" and at least one row. Each Module imports, and Error is an attribute of it that is a subclass of Exception and whose name starts with \"SE\".\n- \"## Registration\" names the entry-point group in backticks and holds a ```toml block that contains the line [project.entry-points.\"<group>\"].\n- \"## Contract tests\" holds at least one link https://github.com/gpbcom/harness-scaffold/blob/develop/<path> or .../tree/develop/<path> whose <path> starts with the page's contract folder (trailing \"/\" optional for a folder) and exists.\n- Links: site pages link code and tests with those absolute develop URLs, and other technical pages and docs/specs/ pages relatively. TechnicalPage(page).missing_targets() == [].",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Docs: the project-management and AI coding tool interface pages",
    "agent": "doc-writer",
    "depends_on": [
      "K01",
      "K02",
      "K05"
    ],
    "files": [
      "docs/technical/interfaces/pm-tool.md",
      "docs/technical/interfaces/ai-tool.md"
    ],
    "brief": "Write the interface pages of `ProjectToolAdapter` and `AiToolAdapter`, each with the sections the interface pins:\n- Operations: for ProjectToolAdapter every operation of `OPERATIONS`; for AiToolAdapter the public operations an adapter provides or overrides;\n- Signatures: the class line and each compared def copied from the source, the abstract private hooks of AiToolAdapter included, decorators and docstrings left out, body `...`;\n- Models: with their modules;\n- Errors: the `SE` errors, with their modules;\n- Registration: the entry-point group and a `toml` example;\n- Contract tests: what `tests/contract/pm/` and `tests/contract/ai/` check, and how to run them.\n\nThe AI coding tool page also states the project and global scopes and the lacks that replace a missing capability (REQ-T05-07). The project-management page states the degradations and the claimed-item and transition errors. Read the code as it is when you run: `src/hscaffold/extension/adapter/pm/tool.py` and `src/hscaffold/extension/adapter/ai/tool.py`.\n\nSpecifications:\n- [I-T04-01](docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).\n- [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n- [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criteria 2 to 5.\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n\nWrite only what the specifications and the code state (TKT-8), in plain British English with no em dash. Link the code with absolute develop URLs, and the specifications and other technical pages relatively. Change no other file.\n\nInterface (the tests and the code meet on it): Helpers used (written by other test tasks, imported by full path):\n- tests.layout.documentation.technical.page.page.TechnicalPage(path: Path)\n  - ROOT: ClassVar[Path]\n  - REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  - title() -> str\n  - headings() -> List[str]\n  - section(heading: str) -> str\n  - blocks(language: str, heading: Optional[str] = None) -> List[str]\n  - table(heading: str) -> List[Dict[str, str]], with backticks stripped from the cells\n  - links() -> List[str]\n  - code_names() -> List[str]\n  - missing_targets() -> List[str]\n- tests.layout.documentation.technical.signature.signature.InterfaceSignature(class_name: str)\n  - from_source(source: str) -> Dict[str, str]\n  - from_block(block: str) -> Dict[str, str]\n  - differences(page: Dict[str, str], code: Dict[str, str]) -> List[str]\n  - Compared methods: every def directly in the class body whose name does not start with \"_\", plus \"__init__\", plus every def with an abstractmethod decorator. Each is rendered as ast.unparse of the def with no decorators, no docstring and the body `...`.\n\nTest: tests/layout/documentation/technical/test_interface.py, class TestInterfacePages, parametrised by page file name.\n\nThe four pages, each with its class, group and contract folder:\n| Page | Module | Class | Entry-point group | Contract folder | Specification |\n| docs/technical/interfaces/language-pack.md | hscaffold.extension.pack.pack | LanguagePack | hscaffold.language_packs | tests/contract/language/pack/ | I-T02-01 |\n| docs/technical/interfaces/git-host.md | hscaffold.extension.adapter.git.host | GitHostAdapter | hscaffold.git_hosts | tests/contract/git/host/ | I-T03-01 |\n| docs/technical/interfaces/pm-tool.md | hscaffold.extension.adapter.pm.tool | ProjectToolAdapter | hscaffold.pm_tools | tests/contract/pm/ | I-T04-01 |\n| docs/technical/interfaces/ai-tool.md | hscaffold.extension.adapter.ai.tool | AiToolAdapter | hscaffold.ai_tools | tests/contract/ai/ | I-T05-01 |\n(The group of each is RegistryKind.<KIND>.group of hscaffold.model.extension.registry.enums.)\n\nWhat each page holds:\n- The first line is a \"# \" title.\n- Its \"## \" headings include, in this order: \"Operations\", \"Signatures\", \"Models\", \"Errors\", \"Registration\", \"Contract tests\". Other headings may come before, between or after them.\n- \"## Signatures\" holds exactly one ```python block: `class <Class>(<its bases as in the source>):`, then one def per compared method, decorators and docstrings left out, each body `...`. InterfaceSignature(<Class>).differences(from_block(block), from_source(source of the module)) == [].\n- \"## Operations\" holds a table with the header \"| Operation | What it does |\". Every Operation cell is the name of a method of the Signatures block. When the class has OPERATIONS, the set of Operation cells equals set(<Class>.OPERATIONS).\n- \"## Models\" holds a table with the header \"| Model | Module |\" and at least one row. Each Module imports with importlib, and Model is an attribute of it that is a subclass of pydantic.BaseModel.\n- \"## Errors\" holds a table with the header \"| Error | Module |\" and at least one row. Each Module imports, and Error is an attribute of it that is a subclass of Exception and whose name starts with \"SE\".\n- \"## Registration\" names the entry-point group in backticks and holds a ```toml block that contains the line [project.entry-points.\"<group>\"].\n- \"## Contract tests\" holds at least one link https://github.com/gpbcom/harness-scaffold/blob/develop/<path> or .../tree/develop/<path> whose <path> starts with the page's contract folder (trailing \"/\" optional for a folder) and exists.\n- Links: site pages link code and tests with those absolute develop URLs, and other technical pages and docs/specs/ pages relatively. TechnicalPage(page).missing_targets() == [].",
    "done_when": "`uv run pytest tests/layout/documentation/technical/test_interface.py -k \"pm-tool or ai-tool\" -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k \"interfaces/pm-tool.md or interfaces/ai-tool.md\" -n 2` passes, but for links to pages that other tasks of this wave write.",
    "interface": "Helpers used (written by other test tasks, imported by full path):\n- tests.layout.documentation.technical.page.page.TechnicalPage(path: Path)\n  - ROOT: ClassVar[Path]\n  - REPOSITORY_URL: ClassVar[str] = \"https://github.com/gpbcom/harness-scaffold/\"\n  - title() -> str\n  - headings() -> List[str]\n  - section(heading: str) -> str\n  - blocks(language: str, heading: Optional[str] = None) -> List[str]\n  - table(heading: str) -> List[Dict[str, str]], with backticks stripped from the cells\n  - links() -> List[str]\n  - code_names() -> List[str]\n  - missing_targets() -> List[str]\n- tests.layout.documentation.technical.signature.signature.InterfaceSignature(class_name: str)\n  - from_source(source: str) -> Dict[str, str]\n  - from_block(block: str) -> Dict[str, str]\n  - differences(page: Dict[str, str], code: Dict[str, str]) -> List[str]\n  - Compared methods: every def directly in the class body whose name does not start with \"_\", plus \"__init__\", plus every def with an abstractmethod decorator. Each is rendered as ast.unparse of the def with no decorators, no docstring and the body `...`.\n\nTest: tests/layout/documentation/technical/test_interface.py, class TestInterfacePages, parametrised by page file name.\n\nThe four pages, each with its class, group and contract folder:\n| Page | Module | Class | Entry-point group | Contract folder | Specification |\n| docs/technical/interfaces/language-pack.md | hscaffold.extension.pack.pack | LanguagePack | hscaffold.language_packs | tests/contract/language/pack/ | I-T02-01 |\n| docs/technical/interfaces/git-host.md | hscaffold.extension.adapter.git.host | GitHostAdapter | hscaffold.git_hosts | tests/contract/git/host/ | I-T03-01 |\n| docs/technical/interfaces/pm-tool.md | hscaffold.extension.adapter.pm.tool | ProjectToolAdapter | hscaffold.pm_tools | tests/contract/pm/ | I-T04-01 |\n| docs/technical/interfaces/ai-tool.md | hscaffold.extension.adapter.ai.tool | AiToolAdapter | hscaffold.ai_tools | tests/contract/ai/ | I-T05-01 |\n(The group of each is RegistryKind.<KIND>.group of hscaffold.model.extension.registry.enums.)\n\nWhat each page holds:\n- The first line is a \"# \" title.\n- Its \"## \" headings include, in this order: \"Operations\", \"Signatures\", \"Models\", \"Errors\", \"Registration\", \"Contract tests\". Other headings may come before, between or after them.\n- \"## Signatures\" holds exactly one ```python block: `class <Class>(<its bases as in the source>):`, then one def per compared method, decorators and docstrings left out, each body `...`. InterfaceSignature(<Class>).differences(from_block(block), from_source(source of the module)) == [].\n- \"## Operations\" holds a table with the header \"| Operation | What it does |\". Every Operation cell is the name of a method of the Signatures block. When the class has OPERATIONS, the set of Operation cells equals set(<Class>.OPERATIONS).\n- \"## Models\" holds a table with the header \"| Model | Module |\" and at least one row. Each Module imports with importlib, and Model is an attribute of it that is a subclass of pydantic.BaseModel.\n- \"## Errors\" holds a table with the header \"| Error | Module |\" and at least one row. Each Module imports, and Error is an attribute of it that is a subclass of Exception and whose name starts with \"SE\".\n- \"## Registration\" names the entry-point group in backticks and holds a ```toml block that contains the line [project.entry-points.\"<group>\"].\n- \"## Contract tests\" holds at least one link https://github.com/gpbcom/harness-scaffold/blob/develop/<path> or .../tree/develop/<path> whose <path> starts with the page's contract folder (trailing \"/\" optional for a folder) and exists.\n- Links: site pages link code and tests with those absolute develop URLs, and other technical pages and docs/specs/ pages relatively. TechnicalPage(page).missing_targets() == [].",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Docs: the guide to write a language pack, with its tested sample pack",
    "agent": "doc-writer",
    "depends_on": [
      "K03",
      "K06"
    ],
    "files": [
      "docs/technical/guides/pack.md"
    ],
    "brief": "Write `docs/technical/guides/pack.md`. It walks a pack author from an empty package to a registered pack that passes its contract tests, in the eight sections the interface pins:\n- the package layout;\n- the `pyproject.toml` entry point in `hscaffold.language_packs`;\n- the interface of `LanguagePack`, linking `../interfaces/language-pack.md`;\n- what a pack holds: rules, skills, agents' instructions, checks and skeleton;\n- the templates;\n- the toolchain defaults (REQ-T02-02 shows the Python pack's uv, ruff, mypy and pytest as the example);\n- the contract tests: install the pack in the environment of a Harness-Scaffold checkout, then run the suite, which picks it up through the registry;\n- publishing on PyPI, and how to propose the pack for the first-party set (Proposed in REQ-T11-05).\n\nThe sample pack is written in the guide itself, one fenced block per file, each preceded by its file marker. A test extracts those files, installs them and runs the contract on them, so the code must be complete and correct: `SamplePack` must pass every check of `tests/contract/language/pack/contract.py`. Study `tests/contract/language/pack/fake/pack.py` (`FakeLanguagePack`) and `src/hscaffold/extension/pack/pack.py` to see what the contract requires: comment styles for each extension, `SELanguagePackToolchainUnknownError` for an unknown toolchain, nothing written to disk, and equal answers on repeated calls. Do not copy the fake: write a small pack for a made-up language.\n\nSpecifications:\n- [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criteria 1, 3, 5 and 6.\n- [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md).\n- [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md).\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n- [Platforms](docs/specs/05-non-functional/platforms.md).\n\nPlain British English, no em dash, no invented facts (TKT-8). Change no other file.\n\nInterface (the tests and the code meet on it): Helper used: tests.contract.guide.script.GuideScript(page: Path)\n- FILE_MARKER = \"<!-- file: \"\n- headings() -> List[str]\n- section(heading: str) -> str\n- files() -> Dict[str, str]\n- commands() -> List[str]\n- entry_points() -> List[Tuple[str, str, str]]\n- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under \"src/\" to site/<path without src/>, then declares and installs the entry points of the guide's pyproject.toml.\nFixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.\n\nTest: tests/contract/guide/test_pack.py, class TestPackGuide.\n\nThe pack guide, docs/technical/guides/pack.md:\n- The first line is \"# Write a language pack\".\n- Its \"## \" headings are exactly, in this order: \"1. Package layout\", \"2. The entry point\", \"3. The interface\", \"4. What a pack holds\", \"5. Templates\", \"6. Toolchain defaults\", \"7. Contract tests\", \"8. Publish the pack\".\n- Each file of the sample is a fenced block preceded by the line \"<!-- file: <path> -->\" (blank lines allowed between). The files include at least \"pyproject.toml\", \"src/hscaffold_sample_pack/__init__.py\" and \"src/hscaffold_sample_pack/pack.py\". More files under src/hscaffold_sample_pack/ (templates) are allowed. No other fenced block carries a file marker.\n- pyproject.toml declares [project.entry-points.\"hscaffold.language_packs\"] with sample = \"hscaffold_sample_pack.pack:SamplePack\" and no other entry point.\n- hscaffold_sample_pack.pack.SamplePack subclasses LanguagePack (hscaffold.extension.pack.pack). describe().id == \"sample\", and describe().interface_version == LanguagePack.INTERFACE_VERSION. It passes every check_* of tests.contract.language.pack.contract.LanguagePackContract, and tests/contract/language/pack/test_contract.py -k SamplePack passes in a child process with the site on PYTHONPATH. It writes no file and runs no process.\n- The page names `hscaffold.language_packs` in backticks. A ```bash block of \"7. Contract tests\" holds the line \"uv run pytest tests/contract/language/pack -n 2\".\n- \"4. What a pack holds\" names the rules, skills, agents' instructions, checks and skeleton (`rules`, `agent_instructions`, `checks`, `skeleton`). \"6. Toolchain defaults\" names `commands` and `COMMAND_NAMES`. \"8. Publish the pack\" names PyPI and how to propose the pack for the first-party set.\n- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/<path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.",
    "done_when": "`uv run pytest tests/contract/guide/test_pack.py -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k \"guides/pack.md\" -n 2` passes, but for links to pages that other tasks of this wave write.",
    "interface": "Helper used: tests.contract.guide.script.GuideScript(page: Path)\n- FILE_MARKER = \"<!-- file: \"\n- headings() -> List[str]\n- section(heading: str) -> str\n- files() -> Dict[str, str]\n- commands() -> List[str]\n- entry_points() -> List[Tuple[str, str, str]]\n- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under \"src/\" to site/<path without src/>, then declares and installs the entry points of the guide's pyproject.toml.\nFixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.\n\nTest: tests/contract/guide/test_pack.py, class TestPackGuide.\n\nThe pack guide, docs/technical/guides/pack.md:\n- The first line is \"# Write a language pack\".\n- Its \"## \" headings are exactly, in this order: \"1. Package layout\", \"2. The entry point\", \"3. The interface\", \"4. What a pack holds\", \"5. Templates\", \"6. Toolchain defaults\", \"7. Contract tests\", \"8. Publish the pack\".\n- Each file of the sample is a fenced block preceded by the line \"<!-- file: <path> -->\" (blank lines allowed between). The files include at least \"pyproject.toml\", \"src/hscaffold_sample_pack/__init__.py\" and \"src/hscaffold_sample_pack/pack.py\". More files under src/hscaffold_sample_pack/ (templates) are allowed. No other fenced block carries a file marker.\n- pyproject.toml declares [project.entry-points.\"hscaffold.language_packs\"] with sample = \"hscaffold_sample_pack.pack:SamplePack\" and no other entry point.\n- hscaffold_sample_pack.pack.SamplePack subclasses LanguagePack (hscaffold.extension.pack.pack). describe().id == \"sample\", and describe().interface_version == LanguagePack.INTERFACE_VERSION. It passes every check_* of tests.contract.language.pack.contract.LanguagePackContract, and tests/contract/language/pack/test_contract.py -k SamplePack passes in a child process with the site on PYTHONPATH. It writes no file and runs no process.\n- The page names `hscaffold.language_packs` in backticks. A ```bash block of \"7. Contract tests\" holds the line \"uv run pytest tests/contract/language/pack -n 2\".\n- \"4. What a pack holds\" names the rules, skills, agents' instructions, checks and skeleton (`rules`, `agent_instructions`, `checks`, `skeleton`). \"6. Toolchain defaults\" names `commands` and `COMMAND_NAMES`. \"8. Publish the pack\" names PyPI and how to propose the pack for the first-party set.\n- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/<path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Docs: the guide to write an adapter, with its tested sample AI coding tool adapter",
    "agent": "doc-writer",
    "depends_on": [
      "K03",
      "K07"
    ],
    "files": [
      "docs/technical/guides/adapter.md"
    ],
    "brief": "Write `docs/technical/guides/adapter.md`. It walks an adapter author from an empty package to a registered adapter that passes its contract tests, in the eight sections the interface pins:\n- choosing the kind: Git host, project management or AI coding tool, in the pinned table with each base class, entry-point group and interface page;\n- the package layout;\n- the entry point;\n- the interface;\n- the scopes and the degradations: the `lacks()` of an AI coding tool, and the `Degradation` of a Git host or project-management operation (REQ-T05-07);\n- the credentials through the keyring: `CredentialStore` of `src/hscaffold/core/credential/store.py`, `hscaffold credentials set <name>` and the `HSCAFFOLD_<NAME>_TOKEN` override (REQ-T08-01). Read `docs/technical/adapters/github.md` for the wording already used;\n- the contract tests;\n- publishing on PyPI, and how to propose the adapter for the first-party set (Proposed).\n\nThe worked sample is an AI coding tool adapter, `SampleToolAdapter`, written in the guide's file blocks. A test extracts the files, installs them and runs `AiAdapterContract` and `tests/contract/ai/test_contract.py` on it, so the code must be complete and correct. Study `tests/contract/ai/fake/tool.py` (`FakeAiToolAdapter`), `tests/contract/ai/contract.py` and `src/hscaffold/extension/adapter/ai/tool.py`; do not copy the fake. For the Git host and project-management kinds, show what differs (base class, group, contract folder, degradations, reserved operations) in prose and short excerpts with no file marker.\n\nSpecifications:\n- [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md), criteria 2, 3, 5 and 6.\n- [I-T03-01](docs/specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md), [I-T04-01](docs/specs/03-technical/t04-project-management-adapters/interfaces/i-t04-01-project-management-adapter-interface.md), [I-T05-01](docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).\n- [REQ-T05-07](docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n- [REQ-T08-01](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md).\n- [REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).\n- [Platforms](docs/specs/05-non-functional/platforms.md).\n\nPlain British English, no em dash, no invented facts (TKT-8). Change no other file.\n\nInterface (the tests and the code meet on it): Helper used: tests.contract.guide.script.GuideScript(page: Path)\n- FILE_MARKER = \"<!-- file: \"\n- headings() -> List[str]\n- section(heading: str) -> str\n- files() -> Dict[str, str]\n- commands() -> List[str]\n- entry_points() -> List[Tuple[str, str, str]]\n- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under \"src/\" to site/<path without src/>, then declares and installs the entry points of the guide's pyproject.toml.\nFixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.\n\nTest: tests/contract/guide/test_adapter.py, class TestAdapterGuide.\n\nThe adapter guide, docs/technical/guides/adapter.md:\n- The first line is \"# Write an adapter\".\n- Its \"## \" headings are exactly, in this order: \"1. Choose the kind\", \"2. Package layout\", \"3. The entry point\", \"4. The interface\", \"5. Scopes and degradations\", \"6. Credentials in the keyring\", \"7. Contract tests\", \"8. Publish the adapter\".\n- \"1. Choose the kind\" holds a table with the header \"| Kind | Interface | Base class | Entry-point group |\" and three rows: base class GitHostAdapter with group hscaffold.git_hosts; ProjectToolAdapter with hscaffold.pm_tools; AiToolAdapter with hscaffold.ai_tools. Base classes and groups are in backticks, and backticks are stripped when the cells are compared. The Interface cell links the interface page of the kind (../interfaces/git-host.md, ../interfaces/pm-tool.md, ../interfaces/ai-tool.md).\n- \"5. Scopes and degradations\" names `scopes`, `lacks`, `Lack` and `Degradation`. \"6. Credentials in the keyring\" names `CredentialStore`, `hscaffold credentials set` and a variable starting with `HSCAFFOLD_`, in backticks. \"8. Publish the adapter\" names PyPI and how to propose the adapter for the first-party set.\n- Each file of the sample is a fenced block preceded by the line \"<!-- file: <path> -->\" (blank lines allowed between). The files include at least \"pyproject.toml\", \"src/hscaffold_sample_tool/__init__.py\" and \"src/hscaffold_sample_tool/tool.py\". No other fenced block carries a file marker.\n- pyproject.toml declares [project.entry-points.\"hscaffold.ai_tools\"] with sample = \"hscaffold_sample_tool.tool:SampleToolAdapter\" and no other entry point.\n- hscaffold_sample_tool.tool.SampleToolAdapter subclasses AiToolAdapter (hscaffold.extension.adapter.ai.tool), with ID \"sample\". It passes every check_* of tests.contract.ai.contract.AiAdapterContract, and tests/contract/ai/test_contract.py -k SampleToolAdapter passes in a child process with the site on PYTHONPATH. Its executable does not exist on the machine, and it lists in lacks() each capability it does not implement.\n- The page names `hscaffold.ai_tools`, `hscaffold.git_hosts` and `hscaffold.pm_tools` in backticks. A ```bash block of \"7. Contract tests\" holds the line \"uv run pytest tests/contract/ai -n 2\".\n- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/<path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.",
    "done_when": "`uv run pytest tests/contract/guide/test_adapter.py -n 2` passes. `uv run pytest tests/layout/documentation/technical/test_link.py -k \"guides/adapter.md\" -n 2` passes, but for links to pages that other tasks of this wave write.",
    "interface": "Helper used: tests.contract.guide.script.GuideScript(page: Path)\n- FILE_MARKER = \"<!-- file: \"\n- headings() -> List[str]\n- section(heading: str) -> str\n- files() -> Dict[str, str]\n- commands() -> List[str]\n- entry_points() -> List[Tuple[str, str, str]]\n- install(site: Path, package: str) -> ThrowAwayPackage: writes the files under \"src/\" to site/<path without src/>, then declares and installs the entry points of the guide's pyproject.toml.\nFixtures from tests/contract/guide/conftest.py: site, install_package, harness_config, project_folder, home_folder, an_agent_request.\n\nTest: tests/contract/guide/test_adapter.py, class TestAdapterGuide.\n\nThe adapter guide, docs/technical/guides/adapter.md:\n- The first line is \"# Write an adapter\".\n- Its \"## \" headings are exactly, in this order: \"1. Choose the kind\", \"2. Package layout\", \"3. The entry point\", \"4. The interface\", \"5. Scopes and degradations\", \"6. Credentials in the keyring\", \"7. Contract tests\", \"8. Publish the adapter\".\n- \"1. Choose the kind\" holds a table with the header \"| Kind | Interface | Base class | Entry-point group |\" and three rows: base class GitHostAdapter with group hscaffold.git_hosts; ProjectToolAdapter with hscaffold.pm_tools; AiToolAdapter with hscaffold.ai_tools. Base classes and groups are in backticks, and backticks are stripped when the cells are compared. The Interface cell links the interface page of the kind (../interfaces/git-host.md, ../interfaces/pm-tool.md, ../interfaces/ai-tool.md).\n- \"5. Scopes and degradations\" names `scopes`, `lacks`, `Lack` and `Degradation`. \"6. Credentials in the keyring\" names `CredentialStore`, `hscaffold credentials set` and a variable starting with `HSCAFFOLD_`, in backticks. \"8. Publish the adapter\" names PyPI and how to propose the adapter for the first-party set.\n- Each file of the sample is a fenced block preceded by the line \"<!-- file: <path> -->\" (blank lines allowed between). The files include at least \"pyproject.toml\", \"src/hscaffold_sample_tool/__init__.py\" and \"src/hscaffold_sample_tool/tool.py\". No other fenced block carries a file marker.\n- pyproject.toml declares [project.entry-points.\"hscaffold.ai_tools\"] with sample = \"hscaffold_sample_tool.tool:SampleToolAdapter\" and no other entry point.\n- hscaffold_sample_tool.tool.SampleToolAdapter subclasses AiToolAdapter (hscaffold.extension.adapter.ai.tool), with ID \"sample\". It passes every check_* of tests.contract.ai.contract.AiAdapterContract, and tests/contract/ai/test_contract.py -k SampleToolAdapter passes in a child process with the site on PYTHONPATH. Its executable does not exist on the machine, and it lists in lacks() each capability it does not implement.\n- The page names `hscaffold.ai_tools`, `hscaffold.git_hosts` and `hscaffold.pm_tools` in backticks. A ```bash block of \"7. Contract tests\" holds the line \"uv run pytest tests/contract/ai -n 2\".\n- Links follow the technical pages' rules: code with https://github.com/gpbcom/harness-scaffold/blob/develop/<path> (or tree/develop for a folder), other technical pages and docs/specs/ relatively, and every target existing.",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Docs: the READMEs of tests/contract and tests/layout for the new test folders",
    "agent": "doc-writer",
    "depends_on": [
      "K01",
      "K02",
      "K03",
      "K04",
      "K05",
      "K06",
      "K07"
    ],
    "files": [
      "tests/contract/README.md",
      "tests/contract/.graphify/",
      "tests/layout/README.md",
      "tests/layout/.graphify/"
    ],
    "brief": "Update two READMEs for the test folders this ticket adds, following the readme skill (`.claude/skills/readme/`) and TKT-29 (`docs/harness/rules/tkt-29.md`).\n\n`tests/contract/README.md` gets the guide suite (`guide/`, built by T9.09):\n- the status note;\n- a row in the Delivers table for [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md);\n- what `GuideScript` does;\n- how `test_pack.py` and `test_adapter.py` build the sample pack and the sample adapter from the guides, find them through the registry ([REQ-T01-05](docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)) and run the contract suites on them in a child process;\n- the Structure tree and a Testing command (`uv run pytest tests/contract/guide -n 2`).\n\n`tests/layout/README.md` gets `documentation/technical/`:\n- the `TechnicalPage` and `InterfaceSignature` helpers;\n- the overview, interface and link tests, and the signature comparison that fails when an interface changes before its page ([REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md));\n- the new pages of the site navigation test.\n\nRedraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/contract` and `--folder tests/layout`, then update the graph paragraph's figures. Describe what the code does, as read from the files. Plain British English, no em dash. Change no other file.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/contract` prints nothing, and so does `python3 .claude/scripts/docs/readmes.py check --folder tests/layout`.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Docs: the technical entry page, its README and the site navigation",
    "agent": "doc-writer",
    "depends_on": [
      "K04",
      "K08",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13"
    ],
    "files": [
      "docs/technical/index.md",
      "docs/technical/README.md",
      "docs/technical/.graphify/",
      "mkdocs.yml",
      "docs/technical/adapters/github.md",
      "docs/technical/adapters/github-projects.md",
      "docs/technical/adapters/gitlab.md",
      "docs/technical/adapters/gitlab-issues.md"
    ],
    "brief": "Finish the technical documentation once every page exists.\n\n1. Rewrite `docs/technical/index.md` as the entry page. Keep its `# ` title. Add the parts Architecture (architecture, layout, configuration, coding rules), Interfaces (the four interface pages), Guides (pack and adapter) and Adapters (the four existing pages), with a one-line description per page and relative links.\n2. Change the \"Technical documentation\" entry of `mkdocs.yml` exactly as the interface pins. Leave the rest of the file as it is.\n3. Update `docs/technical/README.md` to the readme skill's shape (`.claude/skills/readme/`): status, overview table of every page with its specification, business logic, How it works with its Mermaid diagram (add the interface pages, the guides and the tests that check them: `tests/layout/documentation/technical/` and `tests/contract/guide/`), Structure tree and Pages. Keep the line `> No code graph: this folder holds documentation pages and no code.`, and create `docs/technical/.graphify/` only if `readmes.py check` asks for it.\n4. Run the link test on the four adapter pages. Change them only to fix what `tests/layout/documentation/technical/test_link.py` reports.\n\nSpecifications:\n- [REQ-T11-04](docs/specs/03-technical/t11-documentation/requirements/req-t11-04-technical-documentation.md), criteria 1, 4 and 6.\n- [REQ-T11-05](docs/specs/03-technical/t11-documentation/requirements/req-t11-05-guides-to-write-a-language-pack-or-an-adapter.md).\n- [T11 Documentation](docs/specs/03-technical/t11-documentation/README.md).\n- TKT-29 (`docs/harness/rules/tkt-29.md`).\n\nIf a page another task wrote fails a test, report it in `blocked_by`: never change it (TKT-19). Plain British English, no em dash. Change no other file.\n\nInterface (the tests and the code meet on it): tests/layout/documentation/test_site.py, class TestDocumentationSite (existing):\n- New ClassVar, below MANUAL_PAGES:\n  TECHNICAL_PAGES: ClassVar[List[str]] = [\"technical/architecture.md\", \"technical/layout.md\", \"technical/configuration.md\", \"technical/coding-rules.md\", \"technical/interfaces/language-pack.md\", \"technical/interfaces/git-host.md\", \"technical/interfaces/pm-tool.md\", \"technical/interfaces/ai-tool.md\", \"technical/guides/pack.md\", \"technical/guides/adapter.md\"]\n- test_the_navigation_is_exactly_the_planned_one asserts self._paths(nav[2]) == [\"technical/index.md\", *self.TECHNICAL_PAGES, *adapters], where adapters is the sorted glob of docs/technical/adapters/*.md, as today.\n\nmkdocs.yml, the nav entry \"Technical documentation\", exactly:\n  - Technical documentation:\n      - technical/index.md\n      - technical/architecture.md\n      - technical/layout.md\n      - technical/configuration.md\n      - technical/coding-rules.md\n      - Interfaces:\n          - technical/interfaces/language-pack.md\n          - technical/interfaces/git-host.md\n          - technical/interfaces/pm-tool.md\n          - technical/interfaces/ai-tool.md\n      - Guides:\n          - technical/guides/pack.md\n          - technical/guides/adapter.md\n      - Adapters: (the four adapter pages, unchanged and sorted)\nThe sections Home and User manual are unchanged. Every page of the nav starts with a \"# \" title line, and `mkdocs build --strict` prints no WARNING.\n\nThe link rules of the technical pages are checked by tests/layout/documentation/technical/test_link.py (TestTechnicalLinks, parametrised by the page path relative to docs/technical/):\n- missing_targets() is empty. A relative link, with any '#fragment' dropped, resolves from the page's folder. A link https://github.com/gpbcom/harness-scaffold/blob/develop/<path> or .../tree/develop/<path> resolves from the repository root.\n- Each backticked token starting with src/, tests/ or docs/ (with no space, '<', '*' or '...') exists.\n- Each backticked token starting with hscaffold. with at least two dots imports as a module, or as a module and one attribute.\n- Site pages link code and root files with the absolute develop URLs above. Links between technical pages, and to docs/specs/, are relative.",
    "done_when": "`uv run pytest tests/layout/documentation -n 2` passes: the strict site build, the navigation, the technical pages, the interface pages and every link. `uv run pytest tests/contract/guide -n 2` passes. `python3 .claude/scripts/docs/readmes.py check --folder docs/technical` prints nothing.",
    "interface": "tests/layout/documentation/test_site.py, class TestDocumentationSite (existing):\n- New ClassVar, below MANUAL_PAGES:\n  TECHNICAL_PAGES: ClassVar[List[str]] = [\"technical/architecture.md\", \"technical/layout.md\", \"technical/configuration.md\", \"technical/coding-rules.md\", \"technical/interfaces/language-pack.md\", \"technical/interfaces/git-host.md\", \"technical/interfaces/pm-tool.md\", \"technical/interfaces/ai-tool.md\", \"technical/guides/pack.md\", \"technical/guides/adapter.md\"]\n- test_the_navigation_is_exactly_the_planned_one asserts self._paths(nav[2]) == [\"technical/index.md\", *self.TECHNICAL_PAGES, *adapters], where adapters is the sorted glob of docs/technical/adapters/*.md, as today.\n\nmkdocs.yml, the nav entry \"Technical documentation\", exactly:\n  - Technical documentation:\n      - technical/index.md\n      - technical/architecture.md\n      - technical/layout.md\n      - technical/configuration.md\n      - technical/coding-rules.md\n      - Interfaces:\n          - technical/interfaces/language-pack.md\n          - technical/interfaces/git-host.md\n          - technical/interfaces/pm-tool.md\n          - technical/interfaces/ai-tool.md\n      - Guides:\n          - technical/guides/pack.md\n          - technical/guides/adapter.md\n      - Adapters: (the four adapter pages, unchanged and sorted)\nThe sections Home and User manual are unchanged. Every page of the nav starts with a \"# \" title line, and `mkdocs build --strict` prints no WARNING.\n\nThe link rules of the technical pages are checked by tests/layout/documentation/technical/test_link.py (TestTechnicalLinks, parametrised by the page path relative to docs/technical/):\n- missing_targets() is empty. A relative link, with any '#fragment' dropped, resolves from the page's folder. A link https://github.com/gpbcom/harness-scaffold/blob/develop/<path> or .../tree/develop/<path> resolves from the repository root.\n- Each backticked token starting with src/, tests/ or docs/ (with no space, '<', '*' or '...') exists.\n- Each backticked token starting with hscaffold. with at least two dots imports as a module, or as a module and one attribute.\n- Site pages link code and root files with the absolute develop URLs above. Links between technical pages, and to docs/specs/, are relative.",
    "wave": 3
  }
]
```

</details>
