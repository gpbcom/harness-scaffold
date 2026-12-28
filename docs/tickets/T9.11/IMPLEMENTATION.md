# 🎫 T9.11: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The check lists each missing or misordered section, broken relative link and Mermaid block that does not parse (criterion 10 of [TICKET.md](TICKET.md), [REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md)).
- The logo is the owner's ([D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md)); the SVG files are not changed by this ticket.
- The pitch is the description of [D31](../../specs/06-decisions/distribution/d31-repository-description-and-topics.md), and the page links the site ([REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)).
- A count, command or version must be the real one, and what does not exist is marked as coming (criterion 9 of [TICKET.md](TICKET.md)).
- Code follows [`AGENT.md`](../../../AGENT.md): one class per file, no `Any` or `object`, no `unittest.mock`, at most five Python files per folder.
- No specification is invented (TKT-8), and the ticket's area leaves `docs/specs/`, the MkDocs settings and the manual to other tickets ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the README check lives | A test-side class under the layout tests | An engine command of `hscaffold` | The check is reachable only through pytest |
| [📜 D2](#d2) | How a Mermaid block is parsed | A structural parse in Python: type, direction, brackets, node and edge syntax, block closing | Run mermaid-cli | Fidelity to Mermaid for a small dependency-free parser |
| [📜 D3](#d3) | Which Mermaid lines are accepted as flowchart syntax | One composed regular expression applied with `fullmatch`, after quoted strings are replaced | A hand-written tokeniser and parser | Precise diagnostics |
| [📜 D4](#d4) | How brackets are balanced | A stack scanner that treats `>` as an opener only for the flag shape outside brackets | Remove the flag shape with a regex before counting | A little code for correct nesting |
| [📜 D5](#d5) | How code fences are read by the check | The CommonMark closing rule: same character, at least as long, no info string | Toggle on every line starting with three backticks, as the technical page reader [`tests/layout/documentation/technical/page/page.py`](../../../tests/layout/documentation/technical/page/page.py) does | Some code for correct nesting |
| [📜 D6](#d6) | How the section and Quick start order is judged | One helper for both lists | Two separate loops | A splice in one caller |
| [📜 D7](#d7) | Whether the check caches the file | Read the files again on each public call | Read the page once in `__init__`, as [`tests/layout/documentation/technical/page/page.py`](../../../tests/layout/documentation/technical/page/page.py) does | A few reads |
| [📜 D8](#d8) | What happens to the former root page test | Delete it; keep its uncovered checks in the new test of the root page | Rely on `ReadmeCheck` alone | Some duplicated assertions |
| [📜 D9](#d9) | How the logo state is worded | Name the logo as the owner's, citing D23, in the alternative text, the project tree, the footer and the page of `assets/` | Keep the placeholder wording until TICKET.md or PROGRESS.md records the decision (the K08 choice) | The ticket's own assumption lags behind the decision record |
| [📜 D10](#d10) | How features that ship and features that do not are marked | Name the command that ships each feature; no "coming" mark on them | Leave the phase numbers and add a note | Readability for a minimal edit |
| [📜 D11](#d11) | How the status of each phase is stated | "Under way" for a phase with tickets merged on `origin/develop`, "Coming" for P10 | Keep the earlier "Later" labels | Coarse status |
| [📜 D12](#d12) | How the documentation site and manual are linked | A Markdown link to the GitHub Pages address; the manual named in prose | A bare address in prose | A hard-coded address |
| [📜 D13](#d13) | Where the test of the site address reads from | `site_url` of the MkDocs settings, read with a line regular expression, else the Pages address | `yaml.safe_load` | Generality |
| [📜 D14](#d14) | How the diagram test finds the Architecture blocks | Reuse `ReadmeCheck.blocks()`, filtered by the section's lines | Parse the Mermaid fences again in the test | Independence of the test |
| [📜 D15](#d15) | How "each command is tested" is met for installs | Compare each command with its channel's own source, and run `hscaffold` commands through the console script | Run each install | No proof that a published install works |
| [📜 D16](#d16) | How the install commands are tested per channel | One fixture builds every channel's commands; one test is parametrised by channel | One test method per channel | Isolation of failures |
| [📜 D17](#d17) | How a command is recognised in the Quick start | Whole command lines of code blocks | Substring search in the section | Tolerance |
| [📜 D18](#d18) | How subcommands of the Quick start are verified | One test collects every `hscaffold <word>` and requires at least one | Parametrise by words read at collection time | A requirement on the page's content |
| [📜 D19](#d19) | How the project address is narrowed for typing | `assert isinstance(urls, dict)` | `typing.cast` | One extra line |
| [📜 D20](#d20) | How the Architecture block of the root page is tested in the parser tests | A literal copy in the test | Read the page at test time | The copy can drift |
| [📜 D21](#d21) | How strictly the parser and check outputs are asserted | Exact list equality, except that an unbalanced flowchart line asserts the message appears once | Exact equality everywhere | Some strictness on four cases |
| [📜 D22](#d22) | How the README check fixtures are built | One clean page as a class constant, changed by helpers that assert the text they change exists | A separate literal page per case | Coupling to one fixture |
| [📜 D23](#d23) | Where the logo background must be | A `rect` that is a direct child of the mark's root element | Accept any rect anywhere | Tolerance to other SVG structures |
| [📜 D24](#d24) | How neon colours are counted | Read `fill`, `stroke`, `stop-color` and `style` of every element with a regular expression | Search the raw file text | Accuracy |
| [📜 D25](#d25) | How the layout page describes the check | An ordered list of gap kinds that mirrors `gaps()`, one Testing block, and the folder pages left to [`.claude/scripts/docs/readmes.py`](../../../.claude/scripts/docs/readmes.py) | A short prose summary, or every message copied | Upkeep of an ordered list |
| [📜 D26](#d26) | Which command name the Security text gives | `credentials`, as the command's usage line says | Keep `credential` and rename the command | None of note |

## <a id="d1"></a>📜 D1: Where the README check lives

**Chosen:** A test-side class under the layout tests · **Where:** [`tests/layout/documentation/readme/check/check.py:12`](../../../tests/layout/documentation/readme/check/check.py#L12) · **Source:** plan (assumptions)

| Option | For | Against |
| --- | --- | --- |
| ✅ A test-side class under the layout tests | No `src/` module is added; the ticket area is the root page and `assets/`; pytest lists the gaps on failure | Not usable on a page generated by `hscaffold init` (criterion 7 of REQ-T11-01, left out of the ticket) |
| An engine command of `hscaffold` | Could also check generated pages; a person could run it directly | [REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md) marks the command name as Proposed, and it is outside the ticket area |

**Trade-off:** The check is reachable only through pytest.

**Revisit when:** Criterion 7 of REQ-T11-01, or a settled command name, is taken up.

## <a id="d2"></a>📜 D2: How a Mermaid block is parsed

**Chosen:** A structural parse in Python: type, direction, brackets, node and edge syntax, block closing · **Where:** [`tests/layout/documentation/readme/mermaid/mermaid.py:104-131`](../../../tests/layout/documentation/readme/mermaid/mermaid.py#L104-L131) · **Source:** plan (assumptions)

| Option | For | Against |
| --- | --- | --- |
| ✅ A structural parse in Python: type, direction, brackets, node and edge syntax, block closing | Needs no Node toolchain, which the repository does not have | Approximates Mermaid; some valid diagrams are refused (see the follow-ups) |
| Run mermaid-cli | Would accept exactly what Mermaid accepts | The repository has no Mermaid parser and no Node toolchain to run it |

**Trade-off:** Fidelity to Mermaid for a small dependency-free parser.

**Revisit when:** A page uses erDiagram relations, class bodies or trailing `;`, or a Node toolchain arrives.

## <a id="d3"></a>📜 D3: Which Mermaid lines are accepted as flowchart syntax

**Chosen:** One composed regular expression applied with `fullmatch`, after quoted strings are replaced · **Where:** [`tests/layout/documentation/readme/mermaid/mermaid.py:33-44`](../../../tests/layout/documentation/readme/mermaid/mermaid.py#L33-L44) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One composed regular expression applied with `fullmatch`, after quoted strings are replaced | The grammar is short and stays in class constants | A refused line gives no finer reason than "no node, edge or statement" |
| A hand-written tokeniser and parser | Could give precise reasons | Much more code for a test-side helper |

**Trade-off:** Precise diagnostics.

**Revisit when:** Authors need to know which part of a line is wrong.

## <a id="d4"></a>📜 D4: How brackets are balanced

**Chosen:** A stack scanner that treats `>` as an opener only for the flag shape outside brackets · **Where:** [`tests/layout/documentation/readme/mermaid/mermaid.py:53-69`](../../../tests/layout/documentation/readme/mermaid/mermaid.py#L53-L69) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ A stack scanner that treats `>` as an opener only for the flag shape outside brackets | Catches wrong nesting; does not misread a `>` inside a label or an arrow | A few more lines than counting |
| Remove the flag shape with a regex before counting | Simpler scan | Counting after removal does not catch wrong nesting |
| Count each bracket pair separately | Shortest | Accepts wrongly nested brackets |

**Trade-off:** A little code for correct nesting.

**Revisit when:** The bracket rule is limited by diagram type (follow-up).

## <a id="d5"></a>📜 D5: How code fences are read by the check

**Chosen:** The CommonMark closing rule: same character, at least as long, no info string · **Where:** [`tests/layout/documentation/readme/check/check.py:46-64`](../../../tests/layout/documentation/readme/check/check.py#L46-L64) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ The CommonMark closing rule: same character, at least as long, no info string | A fence nested in a four-backtick block is not read as a real Mermaid block or heading | A little more code; the other two test classes still use their own simple toggle |
| Toggle on every line starting with three backticks, as the technical page reader [`tests/layout/documentation/technical/page/page.py`](../../../tests/layout/documentation/technical/page/page.py) does | Shorter | Misreads nested fences |

**Trade-off:** Some code for correct nesting.

**Revisit when:** The tests of the root page reuse this reader (follow-up).

## <a id="d6"></a>📜 D6: How the section and Quick start order is judged

**Chosen:** One helper for both lists · **Where:** [`tests/layout/documentation/readme/check/check.py:95-111`](../../../tests/layout/documentation/readme/check/check.py#L95-L111) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper for both lists | The rule is written once, as AGENT.md asks of similar logic | The section check has to splice the unexpected sections between the missing and out-of-order gaps |
| Two separate loops | Each list reads on its own | The same rule written twice |

**Trade-off:** A splice in one caller.

**Revisit when:** The two lists need different ordering rules.

## <a id="d7"></a>📜 D7: Whether the check caches the file

**Chosen:** Read the files again on each public call · **Where:** [`tests/layout/documentation/readme/check/check.py:40-44`](../../../tests/layout/documentation/readme/check/check.py#L40-L44) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the files again on each public call | The instance holds only the path the interface names | Repeated reads of a small file |
| Read the page once in `__init__`, as [`tests/layout/documentation/technical/page/page.py`](../../../tests/layout/documentation/technical/page/page.py) does | One read | Keeps state beyond the interface |

**Trade-off:** A few reads.

**Revisit when:** Many pages are checked in one run.

## <a id="d8"></a>📜 D8: What happens to the former root page test

**Chosen:** Delete it; keep its uncovered checks in the new test of the root page · **Where:** [`tests/layout/documentation/readme/test_readme.py:65-80`](../../../tests/layout/documentation/readme/test_readme.py#L65-L80) · **Source:** plan and K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Delete it; keep its uncovered checks in the new test of the root page | None of the nine checks gets weaker: project name in the single title, closing of the centred block, this repository's badge address and the exact logo file are kept | Slight overlap with `ReadmeCheck` |
| Rely on `ReadmeCheck` alone | No overlap | It accepts any image of `assets/` and any repository's Actions badge |

**Trade-off:** Some duplicated assertions.

**Revisit when:** `ReadmeCheck` gains project-specific rules.

## <a id="d9"></a>📜 D9: How the logo state is worded

**Chosen:** Name the logo as the owner's, citing D23, in the alternative text, the project tree, the footer and the page of `assets/` · **Where:** [`README.md:3`](../../../README.md#L3) · **Source:** K09 and fix round (replaces the K08 choice)

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the logo as the owner's, citing D23, in the alternative text, the project tree, the footer and the page of `assets/` | Follows [D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md), which records that the owner kept the design on 2026-12-28; specifications win (TKT-8); both pages agree | The first assumption of TICKET.md is now out of date (follow-up) |
| Keep the placeholder wording until TICKET.md or PROGRESS.md records the decision (the K08 choice) | Followed the brief to the letter | Contradicted D23 and the page of `assets/`, which the review did not accept as it stood |
| A separate Testing section in the page of `assets/` for its tests | More visible | More change to the page shape and table of contents; the tests are named under Related documentation instead |

**Trade-off:** The ticket's own assumption lags behind the decision record.

**Revisit when:** The owner provides another logo.

## <a id="d10"></a>📜 D10: How features that ship and features that do not are marked

**Chosen:** Name the command that ships each feature; no "coming" mark on them · **Where:** [`README.md:52-62`](../../../README.md#L52-L62) · **Source:** fix rounds

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the command that ships each feature; no "coming" mark on them | True for the commands on `origin/develop`, such as [`src/hscaffold/command/board/branches.py`](../../../src/hscaffold/command/board/branches.py), [`src/hscaffold/command/board/publish.py`](../../../src/hscaffold/command/board/publish.py) and [`src/hscaffold/command/board/release.py`](../../../src/hscaffold/command/board/release.py) | The bullet at line 59 is long (follow-up) |
| Leave the phase numbers and add a note | Small change | The marks were false for shipped commands |
| Rewrite the whole Board and GitFlow bullet, or move the release wording to the P6 row of the roadmap table | Could read better | A larger edit than the finding asked for |

**Trade-off:** Readability for a minimal edit.

**Revisit when:** The page is next rewrapped.

## <a id="d11"></a>📜 D11: How the status of each phase is stated

**Chosen:** "Under way" for a phase with tickets merged on `origin/develop`, "Coming" for P10 · **Where:** [`README.md:169-185`](../../../README.md#L169-L185) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ "Under way" for a phase with tickets merged on `origin/develop`, "Coming" for P10 | Derived from merged commit subjects, not from phase pages, which are all still proposed; no invented counts | Must be updated by hand as phases start or finish |
| Keep the earlier "Later" labels | No upkeep | No longer true |
| Per-phase ticket counts | More detail | Figures that would go stale or be invented |

**Trade-off:** Coarse status.

**Revisit when:** A phase finishes, or the status is generated.

## <a id="d12"></a>📜 D12: How the documentation site and manual are linked

**Chosen:** A Markdown link to the GitHub Pages address; the manual named in prose · **Where:** [`README.md:238-247`](../../../README.md#L238-L247) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ A Markdown link to the GitHub Pages address; the manual named in prose | The test needs a link target; [`mkdocs.yml`](../../../mkdocs.yml) sets no `site_url` | Must change if another address is set. The worker said the manual folder was empty, but it holds placeholder pages at this checkout ([`docs/manual/README.md`](../../../docs/manual/README.md)), so a link would resolve: open point |
| A bare address in prose | No link to keep up | The test needs a link target |
| Link the manual page as before | One click to the manual | The reason given was a broken link; see the open point |
| Set `site_url` in the MkDocs settings | One source for the address | That file is outside this ticket |

**Trade-off:** A hard-coded address.

**Revisit when:** T9.10 sets a `site_url`, or the manual is written.

## <a id="d13"></a>📜 D13: Where the test of the site address reads from

**Chosen:** `site_url` of the MkDocs settings, read with a line regular expression, else the Pages address · **Where:** [`tests/layout/documentation/readme/test_readme.py:105-110`](../../../tests/layout/documentation/readme/test_readme.py#L105-L110) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ `site_url` of the MkDocs settings, read with a line regular expression, else the Pages address | Keeps working if the file gains Python YAML tags, which `yaml.safe_load` refuses | Only reads a top-level, single-line value |
| `yaml.safe_load` | A real YAML read | Fails on Python tags |

**Trade-off:** Generality.

**Revisit when:** The value becomes nested or multi-line.

## <a id="d14"></a>📜 D14: How the diagram test finds the Architecture blocks

**Chosen:** Reuse `ReadmeCheck.blocks()`, filtered by the section's lines · **Where:** [`tests/layout/documentation/readme/test_readme.py:99-103`](../../../tests/layout/documentation/readme/test_readme.py#L99-L103) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse `ReadmeCheck.blocks()`, filtered by the section's lines | One fence parser only | The test depends on `blocks()` being correct |
| Parse the Mermaid fences again in the test | Independent of the class | A second parser to keep in step |

**Trade-off:** Independence of the test.

**Revisit when:** `blocks()` changes its meaning.

## <a id="d15"></a>📜 D15: How "each command is tested" is met for installs

**Chosen:** Compare each command with its channel's own source, and run `hscaffold` commands through the console script · **Where:** [`tests/layout/documentation/readme/test_quickstart.py:99-113`](../../../tests/layout/documentation/readme/test_quickstart.py#L99-L113) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare each command with its channel's own source, and run `hscaffold` commands through the console script | Sources such as [`packaging/homebrew/README.md`](../../../packaging/homebrew/README.md), [`packaging/install/README.md`](../../../packaging/install/README.md) and [`packaging/release/summary.py`](../../../packaging/release/summary.py) are the truth; installs are already tested by the packaging workflows | No install is run by these tests; the Scoop bucket address stays a placeholder `<bucket address>` |
| Run each install | Proves the command works | The channels are not published yet |

**Trade-off:** No proof that a published install works.

**Revisit when:** The 1.0 release publishes the channels.

## <a id="d16"></a>📜 D16: How the install commands are tested per channel

**Chosen:** One fixture builds every channel's commands; one test is parametrised by channel · **Where:** [`tests/layout/documentation/readme/test_quickstart.py:99-128`](../../../tests/layout/documentation/readme/test_quickstart.py#L99-L128) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ One fixture builds every channel's commands; one test is parametrised by channel | No branching in the test | A broken source page makes every channel case error |
| One test method per channel | Failures isolated | Repeated code |
| A `match` on the channel name in the test | One method | Branching in a test |

**Trade-off:** Isolation of failures.

**Revisit when:** A source page breaks often.

## <a id="d17"></a>📜 D17: How a command is recognised in the Quick start

**Chosen:** Whole command lines of code blocks · **Where:** [`tests/layout/documentation/readme/test_quickstart.py:65-75`](../../../tests/layout/documentation/readme/test_quickstart.py#L65-L75) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole command lines of code blocks | A command in prose or with extra options does not count | Stricter about formatting |
| Substring search in the section | Tolerant | Passes on prose or altered commands |

**Trade-off:** Tolerance.

**Revisit when:** Commands are shown with options.

## <a id="d18"></a>📜 D18: How subcommands of the Quick start are verified

**Chosen:** One test collects every `hscaffold <word>` and requires at least one · **Where:** [`tests/layout/documentation/readme/test_quickstart.py:160-165`](../../../tests/layout/documentation/readme/test_quickstart.py#L160-L165) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ One test collects every `hscaffold <word>` and requires at least one | One failure lists all unknown words; cannot pass with nothing to check | Needs a subcommand such as `init` in a code block |
| Parametrise by words read at collection time | One case per word | Reads the page during collection |
| Accept an empty list | Never fails on an empty section | Passes vacuously |

**Trade-off:** A requirement on the page's content.

**Revisit when:** The Quick start no longer shows a subcommand.

## <a id="d19"></a>📜 D19: How the project address is narrowed for typing

**Chosen:** `assert isinstance(urls, dict)` · **Where:** [`tests/layout/documentation/readme/test_quickstart.py:135-136`](../../../tests/layout/documentation/readme/test_quickstart.py#L135-L136) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `assert isinstance(urls, dict)` | Also checks the shape of [`pyproject.toml`](../../../pyproject.toml) when the test runs; no `Any` | An assertion that serves typing as well as testing |
| `typing.cast` | No runtime cost | Checks nothing |
| A looser return type for the project reader | No narrowing | Would need `Any`, which the typing rules forbid |

**Trade-off:** One extra line.

**Revisit when:** The reader returns a model.

## <a id="d20"></a>📜 D20: How the Architecture block of the root page is tested in the parser tests

**Chosen:** A literal copy in the test · **Where:** [`tests/layout/documentation/readme/mermaid/test_mermaid.py:14-24`](../../../tests/layout/documentation/readme/mermaid/test_mermaid.py#L14-L24) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ A literal copy in the test | Stable and self-contained | Does not follow later edits of the page; the test of the real page covers the live file |
| Read the page at test time | Follows edits | The parser test would depend on a file outside it |
| A line-length `noqa` | Keeps the line unsplit | An exemption in place of implicit concatenation |

**Trade-off:** The copy can drift.

**Revisit when:** The parser test must track the live diagram.

## <a id="d21"></a>📜 D21: How strictly the parser and check outputs are asserted

**Chosen:** Exact list equality, except that an unbalanced flowchart line asserts the message appears once · **Where:** [`tests/layout/documentation/readme/check/test_check.py:160-180`](../../../tests/layout/documentation/readme/check/test_check.py#L160-L180) · **Source:** K01 and K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact list equality, except that an unbalanced flowchart line asserts the message appears once | Catches spurious and misordered gaps; leaves the implementer free where the interface is silent ([`tests/layout/documentation/readme/mermaid/test_mermaid.py:126-130`](../../../tests/layout/documentation/readme/mermaid/test_mermaid.py#L126-L130)) | Fixtures must be clean apart from the one change; extra messages on those four cases are not caught |
| Exact equality everywhere | Catches any extra message | Would fix whether a second "no node" message is given |
| Membership checks everywhere | Looser fixtures | Misses spurious gaps and wrong order |

**Trade-off:** Some strictness on four cases.

**Revisit when:** The interface states what follows an unbalanced line.

## <a id="d22"></a>📜 D22: How the README check fixtures are built

**Chosen:** One clean page as a class constant, changed by helpers that assert the text they change exists · **Where:** [`tests/layout/documentation/readme/check/test_check.py:140-155`](../../../tests/layout/documentation/readme/check/test_check.py#L140-L155) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ One clean page as a class constant, changed by helpers that assert the text they change exists | Each test shows its one change and cannot pass through a no-op replacement | Every case depends on the shared text |
| A separate literal page per case | Independent cases | Much repeated text |
| A builder that assembles the page | Flexible | More test code to trust |

**Trade-off:** Coupling to one fixture.

**Revisit when:** The fixture grows hard to read.

## <a id="d23"></a>📜 D23: Where the logo background must be

**Chosen:** A `rect` that is a direct child of the mark's root element · **Where:** [`tests/layout/documentation/readme/test_logo.py:70-81`](../../../tests/layout/documentation/readme/test_logo.py#L70-L81) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ A `rect` that is a direct child of the mark's root element | A rect in `defs` or a filter is never painted as a background | An owner's logo that wraps its background in a group would fail |
| Accept any rect anywhere | Tolerant | Could pass on an unpainted rect |

**Trade-off:** Tolerance to other SVG structures.

**Revisit when:** The owner replaces the logo.

## <a id="d24"></a>📜 D24: How neon colours are counted

**Chosen:** Read `fill`, `stroke`, `stop-color` and `style` of every element with a regular expression · **Where:** [`tests/layout/documentation/readme/test_logo.py:33-41`](../../../tests/layout/documentation/readme/test_logo.py#L33-L41) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Read `fill`, `stroke`, `stop-color` and `style` of every element with a regular expression | Simple; ignores ids and comments | A colour in an unused gradient counts; named and `rgb()` colours are not read |
| Search the raw file text | Shortest | Matches ids and comments |
| Resolve gradients and count painted colours only | Accurate | Far more code |

**Trade-off:** Accuracy.

**Revisit when:** A replacement logo uses named or `rgb()` colours.

## <a id="d25"></a>📜 D25: How the layout page describes the check

**Chosen:** An ordered list of gap kinds that mirrors `gaps()`, one Testing block, and the folder pages left to [`.claude/scripts/docs/readmes.py`](../../../.claude/scripts/docs/readmes.py) · **Where:** [`tests/layout/README.md:64-65`](../../../tests/layout/README.md#L64-L65) · **Source:** K10 and fix round

| Option | For | Against |
| --- | --- | --- |
| ✅ An ordered list of gap kinds that mirrors `gaps()`, one Testing block, and the folder pages left to [`.claude/scripts/docs/readmes.py`](../../../.claude/scripts/docs/readmes.py) | A reader can predict the output; the text matches what is checked, with no test changed ([REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md)) | Must be updated if `gaps()` changes order; the fix left two bullets with the same opening (follow-up) |
| A short prose summary, or every message copied | Less upkeep, or more detail | No order, or a long duplicate |
| Separate Testing sections per folder, or only the folder command | Finer commands | Breaks the single Testing section; the layout command runs everything |
| Add a layout test for folder pages | Enforced by CI | A new test beyond the ticket; [`.claude/scripts/docs/readmes.py`](../../../.claude/scripts/docs/readmes.py) already lists the gaps |

**Trade-off:** Upkeep of an ordered list.

**Revisit when:** `gaps()` changes order.

## <a id="d26"></a>📜 D26: Which command name the Security text gives

**Chosen:** `credentials`, as the command's usage line says · **Where:** [`README.md:276-278`](../../../README.md#L276-L278) · **Source:** fix round

| Option | For | Against |
| --- | --- | --- |
| ✅ `credentials`, as the command's usage line says | Follows [`src/hscaffold/command/credential/credential.py`](../../../src/hscaffold/command/credential/credential.py); no source file changes | None known |
| Keep `credential` and rename the command | Text unchanged | The brief fixes the page, not the code |

**Trade-off:** None of note.

**Revisit when:** The command is renamed.

## 🧐 Assumptions behind the choices

None.
