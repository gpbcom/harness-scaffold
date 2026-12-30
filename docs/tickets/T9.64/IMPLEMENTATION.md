# 🎫 T9.64: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The state of a release is computed from merged work and never stored ([📏 BR-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-10-a-release-is-optional-and-reached-when-its-step-is-reached.md), [🗃️ E-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md)).
- Releases are optional, and a refused page holds nothing else ([📜 D62](../../specs/06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md), acceptance criteria 9 and 10 of [TICKET.md](TICKET.md)).
- The check names every refused row (acceptance criteria 2 to 6 of [TICKET.md](TICKET.md)) and gives the same verdict on Windows, macOS and Linux ([Platforms](../../specs/05-non-functional/platforms.md#measure)).
- A command class holds no logic, layers only call downwards, no public method returns a dictionary and one class sits in each file ([`AGENT.md`](../../../AGENT.md)).
- Nothing is invented in a template or a drafted row ([📏 BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
- The `release` section and its artefact model already existed, so they are extended, not duplicated ([`src/hscaffold/model/core/config/release/config.py`](../../../src/hscaffold/model/core/config/release/config.py)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where tags and merged or closed work are read | Local repository and board cache | Ask the Git host | The answer can be stale until the local copy is updated |
| [📜 D2](#d2) | How rows are validated | Raw row, then one check that collects every refusal | Validate in the models only | Two row models |
| [📜 D3](#d3) | Where the page is judged | A sixth structural check of `spec check` | Only in `release --list` | The check reads the roadmap and Git tags |
| [📜 D4](#d4) | How the check gets the page | Reads it from disk | Read it from the `SpecTree` | A proposed edit of the page is not judged |
| [📜 D5](#d5) | The ID rule for roadmap pages | Exempt the releases page and the phase pages | Give the releases page an ID | A special case in `SpecIdCheck` |
| [📜 D6](#d6) | Where the list command lives | A `--list` option of `hscaffold release` | A separate command | Other arguments are ignored with it |
| [📜 D7](#d7) | How the table is parsed | First table with the exact headers, lenient rows | Refuse a wrong cell count | A stray cell goes unnoticed |
| [📜 D8](#d8) | A step with no ticket | Pending | Reached | Such a release never proposes itself |
| [📜 D9](#d9) | Where `all` and `none` are refused | In the artefact configuration model | In the releases check | The whole configuration is refused |
| [📜 D10](#d10) | Console blocks of the manual | Real command output | Lines written by hand | Depends on the manual test's sandbox run |
| [📜 D11](#d11) | The empty dependencies of the sample graph | One shared local variable | Full nested type on the graph | One dictionary object is shared |
| [📜 D12](#d12) | How the README describes the check | One row of the checks table | A separate sub-section | A long row |

## <a id="d1"></a>📜 D1: Where tags and merged or closed work are read

**Chosen:** local data only: `git tag --list v*`, merged tickets on the development branch and the board cache · **Where:** [`src/hscaffold/module/board/release/definition/listing/listing.py:159-160`](../../../src/hscaffold/module/board/release/definition/listing/listing.py#L159-L160) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Local repository and board cache | No host call, so `spec check` works offline; [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md) says (Proposed) that the check adds no call to the host | A tag or a closed issue not yet fetched or synced is unknown |
| Git host adapter | The main flow of the same use case reads the last tag through it | It contradicts the other sentence of the use case and needs a credential |

**Trade-off:** freshness for offline, credential-free runs. A Git failure counts as no tag, with a warning ([`src/hscaffold/module/board/release/definition/listing/listing.py:116`](../../../src/hscaffold/module/board/release/definition/listing/listing.py#L116)), and a missing or malformed roadmap means no ID is known.

**Revisit when:** [T9.66](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29) reads the host release for a released row.

## <a id="d2"></a>📜 D2: How rows are validated

**Chosen:** a raw `ReleaseRow` for any cell text, one `ReleaseDefinitionCheck` that collects every refusal, then a validated `ReleaseDefinition` · **Where:** [`src/hscaffold/module/board/release/definition/check/check.py:246`](../../../src/hscaffold/module/board/release/definition/check/check.py#L246) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Raw row, check, definition | Every refused row is named at once, with cross-row rules (duplicate, order, shared step); `spec check` and `release --list` share one verdict | Two row models and rules that overlap the model's validators |
| Validate only in the models | One model | A model raises at its first problem and cannot see other rows |

**Trade-off:** some duplication for complete findings. `definitions()` refuses to build anything if one row is refused, which gives "the page defines no release until it is fixed".

**Revisit when:** another feature needs definitions from a page that is only partly valid.

## <a id="d3"></a>📜 D3: Where the page is judged

**Chosen:** a structural check named `releases`, added last to the check order · **Where:** [`src/hscaffold/module/spec/check/check.py:310`](../../../src/hscaffold/module/spec/check/check.py#L310) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A check of `spec check` | [🗃️ E-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md) and acceptance criterion 2 of [TICKET.md](TICKET.md) ask for it | It reads the roadmap and the local tags, and runs a coroutine with `asyncio.run` |
| Only in `release --list` | Keeps `spec check` to the specifications tree | It would not meet the acceptance criteria |

**Trade-off:** `spec check` now depends on the board modules. Without a releases page it reads neither Git nor the roadmap.

**Revisit when:** the check needs data that only the Git host has.

## <a id="d4"></a>📜 D4: How the check gets the page

**Chosen:** `ReleasePageFile` reads the file from disk · **Where:** [`src/hscaffold/module/spec/check/structure/release/release.py:121-126`](../../../src/hscaffold/module/spec/check/structure/release/release.py#L121-L126) · **Source:** read from the diff, raised as a follow-up by the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Read from disk | The same reader as `release --list`, and it works for a configured path outside the specifications folder | `spec change check` judges the page on disk, not a proposed edit of it |
| Read from the `SpecTree` | A proposed edit would be judged | A page outside the tree would still need the disk |

**Trade-off:** one reader now, at the cost of the proposal case. This is an open follow-up in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** that follow-up is taken up.

## <a id="d5"></a>📜 D5: The ID rule for roadmap pages

**Chosen:** the releases page and the pages directly in the phases folder need no ID; sub-folders of that folder are still refused · **Where:** [`src/hscaffold/module/spec/check/structure/reference/id.py:74-77`](../../../src/hscaffold/module/spec/check/structure/reference/id.py#L74-L77) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Exempt these pages | The page path is fixed by [🗃️ E-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md) and holds no ID, and acceptance criterion 1 needs `spec check` to print nothing | A special case in the ID rule, not yet passed by the other callers of `SpecIdCheck` |
| Give the page an ID in its name | No exemption | The specified default path would change |

**Trade-off:** a narrow exception to [📏 BR-F4-01](../../specs/02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md) for two kinds of page.

**Revisit when:** the other checks that call `SpecIdCheck()` are aligned.

## <a id="d6"></a>📜 D6: Where the list command lives

**Chosen:** `--list` of `hscaffold release`, handled by the flow before the agent refusal · **Where:** [`src/hscaffold/module/board/release/release.py:480-484`](../../../src/hscaffold/module/board/release/release.py#L480-L484) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `--list` option | The name [📝 UC-F6-10](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-10-define-the-releases-in-the-roadmap.md) proposes; an agent may list since nothing starts | A version, `--dry-run` or `--local` given with it is ignored; the board module is still required |
| A separate command | No ignored arguments | A name the specifications do not give |

**Trade-off:** silently ignored arguments for the specified command shape.

**Revisit when:** `release --list --json` or other listing options arrive.

## <a id="d7"></a>📜 D7: How the table is parsed

**Chosen:** the first table with exactly the four header cells; missing cells are empty and extra cells ignored; no such table is one finding · **Where:** [`src/hscaffold/module/board/release/definition/page/page.py:131`](../../../src/hscaffold/module/board/release/definition/page/page.py#L131) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Lenient rows | A short row is still named by the rule it breaks, such as an empty name | A fifth cell on a data row goes unnoticed |
| Refuse a wrong cell count | Catches stray cells | The specifications set no such refusal |

**Trade-off:** tolerance over strictness, since the specifications leave it open.

**Revisit when:** a stray cell hides a real mistake.

## <a id="d8"></a>📜 D8: A step with no ticket

**Chosen:** pending, with no ticket left · **Where:** [`src/hscaffold/module/board/release/definition/state/state.py:69`](../../../src/hscaffold/module/board/release/definition/state/state.py#L69) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Pending | Proposes no release for an epic that has no ticket yet | The line shows nothing left to do |
| Reached | "Every ticket merged" is trivially true | It would reach a release with no work done |

**Trade-off:** the conservative reading ([TKT-8](../../harness/rules/tkt-8.md)). A step whose remaining tickets were all closed without a merge is reached.

**Revisit when:** the specifications say what an empty step means.

## <a id="d9"></a>📜 D9: Where `all` and `none` are refused

**Chosen:** `ReleaseArtefactConfig` refuses them as artefact names · **Where:** [`src/hscaffold/model/core/config/release/artefact/config.py:89-95`](../../../src/hscaffold/model/core/config/release/artefact/config.py#L89-L95) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse in the configuration model | The words are reserved by [🗃️ E-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-05-release-definition.md), so the clash is stopped where the name is declared | A project using such a name has its configuration refused, even with no releases page |
| Refuse in the releases check | Only matters when a page exists | The name would stay ambiguous in the Artefacts column |

**Trade-off:** a stricter configuration for an unambiguous table.

**Revisit when:** the Artefacts column gets another way to write all or none.

## <a id="d10"></a>📜 D10: Console blocks of the manual

**Chosen:** copy the real command output, as the manual test reports it · **Where:** [`docs/manual/f04-specifications.md:33-76`](../../../docs/manual/f04-specifications.md#L33-L76) and [`docs/manual/f06-board-gitflow-and-release.md:182-199`](../../../docs/manual/f06-board-gitflow-and-release.md#L182-L199) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ Real output | Exact agreement with the command | Relies on the test's sandbox run to produce the text |
| Write the lines by hand from the template list | No run needed | The text can differ from what the command prints |

**Trade-off:** exactness over independence from the test run.

**Revisit when:** the manual's console blocks are generated by a command.

## <a id="d11"></a>📜 D11: The empty dependencies of the sample graph

**Chosen:** a typed local variable `deps` shared by every ticket before serialising · **Where:** [`tests/module/spec/check/release/helpers.py:57`](../../../tests/module/spec/check/release/helpers.py#L57) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared local variable | Shorter and easier to read | One dictionary is shared, harmless since it is only serialised |
| Annotate the graph with the full nested type | No shared object | A long annotation |

**Trade-off:** readability in a test helper.

**Revisit when:** a test changes the graph before serialising it.

## <a id="d12"></a>📜 D12: How the README describes the check

**Chosen:** one `releases` row in the checks table, and the exemption inside the `ids` row · **Where:** [`src/hscaffold/module/spec/README.md:504-514`](../../../src/hscaffold/module/spec/README.md#L504-L514) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Rows of the existing table | The six checks stay in one table | The row is long |
| A separate sub-section for the releases check | Room for detail | Splits the list of checks |

**Trade-off:** one long row for one list.

**Revisit when:** the check gains rules that no longer fit a row.

## 🧐 Assumptions behind the choices

None.
