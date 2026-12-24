# 🎫 T7.10: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every statement of a drawn page is "(Proposed)" with its source, and a confirmed statement is never changed ([BR-F10-05](../../specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-05-reverse-engineered-screens-stay-proposed-until-confirmed.md), acceptance criteria 1, 3 and 5).
- A page keeps its template's sections, in order, none blank ([BR-F4-03](../../specs/02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)), and nothing is invented ([BR-F4-04](../../specs/02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).
- A second run on the same input changes no file, and a refusal writes nothing ([reliability](../../specs/05-non-functional/reliability-and-repeatability.md)).
- No secret in briefs, pages or logs, and writes only inside the root ([security](../../specs/05-non-functional/security.md)).
- The same behaviour on every platform, with forward slashes in stored paths ([platforms](../../specs/05-non-functional/platforms.md)).
- One class per file, at most five Python files per folder, layers `command` to `model`, models that never log ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the agent is kept from writing | Read-only agent, engine checks and writes | Write tool limited to the specifications folder | The engine must parse and assemble pages |
| [📜 D2](#d2) | Where drawing fits | A new `adopt` stage | A `spec gui draw` command | No way to draw one screen alone |
| [📜 D3](#d3) | How re-runs are decided | A digest record file | Redraw and compare | A new file the specifications do not name |
| [📜 D4](#d4) | Where proposals go | Retro-specs folder | Beside the page | Links of the proposal do not resolve |
| [📜 D5](#d5) | Which tools draw | Project scope only | Every configured tool | Differs from other agent callers |
| [📜 D6](#d6) | What a source looks like | Code span with path and line | Markdown link | Not clickable |
| [📜 D7](#d7) | What the agent is given | The route's file and screenshots, by name | A new language pack operation for more files | Related files are not listed |
| [📜 D8](#d8) | Who fills Covered by | `SpecCoverageFile.cover` | A separate writer | The class grows |
| [📜 D9](#d9) | How a cell is edited | Raw bytes of one line | Rewrite normalised text | File read twice |
| [📜 D10](#d10) | Order of writes | Per screen, record entry last | Save the record once | Record rewritten several times |
| [📜 D11](#d11) | Missing screens folders | Checked before drawing | Let page creation fail | A repeated check |
| [📜 D12](#d12) | Detecting agent writes | `os.walk` of size and mtime | Hash every file | Some writes go unseen |
| [📜 D13](#d13) | Write check when the run fails | Still run | Report the failure at once | One more walk |
| [📜 D14](#d14) | Source path safety | Resolve and stay below the root | Textual checks only | Outside links are refused |
| [📜 D15](#d15) | End of a page body | The last closing rule | The first rule | A footer without its link is read as statements |
| [📜 D16](#d16) | Fences and comments | One line-by-line pass | Regex over the whole text | Not a full Markdown parser |
| [📜 D17](#d17) | What `assemble` writes | Only the checked body | The body as given | Extra text is dropped |
| [📜 D18](#d18) | Skeleton States table | Header from the template | Fixed header | Assumes its first two columns |
| [📜 D19](#d19) | Lines of sections | Number carried through the section parser | A second heading scan | Inherits that parser's fence limits |
| [📜 D20](#d20) | Order violations | Below the highest position seen | Longest increasing subsequence | May name more sections than needed |
| [📜 D21](#d21) | Proposal content | Existing header and footer | Fresh page from the template | Same ID in two files |
| [📜 D22](#d22) | Proposal folder argument | Optional | Required | A default nothing uses |
| [📜 D23](#d23) | Proposal paths in the report | A map by page | A field of `DraftResult` | A second structure |
| [📜 D24](#d24) | Reason of a failed agent | Printed as a warning | Only "refused" | One more line |
| [📜 D25](#d25) | Agent kind | `TICKET_WRITER` | A kind of its own | Routed as a ticket writer |
| [📜 D26](#d26) | Without an agent | Skeleton from the inventory | No page | Thin pages |
| [📜 D27](#d27) | Name of the waiting count | `waiting_items` | `waiting` or `waiting_count` | Departs from the first plan |
| [📜 D28](#d28) | Page path rule in models | `RelativePath` | A check in each model | A model depends on a pack model |
| [📜 D29](#d29) | Adding a record entry | `model_copy` | Full revalidation | Validators not run again |
| [📜 D30](#d30) | Reading the configuration | Reuse `CaptureSource` | Load again | Capture errors on a broken file |
| [📜 D31](#d31) | Non-ASCII in the record | Kept readable | Escaped | Not pure ASCII |
| [📜 D32](#d32) | What the digest hashes | Raw bytes | Normalised text | Line-ending changes count |
| [📜 D33](#d33) | Mark and source syntax | Class constants filled into the brief | Written in the template | A copy lives in the check side |
| [📜 D34](#d34) | Retry brief | Finding lines only | Prose added in Python | First brief holds the paragraph too |
| [📜 D35](#d35) | Delimiting the page template | Horizontal rules | A code fence | Weaker boundary |
| [📜 D36](#d36) | What the step passes | Root and console only | Pass an adapter | The flow registry is not used |
| [📜 D37](#d37) | The step's results | Copied list | Expose the drawing's list | One shallow copy |
| [📜 D38](#d38) | Model test input | A module function | Fixtures | A function, not a fixture |
| [📜 D39](#d39) | Testing required fields | `model_validate({})` | Ignored constructor call | Not the constructor |
| [📜 D40](#d40) | Proving one cell changes | Line by line comparison | Hand-built expected file | Splits on LF |
| [📜 D41](#d41) | Where cover tests go | Existing `TestFile` | A second file | A longer class |
| [📜 D42](#d42) | Test project builders | Reuse other helpers | Local builders | Cross-folder coupling |
| [📜 D43](#d43) | Record test precision | Exact bytes and digest | Round trip only | Strict on layout |
| [📜 D44](#d44) | Proving no contents in the brief | A secret file and `chdir` | Check the signature | Only relative reads caught |
| [📜 D45](#d45) | Unwritable record test | A file in place of a folder | `chmod` | One failure path |
| [📜 D46](#d46) | Template in page tests | The shipped one | A hand-written one | Override path not tested |
| [📜 D47](#d47) | Statement test | One exact list | One test per exclusion | Failure names lines |
| [📜 D48](#d48) | Causes in check tests | Enum members | String values | Collection needs the models |
| [📜 D49](#d49) | Template in check tests | Small inline one | The shipped one | Shipped one not exercised |
| [📜 D50](#d50) | Refused path cases | Real files exist | Missing targets | POSIX-only file name |
| [📜 D51](#d51) | Proving the check writes nothing | mtime and bytes | Path list | A walk before and after |
| [📜 D52](#d52) | Stand-in tool of the agent test | Reuse `StandInAiToolAdapter` | Subclass the base or the fake | Ties to orchestrator tests |
| [📜 D53](#d53) | Stand-in process | Inline script | A script file | Built from strings |
| [📜 D54](#d54) | Timeout test | Real timeout of 1 s | A raising stand-in | About one second |
| [📜 D55](#d55) | Tool choice test | Real lookup and configuration | A stand-in lookup | Depends on registered adapters |
| [📜 D56](#d56) | Drawing stand-in answers | A counter outside the project | One tool per call | Depends on inventory order |
| [📜 D57](#d57) | Sample project | Subclass `CheckProject` | Own tree | Cross-package coupling |
| [📜 D58](#d58) | Annotation of `FOLDERS` | Plain `Dict` | `ClassVar` on the base | Loses the marker |
| [📜 D59](#d59) | Registry test | Class name and module | Import and identity | Slightly weaker |
| [📜 D60](#d60) | Draw step test fixtures | None for credentials | Capture fixtures | Not isolated from credential reads |
| [📜 D61](#d61) | Documenting `cover` | A paragraph after the steps | A new numbered step | Outside the flow |
| [📜 D62](#d62) | Documenting the brief | A table row | A sub-section | A long row |
| [📜 D63](#d63) | Documenting coverage | Say the cell and mark | Leave it undescribed | Must follow `cover` |
| [📜 D64](#d64) | Place of the draft models' text | Unnumbered paragraph | A numbered step | Outside the list |
| [📜 D65](#d65) | Structure trees | Add the screen folders | Only the new ones | Longer section |
| [📜 D66](#d66) | A broken link found | Fixed | Left | A change outside the ticket's subject |
| [📜 D67](#d67) | A race in the process watcher of the capture tests | Keep every command line seen for a pid | Wait for the process, or retry the assertion | A test helper of T7.09 changes in this ticket |

## <a id="d1"></a>📜 D1: How the agent is kept from writing

**Chosen:** a read-only agent whose answer the engine checks and writes · **Where:** [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:157-160`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L157-L160) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read-only agent | Stricter; UC-F10-08 starts a read-only agent; the engine can refuse a page | The engine parses and assembles pages |
| Write tool limited to the specifications folder | The roadmap's Proposed wording | A write could not be checked before it happens |

**Trade-off:** more engine code, for a page that is never written unchecked.

**Revisit when:** the specifications settle the Proposed wording of the roadmap.

## <a id="d2"></a>📜 D2: Where drawing fits

**Chosen:** a new stage `AdoptStage.DRAW` with a thin step · **Where:** [`src/hscaffold/model/module/adoption/step/enums.py:42`](../../../src/hscaffold/model/module/adoption/step/enums.py#L42) and [`src/hscaffold/module/adoption/draw/step/step.py:17`](../../../src/hscaffold/module/adoption/draw/step/step.py#L17) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Stage of `adopt` | The step registry finds it by its stage; no command logic | No `--screen` option |
| `spec gui draw` command | Named as Proposed in UC-F10-08 | The roadmap row names no command folder |

**Trade-off:** the Proposed command and its options are not built.

**Revisit when:** a ticket adds the command.

## <a id="d3"></a>📜 D3: How re-runs are decided

**Chosen:** a record file with a digest per screen · **Where:** [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:354-366`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L354-L366) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Digest record | Meets NFR-REL-01 and runs no agent for unchanged screens | The specifications name no such file |
| Draw again and compare | No new file | An agent's answer is not stable, and each run costs a run |

**Trade-off:** one more file in the adopted project.

**Revisit when:** the specifications define how a drawn page records its inputs.

## <a id="d4"></a>📜 D4: Where proposals go

**Chosen:** `screen-proposals` in the retro-specs folder · **Where:** [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:219-223`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L219-L223) · **Source:** fix after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Retro-specs folder | No change to the specification checks | Not beside its page, and header links do not resolve |
| A name with no ID beside the page | Beside the page | The structure check would have to accept it |
| `SpecTree` or the ID check skips proposals | Beside the page | Changes the checks of P3 |

**Trade-off:** convenience for a green ID check.

**Revisit when:** UC-F10-08's "beside the page" is confirmed, or a retro folder inside the specifications tree appears.

## <a id="d5"></a>📜 D5: Which AI coding tools draw

**Chosen:** project scope only · **Where:** [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:135`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L135) · **Source:** fix after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Project scope | Matches the adoption README; narrower | Differs from mock-up and page generation, which load every tool |
| Every tool, and correct the README | Same as other callers | A global tool of the person would read the project |

**Trade-off:** a project with only a global tool gets skeleton pages.

**Revisit when:** the specifications say which scope draws.

## <a id="d6"></a>📜 D6: The syntax of a source

**Chosen:** a code span holding a root-relative path, with a line for code · **Where:** [`src/hscaffold/module/adoption/screen/spec/page/page.py:46-47`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py#L46-L47) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Code span | The P3 link check sees no new link; one pattern to parse | Not clickable |
| Markdown link | Clickable | Every source would become a link the P3 check verifies |

**Trade-off:** readers open sources by hand.

**Revisit when:** the P3 check is meant to verify sources too.

## <a id="d7"></a>📜 D7: What the agent is given

**Chosen:** the file of the screen's inventory row and its screenshots, by name · **Where:** [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:273-274`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L273-L274) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Route file and screenshots | No new pack operation; contents are never copied (NFR-SEC-02, NFR-SEC-08) | Components the route file uses are not listed |
| A language pack operation listing every source of a route | A fuller page | New contract for every pack |

**Trade-off:** pages may say less than the code holds.

**Revisit when:** drawn pages prove too thin.

## <a id="d8"></a>📜 D8: Who fills the Covered by cell

**Chosen:** a method of `SpecCoverageFile` · **Where:** [`src/hscaffold/module/spec/coverage/file/file.py:332`](../../../src/hscaffold/module/spec/coverage/file/file.py#L332) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `cover` on the class | AGENT.md gives every operation on one entity to one class | The class grows |
| A writer in the drawing package | Keeps the module local | A loader beside a writer, which the rule forbids |

**Trade-off:** none of note.

**Revisit when:** the coverage file class needs splitting.

## <a id="d9"></a>📜 D9: How one cell is edited

**Chosen:** find the row with `rows()`, split its line and replace one part, in the raw bytes · **Where:** [`src/hscaffold/module/spec/coverage/file/file.py:352-366`](../../../src/hscaffold/module/spec/coverage/file/file.py#L352-L366) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Raw bytes of one line | Keeps CRLF and the byte order mark | A second read; relies on an empty cell having a trailing bar, which the four-cell parse guarantees |
| Edit normalised text | Simpler | Rewrites line ends and the mark |
| Regex on the row end, or rebuild the row | No split | Rebuilding changes spacing or escaping a person wrote |

**Trade-off:** more code for an exact edit; no test yet pins the CRLF and mark cases.

**Revisit when:** `TextFile` can edit one line.

## <a id="d10"></a>📜 D10: Order of writes

**Chosen:** coverage rows once, then per screen page, cell and record entry last · **Where:** [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:212-245`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L212-L245) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Entry last, per screen | A half-written screen is drawn again | May then give an extra page; record rewritten often |
| Save the record once at the end | One write | An interruption loses every entry |
| Entry before the coverage cell | The order of the brief's listing | A recorded screen could stay uncovered |

**Trade-off:** more writes for safer recovery.

**Revisit when:** writes become atomic as a group.

## <a id="d11"></a>📜 D11: Screens folders checked before drawing

**Chosen:** check every owner's folder first · **Where:** [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:127-141`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L127-L141) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Check first | No wasted agent runs, no partial write | Repeats a check of `create_all` |
| Let `create_all` fail | No duplicate code | Fails after the agents ran |

**Trade-off:** a small duplicate check.

**Revisit when:** page creation offers a dry run.

## <a id="d12"></a>📜 D12: Detecting a write of the agent

**Chosen:** size and mtime of every file but `.git`, links recorded and not followed · **Where:** [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:69-94`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L69-L94) · **Source:** plan and K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `os.walk`, pruned | Cheap and confined to the root | A write through a link outward, or one keeping size and mtime, goes unseen |
| `Path.rglob` | Shorter | Cannot prune `.git` |
| Follow links, or hash every file | Sees more | Leaves the root, or costs much more |

**Trade-off:** detection, not proof.

**Revisit when:** false refusals or large projects show up.

## <a id="d13"></a>📜 D13: Write check when the run itself fails

**Chosen:** hold the failure, check writes, then raise · **Where:** [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:161-173`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L161-L173) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Always check | A tool that wrote then failed is never reported as a plain failure | One more walk and a variable |
| Raise at once | Simpler | Hides a write |

**Trade-off:** slightly more code for a refusal that cannot be missed.

**Revisit when:** the adapter contract sandboxes writes.

## <a id="d14"></a>📜 D14: Safety of a cited source path

**Chosen:** resolve and require it to stay below the root · **Where:** [`src/hscaffold/module/adoption/screen/spec/check/check.py:114-140`](../../../src/hscaffold/module/adoption/screen/spec/check/check.py#L114-L140) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Resolve | Meets NFR-SEC-05 for links too | Sources linked from outside are reported missing |
| Textual checks only | Accepts such links | A link could leave the root |

**Trade-off:** strictness over convenience.

**Revisit when:** a real project links sources from outside.

## <a id="d15"></a>📜 D15: Where a page body ends

**Chosen:** the last rule line followed by nothing or one footer with its up link · **Where:** [`src/hscaffold/module/adoption/screen/spec/page/page.py:108-129`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py#L108-L129) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Last closing rule | A rule inside a draft cannot hide statements from the check | A footer without its up link is counted as statements |
| First rule | Simple | A draft could hide statements |
| Last rule whatever follows | Simple | Same risk for text after it |

**Trade-off:** fails closed on unusual footers.

**Revisit when:** pages gain another footer shape.

## <a id="d16"></a>📜 D16: Skipping fences and comments

**Chosen:** one pass that blanks them and keeps line numbers · **Where:** [`src/hscaffold/module/adoption/screen/spec/page/page.py:75-106`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py#L75-L106) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Line-by-line pass | A comment marker cannot swallow later lines | Indented code still counts as statements |
| Regex over the whole text | Short | Can swallow lines and lose numbers |
| Single-line comments only | Shortest | Multi-line comments become statements |

**Trade-off:** not a full Markdown parser.

**Revisit when:** the repository gains one.

## <a id="d17"></a>📜 D17: What `assemble` writes

**Chosen:** only the body the check reads · **Where:** [`src/hscaffold/module/adoption/screen/spec/page/page.py:326-346`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py#L326-L346) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Checked body only | Nothing unchecked is written | Preamble or footer text of an agent is dropped silently |
| Body as given | Nothing lost | Unchecked text reaches the page |

**Trade-off:** silent loss of extra text.

**Revisit when:** dropped text must be reported.

## <a id="d18"></a>📜 D18: The States table of a skeleton

**Chosen:** header from the template, cells by column name · **Where:** [`src/hscaffold/module/adoption/screen/spec/page/page.py:166-188`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py#L166-L188) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Template header | Follows a project's override | Assumes the first two columns are the state and what it shows |
| Fixed eight columns | Predictable | Ignores overrides |

**Trade-off:** one assumption about column order.

**Revisit when:** a template orders them differently.

## <a id="d19"></a>📜 D19: Line numbers of sections

**Chosen:** append each line's number and reuse `SpecPageTemplate.sections` · **Where:** [`src/hscaffold/module/adoption/screen/spec/check/check.py:74-94`](../../../src/hscaffold/module/adoption/screen/spec/check/check.py#L74-L94) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Numbered text | One section parser, linear work | A small encoding trick; that parser knows only backtick fences, so a heading in a tilde fence or comment counts |
| A second scan in `DraftCheck` | Handles more | Two parsers |
| Search the body per heading, or change the template parser | No trick | Repeated work, or a file outside the task |

**Trade-off:** inherits the parser's limits.

**Revisit when:** `SpecPageTemplate` returns line numbers.

## <a id="d20"></a>📜 D20: Which section is out of order

**Chosen:** a position below the highest seen · **Where:** [`src/hscaffold/module/adoption/screen/spec/check/check.py:165-178`](../../../src/hscaffold/module/adoption/screen/spec/check/check.py#L165-L178) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Highest seen | Simple, one finding per displaced section | A section moved far up makes those it jumped be named |
| Longest increasing subsequence | Names the fewest | More code |
| Flag every differing index | Trivial | Many false names |

**Trade-off:** sometimes noisier findings.

**Revisit when:** retries fail because of it.

## <a id="d21"></a>📜 D21: Content of a proposal

**Chosen:** the existing page's header and footer with the new body · **Where:** [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:224`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L224) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the page | Same ID and navigation, easy diff | The duplicated ID trips the spec check inside the tree, hence [D4](#d4) |
| Fresh page from the template | No duplicate | Another ID and no easy diff |

**Trade-off:** the proposal must live outside the specifications.

**Revisit when:** the checks learn about proposals.

## <a id="d22"></a>📜 D22: The folder argument of `proposal_of`

**Chosen:** optional, defaulting to the page's folder · **Where:** [`src/hscaffold/module/adoption/screen/spec/page/page.py:348-364`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py#L348-L364) · **Source:** fix after review

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional | The existing test stays valid | Production code never uses the default |
| Required | No dead default | Changes a test outside the task |
| Take only the returned name | No signature change | The caller rebuilds the path |

**Trade-off:** an unused default.

**Revisit when:** the unit test of the follow-ups is written.

## <a id="d23"></a>📜 D23: Proposal paths in the report

**Chosen:** an optional map by page · **Where:** [`src/hscaffold/module/adoption/screen/spec/report/report.py:110-122`](../../../src/hscaffold/module/adoption/screen/spec/report/report.py#L110-L122) · **Source:** fix after review

| Option | For | Against |
| --- | --- | --- |
| ✅ Map | No model change | A second structure beside the results |
| A field of `DraftResult` | One structure | Changes the model |
| Put it in `DraftResult.page` | No new field | The page path would be wrong |

**Trade-off:** two structures to keep in step.

**Revisit when:** the report gains a machine format.

## <a id="d24"></a>📜 D24: Saying why an agent failed

**Chosen:** print the cause as a warning · **Where:** [`src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:380-384`](../../../src/hscaffold/module/adoption/screen/spec/drawing/drawing.py#L380-L384) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Print the cause | The person learns why a page with no finding was refused | A line the brief did not list |
| Only "refused" | Matches the brief | A silent reason, against NFR-REL-07 |

**Trade-off:** one more line.

**Revisit when:** the report screen page lists its lines exactly.

## <a id="d25"></a>📜 D25: The agent kind

**Chosen:** `AgentKind.TICKET_WRITER` with read-only tools · **Where:** [`src/hscaffold/module/adoption/screen/spec/agent/agent.py:158-159`](../../../src/hscaffold/module/adoption/screen/spec/agent/agent.py#L158-L159) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Ticket writer | Mid tier, as mock-up generation does for its read-only agent | Routed as a ticket writer |
| A kind for drawing | Its own routing | A new enum value and its routing |

**Trade-off:** the name does not fit the job.

**Revisit when:** kinds are routed to different tools.

## <a id="d26"></a>📜 D26: Without an AI coding tool

**Chosen:** skeleton pages from the inventory, checked like any draft · **Where:** [`src/hscaffold/module/adoption/screen/spec/page/page.py:294-324`](../../../src/hscaffold/module/adoption/screen/spec/page/page.py#L294-L324) · **Source:** plan, FL-F10-02

| Option | For | Against |
| --- | --- | --- |
| ✅ Skeleton | Required by acceptance criterion 7; passes the P3 check | Sections mostly say "None" |
| No page | Simpler | Fails the criterion |

**Trade-off:** thin pages that must be redrawn by an agent.

**Revisit when:** never for this criterion.

## <a id="d27"></a>📜 D27: Name of the waiting count

**Chosen:** `waiting_items` · **Where:** [`src/hscaffold/model/module/adoption/screen/draft/result/result.py:44`](../../../src/hscaffold/model/module/adoption/screen/draft/result/result.py#L44) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `waiting_items` | Passes `unit-names` without changing a test; matches `ReviewOutcome.waiting_items` | Departs from the approved plan |
| `waiting`, report the failure as blocked | Follows the plan | A failing convention |
| `waiting_count` | Readable | No unit the scanner accepts |

**Trade-off:** later tasks had to use the new name.

**Revisit when:** never.

## <a id="d28"></a>📜 D28: Checking page paths in models

**Chosen:** the existing `RelativePath` · **Where:** [`src/hscaffold/model/module/adoption/screen/draft/result/result.py:120`](../../../src/hscaffold/model/module/adoption/screen/draft/result/result.py#L120) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `RelativePath` | One path rule | A model depends on a pack model |
| A check in each model | No dependency | Duplicated rule, against AGENT.md |

**Trade-off:** the dependency.

**Revisit when:** `RelativePath` moves.

## <a id="d29"></a>📜 D29: Adding a record entry

**Chosen:** `model_copy` with sorted entries · **Where:** [`src/hscaffold/model/module/adoption/screen/draft/record/record.py:118-130`](../../../src/hscaffold/model/module/adoption/screen/draft/record/record.py#L118-L130) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_copy` | Safe: the same key is filtered out first | Validators not run again |
| Build through full validation | Revalidates | No gain here |

**Trade-off:** safety rests on the filter.

**Revisit when:** the record gains more cross-entry rules.

## <a id="d30"></a>📜 D30: Reading the configuration

**Chosen:** reuse `CaptureSource._config()` · **Where:** [`src/hscaffold/module/adoption/screen/spec/source/source.py:47-65`](../../../src/hscaffold/module/adoption/screen/spec/source/source.py#L47-L65) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | One reader and one error mapping | Depends on a base helper; a broken file raises a capture error |
| Load again with own mapping | Own error family | Duplicate logic |

**Trade-off:** a capture-named error.

**Revisit when:** a shared reader of the configuration exists.

## <a id="d31"></a>📜 D31: Non-ASCII text in the record

**Chosen:** `ensure_ascii=False` · **Where:** [`src/hscaffold/module/adoption/screen/spec/record/record.py:97`](../../../src/hscaffold/module/adoption/screen/spec/record/record.py#L97) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Readable, as the inventory file does | Routes stay readable | Not pure ASCII |
| Default, as the screenshot manifest does | Pure ASCII | Escaped routes |

**Trade-off:** UTF-8 file.

**Revisit when:** the repository settles one convention.

## <a id="d32"></a>📜 D32: What the digest hashes

**Chosen:** raw bytes with `hashlib`, sharing only the prefix · **Where:** [`src/hscaffold/module/adoption/screen/spec/record/record.py:109-139`](../../../src/hscaffold/module/adoption/screen/spec/record/record.py#L109-L139) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Raw bytes | Needed for screenshots; follows the interface | A line-ending change changes the digest |
| `TextFile.digest` | Ignores line ends | Cannot hash images |

**Trade-off:** a redraw after a line-ending change, for example across platforms.

**Revisit when:** that causes proposals on a second machine.

## <a id="d33"></a>📜 D33: Mark and source syntax in the brief

**Chosen:** class constants filled into placeholders · **Where:** [`src/hscaffold/module/adoption/screen/spec/brief/brief.py:30-35`](../../../src/hscaffold/module/adoption/screen/spec/brief/brief.py#L30-L35) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Constants | Follows the interface | The check side holds its own copy of the syntax |
| Written in the template | Readable | Data in two forms |
| Share a constant with the check | One definition | Not what the interface listed |

**Trade-off:** two copies that must agree.

**Revisit when:** the syntax changes.

## <a id="d34"></a>📜 D34: The retry brief

**Chosen:** append the finding lines, explained by the template · **Where:** [`src/hscaffold/module/adoption/screen/spec/brief/brief.py:82-94`](../../../src/hscaffold/module/adoption/screen/spec/brief/brief.py#L82-L94) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Lines only | No prose in Python, one template | The first brief holds the paragraph about refusals too |
| A heading sentence in Python | Clearer first brief | Prose in Python |
| A second template | Clean | Two files to keep |

**Trade-off:** a paragraph with nothing below it on the first run.

**Revisit when:** agents misread it.

## <a id="d35"></a>📜 D35: Delimiting the page template in the brief

**Chosen:** two horizontal rules · **Where:** [`src/hscaffold/conf/templates/adoption/screen/brief.md:26-32`](../../../src/hscaffold/conf/templates/adoption/screen/brief.md#L26-L32) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Rules | Holds templates with fences | Weaker if the template holds rules |
| Code fence | Strong | Breaks on fences inside |
| No delimiter | Simple | Template read as instruction |

**Trade-off:** a weaker boundary.

**Revisit when:** a template holds rules.

## <a id="d36"></a>📜 D36: What the step passes to the drawing

**Chosen:** root and console only · **Where:** [`src/hscaffold/module/adoption/draw/step/step.py:62`](../../../src/hscaffold/module/adoption/draw/step/step.py#L62) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Defaults | Thin step, as the interface states | The flow registry does not load the adapter |
| Pick an adapter from the registry | Uses the flow's registry | More logic in the step |

**Trade-off:** its own adapter lookup.

**Revisit when:** the flow must inject adapters.

## <a id="d37"></a>📜 D37: Holding the step's results

**Chosen:** copy the list · **Where:** [`src/hscaffold/module/adoption/draw/step/step.py:64`](../../../src/hscaffold/module/adoption/draw/step/step.py#L64) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy | Independent of the drawing object | A shallow copy |
| Expose the drawing's list, or keep the object | No copy | Coupled lifetime |

**Trade-off:** negligible.

**Revisit when:** never.

## <a id="d38"></a>📜 D38: Valid input of the model tests

**Chosen:** a module function, one field overridden per bad case · **Where:** [`tests/model/module/adoption/screen/draft/record/entry/test_entry.py:23`](../../../tests/model/module/adoption/screen/draft/record/entry/test_entry.py#L23) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Function | Valid input stated once; matches the inventory tests | Not a fixture |
| Fixtures | pytest style | Differs from neighbours |
| Full model in each test | Explicit | Much repetition |

**Trade-off:** none of note.

**Revisit when:** never.

## <a id="d39"></a>📜 D39: Testing that required fields are refused

**Chosen:** `model_validate({})` · **Where:** [`tests/model/module/adoption/screen/draft/finding/test_finding.py:30`](../../../tests/model/module/adoption/screen/draft/finding/test_finding.py#L30) and [`tests/model/module/adoption/screen/draft/record/entry/test_entry.py:37`](../../../tests/model/module/adoption/screen/draft/record/entry/test_entry.py#L37) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Validation | Passes mypy without suppression; used by most model tests | Not the constructor |
| Empty call with a type ignore | Tests the constructor | Suppresses a check |
| Give the fields defaults | No error to silence | Breaks the pinned interface |

**Trade-off:** the same error through another door.

**Revisit when:** never.

## <a id="d40"></a>📜 D40: Proving that only one cell changes

**Chosen:** compare line by line, require one changed line with exact bytes · **Where:** [`tests/module/spec/coverage/file/test_file.py:190-200`](../../../tests/module/spec/coverage/file/test_file.py#L190-L200) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Line comparison | No repeated link text | Relies on LF splitting |
| Hand-built expected file | Complete | Repeats the row's link |
| Read back through `rows()` | Short | Does not prove other bytes stay |

**Trade-off:** CRLF is not covered.

**Revisit when:** the CRLF case is added.

## <a id="d41"></a>📜 D41: Where the cover tests go

**Chosen:** the existing `TestFile` with real files · **Where:** [`tests/module/spec/coverage/file/test_file.py:26-32`](../../../tests/module/spec/coverage/file/test_file.py#L26-L32) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing class | Real files in the real format | Longer class |
| Hand-written text | Precise | May drift from the format |
| A second test file | Shorter | One test class per subject is the rule |

**Trade-off:** size.

**Revisit when:** the folder is split.

## <a id="d42"></a>📜 D42: Building test projects

**Chosen:** reuse helpers of the screen and capture step tests · **Where:** [`tests/module/adoption/screen/spec/source/test_source.py:22`](../../../tests/module/adoption/screen/spec/source/test_source.py#L22) and [`tests/module/adoption/draw/step/test_step.py:16`](../../../tests/module/adoption/draw/step/test_step.py#L16) · **Source:** K03, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | No duplication; capture source tests already do it | Depends on another folder |
| A local builder | Independent | Duplicated setup, outside K03's files |

**Trade-off:** coupling.

**Revisit when:** those helpers change shape.

## <a id="d43"></a>📜 D43: Precision of the record tests

**Chosen:** exact bytes and exact SHA-256 · **Where:** [`tests/module/adoption/screen/spec/record/test_record.py:52-97`](../../../tests/module/adoption/screen/spec/record/test_record.py#L52-L97) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact | Pins determinism (NFR-REL-01) and hash order | Strict on JSON layout |
| Round trip and prefix | Loose | Misses a change of order |

**Trade-off:** brittleness.

**Revisit when:** the format changes.

## <a id="d44"></a>📜 D44: Proving the brief holds no file contents

**Chosen:** write a secret-bearing file and change into its folder · **Where:** [`tests/module/adoption/screen/spec/brief/test_brief.py:73-79`](../../../tests/module/adoption/screen/spec/brief/test_brief.py#L73-L79) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Real file and `chdir` | Catches reading relative paths | Misses another root |
| Check there is no root argument | Trivial | Proves little |

**Trade-off:** partial proof.

**Revisit when:** `drawing_brief` takes a root.

## <a id="d45"></a>📜 D45: An unwritable record

**Chosen:** a file where a parent folder should be · **Where:** [`tests/module/adoption/screen/spec/record/test_record.py:82-83`](../../../tests/module/adoption/screen/spec/record/test_record.py#L82-L83) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Blocking file | Works on every platform and as root | Only folder creation fails |
| `chmod` | Tests the write | Fails as root and on Windows |

**Trade-off:** one path covered.

**Revisit when:** never.

## <a id="d46"></a>📜 D46: The template used by the page tests

**Chosen:** the shipped screen template with icons filled · **Where:** [`tests/module/adoption/screen/spec/page/test_page.py:64-65`](../../../tests/module/adoption/screen/spec/page/test_page.py#L64-L65) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Shipped template | Real template, no project set-up | The override merge is not exercised |
| `SpecScreenTemplate().text()` on a project | Exercises the merge | Needs a configuration with a GUI |
| Hand-written | Stable | Not the real one |

**Trade-off:** override not covered here.

**Revisit when:** overrides break a drawn page.

## <a id="d47"></a>📜 D47: Testing `statement_lines`

**Chosen:** one exact list on one hand-written page · **Where:** [`tests/module/adoption/screen/spec/page/test_page.py:118-119`](../../../tests/module/adoption/screen/spec/page/test_page.py#L118-L119) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ One assertion | Covers every exclusion and the numbering | A failure names lines, not the rule |
| One test per kind of line | Clear failures | More code |

**Trade-off:** diagnosis.

**Revisit when:** the parser gains rules.

## <a id="d48"></a>📜 D48: Asserting causes

**Chosen:** `DraftCause` members · **Where:** [`tests/module/adoption/screen/spec/check/test_check.py:11`](../../../tests/module/adoption/screen/spec/check/test_check.py#L11) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Enum members | Typed and pinned by the brief | Collection needs the models of K09 |
| String values | Only the check module missing | Untyped |

**Trade-off:** order of tasks.

**Revisit when:** never.

## <a id="d49"></a>📜 D49: The template of the check tests

**Chosen:** a small inline template of three sections · **Where:** [`tests/module/adoption/screen/spec/check/test_check.py:19`](../../../tests/module/adoption/screen/spec/check/test_check.py#L19) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline | Exact line numbers, stable | Shipped template not exercised |
| Render the shipped one | Real | Tests change with it |

**Trade-off:** coverage of the real template sits in the acceptance tests.

**Revisit when:** those tests are removed.

## <a id="d50"></a>📜 D50: Refused path cases

**Chosen:** real targets exist, including a file whose name holds a backslash · **Where:** [`tests/module/adoption/screen/spec/check/test_check.py:113`](../../../tests/module/adoption/screen/spec/check/test_check.py#L113) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing files | Each case fails only for the path rule | Name legal only on POSIX, though NFR-PLAT-01 asks for Windows too |
| Missing files | Portable | A case could pass for the wrong reason |

**Trade-off:** that case would not run on Windows.

**Revisit when:** the tests run on Windows.

## <a id="d51"></a>📜 D51: Proving the check writes nothing

**Chosen:** compare mtime and bytes of every path · **Where:** [`tests/module/adoption/screen/spec/check/test_check.py:47`](../../../tests/module/adoption/screen/spec/check/test_check.py#L47) and [`tests/module/adoption/screen/spec/check/test_check.py:177-181`](../../../tests/module/adoption/screen/spec/check/test_check.py#L177-L181) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ mtime and bytes | Catches a same-content rewrite without permissions | A walk before and after |
| List of paths | Cheap | Misses rewrites |
| Read-only tree | Strict | Depends on permissions |

**Trade-off:** negligible.

**Revisit when:** never.

## <a id="d52"></a>📜 D52: The stand-in tool of the agent tests

**Chosen:** subclass `StandInAiToolAdapter` and override the headless command · **Where:** [`tests/module/adoption/screen/spec/agent/stand_in_tool.py:15`](../../../tests/module/adoption/screen/spec/agent/stand_in_tool.py#L15) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing stand-in | Real output reader, exit code and result parsing | Tied to an orchestrator test class |
| Subclass `AiToolAdapter` | Independent | Rewrites the reader |
| Subclass the fake of the contract suite | As the mock-up stand-in | Less of the real reader |

**Trade-off:** coupling.

**Revisit when:** that stand-in changes.

## <a id="d53"></a>📜 D53: The stand-in process

**Chosen:** an inline script run with `python -c` · **Where:** [`tests/module/adoption/screen/spec/agent/stand_in_tool.py:55`](../../../tests/module/adoption/screen/spec/agent/stand_in_tool.py#L55) and [`tests/module/adoption/screen/spec/drawing/stand_in_tool.py:26`](../../../tests/module/adoption/screen/spec/drawing/stand_in_tool.py#L26) · **Source:** K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline | One file, behaviour in one place | Built from strings and not linted |
| A separate script | Linted | A file the brief did not list |

**Trade-off:** no lint on the script.

**Revisit when:** the script grows.

## <a id="d54"></a>📜 D54: Testing the timeout

**Chosen:** a real sleeping process with the timeout set to 1 s · **Where:** [`tests/module/adoption/screen/spec/agent/test_agent.py:130-131`](../../../tests/module/adoption/screen/spec/agent/test_agent.py#L130-L131) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Real timeout | Exercises the real path | About one second |
| Stand-in raises `SEAgentTimeout` | Instant | Skips the path |
| Untested | Nothing to run | A gap |

**Trade-off:** test time.

**Revisit when:** never.

## <a id="d55"></a>📜 D55: Testing the tool choice

**Chosen:** the real `AdapterLookup` and a validated configuration · **Where:** [`tests/module/adoption/screen/spec/agent/test_agent.py:144`](../../../tests/module/adoption/screen/spec/agent/test_agent.py#L144) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Real | Real behaviour | Depends on the claude-code and codex adapters |
| Stand-in lookup | Isolated | Proves less |

**Trade-off:** registry dependency.

**Revisit when:** those adapters leave.

## <a id="d56"></a>📜 D56: Choosing the answers of the drawing stand-in

**Chosen:** a call counter in a file outside the project · **Where:** [`tests/module/adoption/screen/spec/drawing/stand_in_tool.py:31-33`](../../../tests/module/adoption/screen/spec/drawing/stand_in_tool.py#L31-L33) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Counter | Also proves retry and no redraw; a counter inside would trigger the write refusal | Depends on screens drawn in inventory order |
| One tool per call | Simple | Cannot span a run |
| By the prompt's content | Order-free | Fragile |

**Trade-off:** order dependency.

**Revisit when:** screens are drawn in parallel.

## <a id="d57"></a>📜 D57: The sample project

**Chosen:** subclass `CheckProject` with a screens folder · **Where:** [`tests/module/adoption/screen/spec/drawing/drawing/helpers.py:40-44`](../../../tests/module/adoption/screen/spec/drawing/drawing/helpers.py#L40-L44) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass | A tree already known to pass `SpecCheck` | Coupled to another test package |
| Own tree | Independent | Duplicate set-up |

**Trade-off:** coupling.

**Revisit when:** `CheckProject` changes.

## <a id="d58"></a>📜 D58: The annotation of `FOLDERS`

**Chosen:** a plain `Dict`, as the base declares it · **Where:** [`tests/module/adoption/screen/spec/drawing/drawing/helpers.py:44`](../../../tests/module/adoption/screen/spec/drawing/drawing/helpers.py#L44) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain `Dict` | mypy accepts it; no shared helper changes | No class constant marker |
| `ClassVar` on [`tests/module/spec/check/helpers.py:50`](../../../tests/module/spec/check/helpers.py#L50) | Correct marker | Not a file of the task; subclasses reassign it on instances |
| A second attribute, or a type ignore | Keeps a marker | More overrides, or a suppression |

**Trade-off:** the marker.

**Revisit when:** the base is annotated.

## <a id="d59"></a>📜 D59: The registry test

**Chosen:** check the step's class name and module · **Where:** [`tests/model/module/adoption/step/test_enums.py:43-46`](../../../tests/model/module/adoption/step/test_enums.py#L43-L46) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Name and module | The enum tests collect before the module exists; follows the capture test | Weaker than identity |
| Import and compare with `is` | Stronger | Collection fails early |

**Trade-off:** slight weakness.

**Revisit when:** never.

## <a id="d60"></a>📜 D60: Fixtures of the draw step test

**Chosen:** no keyring or credential fixtures and no server · **Where:** [`tests/module/adoption/draw/step/test_step.py:24-34`](../../../tests/module/adoption/draw/step/test_step.py#L24-L34) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ None | Less set-up; the two cases stop earlier | A step that read credentials would not be isolated |
| Copy the capture autouse fixtures | Isolation | Set-up nothing uses |

**Trade-off:** isolation.

**Revisit when:** the test reaches an account.

## <a id="d61"></a>📜 D61: Where `cover` is documented

**Chosen:** a paragraph after the numbered steps · **Where:** [`src/hscaffold/module/spec/README.md:1180`](../../../src/hscaffold/module/spec/README.md#L1180) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Paragraph | Step numbers and cross references stay | Outside the flow |
| A numbered step with renumbering | In the flow | Renumbers later steps |
| Under the coverage table | Near the data | Away from the mechanism |

**Trade-off:** placement.

**Revisit when:** the section is rewritten.

## <a id="d62"></a>📜 D62: Documenting the brief template

**Chosen:** one table row per folder · **Where:** [`src/hscaffold/conf/README.md:265`](../../../src/hscaffold/conf/README.md#L265) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Row | Matches the table | Long row |
| A sub-section | Room for prose | Breaks the pattern |
| Mention in the templates catalogue row | No new row | Hidden |

**Trade-off:** length.

**Revisit when:** the folder gains templates.

## <a id="d63"></a>📜 D63: Describing the coverage cell

**Chosen:** say where the page ID goes · **Where:** [`src/hscaffold/module/adoption/README.md:403-404`](../../../src/hscaffold/module/adoption/README.md#L403-L404) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Describe it | Reviewers see where the link lives | Must follow `cover`; its wording of the mark is wrong (follow-up) |
| Leave undescribed, or only in the model README | Nothing to keep | The link is hidden |

**Trade-off:** upkeep.

**Revisit when:** the follow-up rewords it.

## <a id="d64"></a>📜 D64: Placing the draft models' text

**Chosen:** an unnumbered bold-led paragraph after the import diagram · **Where:** [`src/hscaffold/model/module/adoption/README.md:430`](../../../src/hscaffold/model/module/adoption/README.md#L430) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Paragraph | Each diagram keeps its own text | Outside the numbered list |
| Numbered step 14 | In the list | The diagram would seem to describe drafts |
| New heading | Findable | Another heading |

**Trade-off:** placement.

**Revisit when:** the section is restructured.

## <a id="d65"></a>📜 D65: The Structure trees

**Chosen:** add the screen folders to both READMEs · **Where:** [`src/hscaffold/module/adoption/README.md:725`](../../../src/hscaffold/module/adoption/README.md#L725) and [`src/hscaffold/model/module/adoption/README.md:542`](../../../src/hscaffold/model/module/adoption/README.md#L542) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Add them, the missing ones too | Shows what the draw step depends on | Longer section |
| Only the new folders | Short | Leaves a gap |
| Leave the trees | No work | Out of date |

**Trade-off:** length.

**Revisit when:** never.

## <a id="d66"></a>📜 D66: A broken link found on the way

**Chosen:** fix it in the module README · **Where:** [`src/hscaffold/module/adoption/README.md:517`](../../../src/hscaffold/module/adoption/README.md#L517) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Fix | One path, in a file the task owns | No test covers links; checked by a script run in the task |
| Leave or exclude it | Stays in scope | A dead link |

**Trade-off:** a change outside the subject.

**Revisit when:** never.

## <a id="d67"></a>📜 D67: A race in the process watcher of the capture tests

**Chosen:** keep, for each pid, every distinct command line seen · **Where:** [`tests/module/adoption/capture/step/step/helpers.py:238-248`](../../../tests/module/adoption/capture/step/step/helpers.py#L238-L248) · **Source:** plan, task K20, added with the person's approval

`watched_processes()` samples the child processes every 10 ms. It used to overwrite each process's description at each sample. As [PLAN.md](PLAN.md) explains, a process that is exiting can still give its name while `cmdline()` returns an empty list, so the last sample could drop the port and fail the assertion at [`tests/module/adoption/capture/step/step/test_cleanup.py:35`](../../../tests/module/adoption/capture/step/step/test_cleanup.py#L35).

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep every distinct line | A later, emptier sample can no longer erase the port; the return type is unchanged, so no caller changes; no assertion changes | The description is now several lines joined, not one command line |
| Wait for the process | The assertions could read a settled process | The exiting process is the one that loses its command line, so waiting cannot bring it back |
| Retry the assertion | No change to the helper | The description already overwritten stays lost |

**Trade-off:** the helper belongs to T7.09, already merged, and T7.10 changes it because its full-suite check failed on it.

**Revisit when:** a test needs the latest command line of a process rather than all those seen.

## 🧐 Assumptions behind the choices

- The full suite that the K20 worker did not run was run afterwards by `checks.py` and passed: supports [D67](#d67).
- A read-only agent whose answer the engine checks and writes is the stricter reading of the roadmap and UC-F10-08: supports [D1](#d1).
- No command is built, the drawing being the DRAW step of `adopt`, since `hscaffold spec gui draw` is only Proposed: supports [D2](#d2).
- A drawn page is never changed and a new draft becomes a proposal in the retro-specs folder, which keeps the P3 ID check green (UC-F10-08, Proposed): supports [D4](#d4).
- Only AI tools of project scope draw screens, with a skeleton otherwise, as the narrower choice: supports [D5](#d5) and [D26](#d26).
