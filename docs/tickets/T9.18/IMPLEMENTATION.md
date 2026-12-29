# 🎫 T9.18: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A read-only agent works beside the main checkout, never in the system's temporary folder, and any change refuses the answer ([TICKET.md](TICKET.md), criteria 1 to 6; [REQ-T06-23](../../specs/03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)).
- One path for every one-off call, with a diff of the worktree as the check ([D59](../../specs/06-decisions/technical/d59-one-path-for-every-one-off-agent-call.md)).
- Temporary folders are removed even on failure, and a later run removes what a killed one left ([NFR-REL-08](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- It must work on Windows, macOS and Linux ([platforms](../../specs/05-non-functional/platforms.md#measure)).
- Layers, one class per file, five files per folder, models in `model/`, async methods after sync ones ([`AGENT.md`](../../../AGENT.md)).
- The existing `WorktreeFolder` and `FolderDigest` had to be reused; the task plan pins the interfaces ([PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Telling a leftover from an area in use | An operating system file lock | Check the owning process identifier | A lock file per area and rare races |
| [📜 D2](#d2) | Where and how areas are made | `WorktreeFolder` under a reserved name | A new placement of their own | Areas share the waves' folder |
| [📜 D3](#d3) | Common shape of the areas | One abstract base, three coroutines | Three unrelated classes | One more file and level |
| [📜 D4](#d4) | Are areas runnables | No | `AsyncRunnable` areas | The caller manages the lifecycle |
| [📜 D5](#d5) | Input of the choice | Two methods, no tools value | A tools enum | T9.19 maps tools to methods |
| [📜 D6](#d6) | Error family | New `SEScratchError` | Join `SEAgentRunError` | A second family for agent calls |
| [📜 D7](#d7) | Moving the digest | Move the class, leave `FileDigest` | Move both | The engine imports a module's model |
| [📜 D8](#d8) | What counts as a change | Ignored files included | Tracked and untracked only | Harmless caches would refuse |
| [📜 D9](#d9) | Folder absent from the worktree | Refuse the call | Run elsewhere | Ignored folders cannot be used |
| [📜 D10](#d10) | Cleanup of a failed `prepare` | `finally` calls `dispose` | One call per `except` | Relies on `area` set only on success |
| [📜 D11](#d11) | Interrupted worktree creation | Remove the folder by name | Leave it to the next sweep | Some lines overlap the sweep |
| [📜 D12](#d12) | Errors in `dispose` of a worktree | Log a warning | Let them propagate | A leftover is only seen in the log |
| [📜 D13](#d13) | When the folder is checked | Before Git and lock | After the worktree exists | Error order outside Git |
| [📜 D14](#d14) | Containment rule | Resolved path | Lexical normalisation | Reads the file system |
| [📜 D15](#d15) | A lock deleted while being taken | Check with `samestat` | Trust `try_acquire` | A collision fails the call |
| [📜 D16](#d16) | Removal in `sweep` | `FileTree.discard` | `FileTree.remove` | A stuck area waits |
| [📜 D17](#d17) | Stale patch files | Deleted by `sweep` | Folder and lock only | One step beyond the brief |
| [📜 D18](#d18) | Git failure when choosing | Fall back with a warning | Only for a missing Git | A timeout loses isolation |
| [📜 D19](#d19) | Digest in a coroutine | Worker thread | Direct call | A cancelled walk finishes |
| [📜 D20](#d20) | Digest errors | One helper | A `try` in each method | None of weight |
| [📜 D21](#d21) | Marking "not prepared" in place | `area` is None | Empty digest list | `area` unreadable after disposal |
| [📜 D22](#d22) | Listing the empty folder | `os.walk` with `onerror` | `Path.rglob` | One helper |
| [📜 D23](#d23) | Where that listing runs | Worker thread | In the coroutine | A thread hop |
| [📜 D24](#d24) | Errors in `dispose` of an empty folder | Discard and free the lock | Keep the lock | A folder may wait for the sweep |
| [📜 D25](#d25) | Disk errors in empty `prepare` | Any `OSError` of sweep or creation | Creation only | A sweep failure stops the call |
| [📜 D26](#d26) | Base tree check | One condition | Two branches | One message for both |
| [📜 D27](#d27) | Path validators | One per field | A shared validator | Duplicated lines |
| [📜 D28](#d28) | Ruff N804 | Local `noqa` | Change the ruff settings | A suppression |
| [📜 D29](#d29) | Guard test for the new error | One builder branch | Change the signature | A branch per new shape |
| [📜 D30](#d30) | README placement | New subsection | Extend or split | A longer README |
| [📜 D31](#d31) | README class listing | Table | Prose | None of weight |
| [📜 D32](#d32) | README diff check | Name the Git commands | General words | Must follow the code |
| [📜 D33](#d33) | Adoption README links | Repoint and trim | Keep stale ones | None of weight |
| [📜 D34](#d34) | Model test of `None` | Every field | Only `base_tree` | A broad test name |
| [📜 D35](#d35) | Model test paths | Never created | `tmp_path` folders | Would miss an existence check |
| [📜 D36](#d36) | Outside-root cases | Include a name-prefix sibling | Parent and unrelated only | One case |
| [📜 D37](#d37) | Order of refused paths | Kept as given | Expect sorting | Sorting untested there |
| [📜 D38](#d38) | Error tests | One parametrised test for three | One per class | Cases named by parameter |
| [📜 D39](#d39) | Test helper newline | Always LF | Platform default | A change to a moved helper |
| [📜 D40](#d40) | Non-ASCII digest case | Separate test | Parametrised case | A few lines |
| [📜 D41](#d41) | Home tests beyond the brief | Two more | Listed ones only | Ties the implementer to them |
| [📜 D42](#d42) | Temporary folder assertion | Redirect with variables | Real temporary folder | Needs monkeypatching |
| [📜 D43](#d43) | Simulating a killed command | A real child process | Simulated lock file | Slower |
| [📜 D44](#d44) | Worktree test repository | Own fixture | Shared fixture | Repeated setup |
| [📜 D45](#d45) | Ignored-only folder | Extra case | Listed cases only | One test |
| [📜 D46](#d46) | Proving the project unchanged (worktree) | Compare bytes | `git status` | Index not looked at |
| [📜 D47](#d47) | Empty-folder test repository | Private helpers, `-c` identity | Shared fixture | Duplicated lines |
| [📜 D48](#d48) | Proving the project unchanged (empty) | Bytes and `git status` | `FolderDigest` | Two checks |
| [📜 D49](#d49) | Finding the lock file in a test | `home.lock_path(task)` | Glob | Relies on attributes |
| [📜 D50](#d50) | Change outside the working folder | Test it | Default folder only | One case |
| [📜 D51](#d51) | Proving disposal removes nothing | Compare every path and content | Original files only | Stricter test |
| [📜 D52](#d52) | Missing-Git branch test | Not tested | Replace `choice.git` | Branch uncovered |
| [📜 D53](#d53) | Proving no area is prepared | Search all of `tmp_path` | Two exact paths | Depends on the folder name |

## <a id="d1"></a>📜 D1: Telling a leftover from an area in use

**Chosen:** one file lock per area, held for the whole call · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py:268`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py#L268) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ File lock | The system drops it when the holder dies, even killed; no reuse of identifiers | A lock file per area; rare races between sweep and free |
| Check that the owning process runs | The ticket's wording, after BR-F5-04 | Process identifiers can be reused |

**Trade-off:** a little more file handling for a safe answer to "is this in use".

**Revisit when:** a file system used by the project does not honour these locks.

## <a id="d2"></a>📜 D2: Where and how the areas are made

**Chosen:** the waves' folder, through `WorktreeFolder` with the reserved ticket name `scratch`, named after the process identifier and random digits · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py:53`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py#L53) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse `WorktreeFolder` | The worktree code of REQ-T06-04 is unchanged; areas never mix with ticket worktrees | A ticket name is reserved |
| A separate worktree creation and place | Independent of the waves | Would duplicate the copy of uncommitted work |

**Trade-off:** the areas depend on the waves' layout.

**Revisit when:** the linked-worktree follow-up moves the areas to the main checkout.

## <a id="d3"></a>📜 D3: One common shape for the three areas

**Chosen:** an abstract `ScratchSpace` with `prepare`, `verify`, `dispose` · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py:17`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py#L17) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Base class | [`AGENT.md`](../../../AGENT.md) wants a shared base for shared public method names; containment and refusal are written once; the names do not collide with `WorktreeFolder` | One more file |
| Unrelated classes | No inheritance | Breaks that rule and repeats the logic |

**Trade-off:** none of weight.

**Revisit when:** an area cannot follow these three steps.

## <a id="d4"></a>📜 D4: Are the areas runnables

**Chosen:** no; they run Git through `GitProcess`, whose command is the runnable · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py:20`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L20) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain classes | Same as `WorktreeFolder`; the call of T9.19 will be the runnable | The caller must call the three steps itself |
| `AsyncRunnable` areas | The lifecycle would close them by construction | An agent runs between preparation and verification, which one `run` does not express |

**Trade-off:** correct use depends on T9.19.

**Revisit when:** T9.19 finds the three calls error prone.

## <a id="d5"></a>📜 D5: What the choice takes as input

**Chosen:** two methods, `for_no_tools` and `for_read_only` · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py:41`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py#L41) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Two methods | No dependency on T9.17, which is not a prerequisite | T9.19 maps a kind's tools to a method |
| A tools value of the agent kind | One entry point | That enum belongs to T9.17 |

**Trade-off:** the mapping is left to the caller.

**Revisit when:** T9.17 has merged.

## <a id="d6"></a>📜 D6: The error family

**Chosen:** a new `SEScratchError` with three subclasses · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py:11`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/exception/scratch_errors.py#L11) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ New family | Lives in the ticket's areas | `SEAgentWriteRefused` is not under the agent run errors |
| Add to the `SEAgentRunError` file | Groups the errors of a call | That file is outside the ticket's areas |

**Trade-off:** T9.19 catches two families; not retrying on a refusal is its job.

**Revisit when:** T9.19 needs one base for all call errors.

## <a id="d7"></a>📜 D7: How far to move the digest

**Chosen:** move `FolderDigest` unchanged and leave `FileDigest` · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py:12`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/digest/digest.py#L12) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Class only | The layer scanner allows engine to model imports; the model folder is outside the ticket's areas | The engine imports a model named after a module |
| Move the model too | A cleaner tree | Changes more files for no rule |

**Trade-off:** a naming tie, kept as a follow-up.

**Revisit when:** T9.21 removes the adoption use.

## <a id="d8"></a>📜 D8: What counts as a change in the worktree

**Chosen:** staged differences from the base tree plus ignored files · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py:122`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L122) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Include ignored files | The ignored files of the checkout are not copied in, so any there was written by the run | A cache written by a tool refuses the answer |
| Ignore them | Fewer refusals | An agent could write unseen |

**Trade-off:** strictness over convenience; empty folders stay invisible to Git.

**Revisit when:** a real read-only agent writes caches it cannot be stopped from writing.

## <a id="d9"></a>📜 D9: A named folder that the worktree does not hold

**Chosen:** refuse with `SEScratchUnavailableError` · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py:84`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L84) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse | The agent never runs somewhere else than asked | Ignored or empty folders cannot be named |
| Run at the root or create it | The call goes on | The agent would not see what the caller meant |

**Trade-off:** some calls fail that could have run.

**Revisit when:** a caller needs an ignored folder.

## <a id="d10"></a>📜 D10: Cleaning up a failed preparation

**Chosen:** a `finally` that calls `dispose()` when no area was set · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py:168`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L168) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `finally` | Covers cancellation and `SEScratchUnavailableError` without a broad `except` | Relies on `area` being set only on success |
| A call in each `except` | Explicit | Misses cancellation |
| Catch `BaseException` | Covers all | A broad catch that [`AGENT.md`](../../../AGENT.md) restricts |

**Trade-off:** an invariant to keep.

**Revisit when:** `prepare` gains a partial success.

## <a id="d11"></a>📜 D11: An interrupted worktree creation

**Chosen:** remove the folder by name, then prune · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py:98`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L98) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Remove it now | No worktree stays behind a cancelled call | Overlaps the clearing of leftovers in `ScratchHome` |
| Leave it to the next sweep | Less code | It stays until another call |
| Make `WorktreeFolder` clean up on cancellation | Fixes it at the source | Not allowed by the brief |

**Trade-off:** a few repeated lines.

**Revisit when:** `WorktreeFolder` cleans up itself.

## <a id="d12"></a>📜 D12: Removal errors of a worktree

**Chosen:** catch and log them as warnings · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py:117`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L117) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Warn | The call's result or refusal is never replaced | The caller learns of a leftover only from the log |
| Propagate | Visible | Could mask `SEAgentWriteRefused` |

**Trade-off:** quiet leftovers, which the next sweep removes.

**Revisit when:** callers must act on a failed removal.

## <a id="d13"></a>📜 D13: When the folder is checked

**Chosen:** before any Git call or lock · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py:159`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/tree/tree.py#L159) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ First | A bad folder costs and leaves nothing | Outside Git, the folder error is reported first |
| After the worktree exists | One place for the path work | Wasted work to undo |

**Trade-off:** error order only.

**Revisit when:** the order of errors matters to a caller.

## <a id="d14"></a>📜 D14: The containment rule

**Chosen:** resolve `project / folder`, then `is_relative_to` · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py:59`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/scratch.py#L59) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Resolved path | One rule for absolute, relative, `..` and links | Reads the file system and returns a link's target |
| `os.path.normpath` | Keeps link names, no reads | Follows no link, so one could lead out |
| Separate checks per form | Explicit | More code |

**Trade-off:** link names are lost.

**Revisit when:** a project needs a linked folder inside it that points outside.

## <a id="d15"></a>📜 D15: A lock file deleted while being locked

**Chosen:** compare the locked handle with the file at the path · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py:62`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py#L62) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `samestat`, then fail | No area is held on a deleted lock, which a sweep would treat as free | A rare collision fails the call |
| Trust `try_acquire` | Simpler | An area in use could be swept |
| Retry a bounded number of times | Hides the collision | More code for a very rare case |

**Trade-off:** fails closed.

**Revisit when:** collisions are seen.

## <a id="d16"></a>📜 D16: Removal errors during a sweep

**Chosen:** `FileTree.discard`, which warns and returns False · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py:178`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py#L178) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `discard` | One stuck area does not stop the sweep or the call | It stays until a later sweep |
| `remove` | The caller sees the `OSError` | A leftover would block new calls |

**Trade-off:** delayed removal.

**Revisit when:** areas accumulate.

## <a id="d17"></a>📜 D17: Stale patch files

**Chosen:** delete the patch of a leftover area too · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py:180`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/home/home.py#L180) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Delete it | No file keeps the shared folder from emptying (NFR-REL-08) | One step beyond the brief |
| Folder and lock only | As the brief lists | Leaves a file behind |

**Trade-off:** `ScratchHome` knows the patch name of `WorktreeFolder`.

**Revisit when:** `WorktreeFolder` changes that name.

## <a id="d18"></a>📜 D18: A Git failure while choosing the area

**Chosen:** fall back to `UnisolatedFolder` with a warning on any `SEGitError` · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py:65`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py#L65) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Any error | Choosing never fails on Git; digests still guard the run | A timeout in a real checkout loses isolation |
| Only a missing executable | Keeps isolation demands | Timeouts and start failures stop the call |

**Trade-off:** availability over isolation; the warning is the sign.

**Revisit when:** isolation becomes mandatory.

## <a id="d19"></a>📜 D19: Digesting inside a coroutine

**Chosen:** `asyncio.to_thread` · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py:58`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py#L58) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Thread | Hashing a project does not block the event loop | A cancelled call leaves the read-only walk to finish |
| Direct call | No thread | Blocks other runs |

**Trade-off:** a thread hop.

**Revisit when:** cancellation must stop the walk.

## <a id="d20"></a>📜 D20: Digest errors

**Chosen:** one helper turns `OSError` and `SEFileDigestInvalidPath` into `SEScratchUnavailableError` · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py:48`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py#L48) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper | Same cause and action for both steps | One indirection |
| A `try` in each method | Local | Written twice |

**Trade-off:** none of weight.

**Revisit when:** the two steps need different advice.

## <a id="d21"></a>📜 D21: Marking an in-place area as not prepared

**Chosen:** `area` is None, reset by `dispose` · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py:96`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py#L96) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `area` | An empty project has no digests and still verifies | `area` cannot be read after disposal |
| Test for empty digests | No extra state | Wrong for an empty project |
| Keep `area` after disposal | Readable | Verification would not fail closed |

**Trade-off:** callers read `area` before disposal.

**Revisit when:** a caller needs it afterwards.

## <a id="d22"></a>📜 D22: Listing the empty folder

**Chosen:** `os.walk` with an `onerror` handler, links listed and not followed · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py:84`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py#L84) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ With handler | A removed or unreadable folder cannot pass as empty | One helper |
| `Path.rglob` or `os.walk` without it | Shorter | Errors pass silently |

**Trade-off:** one helper.

**Revisit when:** none foreseen.

## <a id="d23"></a>📜 D23: Where the listing runs

**Chosen:** off the event loop · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py:153`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py#L153) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Thread | An agent that wrote many files blocks no other run | A hop for a usually empty folder |
| In the coroutine | Simpler | Can block |

**Trade-off:** small overhead.

**Revisit when:** none foreseen.

## <a id="d24"></a>📜 D24: A folder that cannot be removed

**Chosen:** `FileTree.discard`, then free the lock anyway · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py:169`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py#L169) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Discard and free | `dispose` never raises; the next sweep removes an unlocked folder | It waits until then |
| `FileTree.remove` | The error is seen | Could mask the call's refusal |
| Keep the lock | Marks it as mine | The sweep could not remove it while the process lives |

**Trade-off:** delayed removal.

**Revisit when:** areas accumulate.

## <a id="d25"></a>📜 D25: Disk errors in the empty preparation

**Chosen:** any `OSError` of the sweep or the creation, after disposal · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py:129`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/empty/empty.py#L129) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Both | A clear error instead of a raw `OSError` | A sweep failure stops the call; a `SEScratchUnavailableError` from `hold` skips disposal |
| Creation only | Narrower | Raw errors from the sweep |

**Trade-off:** the follow-up asks for a `finally`.

**Revisit when:** that follow-up is done.

## <a id="d26"></a>📜 D26: The base tree check

**Chosen:** compare "no tree" with "is a worktree" in one condition · **Where:** [`src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py:153`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py#L153) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ One condition | Covers both directions with the one pinned exception | One message for both |
| Two branches | A message each | Longer |
| `match` on `ScratchKind` | The rule of [`AGENT.md`](../../../AGENT.md) for enum branches | Longer for a two-way test |

**Trade-off:** a shared message.

**Revisit when:** a kind gains another rule.

## <a id="d27"></a>📜 D27: Root and workdir validators

**Chosen:** one validator per field · **Where:** [`src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py:71`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py#L71) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Two | Each is named after its field and matches the interface | Duplicated lines |
| One for both | No repeat | Must pick the exception from the field name |
| A private helper | Shared rule | An extra member on the model |

**Trade-off:** duplication.

**Revisit when:** a third path field appears.

## <a id="d28"></a>📜 D28: The model validator and ruff

**Chosen:** `# noqa: N804`, as other models do · **Where:** [`src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py:138`](../../../src/hscaffold/model/engine/orchestrator/worktree/scratch/scratch.py#L138) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Local suppression | No convention test is affected | A suppression |
| Change the settings in [`pyproject.toml`](../../../pyproject.toml) | Once for all | Not a file of the task |

**Trade-off:** one comment.

**Revisit when:** the settings are changed for every model.

## <a id="d29"></a>📜 D29: The guard test of exceptions

**Chosen:** one builder branch for a `paths` first parameter · **Where:** [`tests/core/exception/test_catalog.py:55`](../../../tests/core/exception/test_catalog.py#L55) · **Source:** FIX task

| Option | For | Against |
| --- | --- | --- |
| ✅ Branch | `SEAgentWriteRefused` goes through every contract check | A branch for each new shape |
| Change the signature to cause and action | No test change | Contradicts the pinned interface |
| Report the task as blocked | Strict reading of TKT-19 | The fix was small |
| Build arguments from annotations | Generic | A larger rewrite of a guard test |

**Trade-off:** follows the branches the test already has.

**Revisit when:** the branches become unwieldy.

## <a id="d30"></a>📜 D30: Where the README describes the areas

**Chosen:** a subsection "The throwaway areas" with a flowchart · **Where:** [`src/hscaffold/engine/orchestrator/README.md:422`](../../../src/hscaffold/engine/orchestrator/README.md#L422) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsection | Keeps one-off calls apart from ticket worktrees | A longer README |
| Extend "The worktrees" | Shorter | Mixes two subjects |
| A README in the new folder | Close to the code | Needs a graph and is outside the task's files |

**Trade-off:** length.

**Revisit when:** the section outgrows the page.

## <a id="d31"></a>📜 D31: Listing the classes in the README

**Chosen:** a table of members · **Where:** [`src/hscaffold/engine/orchestrator/README.md:466`](../../../src/hscaffold/engine/orchestrator/README.md#L466) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Table | Scannable, as the other class tables | Long cells |
| Prose or one bullet per method | Free form | Repeats the mechanics |

**Trade-off:** none of weight.

**Revisit when:** the table no longer fits.

## <a id="d32"></a>📜 D32: Describing the diff check

**Chosen:** name the Git commands and the error's content · **Where:** [`src/hscaffold/engine/orchestrator/README.md:457`](../../../src/hscaffold/engine/orchestrator/README.md#L457) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Exact commands | A reader can audit the check | Must follow the code |
| General words | Stable | Cannot be audited |
| Name the private helper | Points at the code | Private names are kept out |

**Trade-off:** upkeep.

**Revisit when:** the commands change.

## <a id="d33"></a>📜 D33: The adoption README after the move

**Chosen:** a relative link to the new place, and the old tree line removed · **Where:** [`src/hscaffold/module/adoption/README.md:656`](../../../src/hscaffold/module/adoption/README.md#L656) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Repoint and remove | Links resolve and the tree matches the folders | None of weight |
| Keep the stale link | No edit | The link breaks |
| Keep the line marked as moved | History visible | The folder no longer exists |

**Trade-off:** none.

**Revisit when:** T9.21 removes the use.

## <a id="d34"></a>📜 D34: What the test of `None` covers

**Chosen:** `base_tree` keeps None, and None on each required field raises its exception · **Where:** [`tests/model/engine/orchestrator/worktree/scratch/test_scratch.py:72`](../../../tests/model/engine/orchestrator/worktree/scratch/test_scratch.py#L72) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Every field | Pins that validators refuse None, as the `Worktree` tests do | The test name covers both cases |
| Only `base_tree` | Matches the name | Required fields unpinned |
| Expect Pydantic's error | Simple | Not the model's own exception |

**Trade-off:** a broad name.

**Revisit when:** another field gains a default.

## <a id="d35"></a>📜 D35: Paths of the model tests

**Chosen:** built from a resolved constant and never created · **Where:** [`tests/model/engine/orchestrator/worktree/scratch/test_scratch.py:27`](../../../tests/model/engine/orchestrator/worktree/scratch/test_scratch.py#L27) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Never created | The model is lexical | Would not notice a model that required them to exist |
| Real folders in `tmp_path` | Would notice it | Setup for nothing the model does |

**Trade-off:** that one blind spot.

**Revisit when:** the model reads the disk.

## <a id="d36"></a>📜 D36: Outside-root cases

**Chosen:** include a sibling whose name starts with the root's name · **Where:** [`tests/model/engine/orchestrator/worktree/scratch/test_scratch.py:143`](../../../tests/model/engine/orchestrator/worktree/scratch/test_scratch.py#L143) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ With the sibling | Catches a string-prefix check | One more case |
| Parent and unrelated path only | Shorter | Misses that bug |

**Trade-off:** none of weight.

**Revisit when:** none foreseen.

## <a id="d37"></a>📜 D37: Order of the refused paths

**Chosen:** test that the order given is kept and the list copied · **Where:** [`tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py:49`](../../../tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py#L49) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Kept as given | What the brief states; sorting is the caller's | Sorting is not tested here |
| Expect sorted output | Guards the order in the error | Not the pinned behaviour |

**Trade-off:** sorting is left to the area tests.

**Revisit when:** another caller raises it.

## <a id="d38"></a>📜 D38: Shape of the error tests

**Chosen:** one parametrised test for the three plain errors, own tests for the refusal · **Where:** [`tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py:42`](../../../tests/engine/orchestrator/worktree/scratch/exception/test_scratch_errors.py#L42) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised | Shorter, as the inference error tests | A failure is named by its parameter |
| One test per class | Explicit | Repetition |

**Trade-off:** none of weight.

**Revisit when:** one of them gains its own behaviour.

## <a id="d39"></a>📜 D39: Newlines of the moved test helper

**Chosen:** `write()` uses LF · **Where:** [`tests/engine/orchestrator/worktree/scratch/digest/test_digest.py:21`](../../../tests/engine/orchestrator/worktree/scratch/digest/test_digest.py#L21) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ LF | The sha256 assertions also hold on Windows | A change to a moved helper |
| Platform default | Unchanged move | CRLF on Windows |

**Trade-off:** a one-line change.

**Revisit when:** none foreseen.

## <a id="d40"></a>📜 D40: The non-ASCII digest case

**Chosen:** one separate test asserting the digest and the changed path · **Where:** [`tests/engine/orchestrator/worktree/scratch/digest/test_digest.py:131`](../../../tests/engine/orchestrator/worktree/scratch/digest/test_digest.py#L131) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate test | Proves the root with spaces and the digest of the path | A few more lines |
| Cases of the parametrised change test | Compact | Would not prove those two |

**Trade-off:** length.

**Revisit when:** none foreseen.

## <a id="d41"></a>📜 D41: Home tests beyond the brief

**Chosen:** also test a held lock and the sweep of an orphan lock file · **Where:** [`tests/engine/orchestrator/worktree/scratch/home/test_home.py:99`](../../../tests/engine/orchestrator/worktree/scratch/home/test_home.py#L99) and [`tests/engine/orchestrator/worktree/scratch/home/test_home.py:132`](../../../tests/engine/orchestrator/worktree/scratch/home/test_home.py#L132) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Two more | Covers pinned behaviour otherwise untested | Ties the implementation to them |
| Listed cases only | As briefed | Two gaps |

**Trade-off:** none, both are in the interface.

**Revisit when:** the interface changes.

## <a id="d42"></a>📜 D42: Asserting "not in the temporary folder"

**Chosen:** redirect the system folder through `TMPDIR`, `TEMP` and `TMP` · **Where:** [`tests/engine/orchestrator/worktree/scratch/home/test_home.py:57`](../../../tests/engine/orchestrator/worktree/scratch/home/test_home.py#L57) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Redirect | A real assertion, as the worktree tests do | Needs monkeypatching |
| Real temporary folder | No patch | It contains `tmp_path`, so it always fails |
| Only check the parent | Simple | Does not state the criterion |

**Trade-off:** patched global state.

**Revisit when:** none foreseen.

## <a id="d43"></a>📜 D43: Simulating a killed command

**Chosen:** a real child process, killed once ready · **Where:** [`tests/engine/orchestrator/worktree/scratch/home/test_home.py:140`](../../../tests/engine/orchestrator/worktree/scratch/home/test_home.py#L140) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Child process | Proves the system frees the lock of a killed holder | Slower |
| A lock file nobody holds | Fast | Does not prove it |
| Release in the same process | Fast | Not a kill |

**Trade-off:** test time.

**Revisit when:** the suite's time matters more.

## <a id="d44"></a>📜 D44: The repository of the worktree tests

**Chosen:** an own fixture with local Git settings · **Where:** [`tests/engine/orchestrator/worktree/scratch/tree/test_tree.py:54`](../../../tests/engine/orchestrator/worktree/scratch/tree/test_tree.py#L54) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Own fixture | Exact content, byte comparisons hold on Windows | Repeated setup |
| Shared `sample_repository` fixture | Reuse | Content not made for these cases |

**Trade-off:** duplication, which the brief asks for.

**Revisit when:** a third test needs the same content.

## <a id="d45"></a>📜 D45: A folder holding only ignored files

**Chosen:** an extra case: it is unavailable and leaves nothing · **Where:** [`tests/engine/orchestrator/worktree/scratch/tree/test_tree.py:123`](../../../tests/engine/orchestrator/worktree/scratch/tree/test_tree.py#L123) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Add it | Covers a pinned behaviour | One more test |
| Listed cases only | As briefed | A gap |

**Trade-off:** none of weight.

**Revisit when:** D9 changes.

## <a id="d46"></a>📜 D46: Proving the project unchanged in the worktree tests

**Chosen:** compare the bytes of every file outside `.git` · **Where:** [`tests/engine/orchestrator/worktree/scratch/tree/test_tree.py:38`](../../../tests/engine/orchestrator/worktree/scratch/tree/test_tree.py#L38) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Bytes | Covers ignored and untracked files | Ignores the index |
| `git status` | Short | Misses ignored files |

**Trade-off:** the index is not checked.

**Revisit when:** the area touches the main index.

## <a id="d47"></a>📜 D47: The sample of the empty-folder tests

**Chosen:** private helpers, identity passed with `-c` · **Where:** [`tests/engine/orchestrator/worktree/scratch/empty/test_empty.py:33`](../../../tests/engine/orchestrator/worktree/scratch/empty/test_empty.py#L33) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Own helpers | In a folder with a space and a non-ASCII letter; independent of the machine's Git settings | Duplicated lines |
| Shared fixture | Reuse | Not the content asked |
| Write the identity into the repository configuration | Set once | Alters the sample |

**Trade-off:** duplication.

**Revisit when:** the samples are shared.

## <a id="d48"></a>📜 D48: Proving the project unchanged in the empty-folder tests

**Chosen:** compare bytes and require an empty `git status` · **Where:** [`tests/engine/orchestrator/worktree/scratch/empty/test_empty.py:41`](../../../tests/engine/orchestrator/worktree/scratch/empty/test_empty.py#L41) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Both | Catches ignored files | Two checks |
| `git status` only | Short | Misses ignored files |
| `FolderDigest` | Ready made | Ties the test to another task's code |

**Trade-off:** none of weight.

**Revisit when:** none foreseen.

## <a id="d49"></a>📜 D49: Finding the lock file in a test

**Chosen:** `space.home.lock_path(space.task)`, checked to exist first · **Where:** [`tests/engine/orchestrator/worktree/scratch/empty/test_empty.py:140`](../../../tests/engine/orchestrator/worktree/scratch/empty/test_empty.py#L140) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Pinned attributes | Names the exact file | Relies on `home` and `task` |
| Glob for lock files | No attributes | Less precise |

**Trade-off:** coupling to pinned names.

**Revisit when:** the interface changes.

## <a id="d50"></a>📜 D50: A change outside the working folder

**Chosen:** test that it is refused · **Where:** [`tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py:104`](../../../tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py#L104) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Test it | Pins that the whole project is digested | One more case |
| Default folder only | Shorter | That rule unpinned |

**Trade-off:** none of weight.

**Revisit when:** the digest is narrowed.

## <a id="d51"></a>📜 D51: Proving that disposal removes nothing

**Chosen:** compare every path and content, with an added file left in place · **Where:** [`tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py:125`](../../../tests/engine/orchestrator/worktree/scratch/unisolated/test_unisolated.py#L125) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Everything | Also catches a disposal that restores or cleans | More work in the test |
| Original files still exist | Short | Misses those |

**Trade-off:** none of weight.

**Revisit when:** none foreseen.

## <a id="d52"></a>📜 D52: The missing-Git branch of the choice

**Chosen:** left untested · **Where:** [`src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py:65`](../../../src/hscaffold/engine/orchestrator/worktree/scratch/choice/choice.py#L65) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Not tested | Keeps to the brief's cases | A pinned behaviour is uncovered |
| Replace `choice.git` with a missing executable | Covers it; the brief only rules out a constructor argument | Beyond the listed cases |

**Trade-off:** a gap, kept as a follow-up.

**Revisit when:** the follow-up is done.

## <a id="d53"></a>📜 D53: Proving that the choice prepares nothing

**Chosen:** search all of `tmp_path` for area folders, after all four kinds of choice · **Where:** [`tests/engine/orchestrator/worktree/scratch/choice/test_choice.py:76`](../../../tests/engine/orchestrator/worktree/scratch/choice/test_choice.py#L76) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Search all | Catches a folder made somewhere unexpected | Depends on the reserved name pattern |
| Two exact paths | Precise | Misses other places |
| Only `area` is None | Simple | Says nothing of the disk |

**Trade-off:** tied to the folder name.

**Revisit when:** the folder is renamed.

## 🧐 Assumptions behind the choices

- A leftover is recognised by its lock, which the operating system drops when the holder dies: supports [D1](#d1) and [D15](#d15).
- `FolderDigest` moved while `FileDigest` stayed where it is: supports [D7](#d7).
- Every ignored file found in the worktree counts as a write: supports [D8](#d8).
- A folder is resolved before the containment check: supports [D14](#d14).
- Sweep also deletes a leftover patch file: supports [D17](#d17).
- `dispose` logs and never raises, and frees the lock: supports [D12](#d12) and [D24](#d24).
- Every `SEGitError` from the probe gives an in-place area with a warning: supports [D18](#d18).
- `dispose` resets `area`, so a later `verify` fails closed: supports [D21](#d21).
- The builder branch exempts nothing and weakens no check: supports [D29](#d29).
