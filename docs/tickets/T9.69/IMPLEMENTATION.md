# 🎫 T9.69: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The header, the Documentation section, the GIF, the marks and the link check after publication are fixed by criteria 1 to 8 ([TICKET.md](TICKET.md)).
- The release renders the video from the release commit, attaches it and puts it in the site before the build, and the benchmark gate stops the release before publishing (criteria 10 and 11, [TICKET.md](TICKET.md)).
- A dry run builds everything and publishes nothing, and a failure stops the pipeline before anything is published ([REQ-T10-07](../../specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)).
- A run again skips what is published ([`.github/workflows/release.yml:1-9`](../../../.github/workflows/release.yml#L1-L9), TKT-23).
- Until the release, links to the site are marked as coming with it ([D65](../../specs/06-decisions/distribution/d65-the-first-published-release-is-1-0-0-with-every-p9-epic.md)).
- The site meets WCAG 2.2 level AA, with a text alternative for every image ([accessibility](../../specs/05-non-functional/accessibility.md#measure)).
- The ticket's areas name `tests/ci/release/` and not `packaging/`, and no other open ticket's file may change ([PLAN.md](PLAN.md), TKT-16).
- No module-level constant, one class per file, annotated signatures ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the release checks live | Check classes and gate tests in `tests/ci/release/` | Scripts in `packaging/release/` | Release logic sits under the tests |
| [📜 D2](#d2) | What the benchmark gate blocks | `publish-pypi` and `test-site` | Block the site build too | The site is built even when the release will stop |
| [📜 D3](#d3) | How the video is rendered | Call `demo.yml` unchanged | Render inside the release workflow | One more artifact hand-over between jobs |
| [📜 D4](#d4) | How the video enters the site | A `video` input of the site workflow | A separate path for the release build | The site workflow gains two conditional steps |
| [📜 D5](#d5) | Where the MP4 and GIF are attached | The existing Release step, only when missing | A job of their own | The Release script grows |
| [📜 D6](#d6) | When the published links are checked | Only when the run publishes | Also on a dry run | A broken link is found after publication |
| [📜 D7](#d7) | What counts as an answering address | GET, 200 to 399, three tries | Other status or retry rules | Vendor refusals could stop a release |
| [📜 D8](#d8) | Which errors are a failed try | `OSError`, `HTTPException`, `ValueError`; every `HTTPError` | Accept unfollowed 3xx; a broad `except` | An unusual 3xx is reported as silent |
| [📜 D9](#d9) | How many addresses at once | One after the other, deduplicated | A thread pool | Slow with many silent sources |
| [📜 D10](#d10) | The release date of the 90-day rule | Today's UTC date, `datetime.UTC` | A date from the workflow | A late re-run can fail on age |
| [📜 D11](#d11) | How the benchmark check is built | One helper per rule, the existing schema | One inline method | A few more lines |
| [📜 D12](#d12) | An unreadable data file | A `schema:` problem, logged at `WARNING` | Log at `ERROR` with the message | The log holds only the error type |
| [📜 D13](#d13) | Reading the README for links | A small fence-aware scan | Reuse `ReadmeCheck` | Patterns are duplicated |
| [📜 D14](#d14) | Loggers of the three classes | Each makes its own | A logger constructor argument | A test cannot inject one |
| [📜 D15](#d15) | Where the header links point | Markdown in the repository | The site pages | The header does not reach the site but by the GIF |
| [📜 D16](#d16) | Layout of the header | Links on one line, GIF below | One line for both | A few more blank lines |
| [📜 D17](#d17) | How unpublished links are marked | The phrase in each paragraph or item, `title` for the GIF | One note for the section | Repetitive wording |
| [📜 D18](#d18) | The home page's demo entry | Last item, "Demo page" | Earlier, "Watch the demo" | None of weight |
| [📜 D19](#d19) | Workflow header comments | Rewrite the paragraph in run order | Append sentences | A larger comment diff |
| [📜 D20](#d20) | Testing the Release step | Run it with stand-in `gh` and `uv` | Match its lines as text | Needs bash and maintained stand-ins |
| [📜 D21](#d21) | Testing the new jobs | Pinned dictionaries, named tests, a walk of `needs` | Pin every `needs` list | Overlapping assertions |
| [📜 D22](#d22) | Updating the upload parts test | Three more substrings | One block assertion | Order is not checked there |
| [📜 D23](#d23) | Cutting the README in its tests | Private methods in each test class | A shared `helpers.py` | Repeated fence tracking |
| [📜 D24](#d24) | What the mark tests require | At least one published block, then the mark | Only no unmarked block | The header test depends on the GIF |
| [📜 D25](#d25) | Splitting the README in blocks | Blank lines and list item starts | A Markdown parser | Only simple Markdown is understood |
| [📜 D26](#d26) | Reading the home page's list item | Group continuations, drop link targets | Search one line or the whole text | Only `- ` lists, one regular expression |
| [📜 D27](#d27) | A port nobody listens on | A bound socket that never listens | Free a port and probe it | Relies on the system refusing it |
| [📜 D28](#d28) | The stand-in server of the probe | A `Counter` per path, nested handler | A list of requests | Request order is not recorded |
| [📜 D29](#d29) | Asserting a refused value | `ValueError` only, one `noqa` | `match=` or a narrower type | The named bound is not checked |
| [📜 D30](#d30) | Varying the page in tests | Replace two lines, one fixed release day | Dump the YAML; vary the release date | Relies on one-line keys |
| [📜 D31](#d31) | Names in the stand-in probes | `unanswered` and `silent_urls` | `silent` | The two stand-ins differ in name |
| [📜 D32](#d32) | Tests of the link check | Literal addresses, one fenced-heading test | Read the class constants | Addresses are repeated |
| [📜 D33](#d33) | The repository root in gate tests | A `ClassVar` | A module constant | None of weight |

## <a id="d1"></a>📜 D1: Where the release checks live

**Chosen:** check classes in `tests/ci/release/`, run by two gate tests with `uv run --locked pytest` · **Where:** [`tests/ci/release/gate/test_benchmark.py:17-31`](../../../tests/ci/release/gate/test_benchmark.py#L17-L31) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Classes and gate tests under `tests/ci/release/` | Inside the ticket's areas; the pattern [`.github/workflows/demo.yml`](../../../.github/workflows/demo.yml) already uses for its render check; can import the benchmark schema of the tests | Release logic lives under the tests; the gates show as skipped in every other run |
| Scripts in `packaging/release/` | Beside the other release scripts such as [`packaging/release/assets.py`](../../../packaging/release/assets.py) | Outside the areas, and a file there asks for the packaging README, which another open ticket holds |

**Trade-off:** the place is less obvious than the packaging folder, in exchange for no clash with another ticket.

**Revisit when:** the packaging folder is free and the checks grow beyond the release gates.

## <a id="d2"></a>📜 D2: What the benchmark gate blocks

**Chosen:** `publish-pypi` and `test-site` need `benchmark`; the site build does not · **Where:** [`.github/workflows/release.yml:249`](../../../.github/workflows/release.yml#L249) and [`.github/workflows/release.yml:457`](../../../.github/workflows/release.yml#L457) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Block the first publishing job and the test site | Every other channel already waits for PyPI, so nothing is published past a failed check | The site is built for a release that may stop |
| Block the site build too | Less wasted work | The build publishes nothing, so it adds no safety |

**Trade-off:** some runner time for a shorter list of dependencies.

**Revisit when:** a publishing job no longer comes after `publish-pypi`.

## <a id="d3"></a>📜 D3: How the video is rendered

**Chosen:** a `demo` job calls the existing workflow through `workflow_call` · **Where:** [`.github/workflows/release.yml:79-84`](../../../.github/workflows/release.yml#L79-L84) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Call [`.github/workflows/demo.yml`](../../../.github/workflows/demo.yml) unchanged | One definition of the render; on a tag it checks out the release commit | The MP4 and GIF travel as the artifact `screencast` |
| Render inside the release workflow | No call | Writes the render of T9.68 a second time |

**Trade-off:** the hand-over between jobs is not proven by a real run yet.

**Revisit when:** the first dry run shows the artifact is not found.

## <a id="d4"></a>📜 D4: How the video enters the site

**Chosen:** a boolean input `video`, false by default, with a download and a copy step · **Where:** [`.github/workflows/docs-site.yml:46-56`](../../../.github/workflows/docs-site.yml#L46-L56) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ An input of the site workflow | It stays the one definition of how the site is built; pull request builds do not change | Two conditional steps |
| Copy the video in a build of the release workflow's own | The site workflow stays as it was | Two definitions of the site build |

**Trade-off:** a little branching in the site workflow.

**Revisit when:** pull request builds need the video too.

## <a id="d5"></a>📜 D5: Where the MP4 and GIF are attached

**Chosen:** a loop in the existing Release step, uploading only the cuts `attached.txt` lacks · **Where:** [`.github/workflows/release.yml:342-347`](../../../.github/workflows/release.yml#L342-L347) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The existing Release step | A run again skips what is published, and only that job writes contents | The script grows |
| A job of its own | A smaller script | A second job with `contents: write` |

**Trade-off:** the script is longer, and [`tests/ci/release/workflow/test_video.py:101-126`](../../../tests/ci/release/workflow/test_video.py#L101-L126) runs it to guard it.

**Revisit when:** the release gets more assets of other origins.

## <a id="d6"></a>📜 D6: When the published links are checked

**Chosen:** after `publish-release` and `publish-site`, only when the plan publishes · **Where:** [`.github/workflows/release.yml:482-485`](../../../.github/workflows/release.yml#L482-L485) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Only on a publishing run | Nothing is published on a dry run or a test tag, so there is nothing to probe | A broken link is found when it is already public |
| Also on a dry run | Earlier warning | The site and release addresses do not answer before 1.0.0 |

**Trade-off:** late detection, which criterion 8 asks for.

**Revisit when:** a published staging copy exists.

## <a id="d7"></a>📜 D7: What counts as an answering address

**Chosen:** an HTTP GET with redirects followed, status 200 to 399, three tries, 2 s between, 10 s timeout · **Where:** [`tests/ci/release/probe/probe.py:26-63`](../../../tests/ci/release/probe/probe.py#L26-L63) · **Source:** plan and K09

| Option | For | Against |
| --- | --- | --- |
| ✅ These values | The specification fixes three tries; the rest is the most conservative reading (TKT-8) | A 403 or 429 from a vendor stops the release |
| Count a 403 or 429 as an answer | Fewer false stops | The specification does not say so; left as an open point |

**Trade-off:** a strict gate that may stop a release for a site that refuses the runner.

**Revisit when:** the first dry run shows refusals; the specification should then settle 403 and 429.

## <a id="d8"></a>📜 D8: Which errors are a failed try

**Chosen:** every `HTTPError` (closed) and `OSError`, `HTTPException`, `ValueError` · **Where:** [`tests/ci/release/probe/probe.py:86-92`](../../../tests/ci/release/probe/probe.py#L86-L92) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ These types | A redirect loop cannot pass; bad addresses do not crash the check; other errors still surface | An unusual unfollowed 3xx reads as silent |
| Count an `HTTPError` from 200 to 399 as an answer | Follows the status range literally | A redirect loop would pass the gate |
| Catch only `URLError` and `socket.timeout` | Narrower | A malformed response would crash the check |
| Catch `Exception` | Never crashes | Hides programming errors; [AGENT.md](../../../AGENT.md) allows it only where any failure must be reported |

**Trade-off:** strictness over leniency.

**Revisit when:** a real source answers with a 3xx that the library does not follow.

## <a id="d9"></a>📜 D9: How many addresses at once

**Chosen:** distinct addresses with `dict.fromkeys`, probed one after the other · **Where:** [`tests/ci/release/probe/probe.py:127`](../../../tests/ci/release/probe/probe.py#L127) · **Source:** K09, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ One after the other | Simple, keeps first-seen order, no thread | About 437 distinct sources in a 10-minute job; many silent ones could exceed it |
| A thread pool | Much faster | [AGENT.md](../../../AGENT.md) sets lifecycle rules for threads in the engine; more code |

**Trade-off:** speed for simplicity. No timing was measured.

**Revisit when:** the first dry run comes near the timeout.

## <a id="d10"></a>📜 D10: The release date of the 90-day rule

**Chosen:** the UTC day the pipeline runs, through `datetime.UTC`; `HSCAFFOLD_RELEASE_DATE` only for a run by hand · **Where:** [`tests/ci/release/gate/test_benchmark.py:25-27`](../../../tests/ci/release/gate/test_benchmark.py#L25-L27) · **Source:** plan and K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Today's UTC date | No input to forget | A re-run long after the tag counts the later day |
| A date passed by the workflow | Stable across re-runs | The workflow has no release date to pass |

`datetime.timezone.utc`, as the planned interface wrote it, is the same object, and ruff rule UP017 asks for the alias.

**Trade-off:** a re-run can fail on age.

**Revisit when:** a release date is fixed in the plan job.

## <a id="d11"></a>📜 D11: How the benchmark check is built

**Chosen:** one private helper per rule, and the schema of the pull request check to read the file · **Where:** [`tests/ci/release/benchmark/check.py:50-118`](../../../tests/ci/release/benchmark/check.py#L50-L118) · **Source:** K10, and read from the diff for the schema

| Option | For | Against |
| --- | --- | --- |
| ✅ A helper per rule, reusing [`tests/layout/documentation/benchmark/schema/schema.py`](../../../tests/layout/documentation/benchmark/schema/schema.py) | Each rule reads and logs on its own; one reader of the data | A few more lines and docstrings; the CI test code imports layout test code |
| One inline `problems()` method | Shorter | Mixes three rules |

**Trade-off:** more lines for readability.

**Revisit when:** the schema moves out of the layout tests.

## <a id="d12"></a>📜 D12: An unreadable data file

**Chosen:** log the error type at `WARNING` and return a `schema:` problem · **Where:** [`tests/ci/release/benchmark/check.py:108-112`](../../../tests/ci/release/benchmark/check.py#L108-L112) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ A handled result | Nothing is raised, and the full message is in the problem the gate prints | The log line alone is short |
| Log at `ERROR` with the full message | More detail in the log | `ERROR` is for a failure just before a raise ([AGENT.md](../../../AGENT.md)) |

**Trade-off:** detail sits in the assertion message.

**Revisit when:** the check is used where its return value is not printed.

## <a id="d13"></a>📜 D13: Reading the README for links

**Chosen:** `PublishedLinks` cuts the header and the first Documentation section with its own scan · **Where:** [`tests/ci/release/link/check.py:47-96`](../../../tests/ci/release/link/check.py#L47-L96) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Its own scan | No call to a private method of another class | Fence and link patterns are duplicated |
| Reuse [`tests/layout/documentation/readme/check/check.py`](../../../tests/layout/documentation/readme/check/check.py) | One scan | It exposes only section names, Mermaid blocks and gaps; its line scan is private |

**Trade-off:** duplication instead of widening another ticket's class.

**Revisit when:** a third reader of README sections appears.

## <a id="d14"></a>📜 D14: Loggers of the three classes

**Chosen:** each constructor calls `getLogger(__name__)`, with no logger argument · **Where:** [`tests/ci/release/probe/probe.py:42`](../../../tests/ci/release/probe/probe.py#L42), [`tests/ci/release/benchmark/check.py:44`](../../../tests/ci/release/benchmark/check.py#L44), [`tests/ci/release/link/check.py:41`](../../../tests/ci/release/link/check.py#L41) · **Source:** K09, K10, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Own logger | Keeps the signatures the planned interface pins | A test cannot inject a logger |
| An optional last argument | The shape of the Logging section of [AGENT.md](../../../AGENT.md) | Differs from the pinned interface |

**Trade-off:** a departure from the usual shape, in test-folder code.

**Revisit when:** a caller needs to capture or rename the logs.

## <a id="d15"></a>📜 D15: Where the header links point

**Chosen:** the Markdown of the manual, the demo page and the benchmark in the repository · **Where:** [`README.md:19`](../../../README.md#L19) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Repository Markdown | Works before 1.0.0 (REQ-T11-08 criterion 5) | The site is reached from the header only by the GIF |
| Site pages | The nicer view | Dead until the release |

**Trade-off:** plain Markdown until publication.

**Revisit when:** 1.0.0 is published (T9.70).

## <a id="d16"></a>📜 D16: Layout of the header

**Chosen:** the three links on one line, the GIF on its own line below · **Where:** [`README.md:19-21`](../../../README.md#L19-L21) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate paragraphs | Short paragraphs, in the order of the contract | Extra blank lines |
| Links and GIF on one line | Compact | A very long line, links lost beside the image |
| GIF before the links | The picture first | Departs from the contract's order |

**Trade-off:** a few more lines.

**Revisit when:** the header requirement changes.

## <a id="d17"></a>📜 D17: How unpublished links are marked

**Chosen:** "coming with the 1.0.0 release" in the same paragraph or list item, and the `title` of the GIF link · **Where:** [`README.md:278-290`](../../../README.md#L278-L290) and [`README.md:21`](../../../README.md#L21) · **Source:** K13, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Each block marked | The reader knows which link is not live; each block is testable | Verbose |
| One note under the section | Less text | Does not mark the link itself (criterion 4) |

The Quick start's install-channel marks keep "1.0 release", since the ticket does not list them; that is a follow-up.

**Trade-off:** repetition, removed after the release.

**Revisit when:** 1.0.0 is published.

## <a id="d18"></a>📜 D18: The home page's demo entry

**Chosen:** the last list item, linked as "Demo page" · **Where:** [`docs/index.md:33`](../../../docs/index.md#L33) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Appended, "Demo page" | Keeps the five entry points unchanged; the text names the destination (NFR-ACC-07) | Easy to miss at the end |
| After the manual or install entries | More visible | Reorders the existing list |
| Link text "Watch the demo" | Matches the README header | Names an action more than the destination |

**Trade-off:** visibility for a minimal change.

**Revisit when:** the home page is redesigned.

## <a id="d19"></a>📜 D19: Workflow header comments

**Chosen:** rewrite the release header paragraph in run order and add one sentence to the site header · **Where:** [`.github/workflows/release.yml:1-9`](../../../.github/workflows/release.yml#L1-L9) and [`.github/workflows/docs-site.yml:1-6`](../../../.github/workflows/docs-site.yml#L1-L6) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Rewrite in run order | Reads as the pipeline runs | Larger comment diff |
| Append sentences | Small diff | The order no longer matches |

**Trade-off:** review noise for clarity.

**Revisit when:** not expected.

## <a id="d20"></a>📜 D20: Testing the Release step

**Chosen:** run its script under `bash -e` with small stand-in `gh` and `uv` programs · **Where:** [`tests/ci/release/workflow/test_video.py:24-69`](../../../tests/ci/release/workflow/test_video.py#L24-L69) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Run the script | Proves which cuts are uploaded and that the state is written; survives rewording | Needs bash; the stand-ins must follow new `gh` or `uv` calls |
| Match the pinned shell lines as text | No bash | Proves no behaviour |
| Check only that the names and `state=published` appear | Very short | Proves neither what is uploaded nor when |

**Trade-off:** stand-ins to maintain for real behaviour.

**Revisit when:** the step moves into a script of its own.

## <a id="d21"></a>📜 D21: Testing the new jobs

**Chosen:** one pinned dictionary for `benchmark` and `links`, named tests per behaviour, and a walk of the `needs` chain · **Where:** [`tests/ci/release/workflow/test_benchmark.py:38-94`](../../../tests/ci/release/workflow/test_benchmark.py#L38-L94) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Dictionaries, named tests and the walk | A failure names the broken behaviour; reordering inside the chain does not break it | Some overlap |
| Only the dictionary comparison | Short | A failure says little |
| Only checks of single keys | Loose | An unwanted key passes |
| Pin the `needs` of every job | Exact | Breaks on harmless reorders; the two that matter are pinned already |

**Trade-off:** overlap for clear failures.

**Revisit when:** the jobs change often.

## <a id="d22"></a>📜 D22: Updating the upload parts test

**Chosen:** three more substrings: the loop header, the `attached.txt` check and the upload of `build/demo` · **Where:** [`tests/packaging/release/workflow/test_publish.py:309-311`](../../../tests/packaging/release/workflow/test_publish.py#L309-L311) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Three substrings | The style of the existing test; survives indentation | Does not check the order of the loop |
| One assertion on the whole block | Exact | Brittle |
| One part naming only the upload path | Shortest | Does not see the skip of attached cuts |

**Trade-off:** order is left to the behaviour tests of D20.

**Revisit when:** D20's tests are removed.

## <a id="d23"></a>📜 D23: Cutting the README in its tests

**Chosen:** each test class has its own small private methods · **Where:** [`tests/layout/documentation/readme/promotion/test_header.py:23-48`](../../../tests/layout/documentation/readme/promotion/test_header.py#L23-L48) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Private methods per class | No file beyond the four of the brief | Fence tracking is repeated |
| A `helpers.py` in the folder | [AGENT.md](../../../AGENT.md)'s place for shared test functions | A file the brief did not ask for |
| Reuse the private methods of `TestRootReadme` | No new code | Couples test classes through private methods |

**Trade-off:** duplication in tests.

**Revisit when:** a further class needs the same cut.

## <a id="d24"></a>📜 D24: What the mark tests require

**Chosen:** at least one block with a site or release target, then the mark on each · **Where:** [`tests/layout/documentation/readme/promotion/test_documentation.py:58-66`](../../../tests/layout/documentation/readme/promotion/test_documentation.py#L58-L66) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Require a published block | Cannot pass with nothing to check | The header test also depends on the GIF link |
| Only assert that no unmarked block exists | Independent | Passes on an empty README |

**Trade-off:** coupling for a test that means something.

**Revisit when:** the header no longer links the site after release.

## <a id="d25"></a>📜 D25: Splitting the README in blocks

**Chosen:** split on blank lines and list item starts, whitespace collapsed · **Where:** [`tests/layout/documentation/readme/promotion/test_documentation.py:40-47`](../../../tests/layout/documentation/readme/promotion/test_documentation.py#L40-L47) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ This split | Each item needs its own mark, and a wrapped mark still counts | Only simple Markdown |
| Blank lines only | Simpler | One mark would cover a whole list |
| A Markdown parser | Robust | Adds a dependency |

**Trade-off:** a narrow reader without a dependency.

**Revisit when:** the README uses nested structures here.

## <a id="d26"></a>📜 D26: Reading the home page's list item

**Chosen:** group each `- ` line with its indented continuations, and remove link targets before searching · **Where:** [`tests/layout/documentation/site/test_home.py:19-30`](../../../tests/layout/documentation/site/test_home.py#L19-L30) and [`tests/layout/documentation/site/test_home.py:48-52`](../../../tests/layout/documentation/site/test_home.py#L48-L52) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Group and strip targets | A wrapped item is read whole; checks the words a reader sees | Only `- ` lists, one regular expression |
| Check only the line with the link | Simpler | Misses wrapped words |
| Search the whole item text | No regular expression | The target holds "demo", so it would always pass |
| Parse with a Markdown library | Robust | A new dependency |

**Trade-off:** narrow parsing.

**Revisit when:** the page changes list style.

## <a id="d27"></a>📜 D27: A port nobody listens on

**Chosen:** a socket bound to port 0 that never listens and stays open during the probe · **Where:** [`tests/ci/release/probe/test_probe.py:36-41`](../../../tests/ci/release/probe/test_probe.py#L36-L41) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Bound and not listening | No other process can take the port | Relies on refused connections, as Linux does |
| Bind, close, probe the freed port | Common | Another process may take it |
| A fixed port number | Simplest | May be in use |

**Trade-off:** one system behaviour assumed.

**Revisit when:** these tests run on another system.

## <a id="d28"></a>📜 D28: The stand-in server of the probe

**Chosen:** a `Counter` keyed by path, guarded by a lock, with the handler class nested in `__enter__` · **Where:** [`tests/ci/release/probe/server.py:17-39`](../../../tests/ci/release/probe/server.py#L17-L39) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Counter and nested handler | One comparison fails on any extra request; as other stand-in servers of the repository do | Order is not recorded |
| A list of paths | Keeps order | Longer assertions |
| A handler in its own file | One class per file | Another file for a few lines |

**Trade-off:** order is not asserted.

**Revisit when:** the probe's order of requests matters.

## <a id="d29"></a>📜 D29: Asserting a refused value

**Chosen:** `pytest.raises(ValueError)` with a `noqa` for ruff PT011 · **Where:** [`tests/ci/release/probe/test_probe.py:60-62`](../../../tests/ci/release/probe/test_probe.py#L60-L62) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Type only | The plan pins no message | The named bound is not checked |
| `match=` on a message | Stricter | Pins wording the plan leaves free |
| A specific exception type | [AGENT.md](../../../AGENT.md) asks for the specific exception | The interface has none |

**Trade-off:** a weaker assertion.

**Revisit when:** the probe gets its own exceptions.

## <a id="d30"></a>📜 D30: Varying the page in tests

**Chosen:** copy the real data file, replace the `date:` and `engine-version:` lines, assert one replacement each, against a fixed release day · **Where:** [`tests/ci/release/benchmark/test_check.py:23-39`](../../../tests/ci/release/benchmark/test_check.py#L23-L39) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Line replacement, fixed day 2027-06-30 | The rest stays byte for byte; follows the brief | Relies on one-line keys, guarded by the assertion |
| Load and dump the YAML | Structural | Rewrites the whole file |
| Keep the file's date and vary the release date | No edit of the date | The brief asks to change the data keys |

**Trade-off:** a fixed day far enough ahead for the schema to accept every date.

**Revisit when:** the real sources are read after that day.

## <a id="d31"></a>📜 D31: Names in the stand-in probes

**Chosen:** `unanswered` in one and `silent_urls` in the other, plus `asked` · **Where:** [`tests/ci/release/benchmark/stand_in_probe.py:18-26`](../../../tests/ci/release/benchmark/stand_in_probe.py#L18-L26) and [`tests/ci/release/link/stand_in_probe.py:13-16`](../../../tests/ci/release/link/stand_in_probe.py#L13-L16) · **Source:** K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Another attribute name | Does not hide `UrlProbe.silent()`, which the checks call | Two names for one thing |
| `silent`, as the constructor parameter | Matches the parameter | Shadows the inherited method on the instance |

**Trade-off:** two near-identical stand-ins remain.

**Revisit when:** the two are merged into one.

## <a id="d32"></a>📜 D32: Tests of the link check

**Chosen:** addresses written as literals, and one test of headings inside fenced blocks · **Where:** [`tests/ci/release/link/test_check.py:14-15`](../../../tests/ci/release/link/test_check.py#L14-L15) and [`tests/ci/release/link/test_check.py:87`](../../../tests/ci/release/link/test_check.py#L87) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals and the fence test | A wrong constant fails the tests; the fence rule of the interface is covered | Addresses repeated; one test beyond the brief |
| Build from `PublishedLinks.SITE` and `PublishedLinks.RELEASES` | No repetition | A wrong constant would pass |
| Leave the fence rule untested | Only the briefed tests | A documented behaviour is unproven |

The literals are module-level constants, which [AGENT.md](../../../AGENT.md) does not allow; moving them is a follow-up.

**Trade-off:** repetition for independence.

**Revisit when:** the follow-up is done.

## <a id="d33"></a>📜 D33: The repository root in gate tests

**Chosen:** `ROOT` is a `ClassVar` of each test class · **Where:** [`tests/ci/release/gate/test_benchmark.py:22`](../../../tests/ci/release/gate/test_benchmark.py#L22) and [`tests/ci/release/gate/test_published.py:21`](../../../tests/ci/release/gate/test_published.py#L21) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar` | [AGENT.md](../../../AGENT.md) allows no module-level constant | Written twice |
| A module-level `ROOT` | As the interface's wording reads | Breaks the file shape rule |

**Trade-off:** none of weight.

**Revisit when:** not expected.

## 🧐 Assumptions behind the choices

- The Proposed values of REQ-T11-08, REQ-T11-09 and REQ-T11-10 are kept as written: supports [D7](#d7), [D15](#d15), [D17](#d17).
- The check after publication belongs to this ticket, and no release is published by it: supports [D6](#d6).
- An `HTTPError`, a malformed address or response is a failed try: supports [D8](#d8).
- The release day of the tests is fixed at 2027-06-30: supports [D30](#d30).
- Only the first Documentation section is read: supports [D13](#d13).
- The Release step is tested by behaviour under `bash -e`: supports [D20](#d20).
- K08 pins only the parts its brief lists: supports [D22](#d22).
- The link text "Demo page" names its destination: supports [D18](#d18).
