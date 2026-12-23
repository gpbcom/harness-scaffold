# 🎫 T6.10: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The start is refused with the reason when the host or the tool cannot be reached, never allowed by guess; the refusal and the publishing are Proposed ([BR-F9-04](../../../docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-04-the-start-rule-holds-across-every-person-s-open-tickets.md), [UC-F9-04](../../../docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)).
- A mergeable file is no overlap ([D52](../../../docs/specs/06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).
- No token or email is printed, and the refusal names only people and tickets ([Security](../../../docs/specs/05-non-functional/security.md#measure)).
- The same verdicts on Windows, macOS and Linux ([Platforms](../../../docs/specs/05-non-functional/platforms.md#measure)).
- A question the specifications do not answer gets the most conservative option ([TKT-8](../../../docs/harness/rules/tkt-8.md)), and a command run again does nothing twice ([TKT-23](../../../docs/harness/rules/tkt-23.md)).
- Layers, file shape, at most five Python files per folder and lazy logs ([AGENT.md](../../../AGENT.md)).
- The git host and project-management interfaces already had no operation for the files of a pull request or for comments ([TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | When the condition applies | Only with a team section | Always | A project without the section reads nobody |
| [📜 D2](#d2) | How comments join the interface | Optional concrete methods | Abstract methods | Registry checks no comment support |
| [📜 D3](#d3) | Where pull request files come from | Git in the own clone | A new host operation | Fork heads are not readable |
| [📜 D4](#d4) | What cannot be read | Refuse the start | Carry on with a warning | One broken source stops every start |
| [📜 D5](#d5) | Which items hold paths | Any not-done item with a record | Filter by board column | More calls per start |
| [📜 D6](#d6) | What counts as the starter's own | Same assignee and branch name | The verified account | Relies on the board and branch naming |
| [📜 D7](#d7) | Which paths are compared | Plan files and areas | Plan files only | Wider refusals |
| [📜 D8](#d8) | When the record is published | Only with no reason at all | Before the run starts | A path without a record remains |
| [📜 D9](#d9) | Order of the read in `judge` | Read first, append reasons later | Read after local locks | A second team block |
| [📜 D10](#d10) | State kept from a read | One `items` dictionary | Call the board again | State of the last read |
| [📜 D11](#d11) | Not publishing twice | Compare parsed paths | Compare text | One more parse |
| [📜 D12](#d12) | Reading a path line | Reuse `PATH_LINE` | A regular expression | Less obvious check |
| [📜 D13](#d13) | Finding the last record | Scan newest first | Parse all, keep last | Early return in a loop |
| [📜 D14](#d14) | Git calls for one read | One fetch, forced refspecs | One fetch per branch | Moves remote-tracking references |
| [📜 D15](#d15) | Git failures | One helper, `None` | Raise an exception | The warning names no step |
| [📜 D16](#d16) | Paging GitHub comments | Own page loop | Shared helper or `Link` header | Some repeated lines |
| [📜 D17](#d17) | Paths of a row | `_paths` recomputed | Store on the instance | The plan is read again |
| [📜 D18](#d18) | Naming the prerequisite's person | A `_prerequisite` helper | Inline condition | One more method |
| [📜 D19](#d19) | Two `Degradation` models | Import aliases | Test for a list | Two aliased imports |
| [📜 D20](#d20) | Errors of the optional methods | Under `Notes` | A `Raises` section | Override contract less visible |
| [📜 D21](#d21) | Documenting comments | Own subsection | Add to the 21 operations | Two places to read |
| [📜 D22](#d22) | README layout | New subsection | Extend the list | A longer README |
| [📜 D23](#d23) | README diagram | Flowchart | Sequence diagram | Exchanges are hidden |
| [📜 D24](#d24) | README tree and status | Updated | Left as before | Edits shared header text |
| [📜 D25](#d25) | README on the forced start | Name `StartRule.force`, state the gap | Describe the planned wiring | The gap is on show |
| [📜 D26](#d26) | README on the note | State it is not printed | Claim it is shown | Caveat unseen by users |
| [📜 D27](#d27) | Test remote of the change reader | A separate teammate clone | One clone | One more repository per test |
| [📜 D28](#d28) | Extra cases of the change reader | Added | Only the brief's | More Git processes |
| [📜 D29](#d29) | Fixtures of the change reader | Methods of the class | New `helpers.py` and `conftest.py` | A longer class |
| [📜 D30](#d30) | Expected record in tests | Literal text | Built from the constants | Wording changes touch tests |
| [📜 D31](#d31) | Extra cases of the record | Added | Only the brief's | Two more cases |
| [📜 D32](#d32) | Stand-in host | Subclass `StandInHost` | Implement the adapter again | Depends on another feature's tests |
| [📜 D33](#d33) | Stand-in tool | Subclass the stub | Use `_degrade` | Builds its own degradation |
| [📜 D34](#d34) | Repositories in `StartTeam` tests | Real Git only for pull requests | A clone everywhere | Depends on `PullRequestChanges` |
| [📜 D35](#d35) | How Ana's record is made in tests | Ana's own rule | A hand-written body | Publication bugs fail overlap tests |
| [📜 D36](#d36) | Two people in the rule tests | Two real clones | A stand-in reader | Git subprocesses |
| [📜 D37](#d37) | Account ids in tests | Shaped as emails | Plain ids | Only covers account ids |
| [📜 D38](#d38) | Optional-method tests | `getattr` first | Absence only | An extra assert |
| [📜 D39](#d39) | Failing a later request | `fail_next(after=)` | A refusal table | More recording state |
| [📜 D40](#d40) | Recorded comment endpoints | `_comment_rest` | Inline branches | One more method |
| [📜 D41](#d41) | Seeding comments | Seeder and accessor | Only one of them | Two more methods |
| [📜 D42](#d42) | Paging cases | 99, 100, 101 and 250 | Only above 100 | A few more requests |

## <a id="d1"></a>📜 D1: When the team condition applies

**Chosen:** only with a team section, or when one is given · **Where:** [`src/hscaffold/module/ticket/start/rule/rule.py:97`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L97) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ With a team section | Every verdict without one is what it was before | A project that has other people but no section is not protected |
| Always | No configuration to forget | Every start would depend on a reachable host, including a single person's |

**Trade-off:** protection follows the configuration.

**Revisit when:** the owner wants the rule to apply to any project with a host or a tool.

## <a id="d2"></a>📜 D2: How comments join the interface

**Chosen:** two concrete methods that degrade, outside `OPERATIONS` and the contract · **Where:** [`src/hscaffold/extension/adapter/pm/tool.py:274-310`](../../../src/hscaffold/extension/adapter/pm/tool.py#L274-L310) · **Source:** plan, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional methods, like `assignee` | No existing adapter or contract changes | The registry does not check that an adapter has comments, so callers handle a degradation |
| Abstract methods | Every adapter must say what it does | Every adapter and the contract change |
| A separate optional interface | Support is visible in the type | A second interface to look up |

**Trade-off:** an adapter without comments refuses team starts at run time, not at registration.

**Revisit when:** most adapters implement comments.

## <a id="d3"></a>📜 D3: Where the files of a pull request come from

**Chosen:** Git in the person's clone, `fetch` then `diff base...head` · **Where:** [`src/hscaffold/module/ticket/start/rule/team/change/change.py:85-92`](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py#L85-L92) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Git in the own clone | The host interface and its adapters stay unchanged | A head that lives only in a fork cannot be fetched from `origin`; fetches are serial with a 120 s limit |
| A changed-files operation on the host interface | Works for forks and needs no local fetch | Changes the interface and every adapter, outside the roadmap row's folders |

**Trade-off:** forks are not covered, and an unreadable head refuses every start. Both are follow-ups.

**Revisit when:** the fork follow-up is taken up.

## <a id="d4"></a>📜 D4: What happens when something cannot be read

**Chosen:** refuse with the reason · **Where:** [`src/hscaffold/module/ticket/start/rule/team/team.py:222-225`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L222-L225), [`src/hscaffold/module/ticket/start/rule/team/team.py:243-261`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L243-L261) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | BR-F9-04 says never allow by guess, and TKT-8 asks for the most conservative choice | One unreadable record or pull request stops the whole team |
| Warn and carry on | Work goes on when a source is down | Two people could start on the same folder |

A host that lists no pull requests at all is read as none ([`src/hscaffold/module/ticket/start/rule/team/team.py:248-250`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L248-L250)).

**Trade-off:** availability is given up for safety.

**Revisit when:** the owner settles the Proposed items of BR-F9-04.

## <a id="d5"></a>📜 D5: Which items hold paths

**Chosen:** every item with an assignee that is not the starter's, not closed and not Done, if it has a record · **Where:** [`src/hscaffold/module/ticket/start/rule/team/team.py:213-228`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L213-L228) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ The record decides | A ticket In review stays open; no column mapping to trust | Comments of items that never started are read too |
| Only Planned, Running or In review items (UC-F9-04 step 3) | Fewer calls | Why this was not chosen is not recorded: open point |

**Trade-off:** two GitHub calls for every open item of another person, a follow-up.

**Revisit when:** the call cost is addressed.

## <a id="d6"></a>📜 D6: What counts as the starter's own work

**Chosen:** tickets with the same assignee as this ticket's item; pull requests whose branch ends in one of those IDs · **Where:** [`src/hscaffold/module/ticket/start/rule/team/team.py:147-155`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L147-L155), [`src/hscaffold/module/ticket/start/rule/team/team.py:254`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L254) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Assignee and branch name | Needs no extra call | Without a tool only this ticket's own pull request is skipped |
| The verified account of the person | Holds without a board | Why this was not chosen is not recorded: open point |

**Trade-off:** ownership follows the board and the branch naming.

**Revisit when:** a team works without a project-management tool.

## <a id="d7"></a>📜 D7: Which paths are compared with other people

**Chosen:** plan files and the areas of the roadmap row · **Where:** [`src/hscaffold/module/ticket/start/rule/rule.py:136-145`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L136-L145), [`src/hscaffold/module/ticket/start/rule/rule.py:355-357`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L355-L357) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Files and areas | UC-F9-04 step 6 compares areas and plan files | A named folder holds everything under it |
| Plan files only, as the local lock does | Fewer refusals | A folder the other person works in would not hold |

**Trade-off:** the local file lock keeps plan files only, and a team holder that shares only mergeable files does not move the ticket to a worktree ([`src/hscaffold/module/ticket/start/rule/rule.py:357`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L357) keeps the reasons only).

**Revisit when:** areas prove too broad.

## <a id="d8"></a>📜 D8: When the record is published

**Chosen:** in `judge`, only when the verdict has no reason · **Where:** [`src/hscaffold/module/ticket/start/rule/rule.py:363-366`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L363-L366) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Only on a clean verdict | A held ticket locks nothing for others | A single ticket let through although held by its own reasons starts without a record |
| Before the run starts, on every path | No start without a record | Changes the group run, outside the roadmap row |

**Trade-off:** that path is a follow-up.

**Revisit when:** the follow-up on the group run is taken up.

## <a id="d9"></a>📜 D9: The order of the read in `judge`

**Chosen:** read before the prerequisite reasons, append its reasons after the local locks · **Where:** [`src/hscaffold/module/ticket/start/rule/rule.py:345-357`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L345-L357) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Read first, keep the reasons aside | Owners are known for prerequisites and the order of the brief is kept | A local list and a second team block |
| Read after the locks and rewrite prerequisite reasons | One block | Rewrites reasons already made |
| Append read reasons at once | Simplest | Changes the reason order |

**Trade-off:** a little more code for a stable order.

**Revisit when:** the order of reasons stops mattering.

## <a id="d10"></a>📜 D10: What is kept from the last read

**Chosen:** `items`, keyed by roadmap ID, used by `publish`, `forced` and the pull request filter; not in the pinned interface · **Where:** [`src/hscaffold/module/ticket/start/rule/team/team.py:134`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L134) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One dictionary | No second call to the tool | `publish` and `forced` see the board as last read |
| Store the own item and other tool IDs apart | Explicit | Two attributes for one list |
| Call `list_items` again | Fresh data | One more call per start |

**Trade-off:** `force` relies on the judgement just before it, as its docstring states.

**Revisit when:** a read is cached across passes.

## <a id="d11"></a>📜 D11: Not publishing the same record twice

**Chosen:** compare the parsed paths of the existing record with those of the new body · **Where:** [`src/hscaffold/module/ticket/start/rule/team/team.py:298-303`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L298-L303) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Parsed paths | Backslashes and duplicates are normalised the same on both sides (TKT-23) | One extra parse |
| Compare with `sorted(paths)` | No parse | Misses normalisation |
| Compare bodies as text | Simplest | An edit to the wording writes again |

**Trade-off:** one parse per publication.

**Revisit when:** the format of a record changes.

## <a id="d12"></a>📜 D12: Reading a path line

**Chosen:** split `PATH_LINE` into prefix and suffix and check that formatting gives the line back · **Where:** [`src/hscaffold/module/ticket/start/rule/team/publication/publication.py:43-49`](../../../src/hscaffold/module/ticket/start/rule/team/publication/publication.py#L43-L49) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the constant | Writer and reader share one definition | Less obvious than a pattern |
| A regular expression | Familiar | A second definition to keep in step |
| `startswith` and `endswith` on literals | Short | Repeats the literals |

**Trade-off:** clarity for one source of truth.

**Revisit when:** the line format grows fields.

## <a id="d13"></a>📜 D13: Finding the last record

**Chosen:** scan newest to oldest and return at the first record · **Where:** [`src/hscaffold/module/ticket/start/rule/team/publication/publication.py:84-89`](../../../src/hscaffold/module/ticket/start/rule/team/publication/publication.py#L84-L89) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Newest first | Older comments are never parsed | Early return inside the loop |
| Parse all and keep the last | Uniform loop | Parses every comment |

**Trade-off:** an early return.

**Revisit when:** records are merged across comments.

## <a id="d14"></a>📜 D14: The Git calls for one pull request

**Chosen:** both branches in one forced fetch into remote-tracking references · **Where:** [`src/hscaffold/module/ticket/start/rule/team/change/change.py:85-89`](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py#L85-L89) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One fetch with `+` | One round trip, a rewritten head is read again | Updates the remote-tracking references of the clone |
| One fetch per branch | Simpler failure report | Two round trips |
| `FETCH_HEAD` or a private namespace | Leaves the references alone | Why this was not chosen is not recorded: open point |

**Trade-off:** no local branch or working file changes.

**Revisit when:** all heads are fetched in one call (follow-up).

## <a id="d15"></a>📜 D15: A Git that fails

**Chosen:** one private helper turns a Git that cannot start, times out or exits non-zero into `None` with one warning · **Where:** [`src/hscaffold/module/ticket/start/rule/team/change/change.py:49-69`](../../../src/hscaffold/module/ticket/start/rule/team/change/change.py#L49-L69) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | Failure handling written once, as the brief asks: `None`, never a raise | The warning does not say whether fetch or diff failed; the debug line before it does |
| Inline in `files` | Precise messages | Repeated code |
| A new exception caught by the caller | Typed failure | A class for one caller |

**Trade-off:** less precise warnings.

**Revisit when:** users cannot diagnose a refusal.

## <a id="d16"></a>📜 D16: Paging the comments on GitHub

**Chosen:** its own loop, ending at a page under 100 entries · **Where:** [`src/hscaffold/extension/adapter/pm/github/github.py:1137-1144`](../../../src/hscaffold/extension/adapter/pm/github/github.py#L1137-L1144) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Own loop | Existing code untouched | Repeats a few lines of the milestones loop; an exact multiple of 100 costs one empty request |
| A shared paging helper | No repetition | Changes working code |
| Follow the `Link` header | No extra request | The client returns only the parsed body |

**Trade-off:** a little duplication.

**Revisit when:** a third REST list needs paging.

## <a id="d17"></a>📜 D17: The paths of a row

**Chosen:** `_paths` computes the union at each use · **Where:** [`src/hscaffold/module/ticket/start/rule/rule.py:136-145`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L136-L145) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Recompute | `force` does not depend on state left by `judge` | The plan is read a few more times |
| Store it on the instance | One read | Hidden state between the calls |

**Trade-off:** file reads for independence.

**Revisit when:** reading plans shows in timings.

## <a id="d18"></a>📜 D18: Naming the person of a prerequisite

**Chosen:** a `_prerequisite` helper · **Where:** [`src/hscaffold/module/ticket/start/rule/rule.py:147-161`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L147-L161) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper | `judge` stays readable and the choice is logged | One more method |
| Conditional in the generator | Fewer methods | No place to log |

**Trade-off:** one method.

**Revisit when:** the reason no longer has two forms.

## <a id="d19"></a>📜 D19: Two `Degradation` models in one file

**Chosen:** aliases `GitDegradation` and `ToolDegradation` · **Where:** [`src/hscaffold/module/ticket/start/rule/team/team.py:14`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L14), [`src/hscaffold/module/ticket/start/rule/team/team.py:18`](../../../src/hscaffold/module/ticket/start/rule/team/team.py#L18) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Aliases | The degraded path is explicit and typed | Two aliased imports |
| `isinstance(result, list)` | No alias | Says nothing of degradation |

**Trade-off:** longer imports.

**Revisit when:** the two models share a base.

## <a id="d20"></a>📜 D20: Documenting what an override raises

**Chosen:** under `Notes` · **Where:** [`src/hscaffold/extension/adapter/pm/tool.py:284-286`](../../../src/hscaffold/extension/adapter/pm/tool.py#L284-L286) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Notes | The default body raises nothing, so the docstring stays true | The override's contract is less prominent |
| `Raises`, as the abstract methods | Visible contract | Wrong for the default body |

**Trade-off:** accuracy over prominence.

**Revisit when:** the methods become abstract.

## <a id="d21"></a>📜 D21: Documenting the comment operations

**Chosen:** a subsection in the interface page and the READMEs · **Where:** [`docs/technical/interfaces/pm-tool.md:42-63`](../../../docs/technical/interfaces/pm-tool.md#L42-L63), [`src/hscaffold/extension/adapter/pm/README.md:168-176`](../../../src/hscaffold/extension/adapter/pm/README.md#L168-L176) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Own subsection | The 21-operation contract stays intact and the degradation is stated | Readers look in two places |
| Add to the operations table | One table | Suggests they are required |
| Only the GitHub README | Short | The default is not documented |

**Trade-off:** a separate subsection.

**Revisit when:** comments become required.

## <a id="d22"></a>📜 D22: Where the README describes the condition

**Chosen:** a new subsection and a tenth item in the judging list · **Where:** [`src/hscaffold/module/ticket/README.md:677-680`](../../../src/hscaffold/module/ticket/README.md#L677-L680), [`src/hscaffold/module/ticket/README.md:693`](../../../src/hscaffold/module/ticket/README.md#L693) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsection | Team reads, refusals and force stay apart from the one-clone rule | A longer README |
| Extend the list in place | Compact | Mixes two scopes |
| Only in the business logic section | One place | Hides how it works |

**Trade-off:** length for clarity.

**Revisit when:** the README is split.

## <a id="d23"></a>📜 D23: The README diagram

**Chosen:** a flowchart with a refusal node per unreadable place · **Where:** [`src/hscaffold/module/ticket/README.md:728-745`](../../../src/hscaffold/module/ticket/README.md#L728-L745) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart | Shows the order of refusals | Its unreadable-record edge stops at once, while the code goes on reading (follow-up) |
| Sequence diagram | Shows the messages | Hides the decisions |

**Trade-off:** exchanges are not shown.

**Revisit when:** the follow-up on the flowchart is done.

## <a id="d24"></a>📜 D24: The README tree and status

**Chosen:** add `team/` to the tree and a clause to the status note · **Where:** [`src/hscaffold/module/ticket/README.md:30-31`](../../../src/hscaffold/module/ticket/README.md#L30-L31), [`src/hscaffold/module/ticket/README.md:1079-1083`](../../../src/hscaffold/module/ticket/README.md#L1079-L1083) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Update both | They match the code (TKT-29) | Edits shared header text |
| Leave them | No shared edit | Stale |

**Trade-off:** a possible merge of the header with another ticket.

**Revisit when:** the status note is generated.

## <a id="d25"></a>📜 D25: The README on the forced start

**Chosen:** name `StartRule.force` and say nothing calls it yet · **Where:** [`src/hscaffold/module/ticket/README.md:768-772`](../../../src/hscaffold/module/ticket/README.md#L768-L772) · **Source:** K13, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ State the gap | True of the code; the review asked for it | The README shows an unfinished feature |
| Remove the sentence | No gap on show | The behaviour is undocumented |
| Describe a planned `--force` | Reads complete | Claims what does not exist |

**Trade-off:** honesty over polish.

**Revisit when:** a command passes `--force`.

## <a id="d26"></a>📜 D26: The README on the note

**Chosen:** say the note is held and printed by no line · **Where:** [`src/hscaffold/module/ticket/README.md:763-766`](../../../src/hscaffold/module/ticket/README.md#L763-L766) · **Source:** K13, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ State it | Accurate, since the group run never reads the notes | Users do not see the caveat until a later ticket |
| Keep saying it is shown | Matches AC10's wording | False |

**Trade-off:** AC10 holds at the rule's API only.

**Revisit when:** the note is printed.

## <a id="d27"></a>📜 D27: The remote in the tests of the change reader

**Chosen:** branches pushed from a teammate clone, the person's clone made before them · **Where:** [`tests/module/ticket/start/rule/team/change/test_change.py:61-77`](../../../tests/module/ticket/start/rule/team/change/test_change.py#L61-L77) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Teammate clone | The test cannot pass on references already held locally | One more repository per test |
| One clone that deletes its branch and tracking reference | Fewer repositories | Easy to leave a reference behind |

**Trade-off:** slower tests for a true check of the fetch.

**Revisit when:** test time matters.

## <a id="d28"></a>📜 D28: Extra cases of the change reader

**Chosen:** base advancing, rewritten head, unknown base, Git that cannot start · **Where:** [`tests/module/ticket/start/rule/team/change/test_change.py:91-136`](../../../tests/module/ticket/start/rule/team/change/test_change.py#L91-L136) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Add them | Cover the three-dot diff, the forced refspecs and the `SEGitError` path | More Git processes |
| Only the brief's cases | Faster | Those paths untested |

**Trade-off:** time for coverage.

**Revisit when:** the reader changes its Git calls.

## <a id="d29"></a>📜 D29: Fixtures of the change reader tests

**Chosen:** methods of the one test class, reusing the Git adapter helpers · **Where:** [`tests/module/ticket/start/rule/team/change/test_change.py:18-77`](../../../tests/module/ticket/start/rule/team/change/test_change.py#L18-L77) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Methods | Only the task's one file, nothing but the class at module level | A longer class |
| New `helpers.py` and `conftest.py` | Shorter class | Two files for one test class |
| Module-level fixtures | Short | Breaks the module-level rule |

**Trade-off:** class length.

**Revisit when:** a second test class needs the fixtures.

## <a id="d30"></a>📜 D30: The expected record in tests

**Chosen:** literal marker and header · **Where:** [`tests/module/ticket/start/rule/team/publication/test_publication.py:14-15`](../../../tests/module/ticket/start/rule/team/publication/test_publication.py#L14-L15) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Literal | The published format, which other clones read, is pinned byte for byte | A wording change edits the test |
| Build from the class constants | No edit | A format break passes |

**Trade-off:** a deliberate failure on change.

**Revisit when:** the format is versioned.

## <a id="d31"></a>📜 D31: Extra cases of the record

**Chosen:** a shorter ticket ID and a quoted marker · **Where:** [`tests/module/ticket/start/rule/team/publication/test_publication.py:76-89`](../../../tests/module/ticket/start/rule/team/publication/test_publication.py#L76-L89) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Add them | Guard against prefix and substring matching | Two more cases |
| Only another ticket and an ordinary comment | Shorter | The pinned interface's rule untested |

**Trade-off:** small.

**Revisit when:** the marker changes.

## <a id="d32"></a>📜 D32: The stand-in Git host

**Chosen:** subclass the assignee tests' `StandInHost` and override one method · **Where:** [`tests/module/ticket/start/rule/team/stand_in_host.py:14`](../../../tests/module/ticket/start/rule/team/stand_in_host.py#L14) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass | Much less duplicated code | Depends on another feature's test module |
| Implement the adapter again | Independent | Every abstract operation repeated |

**Trade-off:** coupling between tests.

**Revisit when:** a shared stand-in host exists.

## <a id="d33"></a>📜 D33: The stand-in project tool

**Chosen:** subclass `StubPmToolAdapter` and build its degradation directly · **Where:** [`tests/module/ticket/start/rule/team/stand_in_tool.py:51-60`](../../../tests/module/ticket/start/rule/team/stand_in_tool.py#L51-L60) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Build directly | The tests' warning assertions see only the logs of `StartTeam` | Does not exercise `_degrade` |
| Use `_degrade` | Like a real adapter | An extra warning in the logs |

**Trade-off:** less realism.

**Revisit when:** the degradation's shape changes.

## <a id="d34"></a>📜 D34: Repositories in the `StartTeam` tests

**Chosen:** a bare remote and clone for pull request cases, a plain folder otherwise · **Where:** [`tests/module/ticket/start/rule/team/team/helpers.py:85-106`](../../../tests/module/ticket/start/rule/team/team/helpers.py#L85-L106) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Git only where needed | Faster and no mock | Pull request tests depend on `PullRequestChanges` being right |
| A clone for every test | Uniform | Slower |
| A stand-in reader | Isolated | Misses the real read |

**Trade-off:** coupling for realism.

**Revisit when:** the reader is replaced by a host operation.

## <a id="d35"></a>📜 D35: How Ana's record is made in the rule tests

**Chosen:** run Ana's own `StartRule`, or `StartTeam.publish`, from her clone · **Where:** [`tests/module/ticket/start/rule/rule/team/helpers.py:110-122`](../../../tests/module/ticket/start/rule/rule/team/helpers.py#L110-L122) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Run the real code | End to end, with no dependency on the format | A publication bug fails the overlap tests too |
| Write the body by hand | Isolated | Repeats the format |
| Use `StartPublication.body` | Short | Relies on a name the brief does not pin |

**Trade-off:** less isolated failures.

**Revisit when:** those tests become hard to diagnose.

## <a id="d36"></a>📜 D36: Two people in the rule tests

**Chosen:** two real clones of one bare remote with the branch really pushed · **Where:** [`tests/module/ticket/start/rule/rule/team/helpers.py:83-95`](../../../tests/module/ticket/start/rule/rule/team/helpers.py#L83-L95), [`tests/module/ticket/start/rule/rule/team/helpers.py:131-145`](../../../tests/module/ticket/start/rule/rule/team/helpers.py#L131-L145) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Real clones | AC1 asks for two clones, the real Git read is covered, no mock | A few Git subprocesses per test |
| Inject a stand-in reader | Faster | The real read untested there |

**Trade-off:** time.

**Revisit when:** the suite gets too slow.

## <a id="d37"></a>📜 D37: Account IDs in the rule tests

**Chosen:** shaped as emails, so that asserting no `@` in reasons and logs can catch a leak · **Where:** [`tests/module/ticket/start/rule/rule/team/helpers.py:71-80`](../../../tests/module/ticket/start/rule/rule/team/helpers.py#L71-L80) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Email-shaped | The security measure's assertion means something | Covers leaks of the account ID only |
| Plain IDs such as `ana` | Simple | The assertion proves nothing |

**Trade-off:** other leaks are not covered.

**Revisit when:** items carry more personal data.

## <a id="d38"></a>📜 D38: Testing that the methods are optional

**Chosen:** get the method with `getattr` first · **Where:** [`tests/extension/adapter/pm/test_comment.py:46-55`](../../../tests/extension/adapter/pm/test_comment.py#L46-L55) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `getattr` then absence | The test fails until the method exists | An extra assert |
| Assert absence only | Shorter | Passes before the feature exists |

**Trade-off:** none of weight.

**Revisit when:** the methods become required.

## <a id="d39"></a>📜 D39: Failing a later request in the recording

**Chosen:** `fail_next` gains `after`, default 0 · **Where:** [`tests/contract/pm/github/recording/api.py:136-138`](../../../tests/contract/pm/github/recording/api.py#L136-L138) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `after` | A swallowed REST failure is caught, existing callers unchanged | More state in the recording |
| `fail_next` as it was | No change | Only fails the first GraphQL read |
| A separate REST refusal table | Precise | More code |

**Trade-off:** one counter.

**Revisit when:** tests need failures by operation name.

## <a id="d40"></a>📜 D40: Recording the comment endpoints

**Chosen:** a `_comment_rest` method returning `None` for other paths · **Where:** [`tests/contract/pm/github/recording/board.py:377-399`](../../../tests/contract/pm/github/recording/board.py#L377-L399) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate method | Milestone routing untouched | One more method |
| Inline branches in `rest` | No new method | Grows a routing method |

**Trade-off:** small.

**Revisit when:** the recording gets a router.

## <a id="d41"></a>📜 D41: Seeding comments in the recording

**Chosen:** both `seed_comment` and a `comments` accessor · **Where:** [`tests/contract/pm/github/recording/api.py:158-162`](../../../tests/contract/pm/github/recording/api.py#L158-L162) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Both | Paging cases are fast and independent of the write method | Two more methods |
| Only one of the two | Smaller | Weaker tests |
| Seed through `adapter.comment` | Real path | Paging depends on the write |

**Trade-off:** more test code.

**Revisit when:** the recording is reshaped.

## <a id="d42"></a>📜 D42: The paging cases

**Chosen:** 99, 100, 101 and 250 comments, with the number of calls asserted · **Where:** [`tests/contract/pm/github/comment/test_comment.py:76-85`](../../../tests/contract/pm/github/comment/test_comment.py#L76-L85) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Boundaries | Pins the stop rule at its edge | A few more requests |
| Only more than 100 | Faster | The boundary untested |

**Trade-off:** time.

**Revisit when:** the page size changes.

## 🧐 Assumptions behind the choices

None.
