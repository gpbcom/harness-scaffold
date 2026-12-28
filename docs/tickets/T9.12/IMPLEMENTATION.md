# 🎫 T9.12: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- No agent starts a release, tags, merges or publishes ([REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [BR-F6-03](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)).
- One tag starts the release pipeline, which refuses a tag that differs from the project version ([REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)).
- The head-to-head result is published with 1.0 and no page claims what it does not show ([REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md), [D46](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)).
- The site is built with no warning and published at each release ([REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)).
- A question the specifications do not answer gets the most conservative option (TKT-8), and READMEs follow their folders' changes (TKT-29).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Who makes the release | The person; the ticket only prepares the repository | Agents write the changelog and release documents | Criteria 2 to 6 cannot be checked in this ticket |
| [📜 D2](#d2) | Which publishing path 1.0 takes | The existing release branch, automerge and `v*` tag pipeline, with no `harness.yaml` added | Add a root `harness.yaml` or a new publishing path | How the F6 flow runs for this repository stays unsettled |
| [📜 D3](#d3) | Setting the version in this ticket | `1.0.0` in the project file and the lock, tagged later as `v1.0.0` | Keep `0.1.0.dev0` until the release | The repository claims 1.0.0 before anything is published |
| [📜 D4](#d4) | How the head-to-head is published | Drop the folder exclusion and add a last navigation section, Head-to-head, holding the result | Keep the folder out of the site | Any page later added to that folder is published too |
| [📜 D5](#d5) | Where the site shows 1.0 | A pinned sentence on the home page, in its own paragraph, before the head-to-head paragraph | One merged paragraph, or the version in the title | The sentence must be changed at each release |
| [📜 D6](#d6) | Which extra pages the claim check reads | A `ROOT_PAGES` constant added to the candidates, filtered by `_checked` | A search for changelogs across the whole tree | A nested changelog is not read |
| [📜 D7](#d7) | Whether to guard the release against a stand-in result | No guard; the maintainer's full run is left to the person | Fail on a final version while the result is in stand-in mode | Criterion 1 relies on the person's memory |
| [📜 D8](#d8) | What the version test pins | A final `x.y.z` of at least 1.0, with no literal | Assert the literal `1.0.0` | The test does not notice a wrong later version |
| [📜 D9](#d9) | How the release-tag test reads the version | Through `ReleasePlan.project_version`, compared with a separate `tomllib` read | Pass the `tomllib` value to the constructor | Two readers in one test |
| [📜 D10](#d10) | How the exclusion is tested | Match each `exclude_docs` line with `GitIgnoreSpec` against the result page | Search for the string, or compare the exact list | An undeclared dependency |
| [📜 D11](#d11) | Where the unsigned binaries are named | The person adds the sentence to the release notes; the template is unchanged | Change the engine's release-notes template | It can be forgotten |
| [📜 D12](#d12) | Shape of the head-to-head README | The sections of the `readme` skill, the method kept as sub-sections | Only add the sentence about publication | A longer page |
| [📜 D13](#d13) | Where the old Files section goes | A Structure tree and a Usage list | Keep Files as its own heading | The two files are listed twice |
| [📜 D14](#d14) | How the root README mentions the published result | A sentence under the documentation paragraph | A new bullet in the Documentation list | The paragraph grows |
| [📜 D15](#d15) | How the benchmark README names the extra page | By the root changelog and `ClaimCheck.ROOT_PAGES` | List the pages by hand, or say nothing | A rename of the constant needs a README edit |
| [📜 D16](#d16) | How the layout README describes the site tests | Bullets beside the existing site list | Rewrite the section, or add a head-to-head sub-section | The section grows longer |
| [📜 D17](#d17) | Where the version test is documented | A paragraph under the packaging section, and the table row | A separate section for release tests, or no change | No line per release file |

## <a id="d1"></a>📜 D1: Who makes the release

**Chosen:** The person; the ticket only prepares the repository · **Where:** [`pyproject.toml:3`](../../../pyproject.toml#L3) · **Source:** plan and TICKET.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave the release to the person | REQ-T08-04 and BR-F6-03 reserve it; the release flow refuses an agent | The ticket ends with the release not made |
| Agents write the changelog and release documents by hand | The documents would be in the repository at merge | Hand-written documents would stand in for the test reports that BR-F6-03 requires |

**Trade-off:** Acceptance that depends on a published release is checked later, by the person.

**Revisit when:** The specifications let an agent start a release, which REQ-T08-04 refuses today.

## <a id="d2"></a>📜 D2: Which publishing path 1.0 takes

**Chosen:** The existing release branch, automerge and `v*` tag pipeline, with no `harness.yaml` added · **Where:** [`.github/workflows/release.yml:9-11`](../../../.github/workflows/release.yml#L9-L11) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Use the existing pipeline | It exists and was built by T9.01 to T9.07; it adds no new way to publish | This repository has no `harness.yaml`, so `hscaffold release` cannot read a configuration here |
| Add a configuration or a new publishing path | The engine would release itself with its own flow | No specification settles it (TKT-8) |

**Trade-off:** The most conservative option, at the price of an open point.

**Revisit when:** The owner settles how the F6 flow releases Harness-Scaffold itself. Open point.

## <a id="d3"></a>📜 D3: Setting the version in this ticket

**Chosen:** `1.0.0` in the project file and the lock, tagged later as `v1.0.0` · **Where:** [`pyproject.toml:3`](../../../pyproject.toml#L3) · **Source:** TICKET.md assumption, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Set `1.0.0` now | The pipeline refuses a tag that differs from the project version ([`packaging/release/plan.py:141-143`](../../../packaging/release/plan.py#L141-L143)); no dependency pin was upgraded | The roadmap row names only the changelog and the release folder; the README shows a version no channel serves yet |
| Keep the development version | Matches the roadmap row literally | A `v1.0.0` tag would be refused |

**Trade-off:** An early version number for a release that can start at once.

**Revisit when:** The release flow itself sets the version.

## <a id="d4"></a>📜 D4: How the head-to-head is published

**Chosen:** Drop the folder exclusion and add a last navigation section, Head-to-head, holding the result · **Where:** [`mkdocs.yml:81-82`](../../../mkdocs.yml#L81-L82) · **Source:** plan, K04, review

| Option | For | Against |
| --- | --- | --- |
| ✅ Publish the folder's result in a new section | REQ-T11-06 publishes the result with 1.0; the method README stays out through the existing patterns and a test checks it | The specifications give no section name; removing `/head-to-head/` publishes later files of the folder |
| Keep the folder excluded | No change to the site | The result would not be published with the site |

**Trade-off:** A wider exclusion rule was given up; today the folder holds only the README and the result.

**Revisit when:** A third file is added to the folder.

## <a id="d5"></a>📜 D5: Where the site shows 1.0

**Chosen:** A pinned sentence on the home page, in its own paragraph, before the head-to-head paragraph · **Where:** [`docs/index.md:7`](../../../docs/index.md#L7) · **Source:** plan assumption, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate pinned sentence | Easy to test against the project version ([`tests/layout/documentation/test_site.py:191`](../../../tests/layout/documentation/test_site.py#L191)); the title stays | Written by hand, so a version bump fails the test until it is edited |
| Merge both sentences | Shorter | The pinned sentence is less exact to test |
| Put the version in the title | More visible | The brief keeps the title |

**Trade-off:** A manual edit per release, caught by a test.

**Revisit when:** The site is given a version injected at build time.

## <a id="d6"></a>📜 D6: Which extra pages the claim check reads

**Chosen:** A `ROOT_PAGES` constant added to the candidates, filtered by `_checked` · **Where:** [`tests/e2e/benchmark/claim/claim.py:90-92`](../../../tests/e2e/benchmark/claim/claim.py#L90-L92) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Named root pages | No extra branch; same rules and de-duplication as the other pages | The existence test is implicit in `_checked` |
| A separate existence filter before adding them | The intent is explicit | Repeats what `_checked` already does |
| `rglob` for changelogs | Would read nested ones | The brief does not ask for it |

**Trade-off:** Only the root changelog is covered.

**Revisit when:** A release writes a changelog elsewhere.

## <a id="d7"></a>📜 D7: Whether to guard the release against a stand-in result

**Chosen:** No guard; the maintainer's full run is left to the person · **Where:** [`docs/head-to-head/result.md:5`](../../../docs/head-to-head/result.md#L5) · **Source:** plan assumption, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ No guard | The plan leaves criterion 1 to the paid run, which only the person makes | A 1.0 can be tagged while [`docs/head-to-head/result.md`](../../../docs/head-to-head/result.md) is pending |
| Add the check | Criterion 1 would be enforced | Not in the plan; recorded as a follow-up |

**Trade-off:** Enforcement was given up for a smaller ticket.

**Revisit when:** Before tagging `v1.0.0`, or in a later ticket.

## <a id="d8"></a>📜 D8: What the version test pins

**Chosen:** A final `x.y.z` of at least 1.0, with no literal · **Where:** [`tests/packaging/release/test_version.py:28-31`](../../../tests/packaging/release/test_version.py#L28-L31) · **Source:** plan assumption, K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Shape and lower bound | Still holds after the next release | Would accept `9.9.9` |
| Literal `1.0.0` | Exact | Would need an edit at every release |

**Trade-off:** Precision for durability.

**Revisit when:** Never for the literal; a release check against the tag already exists in the pipeline.

## <a id="d9"></a>📜 D9: How the release-tag test reads the version

**Chosen:** Through `ReleasePlan.project_version`, compared with a separate `tomllib` read · **Where:** [`tests/packaging/release/test_version.py:36-39`](../../../tests/packaging/release/test_version.py#L36-L39) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ The pipeline's own reader | Exercises the code the release runs, while the expected value is read independently | The test loads [`packaging/release/plan.py`](../../../packaging/release/plan.py) by path |
| Pass the `tomllib` value | Simpler | The pipeline's reader would not be exercised |

**Trade-off:** A few more lines for a truer test.

**Revisit when:** The plan script changes its reader.

## <a id="d10"></a>📜 D10: How the exclusion is tested

**Chosen:** Match each `exclude_docs` line with `GitIgnoreSpec` against the result page · **Where:** [`tests/layout/documentation/test_site.py:176-184`](../../../tests/layout/documentation/test_site.py#L176-L184) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Match each pattern | Catches glob patterns that would exclude the page and lets the README patterns through | `pathspec` is not declared by the project |
| No line contains `head-to-head` | No import | Misses a glob that excludes the page |
| Exact expected list | Strict | Breaks on any unrelated exclusion |

**Trade-off:** A transitive import, listed as a follow-up.

**Revisit when:** `pathspec` leaves the lock, or the follow-up is done.

## <a id="d11"></a>📜 D11: Where the unsigned binaries are named

**Chosen:** The person adds the sentence to the release notes; the template is unchanged · **Where:** [`docs/manual/install.md`](../../../docs/manual/install.md) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Person's note | Q4 is open, and the generic template serves every project; [`docs/manual/install.md`](../../../docs/manual/install.md) and [`.github/workflows/README.md`](../../../.github/workflows/README.md) already say the binaries are unsigned | No check enforces it |
| Edit the template | Automatic | Changes the engine for one project |

**Trade-off:** A manual step for a generic template.

**Revisit when:** Q4 is answered.

## <a id="d12"></a>📜 D12: Shape of the head-to-head README

**Chosen:** The sections of the `readme` skill, the method kept as sub-sections · **Where:** [`docs/head-to-head/README.md:42-59`](../../../docs/head-to-head/README.md#L42-L59) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Reshape | `readmes.py check` passes, as `done_when` requires; no method text lost | Goes beyond the brief |
| Add the sentence only | Small diff | Leaves the shape gaps |
| Rewrite the method shorter | Shorter page | Risks losing method content |

**Trade-off:** A larger diff for a passing check.

**Revisit when:** The `readme` skill changes its shape.

## <a id="d13"></a>📜 D13: Where the old Files section goes

**Chosen:** A Structure tree and a Usage list · **Where:** [`docs/head-to-head/README.md:188-201`](../../../docs/head-to-head/README.md#L188-L201) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Structure and Usage | The shape the check expects, with the same links | Some repetition |
| Keep the Files heading | Unchanged | Outside the shape |

**Trade-off:** Repetition for conformity.

**Revisit when:** The shape allows a Files section.

## <a id="d14"></a>📜 D14: How the root README mentions the published result

**Chosen:** A sentence under the documentation paragraph · **Where:** [`README.md:248-250`](../../../README.md#L248-L250) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Sentence under the paragraph | Keeps the flow and the REQ-T11-02 link | Easy to miss |
| New bullet | Easier to scan | Changes the list |

**Trade-off:** Visibility for flow.

**Revisit when:** The section is reorganised.

## <a id="d15"></a>📜 D15: How the benchmark README names the extra page

**Chosen:** By the root changelog and `ClaimCheck.ROOT_PAGES` · **Where:** [`tests/e2e/benchmark/README.md:74-75`](../../../tests/e2e/benchmark/README.md#L74-L75) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the constant | Tied to the code's single source | Couples prose to a name |
| List by hand | No coupling to the name | Can drift from the code |
| Say nothing | No edit | The README would be incomplete (TKT-29) |

**Trade-off:** A small coupling.

**Revisit when:** The constant is renamed.

## <a id="d16"></a>📜 D16: How the layout README describes the site tests

**Chosen:** Bullets beside the existing site list · **Where:** [`tests/layout/README.md:231-239`](../../../tests/layout/README.md#L231-L239) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Edit bullets | Small diff, matching the list style | Longer list |
| Rewrite the section | Tidier | Larger diff |
| New sub-section | Easy to find | Splits one test class's description |

**Trade-off:** Length for a small diff.

**Revisit when:** The section is next reorganised.

## <a id="d17"></a>📜 D17: Where the version test is documented

**Chosen:** A paragraph under the packaging section, and the table row · **Where:** [`tests/README.md:281-285`](../../../tests/README.md#L281-L285) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Paragraph under packaging | Keeps the folder list short | Other files are only summarised |
| Separate section | More room | Splits the packaging folder |
| Leave unchanged | No edit | The README would not describe the new test (TKT-29) |

**Trade-off:** Less detail per file.

**Revisit when:** The release tests grow.

## 🧐 Assumptions behind the choices

- The release, its channels and the head-to-head full run are the person's (REQ-T08-04): supports [D1](#d1) and [D7](#d7).
- The existing tag pipeline is the path for 1.0, and how the F6 flow runs here is not settled: supports [D2](#d2).
- The tag is `v1.0.0` (E-F6-03, [`.github/workflows/release.yml`](../../../.github/workflows/release.yml)): supports [D3](#d3).
- "Published with the release" means the result enters the built site, and the section name is not given by the specifications: supports [D4](#d4).
- "The site shows 1.0" means the home page names it: supports [D5](#d5).
- The root changelog is a page of the release, and none exists yet: supports [D6](#d6).
- [`docs/head-to-head/result.md`](../../../docs/head-to-head/result.md) is published as the stand-in result until the full run: supports [D4](#d4) and [D7](#d7).
- The lock test compares two files with no literal version: supports [D8](#d8).
- Q4 (signing) is open: supports [D11](#d11).
- Reshaping the head-to-head README was needed for the README check: supports [D12](#d12) and [D13](#d13).
