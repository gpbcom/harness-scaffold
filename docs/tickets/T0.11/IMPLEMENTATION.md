# 🎫 T0.11: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The README has the source project's sections in order, shows the placeholder logo, names only real counts, commands and versions, and holds no em dash ([REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md), [D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md)).
- `uv run mkdocs build --strict` passes with no warning, and the navigation has an empty page per manual section ([REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md), [D18](../../specs/06-decisions/distribution/d18-mkdocs-material-site.md)).
- The roadmap row names only [`README.md`](../../../README.md), `assets/`, `docs/` and [`mkdocs.yml`](../../../mkdocs.yml) ([TICKET.md](TICKET.md)).
- The convention tests read every Python file, so the new tests follow the file shape rules ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the site relates to the folder READMEs | New `index.md` pages, READMEs excluded | Turn the READMEs into the site pages | Two files per folder |
| [📜 D2](#d2) | Which pages the skeleton has | Home, install, F1 to F11, technical home | One page for the whole manual | 14 near-empty files |
| [📜 D3](#d3) | How the site gets the logo | `theme.custom_dir: assets` | A copy in `docs/assets/` | A theme override directory |
| [📜 D4](#d4) | The Material version | `>=9.5,<9.7` | `>=9.5` with no bound | A bound to lift later |
| [📜 D5](#d5) | How the site checks links | `warn` levels with `--strict` | Leave the defaults | Strict failures on any new warning |
| [📜 D6](#d6) | How the site links outside documents | Absolute GitHub URLs on `develop` | Relative links | Links break if `develop` is renamed |
| [📜 D7](#d7) | The README's Security sentence | Future tense with "(coming in P4)" | Rewrite the paragraph | Present tense stays elsewhere |
| [📜 D8](#d8) | Where the site build is checked | Inside pytest | A CI job of its own | Slower pytest run |

## <a id="d1"></a>📜 D1: How the site relates to the folder READMEs

**Chosen:** new `index.md` pages and `exclude_docs` for every README · **Where:** [`mkdocs.yml:27-34`](../../../mkdocs.yml#L27-L34) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ `index.md` beside each README | The READMEs stay as GitHub shows them ([`docs/README.md`](../../../docs/README.md)), with no README/index conflict | Two files in each folder |
| Use the READMEs as pages | One file less per folder | Their relative links reach `specs/`, which the site leaves out, so `--strict` would fail |

**Trade-off:** a little duplication so that GitHub and the site read differently.

**Revisit when:** P9 writes the real content and one source for both becomes worth it.

## <a id="d2"></a>📜 D2: Which pages the skeleton has

**Chosen:** an install page and one chapter for each of F1 to F11 · **Where:** [`mkdocs.yml:35-52`](../../../mkdocs.yml#L35-L52) · **Source:** PLAN.md, from the ticket's assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ One page per capability | Matches the list REQ-T11-03 gives, and the criterion asks for a page per section | 14 files with no content yet |
| One manual page | Fewer files | No navigation to test, and P9 would add the pages anyway |

**Trade-off:** the owner may change the list, as the ticket says.

**Revisit when:** P9 settles the manual's chapters.

## <a id="d3"></a>📜 D3: How the site gets the logo

**Chosen:** `theme.custom_dir: assets` and `logo: logo-mark.svg` · **Where:** [`mkdocs.yml:6-8`](../../../mkdocs.yml#L6-L8) · **Source:** read from the diff, with PLAN.md naming both options

| Option | For | Against |
| --- | --- | --- |
| ✅ `custom_dir: assets` | One file, [`assets/logo-mark.svg`](../../../assets/logo-mark.svg), serves README and site | The whole `assets/` folder becomes a theme override directory |
| A copy in `docs/assets/` | No override directory | Two copies can drift when the owner provides the logo (D23) |

**Trade-off:** a test compares the built logo with the file ([`test_documentation_site.py:121-127`](../../../tests/layout/documentation/test_documentation_site.py#L121-L127)), so a drift would fail.

**Revisit when:** `assets/` holds files that must not be served.

## <a id="d4"></a>📜 D4: The Material version

**Chosen:** `mkdocs-material>=9.5,<9.7` · **Where:** [`pyproject.toml:27`](../../../pyproject.toml#L27) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Upper bound below 9.7 | PLAN.md allows a bound if a release logs a warning that breaks `--strict` | The bound must be lifted by hand |
| No bound | Follows releases | A release that warns would fail the build |

**Trade-off:** the reason for the bound is not recorded by any agent. The likely reason, not confirmed, is that 9.7 prints a banner that `--strict` turns into a failure. Open point: confirm it.

**Revisit when:** a Material release builds cleanly under `--strict`.

## <a id="d5"></a>📜 D5: How the site checks links

**Chosen:** `omitted_files`, `not_found` and `anchors` at `warn`, with `--strict` · **Where:** [`mkdocs.yml:20-26`](../../../mkdocs.yml#L20-L26) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit `warn` levels | A page left out of the navigation or a broken link fails the build, as criterion 4 asks | Any new warning fails it |
| Defaults | Shorter file | Some levels default to `info`, which `--strict` ignores |

**Trade-off:** strictness for a skeleton that must stay clean.

**Revisit when:** pages from the roadmap link documents the site does not build.

## <a id="d6"></a>📜 D6: How the site links outside documents

**Chosen:** absolute GitHub URLs on `develop`, as in [`docs/manual/f05-tickets.md:3`](../../../docs/manual/f05-tickets.md#L3) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Absolute URLs | The specifications are left out of the site, so they work on the published site | They name the branch and the repository |
| Relative links | Work on GitHub | Broken on the site, and `--strict` fails |

**Trade-off:** a link depends on the `develop` name.

**Revisit when:** the specifications join the site.

## <a id="d7"></a>📜 D7: The README's Security sentence

**Chosen:** "will be read" with "(coming in P4)" · **Where:** [`README.md:225-227`](../../../README.md#L225-L227) · **Source:** FIX-README.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline tag | Smallest change, as the review brief suggested, and `src/hscaffold/credentials/` is empty until T4.10 | The rest of the section stays in the present tense |
| Rewrite the paragraph in the present state | Fully accurate | A larger change |
| A footnote or a "Not yet built" list | One place for gaps | Another structure in a skeleton |

**Trade-off:** one sentence is marked, not the whole section.

**Revisit when:** P4 builds the credentials, and the tag goes.

## <a id="d8"></a>📜 D8: Where the site build is checked

**Chosen:** the tests run the build ([`conftest.py:15-37`](../../../tests/layout/documentation/conftest.py#L15-L37)) · **Source:** PLAN.md, from the ticket's assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ In pytest | The existing job of `ci.yml` builds it on three systems | The run takes longer |
| A CI job | Separate report | Out of the roadmap row's scope |

**Trade-off:** no dedicated job, which the ticket leaves out.

**Revisit when:** P9 publishes the site at each release.

## 🧐 Assumptions behind the choices

- The manual's sections are an install page and F1 to F11: supports [D2](#d2).
- The placeholder logo is D23's first design, already in `assets/`: supports [D3](#d3).
- No dedicated CI job is added: supports [D8](#d8).
