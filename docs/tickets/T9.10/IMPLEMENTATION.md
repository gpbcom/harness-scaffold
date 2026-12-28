# 🎫 T9.10: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The strict build succeeds with no warning, missing page or broken link, and a test tag, a release tag, a dry run and a
  pull request each behave as the acceptance criteria say ([TICKET.md](TICKET.md)).
- The site is MkDocs Material, published by the release pipeline
  ([D18](../../specs/06-decisions/distribution/d18-mkdocs-material-site.md),
  [REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)).
- A run that is not a release publishes nothing
  ([REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)).
- No credential in a file or a log
  ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- Scripts run by path use the standard library only, one class per file
  ([`AGENT.md`](../../../AGENT.md), and the existing [`packaging/release/plan.py`](../../../packaging/release/plan.py)).
- Tests use no `unittest.mock` and one `Test<Subject>` class per file ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a test tag publishes | Site alone, to a separate test repository | Publish to the project's Pages | A repository and token to set up |
| [📜 D2](#d2) | Where the site is built | One reusable workflow | A job in the CI workflow | One more workflow to wait for |
| [📜 D3](#d3) | When a release publishes the site | After PyPI and the GitHub release | After every channel | The site can be live before the tap |
| [📜 D4](#d4) | How the site shows its version | Footer from an environment variable | Versioned copies of the site | Older versions are not kept |
| [📜 D5](#d5) | How links are checked | Own checker after the strict build | The strict build alone | Code to maintain |
| [📜 D6](#d6) | Links to pages the site leaves out | GitHub develop URLs | Publish those pages | Readers leave the site and the version |
| [📜 D7](#d7) | Root-relative links | Strip the public path read from the sitemap | Parse the site address from the configuration | Depends on the sitemap |
| [📜 D8](#d8) | Mermaid rendering | Superfences custom fence | Leave fences as text | The configuration needs a Python tag |
| [📜 D9](#d9) | Fonts | No web font | Material's default fonts | System fonts |
| [📜 D10](#d10) | Release summary table | Unchanged, jobs added to its needs | A site row | No state line for the site |
| [📜 D11](#d11) | Test tag version check | One shared check | A second block | None of substance |
| [📜 D12](#d12) | Form of the site target | Unpack a class tuple | An enum | Depends on tuple order |
| [📜 D13](#d13) | YAML style of the release jobs | Block style | Flow mappings | More lines |
| [📜 D14](#d14) | Release header comment | Describe the site and test tag | One added clause | Two more lines |
| [📜 D15](#d15) | Home page diagram | Flowchart with a decision | Three boxes | A longer diagram |
| [📜 D16](#d16) | Home page entry points | Bulleted links | A table | Longer page |
| [📜 D17](#d17) | Workflows README | Extend the diagram, add section 16 | A separate diagram | The site flow is less prominent |
| [📜 D18](#d18) | Packaging README | Own site subsection | Fold into the release one | A second diagram |
| [📜 D19](#d19) | Packaging structure tree | `site/` beside `release/` | Nest or omit it | Tree connectors rewritten |
| [📜 D20](#d20) | Layout tests README | One bullet per test file | One paragraph | Longer text |
| [📜 D21](#d21) | Reading the MkDocs configuration in tests | A YAML loader that keeps the tags | MkDocs' own loader | Tag resolution not tested there |
| [📜 D22](#d22) | Which pages hold Mermaid | Scan the sources | A fixed list | The exclusion list is repeated |
| [📜 D23](#d23) | Build with a release version | Its own session fixture | Parametrise the existing one | One more build |
| [📜 D24](#d24) | Credential check | Pattern scan of the built site | Exclusions alone | Only known shapes are found |
| [📜 D25](#d25) | Import path of the checker in tests | A restored path prefix | A permanent insert | Modules stay imported |
| [📜 D26](#d26) | Child-process test guard | Assert the script exists | Check the exit code only | One extra assertion |
| [📜 D27](#d27) | Page order fixtures | Order-independent names | Fix one ordering | An edge order untested |
| [📜 D28](#d28) | Testing the test tag pattern | Through `test_tag()` | Assert the constants | The tuple is not asserted alone |
| [📜 D29](#d29) | Runs that publish nowhere | One parametrised test | One test each | Reason only in parameters |
| [📜 D30](#d30) | Error message assertion | Match the tag name | Match the sentence | Message must hold the tag |
| [📜 D31](#d31) | Workflow step assertions | Exact step per case | One list, or some keys | Any added key fails |
| [📜 D32](#d32) | Workflow parsing in tests | Safe load and host schema | CI test helpers | Small fixtures repeated |
| [📜 D33](#d33) | Testing the test-site job | Its own tests | Join the shared lists | Some repeated shape |
| [📜 D34](#d34) | Testing publish-site steps | One exact list | Fragments | Rewording fails |

## <a id="d1"></a>📜 D1: How a test tag publishes the site

**Chosen:** a tag `v<version>-site-test.<n>` builds and verifies every channel, publishes none, and pushes the site to a separate repository · **Where:** [`.github/workflows/release.yml:414-438`](../../../.github/workflows/release.yml#L414-L438) · **Source:** plan, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate test repository through [`packaging/release/push.sh`](../../../packaging/release/push.sh) | Never touches the public site; reuses the script of the other channels, which keeps the token out of URLs and output | The person creates a repository and a token; stale pages stay there |
| Deploy the test tag to the project's Pages | No second repository | Replaces the public site with a test build |

**Trade-off:** extra setting up in exchange for a public site that a test can never change.

**Revisit when:** the specifications name the test Pages target, which they do not today.

## <a id="d2"></a>📜 D2: Where the site is built and checked

**Chosen:** one reusable workflow with its own `pull_request` trigger · **Where:** [`.github/workflows/docs-site.yml:7-21`](../../../.github/workflows/docs-site.yml#L7-L21) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Reusable workflow called by the release and started by pull requests | One definition of the build and the check | `automerge` must wait for one more workflow |
| A call from [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml) | One place for pull request checks | [`tests/ci/workflows/test_ci_workflow.py`](../../../tests/ci/workflows/test_ci_workflow.py) requires `timeout-minutes` on every job, which a reusable-workflow call cannot have |

**Trade-off:** one more name in [`.github/workflows/automerge.yml:17`](../../../.github/workflows/automerge.yml#L17).

**Revisit when:** the CI test no longer requires a timeout on every job.

## <a id="d3"></a>📜 D3: When a release publishes the site

**Chosen:** after `publish-release`, not waiting for the tap, winget or Scoop · **Where:** [`.github/workflows/release.yml:391-394`](../../../.github/workflows/release.yml#L391-L394) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ After PyPI and the GitHub release | The documented version is installable from PyPI; a failed downstream channel does not hold the documentation | The site may describe a channel not yet updated |
| After every channel | The site appears only when all channels are done | One failed channel holds the site back |

**Trade-off:** the order of REQ-T10-07 is only Proposed, and this is the plan's reading of it.

**Revisit when:** the owner confirms another publication order.

## <a id="d4"></a>📜 D4: How the site shows its version

**Chosen:** the footer, through `copyright` read from `HSCAFFOLD_SITE_COPYRIGHT`; each deployment replaces the last · **Where:** [`mkdocs.yml:3`](../../../mkdocs.yml#L3) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Footer text set by the workflow | No new dependency; a local build says development version | Only the latest version is online |
| Keep a copy of the site for each version | Readers of an older release find their pages | REQ-T11-02 proposes that the latest replaces the one before |

**Trade-off:** no history of the documentation online.

**Revisit when:** the owner asks to keep older versions.

## <a id="d5"></a>📜 D5: How links of the built site are checked

**Chosen:** a standard-library checker run after the strict build · **Where:** [`packaging/site/link.py:18`](../../../packaging/site/link.py#L18) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Own checker | Checks the HTML that is published; no network; no dependency | Three files and their tests to maintain |
| The MkDocs strict build alone | No code | Covers links and anchors between Markdown pages, not the built site, which REQ-T11-02 asks to check |

**Trade-off:** external links are never fetched, so CI does not depend on the network.

**Revisit when:** external links must be checked, or the follow-up test over the real build shows a gap.

## <a id="d6"></a>📜 D6: Relative links to pages the site leaves out

**Chosen:** `https://github.com/gpbcom/harness-scaffold/blob/develop/...` URLs · **Where:** [`docs/technical/architecture.md:10`](../../../docs/technical/architecture.md#L10) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ GitHub URLs | The built site has no broken link; the technical link tests still check that each URL names an existing file | Readers land on develop, not the version being read; longer source lines |
| Publish `docs/specs` and the README pages | Readers stay on the site | The plan leaves specifications out until the owner decides |
| Make the checker ignore those links | No page to edit | The broken links would ship |
| Remove the links | Simple | Loses the references |

**Trade-off:** version accuracy of the references, for a site with no dead link.

**Revisit when:** the owner decides to publish the specifications.

## <a id="d7"></a>📜 D7: Links that start at the root of the host

**Chosen:** strip the site's public path, read from the shortest address of `sitemap.xml` · **Where:** [`packaging/site/link.py:57-75`](../../../packaging/site/link.py#L57-L75) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the sitemap | `404.html` of a site built with `site_url` passes; standard library only | Depends on the sitemap MkDocs writes; goes beyond the agreed interface and no test covers it |
| Resolve a leading slash against the site folder only | Simplest | `404.html` would report false broken links |
| Read `site_url` from [`mkdocs.yml`](../../../mkdocs.yml) | The source of the address | Needs a YAML parser beyond the standard library |

**Trade-off:** an implicit dependency on MkDocs output.

**Revisit when:** the follow-up unit test is written, or the address is passed to the checker.

## <a id="d8"></a>📜 D8: Rendering Mermaid diagrams

**Chosen:** Material's documented `pymdownx.superfences` custom fence · **Where:** [`mkdocs.yml:23-28`](../../../mkdocs.yml#L23-L28) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Superfences fence | Documented by Material; acceptance criterion 8 | Needs the `!!python/name:` tag, so the test cannot load the file as plain YAML |
| Leave the configuration as it was | Plain YAML | Diagrams show as text |

**Trade-off:** the test loader of [D21](#d21).

**Revisit when:** Material changes how it renders diagrams.

## <a id="d9"></a>📜 D9: Fonts

**Chosen:** `theme.font: false` · **Where:** [`mkdocs.yml:8`](../../../mkdocs.yml#L8) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ No web font | No request to Google; assets are only the logo, Material's files and system fonts | Appearance depends on the reader's fonts |
| Material's default fonts | Same look everywhere | Third-party requests, and a licence to record (NFR-LIC-07, Proposed) |

**Trade-off:** looks, for the most conservative reading of the licence budget.

**Revisit when:** the owner confirms NFR-LIC-07 with fonts recorded.

## <a id="d10"></a>📜 D10: The release summary table

**Chosen:** leave the table unchanged and add the three site jobs to the summary's `needs` · **Where:** [`.github/workflows/release.yml:449`](../../../.github/workflows/release.yml#L449) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Only the needs | A failed site job shows in the failed jobs list; [`packaging/release/summary.py`](../../../packaging/release/summary.py) untouched | No "published" line for the site, although the jobs output a state |
| Add a site row | Shows the site with the channels | The table is about install channels |

**Trade-off:** less visibility of a successful site publication.

**Revisit when:** the person wants the site's state in the summary.

## <a id="d11"></a>📜 D11: Checking the version of a test tag

**Chosen:** match either tag pattern and check once, with one error · **Where:** [`packaging/release/plan.py:140-143`](../../../packaging/release/plan.py#L140-L143) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ One shared check | No duplicated check or wording | Both kinds of tag must share a message |
| A second block with its own log and raise | Separate wording possible | Duplicated code |

**Trade-off:** none of substance.

**Revisit when:** the two refusals must say different things.

## <a id="d12"></a>📜 D12: Writing the three site targets

**Chosen:** unpack `SITE_TARGETS` and return through one `DEBUG` log · **Where:** [`packaging/release/plan.py:155-169`](../../../packaging/release/plan.py#L155-L169) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Class tuple | Values written once; the file stays one standard-library class | Depends on the tuple order, noted in `Attributes:` |
| Repeat the literals in the method | Explicit | Values written twice |
| A `StrEnum` | The rule of [`AGENT.md`](../../../AGENT.md) for a string that selects behaviour | A second file for a script run by path |

**Trade-off:** order coupling.

**Revisit when:** a fourth target appears or `packaging/` adopts enums for scripts.

## <a id="d13"></a>📜 D13: YAML style of the new release jobs

**Chosen:** block style for multi-key mappings, with the contract's keys and values · **Where:** [`.github/workflows/release.yml:391-438`](../../../.github/workflows/release.yml#L391-L438) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Block style | Same style as the rest of the file | More lines |
| Flow mappings copied from the brief | Compact | Unlike the file around it |

**Trade-off:** length for consistency.

**Revisit when:** the file changes style as a whole.

## <a id="d14"></a>📜 D14: The header comment of the release workflow

**Chosen:** say that every run builds the site, a release tag deploys it and a test tag publishes it alone · **Where:** [`.github/workflows/release.yml:1-6`](../../../.github/workflows/release.yml#L1-L6) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ A sentence of its own | The deploy order stays apart from the channel chain, which `publish-site` is not part of | Two more lines |
| Name the site and test tag in the channel order sentence | Shorter | Suggests the site is in the chain |

**Trade-off:** two lines.

**Revisit when:** the publication order changes.

## <a id="d15"></a>📜 D15: The diagram of the home page

**Chosen:** a flowchart that starts at a question and branches to three parts · **Where:** [`docs/index.md:9-17`](../../../docs/index.md#L9-L17) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Decision flowchart | Shows where the reader starts, as the contract asks | Slightly longer |
| Three boxes with no start node | Short | Does not show where to start |
| Sequence diagram of the reading order | Shows order | The parts are choices, not a sequence |

**Trade-off:** size for orientation.

**Revisit when:** the site gains a fourth part.

## <a id="d16"></a>📜 D16: The entry points of the home page

**Chosen:** one bullet with a relative link and one sentence each, the install page included · **Where:** [`docs/index.md:19-27`](../../../docs/index.md#L19-L27) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Bullets | Read well on a narrow screen; lines within 120 characters | Longer |
| A table | Compact | Harder to read in the Material theme |
| Links only in the diagram | Shortest | No description of each page |

**Trade-off:** length.

**Revisit when:** there are too many entry points for a list.

## <a id="d17"></a>📜 D17: The site in the workflows README

**Chosen:** add the site jobs to the existing diagram and a new section 16 · **Where:** [`.github/workflows/README.md:198-207`](../../../.github/workflows/README.md#L198-L207), [`.github/workflows/README.md:542-554`](../../../.github/workflows/README.md#L542-L554) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One diagram and a new section | Every workflow in one diagram; no renumbering | The site flow is less prominent |
| A separate diagram | Stands out | Splits the overview |
| Renumber to place it as section 8c | Grouped with packaging | Many headings change |

**Trade-off:** prominence.

**Revisit when:** the README's section numbers are reorganised.

## <a id="d18"></a>📜 D18: The site in the packaging README

**Chosen:** its own subsection with a separate flowchart · **Where:** [`packaging/README.md:331-345`](../../../packaging/README.md#L331-L345) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Own subsection | The checker and the site target are in one place; the release flowchart stays clear | A second diagram to keep |
| Fold into the release pipeline subsection | One diagram | A crowded diagram |
| Describe it only in the workflows README | No duplicate | [`packaging/site/link.py`](../../../packaging/site/link.py) would be undocumented here (TKT-29) |

**Trade-off:** one more diagram.

**Revisit when:** the two READMEs drift apart.

## <a id="d19"></a>📜 D19: The structure tree of the packaging README

**Chosen:** `site/` as a sibling of `release/` · **Where:** [`packaging/README.md:435-443`](../../../packaging/README.md#L435-L443) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Sibling | Matches the folders on disk | Tree connectors rewritten |
| Nest it in `release/` | Small change | Not where the files are |
| Leave it out | No change | An incomplete tree |

**Trade-off:** a larger diff.

**Revisit when:** the folders move.

## <a id="d20"></a>📜 D20: Describing the site tests

**Chosen:** one bullet per test file, the link-check tests only referenced · **Where:** [`tests/layout/README.md:134-147`](../../../tests/layout/README.md#L134-L147) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ A bullet per file | Matches the tree file by file | Longer |
| List only [`tests/layout/documentation/test_site.py`](../../../tests/layout/documentation/test_site.py) | Short | Leaves three files out |
| One paragraph for all | Compact | Harder to scan |

**Trade-off:** length.

**Revisit when:** the folder gains many more test files.

## <a id="d21"></a>📜 D21: Reading the MkDocs configuration in the tests

**Chosen:** a `yaml.SafeLoader` subclass made with `type()`, keeping `!ENV` as a marked mapping through an annotated method that asserts a sequence, and `!!python/name:` as the dotted name · **Where:** [`tests/layout/documentation/test_site.py:48-56`](../../../tests/layout/documentation/test_site.py#L48-L56) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Own loader | The variable name and default can be asserted; `SafeLoader` is not mutated; types checked with no suppression | Does not check that MkDocs resolves the tags (the strict build tests do) |
| `mkdocs.config.load_config` | Real resolution | Resolves `!ENV` away, so the name and default cannot be checked |
| A nested class statement | Plain Python | A second class in the file |
| A lambda with `type: ignore` or `cast` | Shorter | A suppression or an unchecked type |

**Trade-off:** a short helper; a `!ENV` that is not a list fails on the assert.

**Revisit when:** the configuration uses a tag the loader does not know.

## <a id="d22"></a>📜 D22: Which pages must hold a Mermaid diagram

**Chosen:** scan `docs/` sources, map each to its built path, and require the architecture page among them · **Where:** [`tests/layout/documentation/site/test_render.py:19-31`](../../../tests/layout/documentation/site/test_render.py#L19-L31) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Scan | New diagrams are covered without editing the test | The `exclude_docs` list is repeated in the test |
| Fixed list of pages | Explicit | Goes stale |
| Derive from the navigation | No repeated list | Misses pages outside the navigation |

**Trade-off:** duplication of the exclusion list.

**Revisit when:** `exclude_docs` in [`mkdocs.yml`](../../../mkdocs.yml) changes often.

## <a id="d23"></a>📜 D23: Building the site with a release version

**Chosen:** a separate session fixture, `versioned_site` · **Where:** [`tests/layout/documentation/site/conftest.py:14-38`](../../../tests/layout/documentation/site/conftest.py#L14-L38) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Own fixture | The parent [`tests/layout/documentation/conftest.py`](../../../tests/layout/documentation/conftest.py) stays as it is | One more MkDocs build per session |
| Parametrise `built_site` | One definition of the build | Changes the parent fixture for every user |

**Trade-off:** test time.

**Revisit when:** the test suite's time matters more than the isolation.

## <a id="d24"></a>📜 D24: Keeping credentials out of the published site

**Chosen:** the existing exclusions, and a pattern scan of the built pages and search index in the tests · **Where:** [`tests/layout/documentation/site/test_content.py:29-46`](../../../tests/layout/documentation/site/test_content.py#L29-L46) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Exclusions plus scan | Catches a token pasted into a published page (REQ-T08-03) | Only the listed shapes are found |
| Exclusions alone | No test to keep | A pasted token would publish unnoticed |

**Trade-off:** a partial safety net.

**Revisit when:** another token shape is used by an adapter.

## <a id="d25"></a>📜 D25: Loading the checker in its tests

**Chosen:** `monkeypatch.syspath_prepend` · **Where:** [`tests/packaging/site/test_link.py:19-27`](../../../tests/packaging/site/test_link.py#L19-L27) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Restored prefix | The path is restored after each test | The `parser` and `broken` modules stay in `sys.modules` |
| `sys.path.insert` never undone | Simple | Leaks to every later test |

**Trade-off:** modules remain imported.

**Revisit when:** another module named `parser` or `broken` clashes.

## <a id="d26"></a>📜 D26: Guarding the child-process tests

**Chosen:** assert that [`packaging/site/link.py`](../../../packaging/site/link.py) exists first · **Where:** [`tests/packaging/site/test_link.py:57-59`](../../../tests/packaging/site/test_link.py#L57-L59) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Assert the file | Python also exits 2 for a missing script, so the exit-2 test would otherwise pass before the code exists | One more assertion |
| Check the exit code only | Shorter | A false pass |

**Trade-off:** none of substance.

**Revisit when:** the script is no longer run by path.

## <a id="d27"></a>📜 D27: File names in the ordering fixtures

**Chosen:** names whose order is the same sorted as paths or as strings · **Where:** [`tests/packaging/site/test_link.py:78-91`](../../../tests/packaging/site/test_link.py#L78-L91) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Order-independent names | Does not fix what the interface leaves open | The edge ordering is untested |
| Include `a.html` beside `a/b.html` and fix one order | Fully pinned | Fixes a behaviour nobody asked for |

**Trade-off:** one untested ordering.

**Revisit when:** the order of the report matters to a caller.

## <a id="d28"></a>📜 D28: Testing the test tag pattern

**Chosen:** call `test_tag()` with accepted and refused ref names · **Where:** [`tests/packaging/release/test_plan.py:274`](../../../tests/packaging/release/test_plan.py#L274) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Through `test_tag()` | Tests behaviour | `SITE_TARGETS` is not asserted on its own |
| Assert `TEST_TAG` and `SITE_TARGETS` | Direct | Tests constants |

**Trade-off:** the tuple is checked only through `site_target()`.

**Revisit when:** another caller reads the constants.

## <a id="d29"></a>📜 D29: Testing the runs that publish the site nowhere

**Chosen:** one parametrised test · **Where:** [`tests/packaging/release/test_plan.py:256`](../../../tests/packaging/release/test_plan.py#L256) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ One parametrised test | Short, as [`AGENT.md`](../../../AGENT.md) asks for cases of one behaviour | The reason of each case shows only in its parameters |
| One test per reason | Self-describing names | Longer file |

**Trade-off:** less descriptive names.

**Revisit when:** a case fails and its reason is unclear.

## <a id="d30"></a>📜 D30: Asserting the refusal of a test tag of another version

**Chosen:** match the tag name in the `ValueError` · **Where:** [`tests/packaging/release/test_plan.py:280`](../../../tests/packaging/release/test_plan.py#L280) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Match the tag name | Satisfies ruff without pinning the wording | The message must hold the tag name |
| Match the whole sentence | Exact | Fails on a rewording |
| Bare `pytest.raises` with a `noqa` | Loosest | A suppression |

**Trade-off:** one requirement on the message.

**Revisit when:** the wording is part of a contract.

## <a id="d31"></a>📜 D31: Asserting the steps of the site workflow

**Chosen:** compare each of the six steps to an exact dictionary, and count them · **Where:** [`tests/packaging/site/workflow/test_docs_site.py:133-138`](../../../tests/packaging/site/workflow/test_docs_site.py#L133-L138) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ One case per step | A failure names the step at fault | Any added key fails, even a harmless one |
| One equality on the whole list | Short | Vague failure |
| Check selected keys | Tolerant | Misses changes |

**Trade-off:** brittleness for precision.

**Revisit when:** harmless changes to the workflow keep breaking the test.

## <a id="d32"></a>📜 D32: Parsing the site workflow in its tests

**Chosen:** `yaml.safe_load`, validated with the existing host schema · **Where:** [`tests/packaging/site/workflow/test_docs_site.py:58`](../../../tests/packaging/site/workflow/test_docs_site.py#L58) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ As the release workflow tests | Self-contained under `tests/packaging` and like its neighbours | A few small fixtures repeated |
| Helpers of [`tests/ci/workflows/helpers.py`](../../../tests/ci/workflows/helpers.py) | Shared code | Ties the package tests to the bootstrap harness tests, which are removed after P5 |

**Trade-off:** some repetition.

**Revisit when:** a shared workflow helper is added under the engine's tests.

## <a id="d33"></a>📜 D33: Testing the test-site job

**Chosen:** its own tests of condition, keys, values and steps · **Where:** [`tests/packaging/release/workflow/test_publish.py:329-361`](../../../tests/packaging/release/workflow/test_publish.py#L329-L361) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Own tests | The shared parametrised tests keep one rule each | A few repeated shapes |
| Add it to the publishing or push job lists and branch on the name | No repetition | Branches inside shared tests, for a job with another condition and artifact |

**Trade-off:** some repetition.

**Revisit when:** a second job like it appears.

## <a id="d34"></a>📜 D34: Asserting the publish-site steps

**Chosen:** one exact list, `DEPLOY_STEPS`, with step names also in the shared order test · **Where:** [`tests/packaging/release/workflow/test_publish.py:67`](../../../tests/packaging/release/workflow/test_publish.py#L67) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact list | Holds the pinned interface | Any rewording of the run line fails |
| Fragments of the state command, as the PyPI state step | Tolerant | Misses changes |

**Trade-off:** brittleness.

**Revisit when:** the pinned interface is relaxed.

## 🧐 Assumptions behind the choices

- A test tag publishes the site alone to a test repository, settling the gap between REQ-T11-02 and REQ-T10-07:
  supports [D1](#d1).
- Links from `docs/technical` to excluded pages are GitHub develop URLs, as the home page and manual already do:
  supports [D6](#d6).
- The workflows were not run on GitHub, and Pages, the test repository and its token are the person's to set: supports
  [D1](#d1) and [D2](#d2).
- The interface pins neither the refusal wording nor the dry-run reason of a test tag: supports [D11](#d11) and
  [D30](#d30).
- The test writers' readings of the pinned workflow and checker contracts are consistent with the plan: supports
  [D31](#d31) and [D5](#d5).
