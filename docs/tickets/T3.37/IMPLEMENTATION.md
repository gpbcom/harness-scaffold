# 🎫 T3.37: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- With `specs.change-format` unset, no command changes and `spec check` is as today (criteria 1 and 6, BR-F4-11).
- Nothing is written without the person's approval, and a stale page writes nothing (criteria 3 to 5, BR-F3-08).
- A contradiction asks and never changes the exit code (criterion 7, BR-F4-08).
- Unknown facts take the most conservative option (TKT-8); a command class holds no logic, and one class per file with at most five files per folder ([`AGENT.md`](../../../AGENT.md)).
- The clarification question (T3.32), `spec impact` and the other checks are out of scope ([TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the opt-in is read and checked | One protected `_change_config(ticket)` doing config read | Separate methods for the opt-in and the ticket | One method does four things |
| [📜 D2](#d2) | How the key is stored in the configuration | `change_format` added to the existing `SpecsConfig` | A second section class | A person writing `Delta` is refused |
| [📜 D3](#d3) | Proposal models: validation of added and modified | The proposal validators check only the shape and leave the items to Pydantic | Call `SpecChangeItem.model_validate` inside the validator and re-raise as the proposal's exception | A bad item raises the item's exception or a `ValidationError` |
| [📜 D4](#d4) | The contradiction model | Its own small model | Import the clarification question model of T3.32 | The contradiction is a warning with options |
| [📜 D5](#d5) | How a proposal text is parsed and edited | `SpecDocument` for headings and fences | A hand-written line scanner with its own fence tracking | The proposal package imports the page package |
| [📜 D6](#d6) | Page edits and README rows | Footer relabel only on the last non-blank line after a `---` rule | Replace every link to the file in the page | More code for exact bytes. |
| [📜 D7](#d7) | Computing the merged pages without writing | `SpecChangePlan` keeps a local dict of computed texts | Keep the texts in an instance attribute | More parameters on the helpers. |
| [📜 D8](#d8) | Judging a tree as if merged | `SpecChangeTree` reimplements the registration of a held page in `add` | Override a read hook in `SpecTree` | A few duplicated lines |
| [📜 D9](#d9) | Contradiction search | One read of each page into a profile per search call | Re-read both pages for every pair | No number words |
| [📜 D10](#d10) | Printing the contradictions | Three plain lines through `console.write` | Themed rich output on a rich terminal | No colour on warnings |
| [📜 D11](#d11) | How merge is built and written | `SpecChangeMerge` composes the check | Subclass `SpecChangeCheck` | One more read of the specifications folder |
| [📜 D12](#d12) | Archive and re-runs | `archive` writes with `replace_text` | One transaction | The two steps are not atomic. |
| [📜 D13](#d13) | Order of the checks in `new` | Roadmap first | Read the pages first | None noticeable. |
| [📜 D14](#d14) | Command registration and the preview look | A nested Typer `change` group | Four commands on the `spec` group | `test_spec.py` had to change |
| [📜 D15](#d15) | Tests | Existing test files extended | Rewrite files | About ten duplicated lines |
| [📜 D16](#d16) | Documentation | One new README section per module (flows) and one subsection of the models README | One section per flow | A long section |

## <a id="d1"></a>📜 D1: Where the opt-in is read and checked

**Chosen:** One protected `_change_config(ticket)` doing config read, opt-in, folder and ticket check, plus `_read_proposal` · **Where:** [`src/hscaffold/module/spec/change/flow.py:67`](../../../src/hscaffold/module/spec/change/flow.py#L67) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ One protected `_change_config(ticket)` doing config read, opt-in, folder and ticket check, plus `_read_proposal` | It meets the constraints above and the brief of K13. | One method does four things, in exchange for one call and one fixed order per flow. This serves criterion 1 (no file changes when the key is unset). |
| Separate methods for the opt-in and the ticket; or the checks in each flow | Each step is simple. | Four flows would repeat the checks, and the order (opt-in before ticket) could drift. |

**Trade-off:** One method does four things, in exchange for one call and one fixed order per flow. This serves criterion 1 (no file changes when the key is unset).

**Revisit when:** a flow needs the opt-in without the ticket.

## <a id="d2"></a>📜 D2: How the key is stored in the configuration

**Chosen:** `change_format` added to the existing `SpecsConfig`, a case-sensitive `SpecChangeFormat` enum member, strings stripped · **Where:** [`src/hscaffold/model/core/config/spec/config.py:99`](../../../src/hscaffold/model/core/config/spec/config.py#L99) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `change_format` added to the existing `SpecsConfig`, a case-sensitive `SpecChangeFormat` enum member, strings stripped | It meets the constraints above and the brief of K08. | A person writing `Delta` is refused, in return for no guessed meaning. |
| A second section class | Isolates the new key. | `harness.yaml` has one section class per key and the specs section already keeps its owners and retro. |
| Case-insensitive match | More forgiving. | The most conservative option was chosen (TKT-8); the tests refuse `Delta` and `in_place`. |

**Trade-off:** A person writing `Delta` is refused, in return for no guessed meaning.

**Revisit when:** the specification of `specs.change-format` (Proposed) allows other spellings.

## <a id="d3"></a>📜 D3: Proposal models: validation of added and modified

**Chosen:** The proposal validators check only the shape and leave the items to Pydantic; the item heading is an after-validator on `id` and `text` · **Where:** [`src/hscaffold/model/module/spec/change/proposal/proposal.py:76`](../../../src/hscaffold/model/module/spec/change/proposal/proposal.py#L76) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ The proposal validators check only the shape and leave the items to Pydantic | It meets the constraints above and the brief of K09. | A bad item raises the item's exception or a `ValidationError`, not the proposal's field exception. |
| Call `SpecChangeItem.model_validate` inside the validator and re-raise as the proposal's exception | One exception family for the proposal. | More code, and the item's own exceptions are lost. |
| Check the heading inside `validate_text` | Kept with the other text rules. | The validator has no access to `id`. |

**Trade-off:** A bad item raises the item's exception or a `ValidationError`, not the proposal's field exception.

**Revisit when:** callers need one exception type for any bad proposal.

## <a id="d4"></a>📜 D4: The contradiction model

**Chosen:** Its own small model, `SpecChangeContradiction` · **Where:** [`src/hscaffold/model/module/spec/change/contradiction/contradiction.py:20`](../../../src/hscaffold/model/module/spec/change/contradiction/contradiction.py#L20) · **Source:** K09, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Its own small model, `SpecChangeContradiction` | It meets the constraints above and the brief of K09, plan. | The contradiction is a warning with options, not yet the listed question. A follow-up maps it later. |
| Import the clarification question model of T3.32 | Would match criterion 7's wording (a clarification question). | T3.32 is not merged and is out of scope in TICKET.md. |

**Trade-off:** The contradiction is a warning with options, not yet the listed question. A follow-up maps it later.

**Revisit when:** T3.32 merges.

## <a id="d5"></a>📜 D5: How a proposal text is parsed and edited

**Chosen:** `SpecDocument` for headings and fences, `SpecChangePage.body` to drop a pasted breadcrumb and footer, `model_validate` on a dict; `with_state` edits lines by regex · **Where:** [`src/hscaffold/module/spec/change/proposal/file.py:229`](../../../src/hscaffold/module/spec/change/proposal/file.py#L229) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `SpecDocument` for headings and fences, `SpecChangePage.body` to drop a pasted breadcrumb and footer, `model_validate` on a dict | It meets the constraints above and the brief of K10. | The proposal package imports the page package, and the state edits are regexes. |
| A hand-written line scanner with its own fence tracking, or a regex over the raw text | No dependency on the page package. | Would repeat the fence rules (a longer fence holds shorter ones) already in `SpecDocument`. |
| Parse, then render the file again for `with_state` | No regexes. | Would lose the person's text and CRLF bytes, which the specification requires to keep. |

**Trade-off:** The proposal package imports the page package, and the state edits are regexes.

**Revisit when:** the proposal format gains structure the regexes cannot edit safely.

## <a id="d6"></a>📜 D6: Page edits and README rows

**Chosen:** Footer relabel only on the last non-blank line after a `---` rule; README rows split on bars and edited cell by cell · **Where:** [`src/hscaffold/module/spec/change/page/page.py:159`](../../../src/hscaffold/module/spec/change/page/page.py#L159) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Footer relabel only on the last non-blank line after a `---` rule | It meets the constraints above and the brief of K10. | More code for exact bytes. |
| Replace every link to the file in the page | Simpler. | Would change body links, while the brief says footer links only. |
| One regex per README row | Shorter. | Would not keep the padding of other cells, and `BR-F4-1` could match `BR-F4-11`. |

**Trade-off:** More code for exact bytes.

**Revisit when:** a README table form that is not bar-separated appears.

## <a id="d7"></a>📜 D7: Computing the merged pages without writing

**Chosen:** `SpecChangePlan` keeps a local dict of computed texts, builds links from the current text, assembles new pages directly and carries a new title to every page through `relabelled` · **Where:** [`src/hscaffold/module/spec/change/plan/plan.py:410`](../../../src/hscaffold/module/spec/change/plan/plan.py#L410) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `SpecChangePlan` keeps a local dict of computed texts, builds links from the current text, assembles new pages directly and carries a new title to every page through `relabelled` | It meets the constraints above and the brief of K11. | More parameters on the helpers. |
| Keep the texts in an instance attribute, or write a temporary copy of the folder | Fewer parameters. | State between calls, or files written during a check (a check writes no file). |
| `SpecPageNavigation.link` and `SpecPageTemplate.page` | Reuse. | `link` reads the disk, so two additions in one folder cannot chain, and the item already holds the whole page. |
| Find only the previous and next page for a new title | Fewer reads. | Every page of the folder may link to it. |

**Trade-off:** More parameters on the helpers.

**Revisit when:** the plan needs to be resumed between calls.

## <a id="d8"></a>📜 D8: Judging a tree as if merged

**Chosen:** `SpecChangeTree` reimplements the registration of a held page in `add`; `SpecLinkCheck` counts a held target as existing; `SpecCheck` is not changed · **Where:** [`src/hscaffold/module/spec/change/tree/tree.py:90`](../../../src/hscaffold/module/spec/change/tree/tree.py#L90) · **Source:** K11, K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `SpecChangeTree` reimplements the registration of a held page in `add` | It meets the constraints above and the brief of K11, K14. | A few duplicated lines; a plan bug could also fail tree tests. |
| Override a read hook in `SpecTree`, or write the texts to disk first | Less duplicated bookkeeping. | Changes `SpecTree`, or breaks the rule that a check writes nothing. |
| Call `SpecCheck.check` on the merged tree, or add a hook to `SpecCheck` | One path. | BR-F4-11 asks that `spec check` stay as it is (criterion 6). |

**Trade-off:** A few duplicated lines; a plan bug could also fail tree tests.

**Revisit when:** `SpecTree` gains a read hook for other flows.

## <a id="d9"></a>📜 D9: Contradiction search

**Chosen:** One read of each page into a profile per search call; one measure regex; lines outside code from `SpecDocument.matches`; the plural letter re-added when the values are not a single 1 · **Where:** [`src/hscaffold/module/spec/change/contradiction/search.py:205`](../../../src/hscaffold/module/spec/change/contradiction/search.py#L205) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One read of each page into a profile per search call | It meets the constraints above and the brief of K12. | No number words, no ranges, no irregular plurals; a measure inside inline code is ignored. |
| Re-read both pages for every pair, or cache on the instance | Simplest. | A thousand pages would be read many times, and the search would hold state. |
| A tokenizer, a regex per unit, or a catalogue of irregular plurals | More exact. | Heavier, with no measure or catalogue to justify it in the specifications. |

**Trade-off:** No number words, no ranges, no irregular plurals; a measure inside inline code is ignored.

**Revisit when:** false negatives are reported in real projects.

## <a id="d10"></a>📜 D10: Printing the contradictions

**Chosen:** Three plain lines through `console.write`, whatever the console; `judge` reuses `SpecCheck.read`, `findings` and `write_report` · **Where:** [`src/hscaffold/module/spec/change/check/check.py:70`](../../../src/hscaffold/module/spec/change/check/check.py#L70) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Three plain lines through `console.write`, whatever the console | It meets the constraints above and the brief of K14. | No colour on warnings; the report is not followed by clarification questions. |
| Themed rich output on a rich terminal | Colour on warnings. | The format would differ between consoles, so tests could not match it. |

**Trade-off:** No colour on warnings; the report is not followed by clarification questions.

**Revisit when:** T3.32 gives the listing of questions.

## <a id="d11"></a>📜 D11: How merge is built and written

**Chosen:** `SpecChangeMerge` composes the check, plan, preview and archive; the write recomputes the texts under the ID lock, compares with the preview and writes pages and proposal in one `replace_all` · **Where:** [`src/hscaffold/module/spec/change/merge/merge.py:151`](../../../src/hscaffold/module/spec/change/merge/merge.py#L151) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `SpecChangeMerge` composes the check, plan, preview and archive | It meets the constraints above and the brief of K15. | One more read of the specifications folder; the proposal is rewritten before the final check runs. |
| Subclass `SpecChangeCheck`, or duplicate the judge logic | Fewer objects. | The merge is a `SpecChangeFlow` by its interface, and judge, plan and archive are reused unchanged. |
| Trust the preview and write directly, or take the lock before the question | One read fewer. | Criterion 4 and BR-F3-08 want nothing written on stale texts. |
| Write the pages, then the proposal separately | Simpler. | A run could stop between the two. |

**Trade-off:** One more read of the specifications folder; the proposal is rewritten before the final check runs.

**Revisit when:** a measure of the merge's duration says the second read costs too much.

## <a id="d12"></a>📜 D12: Archive and re-runs

**Chosen:** `archive` writes with `replace_text`, then removes the proposal; an archive holding the target text is rewritten as a no-op · **Where:** [`src/hscaffold/module/spec/change/archive/archive.py:77`](../../../src/hscaffold/module/spec/change/archive/archive.py#L77) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `archive` writes with `replace_text`, then removes the proposal | It meets the constraints above and the brief of K13. | The two steps are not atomic. |
| One transaction, or an explicit skip when the texts match | Atomic. | `replace_text` already returns False for identical content, and the two steps are not atomic, so a stopped run is finished by running again (TKT-23). |

**Trade-off:** The two steps are not atomic.

**Revisit when:** the file layer gains a move.

## <a id="d13"></a>📜 D13: Order of the checks in `new`

**Chosen:** Roadmap first, then the existing proposal and archive, the pages last · **Where:** [`src/hscaffold/module/spec/change/creation/creation.py:56`](../../../src/hscaffold/module/spec/change/creation/creation.py#L56) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Roadmap first, then the existing proposal and archive, the pages last | It meets the constraints above and the brief of K13. | None noticeable. |
| Read the pages first | Reads once. | Every refusal should come before any read, and nothing is written before them. |

**Trade-off:** None noticeable.

**Revisit when:** the page read becomes cheap and needed earlier.

## <a id="d14"></a>📜 D14: Command registration and the preview look

**Chosen:** A nested Typer `change` group, with commands that only log and call one flow built in the method; the preview reuses the line kinds of the S-F3-01 upgrade preview · **Where:** [`src/hscaffold/command/spec/change.py:84`](../../../src/hscaffold/command/spec/change.py#L84) · **Source:** K16, K15

| Option | For | Against |
| --- | --- | --- |
| ✅ A nested Typer `change` group, with commands that only log and call one flow built in the method | It meets the constraints above and the brief of K16, K15. | `test_spec.py` had to change, and a small badge map is duplicated. |
| Four commands on the `spec` group, or flows built in `__init__` | Flatter. | The brief and `retro` use a group; the flows hold no state. |
| A table through `console.table`, or plain text | Simpler. | Would differ from S-F3-01 and from rich and plain consoles. |

**Trade-off:** `test_spec.py` had to change, and a small badge map is duplicated.

**Revisit when:** the preview moves to a shared class.

## <a id="d15"></a>📜 D15: Tests

**Chosen:** Existing test files extended; helpers per file (`an_item`, `a_proposal`) or one `ChangeProject` helper; real files in `tmp_path` and whole-project snapshots; `test_change.py` in its own folder · **Where:** [`tests/module/spec/change/helpers.py`](../../../tests/module/spec/change/helpers.py) · **Source:** K01 to K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing test files extended | It meets the constraints above and the brief of K01 to K07. | About ten duplicated lines; snapshots tie tests to flows leaving nothing behind. |
| Rewrite files; fixtures in `conftest.py`; spies on writers | Cleaner or cheaper. | Would lose existing coverage or miss a stray file. TKT test rules want real things, not mocks. |
| A shared helper for `plan` and `tree` tests, or exempting the folder from `files-per-folder` | No duplication. | The first was outside the task's files; the second dodges a rule. |

**Trade-off:** About ten duplicated lines; snapshots tie tests to flows leaving nothing behind.

**Revisit when:** a third test file needs the page-reading helpers.

## <a id="d16"></a>📜 D16: Documentation

**Chosen:** One new README section per module (flows) and one subsection of the models README, redrawn graphs, flows described as reached by the four sub-commands · **Where:** [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) · **Source:** K17 to K20, review

| Option | For | Against |
| --- | --- | --- |
| ✅ One new README section per module (flows) and one subsection of the models README, redrawn graphs, flows described as reached by the four sub-commands | It meets the constraints above and the brief of K17 to K20, review. | A long section, and the quoted graph counts drift at the next redraw. Three README follow-ups remain. |
| One section per flow, or leaving the flows out until wired | Shorter sections, or less to keep true. | The merge sequence needs one diagram, and the specifications state the commands. |
| Saying the flows are reached from Python only | True until K16. | False after K16; the reviewer had it corrected. |

**Trade-off:** A long section, and the quoted graph counts drift at the next redraw. Three README follow-ups remain.

**Revisit when:** the command layer changes.

## 🧐 Assumptions behind the choices

None.
