# 🎫 T9.09: Technical documentation and guides to write a pack or an adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Adds the core technical pages: architecture with a Mermaid diagram, repository layout, `harness.yaml` configuration and coding rules.
- Adds one page for each of four interfaces (language pack, Git host, project management, AI coding tool) and two guides, one to write a pack and one to write an adapter.
- Checks the pages against the code: signatures, links, paths and `hscaffold.` names. A changed signature fails a test.
- Runs the guides as code: the sample pack and the sample adapter written in them are installed as a throw-away package, found by the registry and run against the real contract tests.

## 🏗️ How it works

1. **Site navigation:** the ten new pages are listed under "Technical documentation" in [`mkdocs.yml`](../../../mkdocs.yml#L54-L65), and [`tests/layout/documentation/test_site.py:33-44`](../../../tests/layout/documentation/test_site.py#L33-L44) lists them as `TECHNICAL_PAGES` so the navigation test requires them.
2. **Reading a page:** `TechnicalPage` strips fenced blocks, then exposes headings, sections, fenced blocks, tables, links and backticked names, in [`tests/layout/documentation/technical/page/page.py:9`](../../../tests/layout/documentation/technical/page/page.py#L9). `missing_targets` resolves relative links on disk and repository URLs (`blob/develop/`) against the checkout, in [`page.py:97`](../../../tests/layout/documentation/technical/page/page.py#L97).
3. **Links and names:** each page of `docs/technical/` has its links, repository paths and importable `hscaffold.` names checked by [`test_link.py:37`](../../../tests/layout/documentation/technical/test_link.py#L37), [`test_link.py:41`](../../../tests/layout/documentation/technical/test_link.py#L41) and [`test_link.py:47`](../../../tests/layout/documentation/technical/test_link.py#L47).
4. **Overview pages:** title, Mermaid diagram, the six layers, the folder tree, and the `harness.yaml` example validated as a real `HarnessConfig`, in [`test_architecture.py:37-84`](../../../tests/layout/documentation/technical/test_architecture.py#L37-L84).
5. **Signatures:** `InterfaceSignature` parses the abstract class with `ast` and the page's Signatures block the same way, then lists differences, in [`signature.py:8`](../../../tests/layout/documentation/technical/signature/signature.py#L8) and [`signature.py:53`](../../../tests/layout/documentation/technical/signature/signature.py#L53). [`test_interface.py:88`](../../../tests/layout/documentation/technical/test_interface.py#L88) compares each interface page with its class, and [`test_interface.py:100`](../../../tests/layout/documentation/technical/test_interface.py#L100) proves a changed signature is reported.
6. **Registration and contract tests:** each interface page must name its entry-point group ([`test_interface.py:133`](../../../tests/layout/documentation/technical/test_interface.py#L133)) and link contract tests that exist ([`test_interface.py:140`](../../../tests/layout/documentation/technical/test_interface.py#L140)).
7. **Running a guide:** `GuideScript` reads the `<!-- file: -->` blocks of a guide, its bash commands and its entry points, in [`tests/contract/guide/script.py:12`](../../../tests/contract/guide/script.py#L12). `install` writes the sources into a temporary site and declares the entry points as an installer would, in [`script.py:113`](../../../tests/contract/guide/script.py#L113). Fixtures that build the install and an agent request are in [`conftest.py`](../../../tests/contract/guide/conftest.py#L20).
8. **Pack guide run:** the sample pack is loaded by the registry and passes the language pack contract, in process and in a child pytest, in [`test_pack.py:52`](../../../tests/contract/guide/test_pack.py#L52), [`test_pack.py:64`](../../../tests/contract/guide/test_pack.py#L64) and [`test_pack.py:84`](../../../tests/contract/guide/test_pack.py#L84).
9. **Adapter guide run:** the same for the sample AI coding tool adapter, in [`test_adapter.py:114`](../../../tests/contract/guide/test_adapter.py#L114), [`test_adapter.py:123`](../../../tests/contract/guide/test_adapter.py#L123) and [`test_adapter.py:143`](../../../tests/contract/guide/test_adapter.py#L143). The credentials section is tied to the closed `CredentialName` set by [`test_adapter.py:85`](../../../tests/contract/guide/test_adapter.py#L85).

```mermaid
flowchart LR
  G[guide page] --> S[GuideScript]
  S -->|install| T[throw-away package]
  T --> R[Registry]
  R --> C[contract tests]
  I[interface page] --> X[InterfaceSignature]
  X --> A[abstract class]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/README.md`](../../../docs/technical/README.md) | Modified | [4](../../../docs/technical/README.md#L4), [9-10](../../../docs/technical/README.md#L9), [13-15](../../../docs/technical/README.md#L13), [28-52](../../../docs/technical/README.md#L28), [60](../../../docs/technical/README.md#L60), [70-72](../../../docs/technical/README.md#L70), [78-104](../../../docs/technical/README.md#L78), [107-117](../../../docs/technical/README.md#L107), [120-131](../../../docs/technical/README.md#L120), [143-154](../../../docs/technical/README.md#L143), [164-178](../../../docs/technical/README.md#L164) | +112 | −50 |
| [`docs/technical/architecture.md`](../../../docs/technical/architecture.md) | Added | [1-110](../../../docs/technical/architecture.md#L1) | +110 | −0 |
| [`docs/technical/coding-rules.md`](../../../docs/technical/coding-rules.md) | Added | [1-80](../../../docs/technical/coding-rules.md#L1) | +80 | −0 |
| [`docs/technical/configuration.md`](../../../docs/technical/configuration.md) | Added | [1-142](../../../docs/technical/configuration.md#L1) | +142 | −0 |
| [`docs/technical/guides/adapter.md`](../../../docs/technical/guides/adapter.md) | Added | [1-423](../../../docs/technical/guides/adapter.md#L1) | +423 | −0 |
| [`docs/technical/guides/pack.md`](../../../docs/technical/guides/pack.md) | Added | [1-357](../../../docs/technical/guides/pack.md#L1) | +357 | −0 |
| [`docs/technical/index.md`](../../../docs/technical/index.md) | Modified | [3-22](../../../docs/technical/index.md#L3) | +20 | −1 |
| [`docs/technical/interfaces/ai-tool.md`](../../../docs/technical/interfaces/ai-tool.md) | Added | [1-189](../../../docs/technical/interfaces/ai-tool.md#L1) | +189 | −0 |
| [`docs/technical/interfaces/git-host.md`](../../../docs/technical/interfaces/git-host.md) | Added | [1-250](../../../docs/technical/interfaces/git-host.md#L1) | +250 | −0 |
| [`docs/technical/interfaces/language-pack.md`](../../../docs/technical/interfaces/language-pack.md) | Added | [1-150](../../../docs/technical/interfaces/language-pack.md#L1) | +150 | −0 |
| [`docs/technical/interfaces/pm-tool.md`](../../../docs/technical/interfaces/pm-tool.md) | Added | [1-173](../../../docs/technical/interfaces/pm-tool.md#L1) | +173 | −0 |
| [`docs/technical/layout.md`](../../../docs/technical/layout.md) | Added | [1-68](../../../docs/technical/layout.md#L1) | +68 | −0 |
| [`mkdocs.yml`](../../../mkdocs.yml) | Modified | [54-65](../../../mkdocs.yml#L54) | +12 | −0 |
| [`tests/contract/.graphify/graph.svg`](../../../tests/contract/.graphify/graph.svg) | Modified | 🔄 generated | +47307 | −44425 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [43-45](../../../tests/contract/README.md#L43), [106](../../../tests/contract/README.md#L106), [716-742](../../../tests/contract/README.md#L716), [778](../../../tests/contract/README.md#L778), [820-825](../../../tests/contract/README.md#L820), [1034-1036](../../../tests/contract/README.md#L1034) | +41 | −1 |
| [`tests/contract/guide/conftest.py`](../../../tests/contract/guide/conftest.py) | Added | [1-71](../../../tests/contract/guide/conftest.py#L1) | +71 | −0 |
| [`tests/contract/guide/script.py`](../../../tests/contract/guide/script.py) | Added | [1-125](../../../tests/contract/guide/script.py#L1) | +125 | −0 |
| [`tests/contract/guide/test_adapter.py`](../../../tests/contract/guide/test_adapter.py) | Added | [1-170](../../../tests/contract/guide/test_adapter.py#L1) | +170 | −0 |
| [`tests/contract/guide/test_pack.py`](../../../tests/contract/guide/test_pack.py) | Added | [1-109](../../../tests/contract/guide/test_pack.py#L1) | +109 | −0 |
| [`tests/contract/guide/test_script.py`](../../../tests/contract/guide/test_script.py) | Added | [1-129](../../../tests/contract/guide/test_script.py#L1) | +129 | −0 |
| [`tests/layout/.graphify/graph.svg`](../../../tests/layout/.graphify/graph.svg) | Modified | 🔄 generated | +4259 | −1193 |
| [`tests/layout/README.md`](../../../tests/layout/README.md) | Modified | [34-38](../../../tests/layout/README.md#L34), [46](../../../tests/layout/README.md#L46), [63-65](../../../tests/layout/README.md#L63), [78-80](../../../tests/layout/README.md#L78), [91-95](../../../tests/layout/README.md#L91), [122-124](../../../tests/layout/README.md#L122), [134-170](../../../tests/layout/README.md#L134), [176-177](../../../tests/layout/README.md#L176), [194-204](../../../tests/layout/README.md#L194), [213-215](../../../tests/layout/README.md#L213) | +73 | −7 |
| [`tests/layout/documentation/technical/page/page.py`](../../../tests/layout/documentation/technical/page/page.py) | Added | [1-116](../../../tests/layout/documentation/technical/page/page.py#L1) | +116 | −0 |
| [`tests/layout/documentation/technical/page/test_page.py`](../../../tests/layout/documentation/technical/page/test_page.py) | Added | [1-117](../../../tests/layout/documentation/technical/page/test_page.py#L1) | +117 | −0 |
| [`tests/layout/documentation/technical/signature/signature.py`](../../../tests/layout/documentation/technical/signature/signature.py) | Added | [1-62](../../../tests/layout/documentation/technical/signature/signature.py#L1) | +62 | −0 |
| [`tests/layout/documentation/technical/signature/test_signature.py`](../../../tests/layout/documentation/technical/signature/test_signature.py) | Added | [1-123](../../../tests/layout/documentation/technical/signature/test_signature.py#L1) | +123 | −0 |
| [`tests/layout/documentation/technical/test_architecture.py`](../../../tests/layout/documentation/technical/test_architecture.py) | Added | [1-85](../../../tests/layout/documentation/technical/test_architecture.py#L1) | +85 | −0 |
| [`tests/layout/documentation/technical/test_interface.py`](../../../tests/layout/documentation/technical/test_interface.py) | Added | [1-151](../../../tests/layout/documentation/technical/test_interface.py#L1) | +151 | −0 |
| [`tests/layout/documentation/technical/test_link.py`](../../../tests/layout/documentation/technical/test_link.py) | Added | [1-50](../../../tests/layout/documentation/technical/test_link.py#L1) | +50 | −0 |
| [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py) | Modified | [33-44](../../../tests/layout/documentation/test_site.py#L33), [108](../../../tests/layout/documentation/test_site.py#L108) | +13 | −1 |
| **30 files** | | | **+55087** | **−45678** |
<!-- /changes -->

- [`docs/technical/architecture.md`](../../../docs/technical/architecture.md) (Mermaid diagram from [line 15](../../../docs/technical/architecture.md#L15)), [`layout.md`](../../../docs/technical/layout.md), [`configuration.md`](../../../docs/technical/configuration.md), [`coding-rules.md`](../../../docs/technical/coding-rules.md): the four core pages, written from the specifications and the code.
- [`docs/technical/interfaces/language-pack.md`](../../../docs/technical/interfaces/language-pack.md), [`git-host.md`](../../../docs/technical/interfaces/git-host.md), [`pm-tool.md`](../../../docs/technical/interfaces/pm-tool.md), [`ai-tool.md`](../../../docs/technical/interfaces/ai-tool.md): one page per interface, each with a Signatures block that the signature test compares with the class (for the language pack, [line 40](../../../docs/technical/interfaces/language-pack.md#L40)) and its registration ([line 118](../../../docs/technical/interfaces/language-pack.md#L118)).
- [`docs/technical/guides/pack.md`](../../../docs/technical/guides/pack.md) and [`guides/adapter.md`](../../../docs/technical/guides/adapter.md): the two guides, with sample files in marked blocks. The credentials section is at [adapter.md:366](../../../docs/technical/guides/adapter.md#L366).
- [`docs/technical/index.md`](../../../docs/technical/index.md), [`docs/technical/README.md`](../../../docs/technical/README.md), [`mkdocs.yml`](../../../mkdocs.yml): entry page and navigation for the new pages.
- [`tests/layout/documentation/technical/`](../../../tests/layout/documentation/technical/test_architecture.py): `page/`, `signature/` and the architecture, interface and link tests described above. [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py#L33-L44) now expects the new pages in the navigation.
- [`tests/contract/guide/`](../../../tests/contract/guide/script.py): `script.py`, `conftest.py` and the tests for the script and for the two guides.
- [`tests/contract/README.md`](../../../tests/contract/README.md) and [`tests/layout/README.md`](../../../tests/layout/README.md), with their graphs: describe the new test folders.

## 🧪 How to test it

```bash
uv run pytest tests/layout/documentation -n 2
uv run pytest tests/contract/guide -n 2
python3 .claude/scripts/tickets/ticket_tree.py docs --ticket T9.09
```

The first checks the pages, the second runs the guides as code, the third checks this ticket's documents.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 22418 passed, 21 skipped.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [mypy](tests-evidences/mypy.txt): clean.
- [ticket refs](tests-evidences/ticket-refs.txt): clean.
- [verdict](tests-evidences/verdict.json): all checks passed.

## 🧐 Assumptions accepted

- The ticket's assumptions: the scope covers four interfaces, and the Proposed items are built or written as proposed.
- Workers' assumptions K01 to K15 and their decisions. K13's credentials claim is replaced: credential names are the closed `CredentialName` set, and whether an adapter may add its own is left open. This matches the code and REQ-T08-01.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`docs/tickets/T9.09/PROGRESS.md`](PROGRESS.md) | The guide says that whether a third-party adapter may name its own credential is an open point. That point is not yet in the assumptions of PROGRESS.md, and nothing in `docs/specs/07-questions/` asks it. Add one assumption line: credential names are the closed `CredentialName` set, and an adapter uses one of them. |
| [`docs/technical/guides/adapter.md`](../../../docs/technical/guides/adapter.md#L336) | The paragraph after the tool.py block opens with "Two things" (line 336) but lists three. Fix the count. |
