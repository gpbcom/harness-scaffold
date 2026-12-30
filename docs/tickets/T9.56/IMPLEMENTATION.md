# 🎫 T9.56: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A claim is proved by its one check, on the ticket's tree and then with the blocked task's change, once per round, never a whole suite ([BR-F5-15](../../specs/02-functional/f05-tickets/business-rules/br-f5-15-a-blocker-claim-is-proved-before-a-file-changes-hands.md), criteria 1 to 11 of [TICKET.md](TICKET.md)).
- Another task's file reaches its owner and the rest is applied without running the handing task again ([REQ-T06-10](../../specs/03-technical/t06-orchestrator/requirements/req-t06-10-blocking-findings-reach-the-owners-of-their-files.md), [REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)).
- Layers only call downwards, so the engine cannot use the language packs of the module layer directly (D54, in [`AGENT.md`](../../../AGENT.md)).
- Models are Pydantic with a validator per field, and no public method returns a dictionary ([`AGENT.md`](../../../AGENT.md)).
- [`src/hscaffold/module/ticket/run/run.py`](../../../src/hscaffold/module/ticket/run/run.py) was held by another open ticket, so it does not change ([PLAN.md](PLAN.md)).
- Nothing stages or commits in the main checkout, and temporary worktrees are removed (TKT-5, TKT-27).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where a claim is proved | Throwaway worktree, patch applied second | Run in the main checkout | A worktree per proof |
| [📜 D2](#d2) | Check that cannot run | Owned file goes to its owner | Treat as not proved | Some fixes without proof |
| [📜 D3](#d3) | Another task's file in a hand-off | Forward existing files | Refuse, as BR-F5-03 says | Specifications now differ |
| [📜 D4](#d4) | How to cut the patch | Sections plus `git apply --exclude` | Rewrite a filtered patch | Header parsing |
| [📜 D5](#d5) | Rename reaching another task | Refuse the whole hand-off | Forward the rename | Task runs again |
| [📜 D6](#d6) | Keeping held forwards | In memory | Save with the journal | Lost if the run stops |
| [📜 D7](#d7) | Which check a claim names | First node id or test-writer file | Any command named | Suites are ignored |
| [📜 D8](#d8) | Reading a node id | `FixRouter.files_named` | A second expression | Spaces cut an id |
| [📜 D9](#d9) | Target of a claim with no check | Claimed test, else a writer's test | The whole suite | May find none |
| [📜 D10](#d10) | What "since the ticket started" means | Merge base with development | Recorded start commit | Missing branch reads as unchanged |
| [📜 D11](#d11) | Development diff flags | `--no-renames -z :(literal)` | Plain `--name-only` | Longer command |
| [📜 D12](#d12) | Finding the merge base | Probe, then call | Catch `SEGitError` | One more Git run |
| [📜 D13](#d13) | How the check runs | Pack `test` command, no install | Install first | A missing install reads as failed |
| [📜 D14](#d14) | Which pack holds a target | Extension, then folder | Extension alone | A test outside every folder is unchecked |
| [📜 D15](#d15) | Returning the pack match | Private tuple | A new model | Unnamed fields |
| [📜 D16](#d16) | Worktree removal in the prover | Separate helper with `finally` | One long method | Two more methods |
| [📜 D17](#d17) | What is recorded | Every proof | Only checked ones | Target not remapped in a round |
| [📜 D18](#d18) | Splitting the judge | Cheap rules, then `_decide` | One method | Rules in two places |
| [📜 D19](#d19) | Lifetime of judge objects | New per call, prover kept | Build once | Small objects per task |
| [📜 D20](#d20) | Claims of one task | One after the other | `asyncio.gather` | Slower |
| [📜 D21](#d21) | Passing claims in | Optional argument | Wired in the run | A default built inside |
| [📜 D22](#d22) | Creating claims in the fix round | Lazily | In `__init__` | State set late |
| [📜 D23](#d23) | Where criterion 11 applies | Review fix round only | A verify fix round | None exists yet |
| [📜 D24](#d24) | Stale GIVE | Checked again, becomes FIX | Apply as judged | One more read |
| [📜 D25](#d25) | Wait cycles | Walk the chain | Bound the rounds | A small graph walk |
| [📜 D26](#d26) | Forward loops | Bound per task and file | No bound | A third change stops |
| [📜 D27](#d27) | Forward during a fix in review | Fail | Forward again | Another review run |
| [📜 D28](#d28) | Fixers pending when an owner runs | Integrate them first | Keep all pending | Several integrations |
| [📜 D29](#d29) | Recording a file given | Shared `_own` helper | Call `_append` | Extra helper |
| [📜 D30](#d30) | Forwarded files on conflict | Passed to `_resolve` | Filter on `self.forwarded` | An extra parameter |
| [📜 D31](#d31) | Judgement validator names | `validate_owner_decision` | Pinned name for both | Differs from the interface |
| [📜 D32](#d32) | Nested model errors | Wrap into the outer exception | Let Pydantic raise | A few more lines |
| [📜 D33](#d33) | Forwarded change validator name | `validate_distinct_owner` | One combined method | Differs from the interface |
| [📜 D34](#d34) | Errors of `forwarded` | One exception with the cause | Pydantic's list validation | Detail only in the cause |
| [📜 D35](#d35) | Starting order with the other ticket | Own the shared documents and wait | Drop criterion 12 | The ticket waited |
| [📜 D36](#d36) | Mutual-wait parity test | Stays expected to fail | Include it | A gap stays open |
| [📜 D37](#d37) | Parity test of an uncommitted wave | Expect forwarding | Drop K03 from ownership | No refusal there |
| [📜 D38](#d38) | One-reading test | Judge by the written file | Read forwarded changes | Effect only |
| [📜 D39](#d39) | Intruder parity test | Owner fails its second run | Drop the raise | Success path tested elsewhere |
| [📜 D40](#d40) | Rest-of-hand-off parity test | Compare file content | Count starts of K01 | Starts not pinned |
| [📜 D41](#d41) | Result model tests before the code | Import the exception package | Import names directly | One odd reference |
| [📜 D42](#d42) | Bad `forwarded` values | Own parametrised test | Extend the old list | Cases split |
| [📜 D43](#d43) | Test data for `forwarded` | `full_with_forwarded()` | Change `full()` | Two helpers |
| [📜 D44](#d44) | Engine stand-in check | Constructor flags | A raising class | A branch untested |
| [📜 D45](#d45) | Patches in prover tests | Real `git diff` | Hand-written | Helper repeated |
| [📜 D46](#d46) | Drift test setup | Local refs | A bare remote | No real fetch |
| [📜 D47](#d47) | Forwarded items in tests | Attributes only | Import the model | Class not asserted |
| [📜 D48](#d48) | Odd file names | A parametrised case | Test private helpers | One commit per case |
| [📜 D49](#d49) | Ordering of forwards | K02 before K01 | K01 then K02 | None |
| [📜 D50](#d50) | Test command stand-in | A recording script | Real pytest | pytest not proven |
| [📜 D51](#d51) | Pack with no test command | The generic pack | A stand-in pack | Depends on `.go` |
| [📜 D52](#d52) | Asserting the check result | Attributes only | `isinstance` | Type left to others |
| [📜 D53](#d53) | Typing the recorded runs | `List[Dict[str, JsonValue]]` | Cast or split | `str()` hides a type |
| [📜 D54](#d54) | New error tests | `getattr` in the test | Top import | Names are strings |
| [📜 D55](#d55) | Forward test helpers | Local small helpers | Shared module | Some duplication |
| [📜 D56](#d56) | Conflict with another task's file | Add a case | Clean patch only | One more test |
| [📜 D57](#d57) | Old refused case | Drop it, keep parametrize | Rewrite or flatten | A one-case parametrize |
| [📜 D58](#d58) | Proving "passes then fails" | A file the blocked task creates | Edit the writer's test | Less realistic name |
| [📜 D59](#d59) | Pending patch in claims tests | Write it directly | Run a worker | Relies on the interface |
| [📜 D60](#d60) | Order of the done check | Owner plants a lint error | Record calls | Depends on the stand-in |
| [📜 D61](#d61) | Review fix round fixture | Own two-task plan run once | Default plan or hand-built | One run per test |
| [📜 D62](#d62) | Claims in the orchestrator README | Own subsection | Table or prose | Longer |
| [📜 D63](#d63) | Judge rules in the README | One numbered list | A note before it | Numbers shift |
| [📜 D64](#d64) | `ClaimTarget` order in the README | Full order | One-line summary | Longer paragraph |
| [📜 D65](#d65) | Forwarding rule in the README | A paragraph | Table row | Less scannable |
| [📜 D66](#d66) | Claims in the ticket README | One shared section | In two sections | A link to follow |
| [📜 D67](#d67) | Old owner sentence | Replace with a link | Keep the ticket reference | None beyond wording |
| [📜 D68](#d68) | Review round in the README | Present owner rule | Claim the judge for findings | None |
| [📜 D69](#d69) | Parity row edit | Only the `TKT-19` row | Update other text | None |

## <a id="d1"></a>📜 D1: Where a claim is proved

**Chosen:** a throwaway worktree copied from the main checkout, the patch applied for the second run · **Where:** [`src/hscaffold/engine/orchestrator/fix/proof/proof.py:101`](../../../src/hscaffold/engine/orchestrator/fix/proof/proof.py#L101) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Throwaway worktree | The main checkout is never touched, and removal is in a `finally` | One worktree per proof |
| Run in the main checkout | No worktree to create | Applying the patch would change the tree the run integrates into |

**Trade-off:** disk work per proof for a tree that stays clean.

**Revisit when:** creating worktrees dominates the time of a blocked round.

## <a id="d2"></a>📜 D2: What an unchecked claim does

**Chosen:** an owned file goes to its owner, an unowned one stops the run · **Where:** [`src/hscaffold/engine/orchestrator/fix/judge/judge.py:123`](../../../src/hscaffold/engine/orchestrator/fix/judge/judge.py#L123) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Owner for owned, stop for unowned | Keeps the routing of REQ-T06-10 and the tests that run with no language pack | An owner is run on an unproved claim |
| Return every unchecked claim | Nothing changes hands without proof | A project with no pack could never route a claim |

**Trade-off:** strictness given up to keep existing routing. It is a follow-up for the person to confirm.

**Revisit when:** BR-F5-15 is confirmed, or an open question answers it.

## <a id="d3"></a>📜 D3: What to do with another task's existing file in a hand-off

**Chosen:** forward its change to the owner and apply the rest · **Where:** [`src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py:495`](../../../src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py#L495) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Forward existing files of other tasks | Matches the `TKT-19` parity row and criterion 12, and the handing task is not run again | [BR-F5-03](../../specs/02-functional/f05-tickets/business-rules/br-f5-03-a-file-is-owned-by-one-task-per-wave.md) and [E-F5-04](../../specs/02-functional/f05-tickets/data/e-f5-04-hand-off.md) still say it is refused |
| Refuse the whole hand-off | What the two pages say | Fails the parity row |

New or unowned files are still refused whole.

**Trade-off:** a known difference with two specification pages, listed as a follow-up.

**Revisit when:** the specifications are aligned.

## <a id="d4"></a>📜 D4: How to apply the rest of a patch

**Chosen:** split the patch on its `diff --git` headers and apply with `git apply --exclude`, glob characters escaped · **Where:** [`src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py:164`](../../../src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py#L164) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Sections and `--exclude` | The saved patch is untouched and Git does the filtering | File names are read from headers, quoted and renamed ones included |
| Rewrite a filtered patch file | No exclude escaping | Changes what was saved |
| One `git diff` per file at save time | No header parsing | Changes how hand-offs are saved |

**Trade-off:** some header parsing for an unchanged patch.

**Revisit when:** a header form is met that the parser misses.

## <a id="d5"></a>📜 D5: A rename or copy that reaches another task's file

**Chosen:** refuse the whole hand-off · **Where:** [`src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py:498`](../../../src/hscaffold/engine/orchestrator/worktree/handoff/handoff.py#L498) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | A move is never half applied | The task runs again in this rare case |
| Forward the rename section | No rerun | The two halves of a move could land apart |

**Trade-off:** a rerun for safety.

**Revisit when:** renames across tasks become frequent.

## <a id="d6"></a>📜 D6: Where held forwards and waiting tasks live

**Chosen:** in memory, in the wave · **Where:** [`src/hscaffold/module/ticket/run/wave/wave.py:144`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L144) · **Source:** read from the diff, raised in review

| Option | For | Against |
| --- | --- | --- |
| ✅ In memory | No new journal data | A run that stops before the owner runs loses the change, only the event remains |
| Save with the journal | A re-run would send it | A new journal field |

**Trade-off:** simplicity over resuming. No reason is recorded for it, so it stays an open point, listed as a follow-up.

**Revisit when:** the follow-up is taken up.

## <a id="d7"></a>📜 D7: Which check a claim names

**Chosen:** the first word that is a node id or a test-writer's file · **Where:** [`src/hscaffold/engine/orchestrator/fix/claim/claim.py:86`](../../../src/hscaffold/engine/orchestrator/fix/claim/claim.py#L86) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Node id or test-writer file | The narrowest reading of what the specifications leave open, and never a suite | A folder, glob or command names none |
| Run any command named | Honours what the worker wrote | Could run a whole suite, which BR-F5-15 forbids |

**Trade-off:** some named checks are ignored in favour of the fallback target.

**Revisit when:** the specifications define how a claim names its check.

## <a id="d8"></a>📜 D8: Reading a node id

**Chosen:** `FixRouter.files_named` on the part before `::`, punctuation stripped · **Where:** [`src/hscaffold/engine/orchestrator/fix/claim/claim.py:58`](../../../src/hscaffold/engine/orchestrator/fix/claim/claim.py#L58) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the path reader | No second path reader | A parametrised id with spaces is cut at the first space |
| A second expression for node ids | Could keep spaces | Two ways of reading a path |

**Trade-off:** rare ids are cut.

**Revisit when:** such ids are claimed in practice.

## <a id="d9"></a>📜 D9: The target of a claim with no check

**Chosen:** the claimed file when it is a test, else the first test of the owner's test-writers, then of the blocked task's · **Where:** [`src/hscaffold/engine/orchestrator/fix/target/target.py:101`](../../../src/hscaffold/engine/orchestrator/fix/target/target.py#L101) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One mapped test file | BR-F5-15's proposed fallback, never a suite | May find no target, so the claim is unchecked |
| Run the whole suite | Always a result | Forbidden by the rule |

**Trade-off:** some claims stay unchecked.

**Revisit when:** BR-F5-15 is confirmed with another mapping.

## <a id="d10"></a>📜 D10: Since when a file counts as changed

**Chosen:** since the merge base of HEAD and the development branch, remote first · **Where:** [`src/hscaffold/engine/orchestrator/fix/drift/drift.py:84`](../../../src/hscaffold/engine/orchestrator/fix/drift/drift.py#L84) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Merge base | Needs no stored data and works with a local branch only (TKT-24) | No branch reads as unchanged, with a warning |
| A commit recorded at the start | Exact | No such record was specified |

**Trade-off:** a missing branch never stops a run.

**Revisit when:** the run records its starting commit.

## <a id="d11"></a>📜 D11: The flags of the development diff

**Chosen:** `--no-renames -z` with a `:(literal)` pathspec · **Where:** [`src/hscaffold/engine/orchestrator/fix/drift/drift.py:91`](../../../src/hscaffold/engine/orchestrator/fix/drift/drift.py#L91) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Literal, no renames | A moved file counts as changed, and odd names cannot mislead | Longer than the interface states |
| Plain `--name-only -- <path>` | Shorter | Globs and renames could mislead |

**Trade-off:** a longer command.

**Revisit when:** a renamed file should count as unchanged.

## <a id="d12"></a>📜 D12: Finding the merge base

**Chosen:** probe for the exit code, then call for the commit · **Where:** [`src/hscaffold/engine/orchestrator/fix/drift/drift.py:85`](../../../src/hscaffold/engine/orchestrator/fix/drift/drift.py#L85) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Probe then call | No exception as control flow, no change outside the task | One more Git run, and a real error at the probe reads as no merge base |
| Catch `SEGitError` | One run | Exception as control flow |
| New `GitProcess` method returning both | One run | Changes a file outside the task |

**Trade-off:** one extra Git run.

**Revisit when:** `GitProcess` returns the code with the output.

## <a id="d13"></a>📜 D13: How the check is run

**Chosen:** the pack's `test` command with the one target, with no install step · **Where:** [`src/hscaffold/module/ticket/run/check/check.py:127`](../../../src/hscaffold/module/ticket/run/check/check.py#L127) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Test command only | One run, as the interface pins | With no installed dependencies it reads as `passed=False` |
| Install first, as `TicketTestLoad` does for TypeScript | Works in a bare worktree | More runs per proof |

**Trade-off:** a check may fail for a reason unrelated to the claim. A follow-up also covers targets that do not exist.

**Revisit when:** a pack needs an install to run its tests.

## <a id="d14"></a>📜 D14: Which pack holds a target

**Chosen:** the first pack whose extensions and folders both match · **Where:** [`src/hscaffold/module/ticket/run/check/check.py:65`](../../../src/hscaffold/module/ticket/run/check/check.py#L65) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Extension, then folder | Other packs are skipped without reading their folders | A test outside every pack folder is unchecked |
| Folder first | Same result | Reads folders for every pack |
| Extension alone | Fewer unchecked | Could run in the wrong folder |

**Trade-off:** some multi-language tests stay unchecked.

**Revisit when:** a project keeps tests outside its pack folders.

## <a id="d15"></a>📜 D15: How the pack match is returned

**Chosen:** a private tuple · **Where:** [`src/hscaffold/module/ticket/run/check/check.py:52`](../../../src/hscaffold/module/ticket/run/check/check.py#L52) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Private `_holder` tuple | Keeps `result()` short, private helpers may hold raw values | Unnamed fields |
| A new model | Named fields | A model for an internal value |

**Trade-off:** readability of the fields.

**Revisit when:** the match is needed elsewhere.

## <a id="d16"></a>📜 D16: Removing the proof worktree

**Chosen:** one helper creates and removes, another runs the check · **Where:** [`src/hscaffold/engine/orchestrator/fix/proof/proof.py:101`](../../../src/hscaffold/engine/orchestrator/fix/proof/proof.py#L101) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Two helpers | Removal is apart from the outcome logic (TKT-27) | Two more private methods |
| One long method | Fewer methods | Mixes cleanup and logic |

**Trade-off:** more methods.

**Revisit when:** not expected.

## <a id="d17"></a>📜 D17: Which proofs are recorded

**Chosen:** every one, including a claim with no target · **Where:** [`src/hscaffold/engine/orchestrator/fix/proof/proof.py:173`](../../../src/hscaffold/engine/orchestrator/fix/proof/proof.py#L173) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Every proof | `recorded_proof` answers for every proved claim | A claim with no target is not remapped in the round |
| Only checked ones | Could map a target later | Gaps in the record |

**Trade-off:** no remapping within a round.

**Revisit when:** the plan's files can change within a round.

## <a id="d18"></a>📜 D18: Splitting the judge's rules

**Chosen:** the rules that run nothing in `judge`, the rest in `_decide` · **Where:** [`src/hscaffold/engine/orchestrator/fix/judge/judge.py:110`](../../../src/hscaffold/engine/orchestrator/fix/judge/judge.py#L110) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Two methods | The rules that run nothing are visibly before the proof | Rules split in two places |
| One method with all rules | One place | Mixes async and sync logic |
| One method per decision | Small methods | The order becomes hard to see |

**Trade-off:** two places to read.

**Revisit when:** more rules arrive.

## <a id="d19"></a>📜 D19: Lifetime of the judge's objects

**Chosen:** a new judge, reader and target per call, one prover kept · **Where:** [`src/hscaffold/module/ticket/run/claim/claim.py:119`](../../../src/hscaffold/module/ticket/run/claim/claim.py#L119) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Rebuild per call, replace the prover's target | `FileOwnership` copies its entries, so files given later are seen, and recorded proofs survive | A few small objects per blocked task |
| Build once in `__init__` | Fewer objects | Misses appended or given files |
| A new prover per call | No mutation | Loses the proofs of the round |

**Trade-off:** allocations for correctness.

**Revisit when:** ownership becomes live.

## <a id="d20"></a>📜 D20: Claims of one task

**Chosen:** judged one after the other · **Where:** [`src/hscaffold/module/ticket/run/claim/claim.py:125`](../../../src/hscaffold/module/ticket/run/claim/claim.py#L125) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Sequential | The worktree is named after the task, and events stay in claim order | Slower with several claims |
| `asyncio.gather` | Faster | Concurrent proofs would collide |

**Trade-off:** speed.

**Revisit when:** worktree names include the claim.

## <a id="d21"></a>📜 D21: How the wave and fix round get the claims

**Chosen:** an optional `claims` argument with a default · **Where:** [`src/hscaffold/module/ticket/run/wave/wave.py:143`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L143) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional argument | The held run file does not change, and tests can inject a check | The class builds its own collaborator |
| Wire it in the run | One wiring point | The file was held by another ticket |

**Trade-off:** a default built inside.

**Revisit when:** the run is next changed.

## <a id="d22"></a>📜 D22: When the fix round creates the claims

**Chosen:** on the first blocked fixer · **Where:** [`src/hscaffold/module/ticket/review/fix/fix.py:212`](../../../src/hscaffold/module/ticket/review/fix/fix.py#L212) · **Source:** read from the diff, noted in review

| Option | For | Against |
| --- | --- | --- |
| ✅ Lazily | Nothing is built when no fixer is blocked | Differs from the interface, and an attribute is set late |
| In `__init__`, as the wave does | Consistent | Built even when unused |

**Trade-off:** no worker reported a reason, so it stays an open point.

**Revisit when:** the two classes are made consistent.

## <a id="d23"></a>📜 D23: Where criterion 11 applies

**Chosen:** the review fix round · **Where:** [`src/hscaffold/module/ticket/review/fix/fix.py:196`](../../../src/hscaffold/module/ticket/review/fix/fix.py#L196) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Review fix round only | It is the one fix round the engine has | No verify fix round is covered |
| Add a verify fix round | Covers both names | The done check only fails the run, and no worker is fed |

**Trade-off:** verify is covered only once such a round exists.

**Revisit when:** a verify fix round is built, which would reuse `TicketClaims`.

## <a id="d24"></a>📜 D24: A GIVE judged before another task took the file

**Chosen:** check ownership again and turn it into a FIX · **Where:** [`src/hscaffold/module/ticket/run/wave/wave.py:220`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L220) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Check again | Two tasks claiming one unowned file do not both get it | An extra read |
| Apply every GIVE | Simpler | One file with two owners |

**Trade-off:** a read per GIVE.

**Revisit when:** claims are judged and applied together.

## <a id="d25"></a>📜 D25: Ending wait cycles

**Chosen:** walk the chain of waiting owners · **Where:** [`src/hscaffold/module/ticket/run/wave/wave.py:310`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L310) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Walk the chain | Longer cycles end at once | A small graph walk |
| Check two tasks only | Simpler | Longer cycles remain |
| Bound the rounds | Simple | Loops before stopping |

**Trade-off:** a few lines of graph code.

**Revisit when:** merged fixers for cycles are built.

## <a id="d26"></a>📜 D26: Bounding forwards

**Chosen:** `ATTEMPTS_MAX` per task and file · **Where:** [`src/hscaffold/module/ticket/run/wave/wave.py:562`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L562) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Per task and file | Two owners cannot send changes without end | A third real change stops the run |
| No bound | Never stops a real one | Can loop |
| One bound per wave | Simple | Unrelated changes share it |

**Trade-off:** rare third changes.

**Revisit when:** such runs stop in practice.

## <a id="d27"></a>📜 D27: A forward made during a fix in the review round

**Chosen:** raise `SETicketReviewFixFailed` · **Where:** [`src/hscaffold/module/ticket/review/fix/fix.py:264`](../../../src/hscaffold/module/ticket/review/fix/fix.py#L264) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Fail | Always ends | Two legitimate forwards in a chain need another review |
| Loop with a bound | Completes chains | More code |

**Trade-off:** another review run.

**Revisit when:** chains happen often.

## <a id="d28"></a>📜 D28: Pending fixers when an owner must run

**Chosen:** integrate them first · **Where:** [`src/hscaffold/module/ticket/review/fix/fix.py:241`](../../../src/hscaffold/module/ticket/review/fix/fix.py#L241) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Integrate first | The owner sees the earlier fixes | More than one integration step |
| Keep all pending | One step | The owner works on an old tree |

**Trade-off:** extra integrations.

**Revisit when:** not expected.

## <a id="d29"></a>📜 D29: Recording a given file

**Chosen:** a private `_own` helper shared with `_append` · **Where:** [`src/hscaffold/module/ticket/run/integration/integration.py:139`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L139) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared helper | One place, each caller keeps its event, and `_append` now skips a path already owned | One more method |
| `give` calls `_append` | No helper | Writes the wrong event |
| Repeat the update | No helper | Duplication |

**Trade-off:** one helper.

**Revisit when:** not expected.

## <a id="d30"></a>📜 D30: Forwarded files when a patch conflicts

**Chosen:** pass them to `_resolve` and `_apply_rest` from that call's result · **Where:** [`src/hscaffold/module/ticket/run/integration/integration.py:391`](../../../src/hscaffold/module/ticket/run/integration/integration.py#L391) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Parameter from the result | Follows the engine's verdict, whatever `take_forwarded` emptied | An extra parameter on two methods |
| Filter on `self.forwarded` | No parameter | Depends on when it is emptied |
| Read ownership again | No parameter | A second verdict |

**Trade-off:** a longer signature.

**Revisit when:** not expected.

## <a id="d31"></a>📜 D31: Validator names on the judgement

**Chosen:** the model validator is `validate_owner_decision` · **Where:** [`src/hscaffold/model/engine/orchestrator/fix/judgement/judgement.py:131`](../../../src/hscaffold/model/engine/orchestrator/fix/judgement/judgement.py#L131) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ A distinct name | Keeps both checks and one `validate_<field>` per field | Departs from the pinned name |
| Keep `validate_owner` for both | Matches the interface | The second silently replaces the field validator |
| Fold both checks into one model validator | One name | Loses the field validator |

**Trade-off:** differs from the plan, with no caller of the name.

**Revisit when:** not expected.

## <a id="d32"></a>📜 D32: Errors of nested claim and proof

**Chosen:** pass instances, else `model_validate` and wrap both error types in the outer exception · **Where:** [`src/hscaffold/model/engine/orchestrator/fix/proof/proof.py:53`](../../../src/hscaffold/model/engine/orchestrator/fix/proof/proof.py#L53) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Wrap both | Every refusal raises the outer field's exception with its cause | A few more lines |
| Leave Pydantic to it | Shorter | Mixed exception types |
| Catch only the `SE` one | Shorter | Missing or unknown keys escape |

**Trade-off:** more code for one exception type.

**Revisit when:** not expected.

## <a id="d33"></a>📜 D33: Validator names on the forwarded change

**Chosen:** `validate_distinct_owner` for the model check · **Where:** [`src/hscaffold/model/engine/orchestrator/worktree/integration/forward/forward.py:128`](../../../src/hscaffold/model/engine/orchestrator/worktree/integration/forward/forward.py#L128) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Distinct name | Keeps `validate_<field>` for every field | Departs from the pinned name |
| Rename the field validator | Matches the interface | Breaks the field convention |
| One method for both | One name | Mixes two checks |

**Trade-off:** differs from the plan, with no caller of the name.

**Revisit when:** not expected.

## <a id="d34"></a>📜 D34: Errors of the `forwarded` field

**Chosen:** build each item and re-raise as `SEIntegrationResultInvalidForwarded` · **Where:** [`src/hscaffold/model/engine/orchestrator/worktree/integration/result/result.py:256`](../../../src/hscaffold/model/engine/orchestrator/worktree/integration/result/result.py#L256) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Build and wrap | One exception type for the field | Nested detail only in `__cause__` |
| Pydantic's list validation | Shorter | The nested exception escapes |
| Catch only the `SE` one | Shorter | Missing keys and non-mappings escape |

**Trade-off:** detail is one level down.

**Revisit when:** not expected.

## <a id="d35"></a>📜 D35: Files held by another open ticket

**Chosen:** give the task the two READMEs and the parity page, and wait for that ticket · **Where:** [PLAN.md](PLAN.md) · **Source:** plan, approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ Wait | Criterion 12 and the parity row can be delivered | T9.56 waited on the other ticket (TKT-16) |
| Drop them for now | No wait | The parity test and row must change together, and `check_plan.py` wants READMEs owned |

**Trade-off:** a later start.

**Revisit when:** not applicable, the ticket is done.

## <a id="d36"></a>📜 D36: The mutual-wait parity test

**Chosen:** left expected to fail · **Where:** [`tests/e2e/parity/run/test_fix.py:128`](../../../tests/e2e/parity/run/test_fix.py#L128) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave it | The specifications do not say it is part of this routing (TKT-8) | Merging blocked fixers is still missing |
| Include it | Closes another gap | Not asked by the row |

**Trade-off:** a gap stays.

**Revisit when:** a ticket takes REQ-T06-10 criterion 6.

## <a id="d37"></a>📜 D37: The parity test of an uncommitted wave

**Chosen:** expect forwarding · **Where:** [`tests/e2e/parity/run/test_worktree.py:73`](../../../tests/e2e/parity/run/test_worktree.py#L73) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Expect K02 integrated and the change forwarded | Follows the new behaviour | No longer covers a refusal here |
| Drop K03 from ownership | Keeps the refusal | Changes what the scenario tests |

**Trade-off:** refusal coverage is left to other tests.

**Revisit when:** not expected.

## <a id="d38"></a>📜 D38: The one-reading test

**Chosen:** judge by whether the content reached the checkout · **Where:** [`tests/module/ticket/run/integration/test_reading.py:53`](../../../tests/module/ticket/run/integration/test_reading.py#L53) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ The written file | Independent of a later task's interface | Checks the effect, not the record |
| Read the forwarded changes | Checks the record | Needs an interface built later |

**Trade-off:** the record is not asserted here.

**Revisit when:** not expected.

## <a id="d39"></a>📜 D39: The intruder parity test

**Chosen:** the owner answers `failed` on its second run, so the run still stops · **Where:** [`tests/e2e/parity/run/test_fix.py:89`](../../../tests/e2e/parity/run/test_fix.py#L89) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Owner fails | Keeps both assertions | No successful forward here |
| Drop `pytest.raises` | Simpler | Weaker assertion |
| Owner changes a foreign file | Also stops | A different scenario |

**Trade-off:** success is covered by the next test.

**Revisit when:** not expected.

## <a id="d40"></a>📜 D40: The rest-of-hand-off parity test

**Chosen:** compare the file content with the owner's second step · **Where:** [`tests/e2e/parity/run/test_fix.py:107`](../../../tests/e2e/parity/run/test_fix.py#L107) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Content | Proves the owner's fix run wrote it | K01's start count not pinned |
| Count starts too | Stricter | Not asked by the brief |
| Only that it differs from K02's text | Looser | Proves less |

**Trade-off:** one assertion less.

**Revisit when:** not expected.

## <a id="d41"></a>📜 D41: Result model tests before the code exists

**Chosen:** import the exception package and pass mappings · **Where:** [`tests/model/engine/orchestrator/worktree/integration/result/test_result.py:13`](../../../tests/model/engine/orchestrator/worktree/integration/result/test_result.py#L13) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Package import | The file collects and earlier tests run (TKT-4) | One exception referenced differently |
| Add to the from-import | Uniform | The file fails to collect until built |

**Trade-off:** one odd reference.

**Revisit when:** the file is next tidied.

## <a id="d42"></a>📜 D42: Bad `forwarded` values

**Chosen:** their own parametrised test · **Where:** [`tests/model/engine/orchestrator/worktree/integration/result/test_result.py:124`](../../../tests/model/engine/orchestrator/worktree/integration/result/test_result.py#L124) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Own test | The old list collects before the code | Bad values split over two methods |
| Extend the old list | One method | Needs the new exception at collection |

**Trade-off:** split cases.

**Revisit when:** the file is next tidied.

## <a id="d43"></a>📜 D43: Test data with `forwarded`

**Chosen:** `full_with_forwarded()` beside `full()` · **Where:** [`tests/model/engine/orchestrator/worktree/integration/result/test_result.py:42`](../../../tests/model/engine/orchestrator/worktree/integration/result/test_result.py#L42) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Second helper | Earlier tests keep passing before the field exists | Two helpers |
| Change `full()` | One helper | More tests fail until built |

**Trade-off:** two helpers.

**Revisit when:** the file is next tidied.

## <a id="d44"></a>📜 D44: The engine stand-in check

**Chosen:** `unrunnable` and `error` constructor flags, recording each call · **Where:** [`tests/engine/orchestrator/fix/scripted_check.py:15`](../../../tests/engine/orchestrator/fix/scripted_check.py#L15) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Flags | One class covers the brief | The second-run-unrunnable branch is untested |
| A separate raising class | Clear roles | Another class |
| Unrunnable on the second run only | Covers that branch | Not in the brief |

**Trade-off:** one untested branch.

**Revisit when:** that branch changes.

## <a id="d45"></a>📜 D45: Patches in the prover tests

**Chosen:** made by real `git diff --binary`, then restored · **Where:** [`tests/engine/orchestrator/fix/proof/test_proof.py:49`](../../../tests/engine/orchestrator/fix/proof/test_proof.py#L49) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Real diff | Always well formed | Helper repeated in the judge tests |
| Hand-written text | No Git | Can be malformed |

**Trade-off:** duplication.

**Revisit when:** a shared helper file is added.

## <a id="d46"></a>📜 D46: Drift test setup

**Chosen:** local branches, `update-ref` for the remote and an orphan branch · **Where:** [`tests/engine/orchestrator/fix/drift/test_drift.py:61`](../../../tests/engine/orchestrator/fix/drift/test_drift.py#L61) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Local refs | Faster and simpler | No real fetch exercised |
| A bare remote | Real remote | The interface asks for none |

**Trade-off:** no fetch test.

**Revisit when:** drift fetches.

## <a id="d47"></a>📜 D47: Reading forwarded changes in the hand-off tests

**Chosen:** through the result's attributes, without importing the model · **Where:** [`tests/engine/orchestrator/worktree/handoff/test_forward.py:77`](../../../tests/engine/orchestrator/worktree/handoff/test_forward.py#L77) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Attributes | Collects before the model exists | The class of the items is not asserted |
| Compare whole objects | Stricter | Fails to collect early |

**Trade-off:** type left to the model tests.

**Revisit when:** not expected.

## <a id="d48"></a>📜 D48: Odd forwarded file names

**Chosen:** a parametrised case with glob characters, a space and accents · **Where:** [`tests/engine/orchestrator/worktree/handoff/test_forward.py:123`](../../../tests/engine/orchestrator/worktree/handoff/test_forward.py#L123) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Through public behaviour | Pins escaping and quoted headers | One more commit per case |
| Plain names only | Cheaper | Escaping untested |
| Test the private helpers | Direct | Tied to internals |

**Trade-off:** test time.

**Revisit when:** not expected.

## <a id="d49"></a>📜 D49: Task order in the ordering test

**Chosen:** pass K02 then K01 · **Where:** [`tests/engine/orchestrator/worktree/handoff/test_forward.py:175`](../../../tests/engine/orchestrator/worktree/handoff/test_forward.py#L175) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ K02, K01 | Tells argument order apart from id order | None reported |
| K01, K02 | Natural | Could pass by sorting |

**Trade-off:** none.

**Revisit when:** not expected.

## <a id="d50"></a>📜 D50: The test command stand-in

**Chosen:** a recording script in `tmp_path` · **Where:** [`tests/module/ticket/run/check/test_check.py:35`](../../../tests/module/ticket/run/check/test_check.py#L35) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Recording script | Shows the exact arguments and number of runs | Does not prove pytest accepts the target |
| Real pytest | Real behaviour | Depends on its output |
| Inline `python -c` | No file | Harder to record |

**Trade-off:** pytest behaviour untested, which the follow-up on missing targets touches.

**Revisit when:** that follow-up is done.

## <a id="d51"></a>📜 D51: The pack with no test command

**Chosen:** the real generic pack with no declared commands · **Where:** [`tests/module/ticket/run/check/test_check.py:153`](../../../tests/module/ticket/run/check/test_check.py#L153) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Real generic pack | No new helper file | Depends on it keeping the `.go` extension |
| A stand-in pack | Controlled | Another file |

**Trade-off:** a dependency on the pack.

**Revisit when:** the generic pack's extensions change.

## <a id="d52"></a>📜 D52: Asserting the check result

**Chosen:** only `passed` and `output` · **Where:** [`tests/module/ticket/run/check/test_check.py:72`](../../../tests/module/ticket/run/check/test_check.py#L72) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Attributes | Fails only on the modules under test | Result type left to other tests and mypy |
| `isinstance` | Stricter | Fails for another module |

**Trade-off:** type unasserted.

**Revisit when:** not expected.

## <a id="d53"></a>📜 D53: Typing the recorded runs

**Chosen:** `List[Dict[str, JsonValue]]` and `str()` where a path is built · **Where:** [`tests/module/ticket/run/check/test_check.py:40`](../../../tests/module/ticket/run/check/test_check.py#L40) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ One type and `str()` | Smallest change, no assertion altered | `str()` would not catch a non-string folder |
| Cast at each read | Precise | More noise |
| Split the helper | Precise types | More code |

**Trade-off:** the recorder is trusted to write strings.

**Revisit when:** not expected.

## <a id="d54"></a>📜 D54: Tests of the new errors

**Chosen:** `getattr` on the package inside the tests · **Where:** [`tests/module/ticket/run/exception/test_ticket_run_errors.py:26`](../../../tests/module/ticket/run/exception/test_ticket_run_errors.py#L26) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `getattr` | Existing tests keep passing and all are collected | Names are strings |
| Top-level import | Checked names | Collection fails until built |

**Trade-off:** strings.

**Revisit when:** they are folded into `RUN_ERRORS`.

## <a id="d55"></a>📜 D55: Helpers of the integration forward tests

**Chosen:** own `_wave` and `_hand_off` helpers · **Where:** [`tests/module/ticket/run/integration/test_forward.py:24`](../../../tests/module/ticket/run/integration/test_forward.py#L24) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Local helpers | No file outside the task, folder stays at five files | Some duplication |
| A shared helpers module | No duplication | Touches another task's file |

**Trade-off:** duplication.

**Revisit when:** a third file needs them.

## <a id="d56"></a>📜 D56: A patch that conflicts and reaches another task

**Chosen:** add a case with a stand-in integrator · **Where:** [`tests/module/ticket/run/integration/test_forward.py:127`](../../../tests/module/ticket/run/integration/test_forward.py#L127) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Add it | The only test that `_apply_rest` never applies a forwarded file | One more test |
| Clean patch only | Less code | That path untested |

**Trade-off:** test time.

**Revisit when:** not expected.

## <a id="d57"></a>📜 D57: The old refused case

**Chosen:** drop only that case and keep the parametrize · **Where:** [`tests/module/ticket/run/integration/test_integration.py:111`](../../../tests/module/ticket/run/integration/test_integration.py#L111) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ One-case parametrize | Small change, same test id, forwarding covered elsewhere | Looks odd |
| Unparametrised test | Cleaner | Changes the id |
| Rewrite the case | Keeps two cases | Duplicates the forward tests |

**Trade-off:** tidiness.

**Revisit when:** the test is next edited.

## <a id="d58"></a>📜 D58: Proving "passes on the tree, fails with the change"

**Chosen:** a node id in a file the blocked task creates · **Where:** [`tests/module/ticket/run/wave/test_claim.py:111`](../../../tests/module/ticket/run/wave/test_claim.py#L111) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ A new file | Isolated from forwarding | Less realistic name |
| Edit the writer's test | Realistic | Also goes through forwarding |

**Trade-off:** realism.

**Revisit when:** not expected.

## <a id="d59"></a>📜 D59: The pending patch in the claims tests

**Chosen:** write it from a real `git diff` to the patch path · **Where:** [`tests/module/ticket/run/claim/test_claim.py:49`](../../../tests/module/ticket/run/claim/test_claim.py#L49) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Write directly | Faster and focused | Relies on the judge reading only the patch |
| Run a `TaskWorker` | Real hand-off | Slower |

**Trade-off:** an assumption on the interface.

**Revisit when:** the judge reads more of the hand-off.

## <a id="d60"></a>📜 D60: Proving the done check runs after the forward

**Chosen:** the owner plants a lint error and the check must fail · **Where:** [`tests/module/ticket/review/fix/test_claim.py:160`](../../../tests/module/ticket/review/fix/test_claim.py#L160) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Planted error | Real done check, no new stand-in | Depends on the stand-in pack linting every `.py` file |
| A recording `DoneCheck` subclass | Direct | An extra class |

**Trade-off:** a dependency on the pack.

**Revisit when:** the stand-in pack changes.

## <a id="d61"></a>📜 D61: The review fix round fixture

**Chosen:** its own two-task plan run once · **Where:** [`tests/module/ticket/review/fix/test_claim.py:35`](../../../tests/module/ticket/review/fix/test_claim.py#L35) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Own plan, one run | A real test-writer target and realistic journal | A full stand-in run per test |
| Default project plan | Less setup | No test-writer target |
| Hand-built journal | Faster | Less realistic |

**Trade-off:** test time.

**Revisit when:** the suite time becomes a problem.

## <a id="d62"></a>📜 D62: Documenting claims in the orchestrator README

**Chosen:** a subsection with a Mermaid chart and an ordered list · **Where:** [`src/hscaffold/engine/orchestrator/README.md:726`](../../../src/hscaffold/engine/orchestrator/README.md#L726) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Ordered list | Shows the first matching rule decides | Longer |
| Table | Compact | Hides the order |
| Prose | Flexible | Hard to follow |

**Trade-off:** length.

**Revisit when:** the rules change.

## <a id="d63"></a>📜 D63: The judge rules in the README

**Chosen:** one numbered list with the needless rule first · **Where:** [`src/hscaffold/engine/orchestrator/README.md:765`](../../../src/hscaffold/engine/orchestrator/README.md#L765) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Single list | Matches "first rule decides" | Numbers shift for readers of the old list |
| A note before the list | Numbers kept | Splits the order |

**Trade-off:** renumbering.

**Revisit when:** not expected.

## <a id="d64"></a>📜 D64: The target order in the README

**Chosen:** the full order · **Where:** [`src/hscaffold/engine/orchestrator/README.md:735`](../../../src/hscaffold/engine/orchestrator/README.md#L735) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Full order | Mirrors [`src/hscaffold/engine/orchestrator/fix/target/target.py`](../../../src/hscaffold/engine/orchestrator/fix/target/target.py) | Longer paragraph |
| One-line summary | Short | Inexact |

**Trade-off:** length.

**Revisit when:** the mapping changes.

## <a id="d65"></a>📜 D65: The forwarding rule in the README

**Chosen:** a paragraph in the hand-offs section · **Where:** [`src/hscaffold/engine/orchestrator/README.md:514`](../../../src/hscaffold/engine/orchestrator/README.md#L514) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Paragraph | Keeps the method row short | Less scannable |
| A table row or own section | Easier to find | Longer rows or more headings |

**Trade-off:** scanning.

**Revisit when:** the section grows.

## <a id="d66"></a>📜 D66: Claims in the ticket README

**Chosen:** one shared section · **Where:** [`src/hscaffold/module/ticket/README.md:622`](../../../src/hscaffold/module/ticket/README.md#L622) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ One section | No repeated logic | Readers follow a link |
| In both sections | Local | Duplicated |
| Class names only | Short | Explains nothing |

**Trade-off:** a link to follow.

**Revisit when:** waves and review diverge.

## <a id="d67"></a>📜 D67: The old owner-rule sentence

**Chosen:** a link to the new section, the T5.09 reference removed · **Where:** [`src/hscaffold/module/ticket/README.md:743`](../../../src/hscaffold/module/ticket/README.md#L743) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Link | No longer names an unbuilt ticket | None reported |
| Keep the reference in the past tense | History kept | Says little |

**Trade-off:** none.

**Revisit when:** not expected.

## <a id="d68"></a>📜 D68: Describing the review fix round

**Chosen:** present owner rule for findings, the judge only for `blocked_by` claims · **Where:** [`src/hscaffold/module/ticket/README.md:653`](../../../src/hscaffold/module/ticket/README.md#L653) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ As the code does | Matches the code | None reported |
| Say findings use the judge | Shorter | False |

**Trade-off:** none.

**Revisit when:** the routing of findings changes.

## <a id="d69"></a>📜 D69: The parity row edit

**Chosen:** set the `TKT-19` row to `carried` and remove its failing line · **Where:** [`docs/technical/parity.md:74`](../../../docs/technical/parity.md#L74) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ That row only | What the brief asks | None |
| Update counts too | Consistent | No count text exists |

**Trade-off:** none.

**Revisit when:** not expected.

## 🧐 Assumptions behind the choices

None.
