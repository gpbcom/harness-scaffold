# 🎫 T9.57: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The twelve acceptance criteria of [TICKET.md](TICKET.md), from BR-F5-08, BR-F5-16, BR-F5-17, UC-F5-09 and UC-F7-06.
- The layers and file shape of [`AGENT.md`](../../../AGENT.md): no public method returns a dictionary, and five Python files a folder at most, so new tests sit in sub-folders.
- A machine over its limits is waited for (BR-F5-09), and a second run changes no file ([reliability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- [D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): the bootstrap's improvements become the engine's.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the areas of a ticket come from | the backticked paths of the roadmap row, a folder or one file | Lock every area for prose | Prose rows lock only plan files |
| [📜 D2](#d2) | Where a forced start is refused for a missing plan or the machine limits | gate both in the group run before the rule is forced | Refuse in the rule | Gate not shared with other callers |
| [📜 D3](#d3) | How a forced ticket waits for the machine limits | cut its reasons to the limit reason alone | Widen `_only_limit` | Other reasons hidden while waiting |
| [📜 D4](#d4) | Which merge tells that a checkout is behind | the newest commit whose subject names the prerequisite must be an ancestor of HEAD | Require an up-to-date branch | Fails open on Git errors |
| [📜 D5](#d5) | Which phase the efficiency gate looks at | only the phase just before the ticket's own | Every earlier phase | Older gaps pass |
| [📜 D6](#d6) | How the largest set is found | an exact branch and bound over bitmasks | Greedy | Exponential worst case |
| [📜 D7](#d7) | How the order and the conflicts are returned | `order` takes the roadmap rows and `conflicts` returns a list of pairs | Return dictionaries | Recount per call |
| [📜 D8](#d8) | What the team's cap counts | the runs going in this process | Count unmerged tickets | Cap on runs only |
| [📜 D9](#d9) | What a kind of area is and when pilots apply | the first folder of a folder area, for a whole phase reference | Finer kinds | Coarse kinds |
| [📜 D10](#d10) | How an issue reference is resolved | through the `tool_id` of the board file's records | Query the tool | Depends on the board file |
| [📜 D11](#d11) | Shape of the new configuration | two optional sections, absent unless written | Always written | None checks |
| [📜 D12](#d12) | Whether to add a pilots command | no `ticket pilots` command; its parity test stays marked | Add the command | Test stays marked |
| [📜 D13](#d13) | When forced events are written | one progress event per reason, only when the start goes ahead | Write before publishing | No record of refusals |
| [📜 D14](#d14) | How a chosen ticket is started | judge every pending ticket, choose, then judge each chosen one again | Reuse the first verdict | Double judging |
| [📜 D15](#d15) | How the limit case is tested | a meter that always reads 100 percent and a 2 second timeout | Falling meter | Slow, partial |
| [📜 D16](#d16) | Where the manual explains the options | one paragraph after the UC-F5-04 link | Bullet list | Away from the help |
| [📜 D17](#d17) | How the manual's help block is written | copied from the real command output | Hand-written block | Differs from the brief |
| [📜 D18](#d18) | How the README claims flagged by the review were fixed | rewrite the three sentences in place | Rewrite the sections | Long lines |

## <a id="d1"></a>📜 D1: Where the areas of a ticket come from

**Chosen:** the backticked paths of the roadmap row, a folder or one file · **Where:** [`src/hscaffold/module/ticket/start/rule/area/area.py:46`](../../../src/hscaffold/module/ticket/start/rule/area/area.py#L46) · **Source:** plan assumptions, BR-F5-08

| Option | For | Against |
| --- | --- | --- |
| ✅ Backticked paths of the row's `where` | The same reading the planner facts already make, reused in [`src/hscaffold/module/ticket/start/rule/area/area.py:61`](../../../src/hscaffold/module/ticket/start/rule/area/area.py#L61); a root file locks only itself | Packs contribute through their mergeable files only, with no area hook |
| Lock every area for a row written in prose, as the bootstrap does | Never misses an overlap | The plan states it would hold every existing sample ticket |
| An area hook on each language pack | BR-F5-08 says areas come from the packs and the layout | No pack is given such a hook by this ticket; the plan reads the rule as met by the layout and the mergeable files |

**Trade-off:** A row with no backticked path locks nothing beyond its plan files.

**Revisit when:** a pack needs areas the roadmap row cannot name.

## <a id="d2"></a>📜 D2: Where a forced start is refused for a missing plan or the machine limits

**Chosen:** gate both in the group run before the rule is forced · **Where:** [`src/hscaffold/module/ticket/group/run/run.py:331`](../../../src/hscaffold/module/ticket/group/run/run.py#L331) · **Source:** FIX-K22+K10, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ In `TicketGroupRun._overrides` | No forced event and no publication happen, and the rule stays unchanged | Another caller of `StartRule.force` does not get the gate |
| Make `StartRule.force` refuse these reasons | Every caller would get the gate | The rule was not in that task |
| Filter unplanned tickets out in `resolve` | They would never reach the rule | It would not cover the machine limits, and the reason of the held ticket would not be reported |

**Trade-off:** The protection lives in the group run, not in the start rule.

**Revisit when:** a second caller of `StartRule.force` appears.

## <a id="d3"></a>📜 D3: How a forced ticket waits for the machine limits

**Chosen:** cut its reasons to the limit reason alone · **Where:** [`src/hscaffold/module/ticket/group/run/run.py:333-336`](../../../src/hscaffold/module/ticket/group/run/run.py#L333-L336) · **Source:** FIX-K22+K10, reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Narrow the reasons to the limit reason | `_only_limit` at [`src/hscaffold/module/ticket/group/run/run.py:174`](../../../src/hscaffold/module/ticket/group/run/run.py#L174) keeps one meaning and the group waits (BR-F5-09) | While the limits hold, the ticket's other reasons are not listed |
| Change `_only_limit` to accept mixed reasons when forced | All reasons stay listed | Gives the method a second meaning |

**Trade-off:** The listing of the other reasons is lost while waiting.

**Revisit when:** the person needs to see every reason during a wait.

## <a id="d4"></a>📜 D4: Which merge tells that a checkout is behind

**Chosen:** the newest commit whose subject names the prerequisite must be an ancestor of HEAD · **Where:** [`src/hscaffold/module/ticket/start/rule/checkout/checkout.py:108`](../../../src/hscaffold/module/ticket/start/rule/checkout/checkout.py#L108) · **Source:** plan assumptions, BR-F5-16

| Option | For | Against |
| --- | --- | --- |
| ✅ Commit subject and `merge-base --is-ancestor` | Works from Git alone; the origin branch is preferred, else the local one, [`src/hscaffold/module/ticket/start/rule/checkout/checkout.py:48`](../../../src/hscaffold/module/ticket/start/rule/checkout/checkout.py#L48) | Depends on the subject naming the ticket; a Git failure holds nothing |
| Compare HEAD with the whole development branch | Needs no commit subject | BR-F5-16 is about the merged prerequisites, so unrelated commits would hold tickets |

**Trade-off:** A failure to read Git lets the ticket start, with a warning in the log.

**Revisit when:** merge commits stop naming their ticket, or the repeated `git log` costs too much (follow-up).

## <a id="d5"></a>📜 D5: Which phase the efficiency gate looks at

**Chosen:** only the phase just before the ticket's own · **Where:** [`src/hscaffold/module/ticket/start/rule/phase/phase.py:67`](../../../src/hscaffold/module/ticket/start/rule/phase/phase.py#L67) · **Source:** plan assumptions, UC-F7-06

| Option | For | Against |
| --- | --- | --- |
| ✅ Phase n-1 only | Its tickets come from the roadmap and the done tickets, so a project with no readable roadmap still has a gate, [`src/hscaffold/module/ticket/start/rule/phase/phase.py:81`](../../../src/hscaffold/module/ticket/start/rule/phase/phase.py#L81) | An older phase without a report is not caught |
| Every earlier phase | Catches any missing report | The plan records phase n-1; no further reason is given (open point) |

**Trade-off:** Only the latest phase is enforced.

**Revisit when:** reports of older phases must be enforced too.

## <a id="d6"></a>📜 D6: How the largest set is found

**Chosen:** an exact branch and bound over bitmasks · **Where:** [`src/hscaffold/module/ticket/group/choice/choice.py:60`](../../../src/hscaffold/module/ticket/group/choice/choice.py#L60) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact search | BR-F5-17 asks for the largest set; ties go to the earliest ticket, so a second run gives the same set | Exponential in the worst case, not measured |
| Greedy choice in order | Linear and simple | Can return a smaller set than the largest |

**Trade-off:** Worst-case time for an exact answer on groups of a few dozen tickets.

**Revisit when:** a large group with sparse conflicts is slow (follow-up).

## <a id="d7"></a>📜 D7: How the order and the conflicts are returned

**Chosen:** `order` takes the roadmap rows and `conflicts` returns a list of pairs · **Where:** [`src/hscaffold/module/ticket/group/choice/choice.py:88`](../../../src/hscaffold/module/ticket/group/choice/choice.py#L88) · **Source:** plan change approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ Rows in, lists out | No public method returns a dictionary (AGENT.md); the count stays in a private helper, [`src/hscaffold/module/ticket/group/choice/choice.py:38`](../../../src/hscaffold/module/ticket/group/choice/choice.py#L38) | `order` recounts the dependents on each call |
| Return a dictionary of counts or of neighbours | Direct lookup for the caller | Refused by the raw-dictionary rule of AGENT.md |

**Trade-off:** Some recomputation for a rule kept.

**Revisit when:** the count shows in a profile.

## <a id="d8"></a>📜 D8: What the team's cap counts

**Chosen:** the runs going in this process · **Where:** [`src/hscaffold/module/ticket/group/run/run.py:290`](../../../src/hscaffold/module/ticket/group/run/run.py#L290) · **Source:** read from the diff, reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ `max_running` less the runs going | Needs no state beyond the process | A slot frees when a run ends, which can be at awaiting review; forced starts skip the cap |
| Count the tickets not yet merged | Bounds the unmerged work | Named by the review as the other reading; not decided (open point) |

**Trade-off:** The cap bounds concurrent runs, not unmerged tickets.

**Revisit when:** the person decides the other reading is meant.

## <a id="d9"></a>📜 D9: What a kind of area is and when pilots apply

**Chosen:** the first folder of a folder area, for a whole phase reference · **Where:** [`src/hscaffold/module/ticket/group/pilot/pilot.py:80`](../../../src/hscaffold/module/ticket/group/pilot/pilot.py#L80) · **Source:** plan assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ First folder, `docs` and files excluded | Follows the bootstrap's pilot finder, the specifications defining no kind | Areas under one first folder, such as the source folder, are one kind |
| A finer kind, such as the layer folder | Tells more areas apart | Not stated by any specification; the plan takes the most conservative reading |

**Trade-off:** Coarse kinds. As written, pilots hold every other ready ticket of the group, including tickets of other references ([`src/hscaffold/module/ticket/group/run/run.py:313-317`](../../../src/hscaffold/module/ticket/group/run/run.py#L313-L317)); whether that is wanted is an open point.

**Revisit when:** the specifications define a kind, or a group mixes a phase with other references.

## <a id="d10"></a>📜 D10: How an issue reference is resolved

**Chosen:** through the `tool_id` of the board file's records · **Where:** [`src/hscaffold/module/ticket/group/group.py:157`](../../../src/hscaffold/module/ticket/group/group.py#L157) · **Source:** plan assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the board file | Local, and already read by `BoardFile` | A missing or stale file makes the reference unknown |
| Ask the project-management tool | Always current | Why it was not chosen is not recorded (open point) |

**Trade-off:** The reference is only as current as the board file.

**Revisit when:** people name issues the board file does not hold yet.

## <a id="d11"></a>📜 D11: Shape of the new configuration

**Chosen:** two optional sections, absent unless written · **Where:** [`src/hscaffold/model/core/config/ticket/config.py:17`](../../../src/hscaffold/model/core/config/ticket/config.py#L17) · **Source:** plan assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ `tickets` and `rules.efficiency`, optional | Existing configuration files and dumps are unchanged | Callers handle an absent section, as in [`src/hscaffold/model/core/config/rule/config.py:398-404`](../../../src/hscaffold/model/core/config/rule/config.py#L398-L404) |
| Always write the defaults | No `None` checks | Would change existing dumps |
| Also add `rules.efficiency.dir` | Would let the report folder move | Nothing in the engine reads it yet |

**Trade-off:** Absence checks in the callers.

**Revisit when:** a later ticket reads a report folder.

## <a id="d12"></a>📜 D12: Whether to add a pilots command

**Chosen:** no `ticket pilots` command; its parity test stays marked · **Where:** [`src/hscaffold/command/ticket/ticket.py:44`](../../../src/hscaffold/command/ticket/ticket.py#L44) · **Source:** plan assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ No new command | I-T01-01 does not list it, and REQ-T04-12 gives the pilots to the board command of T9.58 | The parity test of the command stays failing |
| Add `ticket pilots` | Would pass the parity test | Adds a command no specification lists |

**Trade-off:** One parity test stays marked.

**Revisit when:** T9.58 delivers the pilot list.

## <a id="d13"></a>📜 D13: When forced events are written

**Chosen:** one progress event per reason, only when the start goes ahead · **Where:** [`src/hscaffold/module/ticket/start/rule/rule.py:373-377`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L373-L377) · **Source:** plan assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ After the refusals are known | A refused start leaves no progress file saying it started | The refused attempt is only in the log, [`src/hscaffold/module/ticket/start/rule/rule.py:363-364`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L363-L364) |
| Write them before publishing the team record | Records every attempt | A publication failure still refuses the start, so the event would be false |

**Trade-off:** Refused attempts are not in the progress file.

**Revisit when:** attempts must be audited.

## <a id="d14"></a>📜 D14: How a chosen ticket is started

**Chosen:** judge every pending ticket, choose, then judge each chosen one again · **Where:** [`src/hscaffold/module/ticket/group/run/run.py:500-510`](../../../src/hscaffold/module/ticket/group/run/run.py#L500-L510) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Judge twice | The place and the verdict are current when the ticket starts, after earlier starts of the same pass | Twice the Git reads. With a team, the first judgement publishes the record of every ready ticket ([`src/hscaffold/module/ticket/start/rule/rule.py:442-443`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L442-L443)), chosen or not (open point) |
| Start from the first verdict | Half the work | A ticket started earlier in the pass would not be seen by the rule |

**Trade-off:** Extra reads, and possibly records published for tickets left waiting.

**Revisit when:** a team runs groups, or judging is slow.

## <a id="d15"></a>📜 D15: How the limit case is tested

**Chosen:** a meter that always reads 100 percent and a 2 second timeout · **Where:** [`tests/module/ticket/group/run/start/test_force.py`](../../../tests/module/ticket/group/run/start/test_force.py) · **Source:** FIX-K22+K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Fixed full meter | Deterministic, with no patching | Takes 2 seconds and does not cover the later forced start |
| A meter that falls after some reads, with the poll interval patched | Quicker and shows the later start | Needs patching |

**Trade-off:** Coverage of the start after the wait.

**Revisit when:** the test is next edited (follow-up).

## <a id="d16"></a>📜 D16: Where the manual explains the options

**Chosen:** one paragraph after the UC-F5-04 link · **Where:** [`docs/manual/f05-tickets.md:119-124`](../../../docs/manual/f05-tickets.md#L119-L124) · **Source:** K27

| Option | For | Against |
| --- | --- | --- |
| ✅ Paragraph with one sentence per option and a rule link each | Keeps the explanation next to the use case | It sits before the example, not beside the help block |
| A bullet list under the console block | Easy to scan | Further from the use case |
| Sentences after the console block, beside the terminal note | Beside the help | Further from the use case |

**Trade-off:** Distance from the help block.

**Revisit when:** the page gains more options.

## <a id="d17"></a>📜 D17: How the manual's help block is written

**Chosen:** copied from the real command output · **Where:** [`docs/manual/f05-tickets.md:140-145`](../../../docs/manual/f05-tickets.md#L140-L145) · **Source:** K27

| Option | For | Against |
| --- | --- | --- |
| ✅ Real output | The manual test compares the page with the command | Differs from the wording of the task's brief where the command does |
| Write it from the brief | Follows the brief | Would drift from the command and fail the manual test |

**Trade-off:** The brief's wording gives way to the command.

**Revisit when:** the help texts change.

## <a id="d18"></a>📜 D18: How the README claims flagged by the review were fixed

**Chosen:** rewrite the three sentences in place · **Where:** [`src/hscaffold/module/ticket/README.md:790`](../../../src/hscaffold/module/ticket/README.md#L790) · **Source:** K24

| Option | For | Against |
| --- | --- | --- |
| ✅ In place | Smallest edit, the rest untouched | Other parts of the task's brief were not audited again, and lines are long |
| Rewrite the pilots and phase-gate sections | Could rewrap and recheck everything | Larger edit than the findings asked |
| Add a paragraph on the largest set | Leaves the old text | The wrong claims would remain |

**Trade-off:** Long lines and an unaudited remainder.

**Revisit when:** the README is next edited (follow-up).

## 🧐 Assumptions behind the choices

- When the machine is over its limits and the ticket has no reason the assignee condition refuses, a forced group ticket's reasons are cut to the limit reason alone, so the group waits and judges it again (BR-F5-09): supports [D3](#d3).
