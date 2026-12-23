# 🎫 T3.38: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A semantic check asks and never changes a page ([BR-F4-08](../../specs/02-functional/f04-specifications/business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)), and nothing is written without approval ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)).
- An unanswered usage or duplicate finding fails the check ([D58](../../specs/06-decisions/product/d58-an-unclear-persona-or-entity-refuses-the-change.md)).
- IDs never change and are never reused ([BR-F4-02](../../specs/02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).
- The existing tests pass as they are (acceptance criterion 13 of [TICKET.md](TICKET.md)), and the checks of 1,000 pages end in under 10 seconds (proposed, [performance](../../specs/05-non-functional/performance.md)).
- One class per file, Pydantic models with their own exceptions, `match` on enums, no `Any` ([AGENT.md](../../../AGENT.md)).
- `harness.yaml` has no key for these checks, and [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) was held by another ticket ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | One option with several edits | `more_edits` list | One edit per question | A larger option model |
| [📜 D2](#d2) | What a merge does | Move citations only | Delete the merged page | A later usage question |
| [📜 D3](#d3) | Dump of an empty `more_edits` | Left out | Always written | A custom serialiser |
| [📜 D4](#d4) | Writing several pages | `apply_all` through `replace_all` | Loop and restore | Failing page not named |
| [📜 D5](#d5) | Order of edits in a page | Original lines, one slot each | Last line first | Pages held in memory |
| [📜 D6](#d6) | `apply` and `apply_all` | Shared helpers | `apply` calls `apply_all` | Two write paths |
| [📜 D7](#d7) | Confirming one or many edits | Always `apply_all` | Branch on the count | One edit uses `replace_all` |
| [📜 D8](#d8) | Exit code in the summary | `refusals` callable on `settle` | Move the summary | Refusals computed twice |
| [📜 D9](#d9) | Which answers refuse | `match` on the answer | `is_closed` | A longer method |
| [📜 D10](#d10) | Writing the refusals | Separate lines after `settle` | Fold into the report | Two result lines |
| [📜 D11](#d11) | Running the checks | On by default | Only when passed | No switch off |
| [📜 D12](#d12) | Configuration keys | Not read | Wire them now | Share fixed at 0.8 |
| [📜 D13](#d13) | JSON output | Shape unchanged | Add the refusals | Refusals shown by exit code |
| [📜 D14](#d14) | When a question returns | T3.32's question key | Track every page concerned | An approximation |
| [📜 D15](#d15) | Base of the field share | The larger page | The smaller page | Fewer pairs |
| [📜 D16](#d16) | What counts as a use | Use cases and rules | Any citation | Screens do not count |
| [📜 D17](#d17) | The out-of-scope mark | README heading | A mark on the page | Narrow reading |
| [📜 D18](#d18) | Reading citations | Inverted index | Scan per query | Late pages not seen |
| [📜 D19](#d19) | Citations under "Out of scope" | Graph plus headings | `sections()` and a pattern | Line range logic |
| [📜 D20](#d20) | Page name from a title | Strip word by word | One pattern | A glued icon stays |
| [📜 D21](#d21) | Sharing the graph in usage | One per call | One on the instance | Rebuilt each run |
| [📜 D22](#d22) | No use case page | Return early | Run the IDs check first | Broken pages unnamed here |
| [📜 D23](#d23) | Skipped notice | Persona and entity pages | Every failing page | Differs from contradiction |
| [📜 D24](#d24) | Name and alias matching | Map of keys | All pairs | Extra bookkeeping |
| [📜 D25](#d25) | Field matching | Intersect every pair | Inverted index | Quadratic |
| [📜 D26](#d26) | Persona use case matching | Group by exact set | All pairs | Only identical sets |
| [📜 D27](#d27) | Reading the glossary | At each call | Cache | Parsed twice |
| [📜 D28](#d28) | Agent input | Two whole pages | Excerpts | Large prompts |
| [📜 D29](#d29) | End of the prompt | A fixed closing line | Strip the pages | One extra line |
| [📜 D30](#d30) | Rewriting citations | By position in the masked line | Regex on the raw line | Split links missed |
| [📜 D31](#d31) | Alias edit | One cell of the row | Rebuild the row | Relies on table layout |
| [📜 D32](#d32) | Finding a page | One `_document` helper that raises | Return `Optional` | Linear lookup |
| [📜 D33](#d33) | Reason texts | `match` per reason | A dictionary | More lines |
| [📜 D34](#d34) | Path and ID validators | Written in each | One shared | Repetition |
| [📜 D35](#d35) | Serialiser typing | As `GitConfig` | Pydantic wrapper type | None noted |
| [📜 D36](#d36) | Model README | New pair section | Fold into clarification | A longer page |
| [📜 D37](#d37) | Module README diagrams | Two, one per check | One combined | Some duplication |
| [📜 D38](#d38) | Refusal rule in the README | One section | In each check | A cross-reference |
| [📜 D39](#d39) | Structure listing | Entries in the tree | A table | Longer tree |
| [📜 D40](#d40) | The existing fixture | Cite U01 | Change the sections | An existing helper edited |
| [📜 D41](#d41) | Model tests | Extend and pin | Leave as is | Stricter tests |
| [📜 D42](#d42) | Test typing fixes | Narrow annotations and ignores | Change the model | One ignore |
| [📜 D43](#d43) | Write failure in tests | Read-only folder | Stand-in writer | Skips as root |
| [📜 D44](#d44) | Invalid edit position | First and last | Last only | Twice the cases |
| [📜 D45](#d45) | Merge test helpers | In the test class | Extend `helpers.py` | Methods in the class |
| [📜 D46](#d46) | Trees in graph and scope tests | Private helpers | Shared fixtures | Repeated helper |
| [📜 D47](#d47) | Page order in tests | Reversed | Read order | Differs from production |
| [📜 D48](#d48) | Usage test project | One builder class | Reuse another | More set-up lines |
| [📜 D49](#d49) | Failing IDs in tests | Real `SpecIdCheck` | A stand-in | Depends on its rules |
| [📜 D50](#d50) | Candidate test trees | Minimal real pages | Full project or memory | Pages not fully valid |
| [📜 D51](#d51) | Field and speed tests | Narrow scope | Include reading | Citation lookup not loaded |
| [📜 D52](#d52) | Extra candidate tests | Added | Brief only | More tests |
| [📜 D53](#d53) | Stand-in AI tool | Reuse the engine's | A new adapter | Cross-folder helper |
| [📜 D54](#d54) | Duplicate test method | Real trees and pairs | Hand-built objects | Failures cascade |
| [📜 D55](#d55) | Privacy assertion | All DEBUG records | By review | Also covers the engine |
| [📜 D56](#d56) | Refusal tests | End to end, real record | Unit tests | No isolated `refusals()` test |

## <a id="d1"></a>📜 D1: How one option changes several lines

**Chosen:** `ClarificationOption.more_edits` · **Where:** [`src/hscaffold/model/module/spec/clarification/option/option.py:57`](../../../src/hscaffold/model/module/spec/clarification/option/option.py#L57) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A list beside `edit` | Existing records keep their shape | Two places hold edits |
| One edit per question | No model change | A merge would take several approvals and could stop half done |

**Trade-off:** a little more model for one approval of a whole merge (UC-F4-12 A6).

**Revisit when:** an option needs an edit that is not a line change, such as deleting a page.

## <a id="d2"></a>📜 D2: What a merge does

**Chosen:** move every citation and link to the first page by path, and leave the other page · **Where:** [`src/hscaffold/module/spec/duplicate/edit/edit.py:137`](../../../src/hscaffold/module/spec/duplicate/edit/edit.py#L137) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Move citations only | No ID is renamed or reused (BR-F4-02); an edit is a line change | The next run asks about the uncited page |
| Also delete the merged page | No follow-up question | An option cannot delete a page |

**Trade-off:** the person handles the leftover page through the usage question. A review follow-up asks to say so.

**Revisit when:** edits can remove a file.

## <a id="d3"></a>📜 D3: How an empty `more_edits` is dumped

**Chosen:** a wrap serialiser drops the key · **Where:** [`src/hscaffold/model/module/spec/clarification/option/option.py:186-203`](../../../src/hscaffold/model/module/spec/clarification/option/option.py#L186-L203) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Serialiser on the model | Records and JSON unchanged, no caller changes | Custom code on the model |
| `exclude_defaults` or `exclude_none` at each dump | Standard Pydantic | Every caller must remember |
| `Optional[List]` defaulting to `None` | No serialiser if nulls are excluded | Still needs the exclusion, and two empty values |

**Trade-off:** one method for an unchanged file format.

**Revisit when:** the format is versioned.

## <a id="d4"></a>📜 D4: How several pages are written

**Chosen:** `TextFile.replace_all` · **Where:** [`src/hscaffold/module/spec/clarification/edit/edit.py:213`](../../../src/hscaffold/module/spec/clarification/edit/edit.py#L213) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `replace_all` | Reuses tested all-or-none logic | The restore writes in place, and the failing page is not named |
| Loop over `replace` and restore bytes | Could name the page | New restore code to test |

**Trade-off:** a less precise message for no new write code.

**Revisit when:** a person needs to know which page failed.

## <a id="d5"></a>📜 D5: Order of several edits on one page

**Chosen:** group by page, apply each to the original list of lines · **Where:** [`src/hscaffold/module/spec/clarification/edit/edit.py:114`](../../../src/hscaffold/module/spec/clarification/edit/edit.py#L114) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ A multi-line `after` stays in one slot | No offset arithmetic | Pages held in memory |
| Apply from last line to first | Simple | Depends on order |
| Recompute offsets | General | More arithmetic |

**Trade-off:** memory for simplicity, small at specification sizes.

**Revisit when:** pages become very large.

## <a id="d6"></a>📜 D6: How `apply` relates to `apply_all`

**Chosen:** shared `_located`, `_parts` and `_change` · **Where:** [`src/hscaffold/module/spec/clarification/edit/edit.py:171`](../../../src/hscaffold/module/spec/clarification/edit/edit.py#L171) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared checks, two writes | One copy of the checks, unchanged `apply` behaviour | Two write paths |
| `apply` calls `apply_all([edit])` | One path | Changes `apply`'s write and message |
| Leave `apply` as it was | No risk to it | Duplicated checks |

**Trade-off:** two write paths to keep in step.

**Revisit when:** `apply` has no caller of its own.

## <a id="d7"></a>📜 D7: What a confirmation calls

**Chosen:** `_confirm` takes a sequence and always calls `apply_all` · **Where:** [`src/hscaffold/module/spec/clarification/clarification.py:266`](../../../src/hscaffold/module/spec/clarification/clarification.py#L266) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Always `apply_all` | One path in the flow, free text included | A single edit goes through `replace_all` |
| `apply` for one edit | Old behaviour for single edits | A branch to test |

**Trade-off:** a changed write for single edits.

**Revisit when:** the two writes behave differently for the person.

## <a id="d8"></a>📜 D8: Which exit code the summary shows

**Chosen:** `settle` takes an optional `refusals` callable · **Where:** [`src/hscaffold/module/spec/clarification/clarification.py:415-449`](../../../src/hscaffold/module/spec/clarification/clarification.py#L415-L449) · **Source:** review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ A callable | The rule stays in one place; other callers unchanged | `refusals()` runs twice |
| `SpecCheck` calls `write_summary` itself | Computed once | Touches files outside the fix |
| Pass the refusing checks to `settle` | One computation | The rule would be repeated in the flow |

**Trade-off:** a duplicate DEBUG line, listed as a follow-up.

**Revisit when:** `settle` can return the refused list.

## <a id="d9"></a>📜 D9: Which answers refuse

**Chosen:** `match` on the answer: none or `skip` refuses, `keep` passes, a number refuses only if its option is free · **Where:** [`src/hscaffold/module/spec/check/check.py:325-349`](../../../src/hscaffold/module/spec/check/check.py#L325-L349) · **Source:** K16, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `match` | Follows AGENT.md on enums and D58 | Longer |
| Reuse `is_closed` | No new rule | An unconfirmed edit option is not closed but is a clear answer |
| One comprehension | Short | Does not branch on the enum with `match` |

**Trade-off:** a second notion of "answered" beside `is_closed`.

**Revisit when:** D58 and `is_closed` are aligned.

## <a id="d10"></a>📜 D10: How refusals are written

**Chosen:** lines built with their result line, written after `settle` · **Where:** [`src/hscaffold/module/spec/check/check.py:351`](../../../src/hscaffold/module/spec/check/check.py#L351) · **Source:** K16, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate writer | `write_report`, `write_json` and the JSON shape unchanged; refusals are known only after `settle` | A second result line |
| Fold into `write_report` | One result | The report precedes the answers |
| Add as `SpecFinding`s | One list | Changes the structural findings |

**Trade-off:** the screen may show `Exit code 0` then `Exit code 1`, listed as a follow-up.

**Revisit when:** the owner confirms a new wording for S-F4-01.

## <a id="d11"></a>📜 D11: Whether the checks run by default

**Chosen:** both run by default in `SpecCheck` · **Where:** [`src/hscaffold/module/spec/check/check.py:103-105`](../../../src/hscaffold/module/spec/check/check.py#L103-L105) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ On by default | UC-F4-12's trigger is `spec check`; command layer unchanged | Every flow building `SpecCheck` runs them |
| Only when passed in | No surprise for existing projects | The use case would not be delivered |

**Trade-off:** projects with uncited pages now fail until answered.

**Revisit when:** `specs.checks` is read.

## <a id="d12"></a>📜 D12: Whether to read configuration keys

**Chosen:** neither `specs.checks` nor `specs.duplicates` is read; the share is a `ClassVar` · **Where:** [`src/hscaffold/module/spec/duplicate/candidate/candidate.py:38`](../../../src/hscaffold/module/spec/duplicate/candidate/candidate.py#L38) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Not read | `harness.yaml` has no key, and `app.yaml` was held by T5.15; the roadmap row does not ask | No switch off, share fixed |
| Add the keys | Matches UC-F4-12 and D58 | Outside the ticket's files |

**Trade-off:** a recorded gap.

**Revisit when:** the configuration key is wired.

## <a id="d13"></a>📜 D13: The JSON output

**Chosen:** the shape of T3.32 stays; only the exit code changes · **Where:** [`src/hscaffold/module/spec/check/check.py:406-409`](../../../src/hscaffold/module/spec/check/check.py#L406-L409) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Unchanged shape | Existing readers keep working | A reader derives the refused ones |
| Add a refusals list | Explicit | Changes a published shape that no criterion asks for |

**Trade-off:** less explicit output.

**Revisit when:** a consumer needs the refused list.

## <a id="d14"></a>📜 D14: When a question is asked again

**Chosen:** T3.32's key: finding text plus the digest of the title line · **Where:** [`src/hscaffold/module/spec/clarification/clarification.py:397-409`](../../../src/hscaffold/module/spec/clarification/clarification.py#L397-L409) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing key | No record change | Only approximates "until a page concerned changes" |
| Digest every page concerned | Exact | A change to the shared record |

**Trade-off:** an edit that leaves the title line and finding unchanged does not reopen a question.

**Revisit when:** a stale answer is met in practice.

## <a id="d15"></a>📜 D15: What the 80 % share is measured against

**Chosen:** the field count of the larger page · **Where:** [`src/hscaffold/module/spec/duplicate/candidate/candidate.py:137`](../../../src/hscaffold/module/spec/duplicate/candidate/candidate.py#L137) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Larger page | Each page shares at least 80 %; stricter for a check that refuses | A small page inside a large one is missed |
| Smaller page | Finds subsets | More refusals of distinct entities |

**Trade-off:** fewer pairs.

**Revisit when:** the owner states the base.

## <a id="d16"></a>📜 D16: What counts as a use

**Chosen:** citations from use cases and business rules · **Where:** [`src/hscaffold/module/spec/usage/usage.py:45`](../../../src/hscaffold/module/spec/usage/usage.py#L45) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `uc` and `br` | BR-F4-13 and its examples | A page used only by a screen or flow is asked about |
| Any citation | Fewer questions | Against BR-F4-13 |

**Trade-off:** the rule is followed as written.

**Revisit when:** BR-F4-13 changes.

## <a id="d17"></a>📜 D17: How a page is marked out of scope

**Chosen:** its ID is cited under an "Out of scope" heading of a README · **Where:** [`src/hscaffold/module/spec/usage/scope/scope.py:85`](../../../src/hscaffold/module/spec/usage/scope/scope.py#L85) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ README heading | The shipped README template has the section | Other marks are ignored |
| A mark on the page itself | Local | No specification gives a format |

**Trade-off:** the narrowest reading.

**Revisit when:** a format is specified.

## <a id="d18"></a>📜 D18: How `citers()` answers

**Chosen:** an inverted index built once · **Where:** [`src/hscaffold/module/spec/usage/graph/graph.py:42`](../../../src/hscaffold/module/spec/usage/graph/graph.py#L42) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Index | Each query is a lookup, suited to 700 pages | A page added later is not seen |
| Scan at each query | Always current | Cost per query grows with the tree |

**Trade-off:** add all pages before the first query.

**Revisit when:** a tree is edited while a graph lives.

## <a id="d19"></a>📜 D19: How the out-of-scope citations are read

**Chosen:** `CitationGraph.citations` filtered by the lines of the heading · **Where:** [`src/hscaffold/module/spec/usage/scope/scope.py:58`](../../../src/hscaffold/module/spec/usage/scope/scope.py#L58) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Graph and `headings()` | Code and comments excluded, one pattern | Line range logic |
| `sections()` and a search of the body | Short | Level two only, unmasked text |
| Pattern on the masked text between offsets | Exact | Repeats the pattern's use |

**Trade-off:** a small method of its own.

**Revisit when:** `sections()` covers all levels.

## <a id="d20"></a>📜 D20: How a name is read from a title

**Chosen:** drop leading words with no letter or digit, then the ID · **Where:** [`src/hscaffold/module/spec/usage/name/name.py:67`](../../../src/hscaffold/module/spec/usage/name/name.py#L67) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Word by word | Keeps a bracket or quote attached to the first word | Keeps an icon glued to it |
| One pattern stripping leading symbols and ID | Short | Removes such brackets and quotes |

**Trade-off:** glued icons stay.

**Revisit when:** titles with glued icons appear.

## <a id="d21"></a>📜 D21: How long the usage check keeps a graph

**Chosen:** one per `unused()` call, shared with `OutOfScope` · **Where:** [`src/hscaffold/module/spec/usage/usage.py:79`](../../../src/hscaffold/module/spec/usage/usage.py#L79) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Per call | Citations read once, no stale state | Not shared with the duplicate check |
| `OutOfScope` builds its own | Independent | Reads twice |
| Kept on the check | Reused | Could go stale |

**Trade-off:** sharing across checks is a follow-up.

**Revisit when:** one graph per run is built.

## <a id="d22"></a>📜 D22: What happens with no use case page

**Chosen:** return before the IDs check · **Where:** [`src/hscaffold/module/spec/usage/usage.py:80-82`](../../../src/hscaffold/module/spec/usage/usage.py#L80-L82) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Return early | No needless work or notice (A3) | A broken page goes unnamed by this check |
| Run `SpecIdCheck` first | Reports skipped pages | A notice for a check that does not run |

**Trade-off:** the structural IDs check still lists the page.

**Revisit when:** the use case changes A3.

## <a id="d23"></a>📜 D23: Which pages the usage notice names

**Chosen:** only the candidate persona and entity pages · **Where:** [`src/hscaffold/module/spec/usage/usage.py:91-94`](../../../src/hscaffold/module/spec/usage/usage.py#L91-L94) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Judged pages | Says what this check did not judge | Differs from `ContradictionCheck` |
| Every failing page | Consistent | Names unrelated pages |

**Trade-off:** notices differ between checks; the duplicate check's notice is a follow-up.

**Revisit when:** the notices are unified.

## <a id="d24"></a>📜 D24: How names and aliases are matched

**Chosen:** one map from name key to page positions · **Where:** [`src/hscaffold/module/spec/duplicate/candidate/candidate.py:106`](../../../src/hscaffold/module/spec/duplicate/candidate/candidate.py#L106) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Map | Cost grows with pages and aliases | Position bookkeeping |
| Compare every two pages | Simple | Quadratic |

**Trade-off:** an extra map.

**Revisit when:** no reason is known.

## <a id="d25"></a>📜 D25: How shared fields are found

**Chosen:** field sets built once, every two non-empty sets intersected · **Where:** [`src/hscaffold/module/spec/duplicate/candidate/candidate.py:123`](../../../src/hscaffold/module/spec/duplicate/candidate/candidate.py#L123) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Intersections | Simple; the speed test with 500 entities passes | Quadratic |
| Inverted index of fields | Skips pages sharing nothing | Near quadratic when every entity has an `id` |

**Trade-off:** quadratic growth.

**Revisit when:** projects go well past 500 entities.

## <a id="d26"></a>📜 D26: How personas sharing use cases are found

**Chosen:** group by the exact set of citing use case IDs · **Where:** [`src/hscaffold/module/spec/duplicate/candidate/candidate.py:142`](../../../src/hscaffold/module/spec/duplicate/candidate/candidate.py#L142) · **Source:** K13, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Grouping | Linear apart from the pairs found | Works only for identical, non-empty sets |
| Compare every two personas | Would allow a share | Quadratic |

**Trade-off:** matches the rule, which asks for identical sets.

**Revisit when:** the rule asks for a share.

## <a id="d27"></a>📜 D27: When the glossary aliases are read

**Chosen:** at each `aliases()` call, one notice if unreadable · **Where:** [`src/hscaffold/module/spec/duplicate/candidate/candidate.py:165`](../../../src/hscaffold/module/spec/duplicate/candidate/candidate.py#L165) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Each call | Pinned signatures hold, nothing stale, one notice (E2) | Rows parsed for personas and for entities |
| Cache on the instance | Parsed once | Could go stale |
| Read once in `candidates` and pass down | Parsed once | Changes the pinned signature |

**Trade-off:** a second parse.

**Revisit when:** the glossary becomes large.

## <a id="d28"></a>📜 D28: What the agent receives

**Chosen:** the full text of the two pages, answering a `same` boolean · **Where:** [`src/hscaffold/module/spec/duplicate/agent/agent.py:42-51`](../../../src/hscaffold/module/spec/duplicate/agent/agent.py#L42-L51) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Two whole pages | UC-F4-12 (proposed); same shape as the contradiction agent | Prompt grows with the pages |
| Names and fields only | Smaller | Against the use case; loses the description |

**Trade-off:** token cost per pair.

**Revisit when:** the owner settles the Proposed item.

## <a id="d29"></a>📜 D29: How the prompt ends

**Chosen:** a fixed line "End of the two pages." · **Where:** [`src/hscaffold/module/spec/duplicate/agent/agent.py:50`](../../../src/hscaffold/module/spec/duplicate/agent/agent.py#L50) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Closing line | `AgentRequest` strips the prompt, so it still equals `PROMPT.format` | One extra line |
| End with `{second}` | Shorter | A final newline would be stripped |
| Strip the pages first | Also equal | Alters the page texts |

**Trade-off:** one line.

**Revisit when:** the request stops stripping.

## <a id="d30"></a>📜 D30: How a merge rewrites a line

**Chosen:** replace by positions found in the masked line, right to left · **Where:** [`src/hscaffold/module/spec/duplicate/edit/edit.py:87`](../../../src/hscaffold/module/spec/duplicate/edit/edit.py#L87) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Positions | Code and comments untouched, as the graph counts | More code; a link split over two lines is not rewritten |
| Regex substitution on the raw line | Short | Rewrites code spans and comments |

**Trade-off:** split links are missed.

**Revisit when:** pages wrap links.

## <a id="d31"></a>📜 D31: How the alias is added

**Chosen:** edit only the Aliases cell, header found two lines above the first row · **Where:** [`src/hscaffold/module/spec/duplicate/edit/edit.py:188`](../../../src/hscaffold/module/spec/duplicate/edit/edit.py#L188) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One cell | Other cells keep their text | Relies on header, separator, then contiguous rows |
| A column accessor on `GlossaryPage` | Explicit | Outside the task's files |
| Rebuild the row | Simple | Loses the original text |

**Trade-off:** coupling to the table layout.

**Revisit when:** `GlossaryPage` exposes its columns.

## <a id="d32"></a>📜 D32: How a page of a pair is found

**Chosen:** one `_document` helper raising `SEDuplicateError` · **Where:** [`src/hscaffold/module/spec/duplicate/duplicate.py:91`](../../../src/hscaffold/module/spec/duplicate/duplicate.py#L91) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Raising helper | A missing page fails the same way everywhere | Linear per lookup |
| Return `Optional`, raise in `finding` only | As `ContradictionCheck` | Two behaviours |
| A dictionary per run | Fast | Extra state; few pairs are kept |

**Trade-off:** negligible lookup cost.

**Revisit when:** many pairs are kept.

## <a id="d33"></a>📜 D33: How the reason texts are picked

**Chosen:** `match` per reason · **Where:** [`src/hscaffold/module/spec/duplicate/duplicate.py:110`](../../../src/hscaffold/module/spec/duplicate/duplicate.py#L110) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `match` | AGENT.md's rule on enums | More lines |
| Dictionary | Short | Against that rule |

**Trade-off:** length.

**Revisit when:** the rule changes.

## <a id="d34"></a>📜 D34: Where the path and ID checks live

**Chosen:** inline in each of four validators · **Where:** [`src/hscaffold/model/module/spec/duplicate/pair/pair.py:86`](../../../src/hscaffold/model/module/spec/duplicate/pair/pair.py#L86) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline | One `validate_<field>` and exception per field, no `@classmethod` | Repeated lines |
| One shared validator | Short | Each field needs its own exception |
| A helper class | No repetition | Another class for a few lines |

**Trade-off:** repetition.

**Revisit when:** more path fields are added.

## <a id="d35"></a>📜 D35: How the serialiser is typed

**Chosen:** `Callable[[ClarificationOption], Dict[str, JsonValue]]`, as `GitConfig` · **Where:** [`src/hscaffold/model/module/spec/clarification/option/option.py:188`](../../../src/hscaffold/model/module/spec/clarification/option/option.py#L188) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Callable | Docstring type equals the annotation | Less exact than Pydantic's type |
| `SerializerFunctionWrapHandler`, as `LanguageConfig` | Pydantic's own type | Its name in a docstring fails the British English scanner |

**Trade-off:** none noted.

**Revisit when:** the scanner exempts type names.

## <a id="d36"></a>📜 D36: How the models README documents the changes

**Chosen:** a separate "The duplicate pair" section with its own diagram; describes the pair as frozen with its default status, and the empty `more-edits` as left out · **Where:** [`src/hscaffold/model/module/spec/README.md:355-389`](../../../src/hscaffold/model/module/spec/README.md#L355-L389) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate section | Clarification prose stays short; states only what the code does | A longer page |
| Fold into the clarification section | Shorter | Mixes two models |
| No diagram | Less to keep | Other model sections have one |

**Trade-off:** length.

**Revisit when:** the README is split.

## <a id="d37"></a>📜 D37: Diagrams of the module README

**Chosen:** two flowcharts, one per check, labels from the code · **Where:** [`src/hscaffold/module/spec/README.md:700`](../../../src/hscaffold/module/spec/README.md#L700) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Two flowcharts | Easier to read per check | A little duplication of UC-F4-12's |
| UC-F4-12's single diagram | One source | Mixes both checks |
| A sequence diagram | Shows calls | Harder to read for rules |

**Trade-off:** duplication.

**Revisit when:** the use case diagram changes.

## <a id="d38"></a>📜 D38: Where the README states refusals

**Chosen:** one section for D58 and `apply_all` · **Where:** [`src/hscaffold/module/spec/README.md:746`](../../../src/hscaffold/module/spec/README.md#L746) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ One section | The rule is read once | A cross-reference |
| In each check's section | Local | Stated twice |
| Only in the check flow | Fewer sections | Harder to find |

**Trade-off:** one jump for the reader.

**Revisit when:** the two rules diverge.

## <a id="d39"></a>📜 D39: How the README lists the new folders

**Chosen:** `usage/` and `duplicate/` in the Structure tree · **Where:** [`src/hscaffold/module/spec/README.md:1562`](../../../src/hscaffold/module/spec/README.md#L1562) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Tree entries | The tree already is the file list | A longer tree |
| Separate file table | Compact | A second list |
| Leave unchanged | No work | TKT-29 asks the README to follow the code |

**Trade-off:** length.

**Revisit when:** the README is split.

## <a id="d40"></a>📜 D40: How the existing fixture meets the new rule

**Chosen:** its use case cites U01 · **Where:** [`tests/module/spec/check/helpers.py:169`](../../../tests/module/spec/check/helpers.py#L169) · **Source:** K08, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One extra sentence | No assertion changes | Criterion 13 conflicts with D58 here |
| Change the Personas section in `_sections` | Also satisfies D58 | A wider change to the fixture |

**Trade-off:** a helper of existing tests is edited.

**Revisit when:** no reason is known.

## <a id="d41"></a>📜 D41: How the model tests pin the new values

**Chosen:** update the existing order test and add separate tests; pin the whole dump of an option without `more_edits` · **Where:** [`tests/model/module/spec/clarification/test_enums.py:14-37`](../../../tests/model/module/spec/clarification/test_enums.py#L14-L37), [`tests/model/module/spec/clarification/option/test_more.py:76`](../../../tests/model/module/spec/clarification/option/test_more.py#L76) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Update and pin exactly | Full member list and unchanged dump checked directly | A new option field needs a test update |
| Leave the order test | No edit | It would fail |
| Only assert the key is absent | Looser | Misses other changes to the dump |

**Trade-off:** stricter tests.

**Revisit when:** the option gains a field.

## <a id="d42"></a>📜 D42: How the model tests stay type correct

**Chosen:** a typed `Dict` for the alias, enum members in the full construction, one `type: ignore` on a deliberately wrong argument · **Where:** [`tests/model/module/spec/clarification/option/test_more.py:58`](../../../tests/model/module/spec/clarification/option/test_more.py#L58), [`tests/model/module/spec/duplicate/pair/test_pair.py:57`](../../../tests/model/module/spec/duplicate/pair/test_pair.py#L57), [`tests/model/module/spec/duplicate/pair/test_pair.py:165`](../../../tests/model/module/spec/duplicate/pair/test_pair.py#L165) · **Source:** K01 fixes

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotations and one ignore | Calls stay checked and use the shared helper | `use-cases` is given as a member only in that test |
| More `type: ignore` | Keeps raw values | Silences more checks |
| `model_validate` on the mapping or `cast` | No ignore | Bypasses the helper or hides the intent |
| Widen `with_status` | No ignore | The pinned interface forbids it |

**Trade-off:** one silenced line.

**Revisit when:** the signatures change.

## <a id="d43"></a>📜 D43: How a failed later write is forced

**Chosen:** a read-only folder, each of two in turn · **Where:** [`tests/module/spec/clarification/edit/test_all.py:111-125`](../../../tests/module/spec/clarification/edit/test_all.py#L111-L125) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Real folder, parametrised | No mock, any write order | Skips as root |
| Lock one folder | Simpler | Depends on the order |
| A stand-in for `TextFile.replace` | Runs as root | A replaced collaborator |

**Trade-off:** no run as root.

**Revisit when:** CI runs as root.

## <a id="d44"></a>📜 D44: Where the invalid edit sits

**Chosen:** first and last · **Where:** [`tests/module/spec/clarification/edit/test_all.py:57-68`](../../../tests/module/spec/clarification/edit/test_all.py#L57-L68) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Both | Catches writing while checking | Twice the cases |
| Last only | Fewer | Misses some orders |

**Trade-off:** more cases.

**Revisit when:** no reason is known.

## <a id="d45"></a>📜 D45: Where the merge test builds its finding

**Chosen:** helper methods in `TestMergeAnswer` on `ClarificationProject` · **Where:** [`tests/module/spec/clarification/clarification/merge/test_merge.py:41`](../../../tests/module/spec/clarification/clarification/merge/test_merge.py#L41) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ In the class | The brief keeps `helpers.py` unchanged | Helpers in a test class |
| Extend `helpers.py` | Shared | Outside the brief |

**Trade-off:** local helpers.

**Revisit when:** a second test needs them.

## <a id="d46"></a>📜 D46: How graph and scope tests build trees

**Chosen:** a private helper in each test class, real files · **Where:** [`tests/module/spec/usage/graph/test_graph.py:22`](../../../tests/module/spec/usage/graph/test_graph.py#L22), [`tests/module/spec/usage/scope/test_scope.py:17`](../../../tests/module/spec/usage/scope/test_scope.py#L17) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Private helpers | Each test shows its pages; within the brief | Repeated in two files |
| Shared `helpers.py` or `conftest.py` | No repetition | Outside the brief's three files |
| Committed fixture trees | Realistic | Pages hidden from the test |

**Trade-off:** repetition.

**Revisit when:** a third file needs it.

## <a id="d47"></a>📜 D47: In which order test pages are added

**Chosen:** reverse path order · **Where:** [`tests/module/spec/usage/graph/test_graph.py:29`](../../../tests/module/spec/usage/graph/test_graph.py#L29), [`tests/module/spec/usage/usage/helpers.py:164`](../../../tests/module/spec/usage/usage/helpers.py#L164) · **Source:** K03, K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Reversed | Proves results are sorted | Differs from production |
| `tree.paths()` order | Realistic | A missing sort would pass |

**Trade-off:** less realism.

**Revisit when:** the tree guarantees an order.

## <a id="d48"></a>📜 D48: Which project the usage tests use

**Chosen:** `UsageProject`, writing each page into an empty folder · **Where:** [`tests/module/spec/usage/usage/helpers.py:15`](../../../tests/module/spec/usage/usage/helpers.py#L15) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Own builder | Absence cases such as no use case page | More set-up per test |
| Pre-written fixed pages | Short tests | Cannot express absence |
| Reuse glossary or contradiction helpers | No new code | Built for other trees |

**Trade-off:** verbosity.

**Revisit when:** no reason is known.

## <a id="d49"></a>📜 D49: How tests break a page's IDs check

**Chosen:** real content and the real `SpecIdCheck` · **Where:** [`tests/module/spec/usage/usage/test_skip.py:46`](../../../tests/module/spec/usage/usage/test_skip.py#L46) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Real check | No mock | Depends on its current rules |
| Stand-in findings | Independent | Not the real behaviour |

**Trade-off:** coupling.

**Revisit when:** the ID rules change.

## <a id="d50"></a>📜 D50: How candidate tests build pages

**Chosen:** `PairProject` with minimal real pages · **Where:** [`tests/module/spec/duplicate/candidate/candidate/helpers.py:14`](../../../tests/module/spec/duplicate/candidate/candidate/helpers.py#L14) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Minimal files | Fast, shows what each test depends on | Not full valid pages |
| Extend `CheckProject` | Valid project | Writes far more |
| In-memory documents | Fastest | Skips the citation graph and glossary reader |

**Trade-off:** simplified pages.

**Revisit when:** detection depends on more of a page.

## <a id="d51"></a>📜 D51: Scope of the field and speed tests

**Chosen:** `EntityFields` on string documents; the speed test times `candidates()` only, 200 personas and 500 entities, no use case page · **Where:** [`tests/module/spec/duplicate/field/test_field.py:15-18`](../../../tests/module/spec/duplicate/field/test_field.py#L15-L18), [`tests/module/spec/duplicate/candidate/test_speed.py:15`](../../../tests/module/spec/duplicate/candidate/test_speed.py#L15) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Narrow | Measures the comparison the brief names | Persona citation lookup not under load |
| Time tree reading too | Closer to the target | Mixes in reading |
| Add citing use cases | Loads the lookup | Not in the brief |
| Files for the field tests | Real | Adds nothing for `names()` |

**Trade-off:** partial coverage of the target.

**Revisit when:** the whole run approaches 10 seconds.

## <a id="d52"></a>📜 D52: Tests beyond the brief's list

**Chosen:** add alias direction, share base, ignored rule citations and reason order · **Where:** [`tests/module/spec/duplicate/candidate/candidate/test_fields.py:38`](../../../tests/module/spec/duplicate/candidate/candidate/test_fields.py#L38) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Extra tests | Pin more of the interface and BR-F4-14 | More to maintain |
| Brief only | Less | Gaps |

**Trade-off:** maintenance.

**Revisit when:** no reason is known.

## <a id="d53"></a>📜 D53: Which stand-in AI tool the tests use

**Chosen:** the engine tests' `StandInAiToolAdapter`, subclassed for the check · **Where:** [`tests/module/spec/duplicate/agent/test_agent.py:20`](../../../tests/module/spec/duplicate/agent/test_agent.py#L20), [`tests/module/spec/duplicate/duplicate/stand_in_tool.py:10`](../../../tests/module/spec/duplicate/duplicate/stand_in_tool.py#L10) · **Source:** K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | A real child process, no duplicated class | Depends on another test folder |
| New adapter | Self-contained | Much more code |

**Trade-off:** cross-folder dependency.

**Revisit when:** the engine helper moves.

## <a id="d54"></a>📜 D54: How duplicate tests build their inputs

**Chosen:** real trees, pairs from `candidates()`, a real `AdapterLookup` over an empty registry, answers from markers in the pages; edit tests assert page, line and new text · **Where:** [`tests/module/spec/duplicate/duplicate/test_confirm.py:110-116`](../../../tests/module/spec/duplicate/duplicate/test_confirm.py#L110-L116), [`tests/module/spec/duplicate/duplicate/test_finding.py:66`](../../../tests/module/spec/duplicate/duplicate/test_finding.py#L66), [`tests/module/spec/duplicate/duplicate/stand_in_tool.py:10-37`](../../../tests/module/spec/duplicate/duplicate/stand_in_tool.py#L10-L37), [`tests/module/spec/duplicate/edit/edit/helpers.py:18`](../../../tests/module/spec/duplicate/edit/edit/helpers.py#L18) · **Source:** K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Real things | No mock; real link and citation behaviour; both pages shown to reach the agent | A detection fault fails these tests too |
| Hand-built pairs or graph | Isolated | Can drift from production |
| Stand-in lookup raising `SEError` | Independent of the registry | A second stand-in in a folder of five files |
| Fixed agent answers | Simple | Wiring of the texts left to one test |

**Trade-off:** failures can cascade.

**Revisit when:** these tests become hard to diagnose.

## <a id="d55"></a>📜 D55: How privacy of the agent run is tested

**Chosen:** no page text or output in any DEBUG record, on success and failure · **Where:** [`tests/module/spec/duplicate/agent/test_agent.py:128-136`](../../../tests/module/spec/duplicate/agent/test_agent.py#L128-L136) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ All records | Also covers the engine run underneath | Can fail on engine logging |
| Leave to review | No test | Not enforced |
| Only the agent's logger | Isolated | Misses the engine |

**Trade-off:** coupling to engine logs.

**Revisit when:** the engine logs prompts on purpose.

## <a id="d56"></a>📜 D56: How refusals are tested

**Chosen:** end to end on a `RefusalProject` subclass of `CheckProject` with switches, asserting literal output lines, with earlier answers built from a real JSON run · **Where:** [`tests/module/spec/check/refusal/helpers.py:26-98`](../../../tests/module/spec/check/refusal/helpers.py#L26-L98) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ End to end, real record | Real keys and digests; a wrong `REFUSAL` format is caught | No isolated test of `refusals()`; depends on the JSON listing |
| Unit-test `refusals()` or format from `REFUSAL` | Focused | Not collectable before the code, and misses a wrong format |
| Hand-written record | Independent | Duplicates digests |
| Interactive first run each time | No JSON dependency | Slower to write; one test already covers it |
| One builder per scenario | Explicit | Repeats the tree writer |

**Trade-off:** `refusals()` is covered through the command only.

**Revisit when:** the refusal rule gains cases.

## 🧐 Assumptions behind the choices

None.
