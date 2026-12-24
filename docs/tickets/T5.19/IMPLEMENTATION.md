# 🎫 T5.19: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Nothing is written without the person's approval, and no terminal with no `--yes` writes nothing ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), acceptance criteria 2 and 3 of [TICKET.md](TICKET.md)).
- The preview comes before any write ([BR-F3-07](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)).
- A second run changes no file and no file is left half written, NFR-REL-01 and NFR-REL-03 ([reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md)).
- A project with none of the new keys behaves as before ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), NFR-MAINT-10).
- The same behaviour on Windows, macOS and Linux ([platforms](../../specs/05-non-functional/platforms.md)).
- Command classes hold no logic, models are Pydantic, layers only call downwards, five Python files per folder at most ([`AGENT.md`](../../../AGENT.md)).
- The pack registry of T3.27 (lock, store, signature check) and the pack check of T5.17 are reused, not rebuilt (out of scope in [TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the new pins are written | The lock and the store only | Also write `harness.yaml` | Differs from the wording of criterion 2 |
| [📜 D2](#d2) | Writing several packs | Snapshot and restore | Install one by one | A second copy of each pack |
| [📜 D3](#d3) | Where the team's pack lives | `.hscaffold/workflows/` | `.hscaffold/overrides/` | A new folder |
| [📜 D4](#d4) | Which version is "newer" | The newest tag, even if refused | The newest tag that fits the engine | An older fitting tag is not offered |
| [📜 D5](#d5) | How a rollback gets the old version | Fetch and check it again | Keep it in the store | Needs the source to be reachable |
| [📜 D6](#d6) | Unsigned versions | Refused only over a signed pin | Refuse every unsigned version | Unsigned over unsigned is not marked |
| [📜 D7](#d7) | How the person confirms | Once, as a whole | Pack by pack | No partial approval |
| [📜 D8](#d8) | An unreachable source | Stop the whole update | Go on with the other packs | One bad source blocks the rest |
| [📜 D9](#d9) | What a snapshot records | A `copies` map | Infer from the snapshot folder | One more public attribute |
| [📜 D10](#d10) | How a pack is put back | `os.replace` of the copy | Copy again, then swap | A restore runs once |
| [📜 D11](#d11) | How a pack folder is copied | `copytree` with links | Walk the store's files | Unpacks `shutil.Error` |
| [📜 D12](#d12) | A restore that partly fails | Try every item | Stop at the first | One cause reported |
| [📜 D13](#d13) | Planning update and rollback | One helper, tags first | Pin by pin, two paths | Listing and fetching not interleaved |
| [📜 D14](#d14) | Discarding checkouts on failure | `try/finally` with a flag | `except SEException` | One flag |
| [📜 D15](#d15) | Duplicate changes in a plan | In the field validator | Model validator | The validator does two things |
| [📜 D16](#d16) | Name pattern of a refusal | Declared again | Import it from `PackPin` | Written twice |
| [📜 D17](#d17) | Count lines of a comparison | One helper over a list | One `if` per line | Texts built from parts |
| [📜 D18](#d18) | Comparing step settings | A table and `str()` | Three comparisons | Relies on `str()` of an enum |
| [📜 D19](#d19) | Listing catalogue files | `ProviderCatalogFile.providers()` | Glob the folder | Manifest filtered afterwards |
| [📜 D20](#d20) | Refusal line templates | `match` with a default | A case per reason | A new reason reads "not offered" |
| [📜 D21](#d21) | Shape of the preview | Two private helpers | One method | Two more methods |
| [📜 D22](#d22) | Printing the diagram | `write`, unwrapped | `text`, wrapped | Long lines |
| [📜 D23](#d23) | Writing a team pack | Random `.tmp`, `finally` | Raise a new exception | A raw `OSError` reaches the person |
| [📜 D24](#d24) | Renaming a copied pack | `model_validate` again | `model_copy` | One more validation |
| [📜 D25](#d25) | The `update` command body | A local variable | One line | None of note |
| [📜 D26](#d26) | Logging of the diagram | Once in `draw` | Once per step | No per-step trace |
| [📜 D27](#d27) | Building the Mermaid text | Lines joined in code | A template in `conf/templates/` | Line shapes stay in code |
| [📜 D28](#d28) | README of the module | One flowchart | Sequence or per-class diagrams | A large diagram |
| [📜 D29](#d29) | README of the models | A class diagram | A table per model | None of note |
| [📜 D30](#d30) | README classes table | One table with methods | Classes only | Long cells |
| [📜 D31](#d31) | README of the command | A group subsection | A README in a sub-folder | About 40 more lines |
| [📜 D32](#d32) | Code graph paragraph | Left as is | Rewrite it now | The new class is not listed there |
| [📜 D33](#d33) | Data of the model tests | Built in each file | A shared `helpers.py` | Lines repeated |
| [📜 D34](#d34) | Changes in the plan tests | A factory fixture | One fixture per change | One indirection |
| [📜 D35](#d35) | Exit code assertions | Class and instance | Instance only | One more assertion |
| [📜 D36](#d36) | Packs of the difference tests | Edit the shipped pack's dump | Hand-written dictionaries | Tied to the shipped values |
| [📜 D37](#d37) | Typing the test model list | Unpack into a new list | A cast or an ignore | Reason not obvious |
| [📜 D38](#d38) | Checking a restore | Whole project as bytes | File by file | Large diff on failure |
| [📜 D39](#d39) | Forcing copy failures | Real `chmod` | Mocks | Skipped on Windows and as root |
| [📜 D40](#d40) | Proving byte restore | A CRLF comment in the lock | Compare parsed locks | None of note |
| [📜 D41](#d41) | Expected diagram labels | Literals | Build them from the code | Tied to the shipped pack |
| [📜 D42](#d42) | Asserting preview badges | The theme's `badge()` | Text only | Relies on `Theme.badge` |
| [📜 D43](#d43) | Forcing a failing install | A `PackSource` subclass | Read-only store throughout | No restore while read-only |
| [📜 D44](#d44) | The stand-in workflow pack | The shipped pack, renamed | Hand-written YAML | Tied to the `plan` step |
| [📜 D45](#d45) | The newer stand-in catalogue | Point a tier at an existing model | Add a model | Additions not tested there |
| [📜 D46](#d46) | Refusal tests | One parametrised test | One per reason | Two fetches per source |
| [📜 D47](#d47) | Data of the custom pack tests | `ClassVar`s per class | A `helpers.py` | Lines repeated |
| [📜 D48](#d48) | Helpers of the custom pack tests | Reuse the uninstall helpers | Local copies | Depends on another feature's tests |
| [📜 D49](#d49) | Broken packs of the tests | Edit the shipped pack | Hand-written YAML | Tied to step names |
| [📜 D50](#d50) | Checking the drawn order | Search names in turn | Exact text | Weaker assertion |
| [📜 D51](#d51) | Result type in command tests | `typer.testing.Result` | A tuple | None of note |
| [📜 D52](#d52) | Fixture of the command tests | A seeded project and `HOME` | A run helper | None of note |

## <a id="d1"></a>📜 D1: Where the new pins are written

**Chosen:** `hscaffold.lock` and the pack store only · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:229-230`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L229-L230) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Lock only | E-F3-04 puts versions, signatures and hashes in the lock. Today's harness.yaml schema has no `packs` or `catalogues` key | Criterion 2 names `harness.yaml` too |
| Also write `harness.yaml` | Follows the wording of criterion 2 | It would add keys that the current schema does not have |

**Trade-off:** `harness.yaml` keeps the same pack name, and the new versions are only in the lock.

**Revisit when:** `harness.yaml` gains the `packs` or `catalogues` keys.

## <a id="d2"></a>📜 D2: Writing several packs as one

**Chosen:** snapshot the lock and the affected folders, restore on any install failure · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:225-236`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L225-L236) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Snapshot and restore | Meets NFR-REL-03 across several packs, with the registry's `install` unchanged | A second copy of each affected pack, and a new class |
| Install one by one with no snapshot | No new code | A failure on the second pack would leave the first updated (criterion 7) |

**Trade-off:** disk space and time for the copy, in exchange for an update that is whole or absent. Only `SEException` and `OSError` trigger the restore.

**Revisit when:** the pack registry offers an install of several packs as one write.

## <a id="d3"></a>📜 D3: Where the team's own pack lives

**Chosen:** `.hscaffold/workflows/<name>.yaml` · **Where:** [`src/hscaffold/module/lifecycle/workflow/custom/custom.py:45`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L45) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `.hscaffold/workflows/` | `upgrade` and `doctor` behave as before (D47) | UC-F3-08 says "the project's overrides" and names no path |
| `.hscaffold/overrides/` | Closest to that wording | A file there that targets no managed file is reported as an orphan by `upgrade` and as a failure by `doctor` |

**Trade-off:** a folder of its own instead of the overrides folder.

**Revisit when:** the specifications name the path.

## <a id="d4"></a>📜 D4: Which version counts as newer

**Chosen:** the first tag the source lists when it differs from the pin, fetched explicitly · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:264-266`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L264-L266) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Newest tag | A version whose engine range excludes the engine is listed with the range it needs (criterion 5) | An older tag that fits is not offered in its place |
| Let `preview` choose the newest tag that fits | Always offers something installable | The incompatible version would be skipped silently |

**Trade-off:** a refused newest version means no update for that pack in that run.

**Revisit when:** a team needs the older fitting version while the newest is refused.

## <a id="d5"></a>📜 D5: How a rollback gets the previous version

**Chosen:** fetch the lock's `previous` tag again and check it again · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:284-286`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L284-L286) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Fetch again | T3.27's store holds one version per pack, and the signature is checked again | A rollback fails when the source is unreachable |
| Keep the previous version in the store | A rollback works offline | It changes the registry's store, which is T3.27's |

**Trade-off:** UC-F3-08 step 7 is read as the version kept in the lock.

**Revisit when:** the store keeps more than one version.

## <a id="d6"></a>📜 D6: Unsigned versions

**Chosen:** refuse an unsigned version only over a signed pin · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:173-176`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L173-L176) · **Source:** plan, reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse only over a signed pin | An unsigned pin was already trusted by name | An unsigned over unsigned update installs under the general question, unmarked |
| Refuse every unsigned version | Simplest rule | A pack pinned unsigned could never be updated |

**Trade-off:** the trust given at the first install carries over to later versions.

**Revisit when:** the follow-up that marks unsigned versions in the preview is taken (REQ-T01-07, Proposed).

## <a id="d7"></a>📜 D7: How the person confirms

**Chosen:** one question for the whole plan · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:303`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L303) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ As a whole | Reuses `WriteApproval`, and matches the roadmap's "the person confirms" | The person cannot accept one pack and decline another |
| Pack by pack | UC-F3-08 also allows it | More questions, and a partial write to define |

**Trade-off:** no partial approval.

**Revisit when:** the owner asks for pack by pack approval.

## <a id="d8"></a>📜 D8: An unreachable source

**Chosen:** stop the whole update · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:261-266`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L261-L266) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop | The source is named and nothing is written (criterion 7) | Healthy sources are not updated either |
| Refuse that pack and go on | The other packs move on | Treats an outage like a refused version |

**Trade-off:** availability of the other updates for a simple, safe failure.

**Revisit when:** projects pin several independent sources and one is often down.

## <a id="d9"></a>📜 D9: What a snapshot records

**Chosen:** an extra public `copies` map of each target to its copy, `None` when absent · **Where:** [`src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py:51`](../../../src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py#L51) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `copies` map | A copy that goes missing raises and never leads the restore to delete a pack folder | One attribute more than the planned interface |
| Infer absence from a missing copy | No new attribute | A lost copy would look like "there was nothing" |
| Marker files in the snapshot folder | The record is on disk | More files to write and read |

**Trade-off:** a larger interface for a safer restore.

**Revisit when:** a snapshot has to outlive the process.

## <a id="d10"></a>📜 D10: How a pack folder is put back

**Chosen:** move the current folder aside and `os.replace` the copy into place · **Where:** [`src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py:107-117`](../../../src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py#L107-L117) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Move the copy | No second copy that could fail on a full disk, and the current folder returns if the move fails | The snapshot is consumed, so a restore runs once |
| Copy into a temporary folder, then swap | The snapshot stays | A second copy can fail |
| Remove, then `copytree` | Short | A failure between the two leaves no pack |

**Trade-off:** one restore only.

**Revisit when:** a restore must be retried.

## <a id="d11"></a>📜 D11: How a pack folder is copied

**Chosen:** `shutil.copytree(symlinks=True)` · **Where:** [`src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py:151`](../../../src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py#L151) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `copytree` | Faithful, with links and empty folders | A helper unpacks `shutil.Error` to name the file |
| Walk `PackStore.files` and copy | Reuses the store | Skips the Git metadata folder, drops empty folders and refuses links |

**Trade-off:** one more helper for a faithful copy.

**Revisit when:** the store's walk keeps everything.

## <a id="d12"></a>📜 D12: A restore that partly fails

**Chosen:** try every item, then raise · **Where:** [`src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py:175-193`](../../../src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py#L175-L193) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Best effort | More of the previous state comes back, and every failed path is named | Only one underlying cause is chained |
| Stop at the first failure | One clear cause | Later items stay changed |

**Trade-off:** the snapshot is removed even when an item failed, so the person is pointed to version control.

**Revisit when:** a failed restore should keep the snapshot for recovery.

## <a id="d13"></a>📜 D13: Planning an update and a rollback

**Chosen:** one `_planned(wanted)` helper, with all tags listed before any fetch · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:182-206`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L182-L206) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | One place for refusals and clean-up, and an unreachable source fails before any checkout | Listing and fetching are not interleaved as the brief suggested, with the same results |
| Pin by pin, with a separate rollback path | Follows the brief's wording | Two copies of the clean-up |

**Trade-off:** a small departure from the brief's order.

**Revisit when:** listing every source first is too slow to bear.

## <a id="d14"></a>📜 D14: Discarding checkouts on a failure

**Chosen:** `try/finally` with a completion flag, each preview recorded as fetched · **Where:** [`src/hscaffold/module/lifecycle/workflow/update/update.py:191-204`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L191-L204) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `finally` and flag | Also cleans up on `OSError`, cancellation, interrupt, and a failed comparison or validation | One flag |
| `except SEException`, discard, raise | Shorter, as the interface suggested | Leaves checkouts behind on the other failures |

**Trade-off:** one flag.

**Revisit when:** checkouts become a context manager of the source.

## <a id="d15"></a>📜 D15: Refusing two changes of one pack

**Chosen:** inside `validate_changes` · **Where:** [`src/hscaffold/model/module/lifecycle/workflow/plan/plan.py:64-68`](../../../src/hscaffold/model/module/lifecycle/workflow/plan/plan.py#L64-L68) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Field validator | The check stays with the only field it concerns, with no `noqa` | The validator builds and checks |
| `model_validator(mode="after")` | AGENT.md names it for rules across fields | This rule concerns one field only |

**Trade-off:** a validator that does two things.

**Revisit when:** the rule comes to involve `refusals` too.

## <a id="d16"></a>📜 D16: The pack name pattern of a refusal

**Chosen:** its own `NAME_PATTERN` with the same text · **Where:** [`src/hscaffold/model/module/lifecycle/workflow/refusal/refusal.py:32`](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/refusal.py#L32) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Declare it again | The refusal model does not depend on the pin model, and a test keeps the two equal | Written twice |
| `NAME_PATTERN = PackPin.NAME_PATTERN` | One text | Couples the two models |

**Trade-off:** duplication held by a test.

**Revisit when:** a third model needs the pattern.

## <a id="d17"></a>📜 D17: The count lines of a comparison

**Chosen:** one helper over `(subject, count, verb)` · **Where:** [`src/hscaffold/module/lifecycle/workflow/difference/difference.py:46-57`](../../../src/hscaffold/module/lifecycle/workflow/difference/difference.py#L46-L57) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ One helper | The order reads as one list and the zero filter is written once | Lines are built from parts |
| One `if` per line | Each text is literal | Repeated code |

**Trade-off:** literal texts for brevity.

**Revisit when:** a line needs its own wording.

## <a id="d18"></a>📜 D18: Comparing step settings

**Chosen:** a table of `(label, old, new)`, written with `str()` · **Where:** [`src/hscaffold/module/lifecycle/workflow/difference/difference.py:80-89`](../../../src/hscaffold/module/lifecycle/workflow/difference/difference.py#L80-L89) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Table and `str()` | Short and ordered | Relies on `str()` of a `StrEnum` giving its value |
| Three comparisons | Explicit | Repeated code |
| `match` on the type to read `.value` | No reliance on `str()` | More code |

**Trade-off:** reliance on `StrEnum` behaviour.

**Revisit when:** a setting of another type is compared.

## <a id="d19"></a>📜 D19: Listing catalogue files

**Chosen:** `ProviderCatalogFile.providers()`, without the manifest · **Where:** [`src/hscaffold/module/lifecycle/workflow/difference/difference.py:128-129`](../../../src/hscaffold/module/lifecycle/workflow/difference/difference.py#L128-L129) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ The reader's list | Reuses its rule for a catalogue file and its sorted order | The manifest is filtered afterwards |
| Glob in `PackDifference` | One step | A second rule for the same thing |

**Trade-off:** one extra filter.

**Revisit when:** the reader excludes the manifest itself.

## <a id="d20"></a>📜 D20: Refusal line templates

**Chosen:** `ENGINE_RANGE` reads "incompatible", `case _` reads "not offered" · **Where:** [`src/hscaffold/module/lifecycle/workflow/preview/preview.py:80-85`](../../../src/hscaffold/module/lifecycle/workflow/preview/preview.py#L80-L85) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Default case | Follows the brief's "every other reason" | A new reason reads "not offered" with no warning |
| Name each reason | A new reason is noticed | More cases with the same result |
| Dictionary of templates | Data, not branches | AGENT.md uses `match` to branch on an enum |

**Trade-off:** silent default for a future reason.

**Revisit when:** a reason is added to `PackRefusalReason`.

## <a id="d21"></a>📜 D21: Shape of the preview

**Chosen:** a helper for changes and one for refusals · **Where:** [`src/hscaffold/module/lifecycle/workflow/preview/preview.py:57-91`](../../../src/hscaffold/module/lifecycle/workflow/preview/preview.py#L57-L91) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Two helpers | Each is short and logs its count | Two more methods |
| One `display` with both loops | All in one place | A longer method |

**Trade-off:** more methods.

**Revisit when:** the block gains another list.

## <a id="d22"></a>📜 D22: Printing the diagram

**Chosen:** `TerminalConsole.write` per line · **Where:** [`src/hscaffold/module/lifecycle/workflow/custom/custom.py:243`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L243) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `write` | The output can be pasted as Mermaid and no step name is split | Long labels are not wrapped |
| `text`, which wraps | Fits the terminal | May break the Mermaid |
| `line` with a badge | Matches other output | The badge is not Mermaid |

**Trade-off:** long lines.

**Revisit when:** the diagram is drawn rather than printed.

## <a id="d23"></a>📜 D23: Writing a team pack

**Chosen:** a random `.tmp` file, replaced into place and removed in `finally` · **Where:** [`src/hscaffold/module/lifecycle/workflow/custom/custom.py:122-128`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L122-L128) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ `finally` | No new exception outside the task's files, and `.tmp` stays out of `WorkflowPackFile.names()` | A write failure reaches the person as an `OSError` |
| Log and raise an engine exception, as `PackLockFile.write` does | A clean message | A new exception |
| A fixed temporary name | Predictable | Two runs would share it |

**Trade-off:** a less friendly error message.

**Revisit when:** write errors of `workflow new` need their own message.

## <a id="d24"></a>📜 D24: Renaming a copied pack

**Chosen:** `WorkflowPack.model_validate` on the dumped data · **Where:** [`src/hscaffold/module/lifecycle/workflow/custom/custom.py:97`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L97) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Validate again | An invalid name, a path traversal included, is refused before a path is built | One more validation |
| `model_copy(update=...)` | Shorter | Skips validation |

**Trade-off:** one validation.

**Revisit when:** not expected.

## <a id="d25"></a>📜 D25: The body of the `update` command

**Chosen:** the flow in a local variable, then `asyncio.run` · **Where:** [`src/hscaffold/command/workflow.py:105-106`](../../../src/hscaffold/command/workflow.py#L105-L106) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Local variable | Stays within 120 characters, with no logic in the command | One more line |
| One line, as the interface shows | Matches the plan | Hard to read |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d26"></a>📜 D26: Logging of the diagram

**Chosen:** `label` is silent and marked "Runs for every event", `draw` logs the count · **Where:** [`src/hscaffold/module/lifecycle/workflow/diagram/diagram.py:45-46`](../../../src/hscaffold/module/lifecycle/workflow/diagram/diagram.py#L45-L46) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ One line per drawing | A readable `label` | No per-step trace |
| A `DEBUG` line per step | A trace | Noise |
| `label` as one return expression | Counts as a one-statement function | Hard to read |

**Trade-off:** no per-step trace.

**Revisit when:** a label is ever wrong in a way the count cannot explain.

## <a id="d27"></a>📜 D27: Building the Mermaid text

**Chosen:** a list of lines joined with LF · **Where:** [`src/hscaffold/module/lifecycle/workflow/diagram/diagram.py:64-68`](../../../src/hscaffold/module/lifecycle/workflow/diagram/diagram.py#L64-L68) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Lines in code | No file outside the task | The line shapes are in Python |
| A template in `conf/templates/` | Keeps text out of code | Files outside this task |
| Step by step concatenation | Direct | Harder to read |

**Trade-off:** line shapes in code.

**Revisit when:** the diagram gains variants.

## <a id="d28"></a>📜 D28: The module README's picture of an update

**Chosen:** one Mermaid flowchart and prose bullets · **Where:** [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ One flowchart | The whole path from pins to discard | A large diagram |
| A sequence diagram | Shows the call order | Not the branches |
| A flowchart per class | Small pictures | No whole path |

**Trade-off:** size for completeness.

**Revisit when:** the flow grows further.

## <a id="d29"></a>📜 D29: The models README

**Chosen:** a `classDiagram` and three exception tables · **Where:** [`src/hscaffold/model/module/lifecycle/README.md`](../../../src/hscaffold/model/module/lifecycle/README.md) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Class diagram | Shows what the plan holds and the reason enum | One more diagram |
| A table per model | Simple | Relations not shown |
| Merge into the change set section | One section | Mixes two entities |

**Trade-off:** none of note.

**Revisit when:** the folder's README is restructured.

## <a id="d30"></a>📜 D30: The classes table of the module README

**Chosen:** one table with public methods, async ones marked · **Where:** [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ One table with methods | One class list, and a reader sees what to await | Long cells |
| Classes only | Short | Methods not listed |
| A separate workflow table | Grouped | Two lists to keep |

**Trade-off:** long cells.

**Revisit when:** the table becomes unreadable.

## <a id="d31"></a>📜 D31: Documenting the command group

**Chosen:** a "The workflow group" subsection · **Where:** [`src/hscaffold/command/README.md:805`](../../../src/hscaffold/command/README.md#L805) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsection | Matches the other groups | About 40 more lines |
| A README in a `workflow/` sub-folder | Separate | There is no such source folder, the command is one file |
| One table of commands | Short | Less detail |

**Trade-off:** length.

**Revisit when:** the group gains its own folder.

## <a id="d32"></a>📜 D32: The code graph paragraph

**Chosen:** left untouched · **Where:** [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Leave it | TKT-29 draws graphs when the phase ends | The new class is not in its list |
| Rewrite it now | Current | No graph to base it on |

**Trade-off:** a stale paragraph until the phase ends.

**Revisit when:** the graphs of P5 are drawn.

## <a id="d33"></a>📜 D33: Data of the model tests

**Chosen:** each file builds its own `PackPin` and `PackPreview` · **Where:** [`tests/model/module/lifecycle/workflow/change/test_change.py`](../../../tests/model/module/lifecycle/workflow/change/test_change.py), [`tests/model/module/lifecycle/workflow/plan/test_plan.py:34`](../../../tests/model/module/lifecycle/workflow/plan/test_plan.py#L34) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Per file | No file beyond the four listed | A few lines repeated |
| A shared `helpers.py` | One place | One more file |

**Trade-off:** repetition.

**Revisit when:** a third file needs the data.

## <a id="d34"></a>📜 D34: Changes in the plan tests

**Chosen:** a `make_change` factory fixture · **Where:** [`tests/model/module/lifecycle/workflow/plan/test_plan.py:34`](../../../tests/model/module/lifecycle/workflow/plan/test_plan.py#L34) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Factory | Duplicate and distinct cases vary kind, name and version | One indirection |
| One fixture per change | Direct | Many fixtures |
| A method on the test class | No fixture | Needs `tmp_path` passed in |

**Trade-off:** indirection.

**Revisit when:** not expected.

## <a id="d35"></a>📜 D35: Exit code assertions

**Chosen:** the class `EXIT_CODE` and a raised instance's `exit_code` · **Where:** [`tests/module/lifecycle/workflow/exception/test_workflow_errors.py:57-58`](../../../tests/module/lifecycle/workflow/exception/test_workflow_errors.py#L57-L58) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Both | Covers the pinned constant and the public property | One more assertion |
| Instance only, as the lifecycle errors test does | Shorter | The constant is not checked directly |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d36"></a>📜 D36: Packs of the difference tests

**Chosen:** edit the shipped pack's `model_dump` and validate again · **Where:** [`tests/module/lifecycle/workflow/difference/test_difference.py:27`](../../../tests/module/lifecycle/workflow/difference/test_difference.py#L27) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Edit the shipped pack | Real packs with every BR-F5-12 control | Expected old values depend on the shipped pack |
| Hand-written dictionaries | Independent | Must keep the controls by hand |
| `model_copy` | Short | Skips validation |

**Trade-off:** a change to the shipped pack needs the tests updated.

**Revisit when:** the shipped pack changes often.

## <a id="d37"></a>📜 D37: Typing the test's list of models

**Chosen:** unpack into a new list so mypy infers `JsonValue` · **Where:** [`tests/module/lifecycle/workflow/difference/test_difference.py:69`](../../../tests/module/lifecycle/workflow/difference/test_difference.py#L69) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Unpack | No signature or call site changes | The reason is not obvious from the line |
| Annotate `List[JsonValue]` everywhere | Explicit | Changes many annotations |
| `typing.cast` or `type: ignore` | One line | Hides the type check |

**Trade-off:** a list copied once.

**Revisit when:** not expected.

## <a id="d38"></a>📜 D38: Checking a restore

**Chosen:** compare a map of path to bytes of the whole project, snapshot folders left out · **Where:** [`tests/module/lifecycle/workflow/snapshot/test_snapshot.py:56`](../../../tests/module/lifecycle/workflow/snapshot/test_snapshot.py#L56) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole project | Also catches extra or leftover files | A larger failure diff |
| File by file | Precise | Misses leftovers |
| `PackStore.hash_of` per folder | Short | Does not cover the lock |

**Trade-off:** harder failure output.

**Revisit when:** not expected.

## <a id="d39"></a>📜 D39: Forcing copy and restore failures

**Chosen:** real `chmod`, skipped on Windows and as root · **Where:** [`tests/module/lifecycle/workflow/snapshot/test_snapshot.py:201-229`](../../../tests/module/lifecycle/workflow/snapshot/test_snapshot.py#L201-L229) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ `chmod` | Real failures with no mocks, as AGENT.md asks | Not run on Windows or as root |
| `unittest.mock` or monkeypatching | Runs everywhere | AGENT.md does not use `unittest.mock` |
| A folder where a file is expected | Portable | A different failure from a refused access |

**Trade-off:** two cases not covered on every platform (NFR-PLAT-09).

**Revisit when:** CI runs on Windows and these paths need cover there.

## <a id="d40"></a>📜 D40: Proving a byte for byte restore

**Chosen:** append a CRLF comment to the lock before the snapshot · **Where:** [`tests/module/lifecycle/workflow/snapshot/test_snapshot.py:47`](../../../tests/module/lifecycle/workflow/snapshot/test_snapshot.py#L47) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ CRLF comment | Proves the lock is not rendered again from the model | A hand-written detail |
| Compare the parsed `PackLock` | Simple | Misses a re-render |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d41"></a>📜 D41: Expected diagram labels

**Chosen:** ten literal labels · **Where:** [`tests/module/lifecycle/workflow/diagram/test_diagram.py:13`](../../../tests/module/lifecycle/workflow/diagram/test_diagram.py#L13) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals | The test does not repeat the logic it checks | A change of the shipped pack needs the test updated |
| Build from `label()` or the step fields | Follows the pack | Repeats the logic |

**Trade-off:** maintenance on pack changes.

**Revisit when:** the shipped pack changes often.

## <a id="d42"></a>📜 D42: Asserting preview badges

**Chosen:** the console theme's `badge()` for each `LineKind` · **Where:** [`tests/module/lifecycle/workflow/preview/test_preview.py:125-130`](../../../tests/module/lifecycle/workflow/preview/test_preview.py#L125-L130) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ `badge()` | Checks the line kind without the badge's wording | Relies on `Theme.badge` |
| Text only | Simple | The kind is not checked |
| Hard-coded badge strings | Exact | Breaks on a theme change |

**Trade-off:** reliance on the theme.

**Revisit when:** not expected.

## <a id="d43"></a>📜 D43: Forcing a failing install

**Chosen:** `ReadOnlyStoreSource`, which makes one kind's store folder read-only during that install · **Where:** [`tests/module/lifecycle/workflow/update/update/helpers.py:189`](../../../tests/module/lifecycle/workflow/update/update/helpers.py#L189) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass | A real write failure that does not depend on how the restore treats a read-only folder | A restore while still read-only is not tested there |
| Read-only store for the whole update | Simple | The restore would raise and replace the source's write error |
| Read-only project root | Fails the lock write | Same effect on the restore |

**Trade-off:** that path is left to the snapshot's own tests.

**Revisit when:** not expected.

## <a id="d44"></a>📜 D44: The stand-in workflow pack

**Chosen:** the shipped pack's dump with name, version and `plan` turn limit changed · **Where:** [`tests/module/lifecycle/workflow/update/update/helpers.py:40`](../../../tests/module/lifecycle/workflow/update/update/helpers.py#L40) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Shipped pack | Keeps every control of BR-F5-12 | Depends on a `plan` step with 40 turns |
| Hand-written YAML | Independent | Must keep the controls by hand |

**Trade-off:** coupling to the shipped pack.

**Revisit when:** the `plan` step changes.

## <a id="d45"></a>📜 D45: The newer stand-in catalogue

**Chosen:** point the strong tier at an existing model and change one reasoning setting, turn limit and price · **Where:** [`tests/module/lifecycle/workflow/update/update/helpers.py:51`](../../../tests/module/lifecycle/workflow/update/update/helpers.py#L51) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Existing model | Each difference line counts exactly 1 | Additions and removals are left to the `PackDifference` tests |
| Add a new model | Also covers an addition | Counts are mixed |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d46"></a>📜 D46: Refusal tests

**Chosen:** one parametrised test of four reasons, asserting the plan and the printed line · **Where:** [`tests/module/lifecycle/workflow/update/update/test_refusal.py:48`](../../../tests/module/lifecycle/workflow/update/update/test_refusal.py#L48) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Parametrised | Less repetition | `plan()` then `update()` fetches each source twice |
| One test per reason | Explicit | Repeated code |

**Trade-off:** a slower test.

**Revisit when:** the update tests become slow.

## <a id="d47"></a>📜 D47: Data of the custom pack tests

**Chosen:** `ClassVar`s and small methods on each test class · **Where:** [`tests/module/lifecycle/workflow/custom/custom/test_check.py:21-42`](../../../tests/module/lifecycle/workflow/custom/custom/test_check.py#L21-L42) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Per class | Only the listed files change, nothing at module level | Lines repeated in three files |
| A `helpers.py` in the folder | AGENT.md names it for shared values | Not in the task's file list |

**Trade-off:** repetition, against the usual layout.

**Revisit when:** those tests are next edited.

## <a id="d48"></a>📜 D48: Helpers of the custom pack tests

**Chosen:** reuse `snapshot`, `output_of` and `TtyProbe` · **Where:** [`tests/module/lifecycle/workflow/custom/custom/test_new.py:14-15`](../../../tests/module/lifecycle/workflow/custom/custom/test_new.py#L14-L15) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | Compares the project the same way as the lifecycle tests | Depends on another feature's helpers |
| New copies | Independent | Duplicates |

**Trade-off:** a cross-feature dependency.

**Revisit when:** the uninstall helpers move or change.

## <a id="d49"></a>📜 D49: Broken and custom packs of the tests

**Chosen:** edit one step of the shipped pack's dump · **Where:** [`tests/module/lifecycle/workflow/custom/custom/test_check.py:30`](../../../tests/module/lifecycle/workflow/custom/custom/test_check.py#L30) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Edit the shipped pack | Each case fails for one reason only | Relies on the step names `code-review`, `explain` and `review` |
| Hand-written YAML | Independent | May fail for more than one reason |

**Trade-off:** coupling to step names.

**Revisit when:** the shipped steps are renamed.

## <a id="d50"></a>📜 D50: Checking the drawn order

**Chosen:** search each step name after the previous match · **Where:** [`tests/module/lifecycle/workflow/custom/custom/test_explain.py:29`](../../../tests/module/lifecycle/workflow/custom/custom/test_explain.py#L29) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Search in turn | Independent of diagram syntax and console wrapping | Weaker than an exact comparison |
| Compare with the exact `WorkflowDiagram` text | Strict | Breaks on any syntax change |

**Trade-off:** strictness, which the diagram's own tests provide.

**Revisit when:** not expected.

## <a id="d51"></a>📜 D51: The result type of the command tests

**Chosen:** `typer.testing.Result` · **Where:** [`tests/command/workflow/test_workflow.py:9`](../../../tests/command/workflow/test_workflow.py#L9) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Typer's `Result` | Typer 0.29 vendors its own Click, and the rollback case needs `result.exception` | Tied to Typer |
| `click.testing.Result` | Common | An unrelated class here |
| A tuple of code and output | As the upgrade command test does | Loses the exception |

**Trade-off:** none of note.

**Revisit when:** Typer stops vendoring Click.

## <a id="d52"></a>📜 D52: The fixture of the command tests

**Chosen:** a fixture that sets the current folder and `HOME`, with one seeded file · **Where:** [`tests/command/workflow/test_workflow.py:21`](../../../tests/command/workflow/test_workflow.py#L21) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Seeded fixture | Shorter tests, and a change or removal is caught, not only an addition | Hidden set-up |
| A run helper given project, home and monkeypatch | Explicit | Longer tests |
| An empty project folder | Simple | Misses changes and removals |

**Trade-off:** none of note.

**Revisit when:** not expected.

## 🧐 Assumptions behind the choices

- `workflow update` writes only `hscaffold.lock` and the pack store: supports [D1](#d1).
- The team's pack goes to `.hscaffold/workflows/`: supports [D3](#d3).
- No release channel is defined, so each pin's source is used: supports [D4](#d4) and [D5](#d5).
- The signature check of T3.27 is reused: supports [D6](#d6).
- An unsigned version over an unsigned pin is offered: supports [D6](#d6).
- A declined confirmation exits 0 and no terminal exits 1: supports [D7](#d7).
- The restore is best effort, names every failed path and copies links as links: supports [D11](#d11) and [D12](#d12).
- Every refusal reason but the engine range reads "not offered": supports [D20](#d20).
- `explain` writes lines unwrapped: supports [D22](#d22).
- A write `OSError` in `new` propagates after the temporary file is removed: supports [D23](#d23).
