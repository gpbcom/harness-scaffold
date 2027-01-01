# 🎫 T9.72: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The nine acceptance criteria of [TICKET.md](TICKET.md), built on [REQ-T06-32](../../specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md).
- Every speed-up keeps every gate ([D67](../../specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)), and in doubt today's behaviour is kept ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- A person reviews the code before the push ([BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).
- One class per file, five Python files per folder at most, layers that only use those below, kebab-case data keys and typed public returns ([`AGENT.md`](../../../AGENT.md)).
- The behaviour must hold on Windows, macOS and Linux ([Platforms](../../specs/05-non-functional/platforms.md#measure)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | When CI covers the merge | Conservative reading of the CI files | Reuse whatever the CI coverage | More full runs |
| [📜 D2](#d2) | What the checks' own code is | Version, commands and configuration files | Toolchain name only | A wide digest |
| [📜 D3](#d3) | Which runs may reuse a moved base | The push run only | Every run | A second set of rules |
| [📜 D4](#d4) | What still runs on a push reuse | Merge, conventions, documents | Documents only | Some commands still run |
| [📜 D5](#d5) | How a reuse is recorded | `run` and `reuse` on the record, appended event text | New event text | Wider record model |
| [📜 D6](#d6) | Records written before this ticket | Never reused | Accept a missing suite | One extra full run |
| [📜 D7](#d7) | How the suite parts are hashed | One JSON array | Null-byte separators | Depends on JSON encoding |
| [📜 D8](#d8) | Where configuration files are matched | Root and the pack's own folders | All patterns everywhere | A root file matches any pack |
| [📜 D9](#d9) | How CI files are read | All first, one broken file refuses | Skip the broken file | Needless re-runs possible |
| [📜 D10](#d10) | How `covers` is structured | Three helpers | One method | Logic spread out |
| [📜 D11](#d11) | Where the suite folder name lives | `PackRuleCatalog.TARGET_ROOT` | A literal | One more import |
| [📜 D12](#d12) | Shape of the convention selection | A `_steps` helper | One loop | One more method |
| [📜 D13](#d13) | One code path for three cases | `selected` holds what runs | A separate helper for the push reuse | The name changes meaning |
| [📜 D14](#d14) | Where the reuse rules sit | `_reusable` and `_base_allows` | One helper | Two methods |
| [📜 D15](#d15) | Building the reused record | Keep previous checks, overlay fresh ones | Rebuild every check | Two lookups by name |
| [📜 D16](#d16) | How `show` learns the source run | `DoneCheck.reused_run` | A field on `DoneReport` | Same instance only |
| [📜 D17](#d17) | Where `MergePipeline` is built | Inside `_check` | Injected into the finish | Steered through the host |
| [📜 D18](#d18) | Run ID pattern | `VerdictReuse.RUN_PATTERN` | A copy on the record | A model dependency |
| [📜 D19](#d19) | Errors for a refused `reuse` | Two messages | One message | Two except branches |
| [📜 D20](#d20) | Who validates `suite` and `run` | The model alone | The builder too | No builder error log |
| [📜 D21](#d21) | Tests of the new model fields | Table of bad values, `missing` error | Separate tests | Chaining not asserted |
| [📜 D22](#d22) | New imports in an existing test file | At the top | A second file | Failed collection before code |
| [📜 D23](#d23) | Stand-ins for the suite fingerprint tests | Classes nested in helper methods | A helpers file | Not reusable |
| [📜 D24](#d24) | What the fingerprint tests vary | A pack subclass and a passed config | Rewrite the harness file | Relies on `PackSet.packs` |
| [📜 D25](#d25) | Fixtures of the pipeline tests | One generator over three hosts, extra cases | Literal YAML | Simple shapes only |
| [📜 D26](#d26) | Making the warning test stable | Set DEBUG, filter by level | Move the logs | DEBUG and INFO unchecked |
| [📜 D27](#d27) | Assertions of the convention tests | Whole values and a sub-folder pair | Field by field | Larger diffs |
| [📜 D28](#d28) | Stand-in suite of the push tests | `SuitePack` subclass, shared with the finish test | `setattr` on the instance | `push/` is at five files |
| [📜 D29](#d29) | How the push tests move the base | Commit from a fresh clone | Push without moving the merge base | One clone per commit |
| [📜 D30](#d30) | Proving the push argument matters | A test in `push/` | Edit the older test | One more test |
| [📜 D31](#d31) | Finish test host and assertions | Patch the real adapter method, reuse a helper | New host file | Calls a private helper |
| [📜 D32](#d32) | README wording and diagrams | A branch in the diagram, refusals as a list | One node, prose | Longer pages |
| [📜 D33](#d33) | Parity page | A "built" section, GitHub links | Mark the bullet in place | Links resolve after merge |
| [📜 D34](#d34) | A reported failure that no longer reproduced | Leave the code unchanged | Edit anyway | Empty hand-off |

## <a id="d1"></a>📜 D1: When the CI covers the merge

**Chosen:** plain Git, a degraded host, no reader, no CI file, an unreadable or unparsable file, or a test command in no job all mean "not covered"; each pack's command may sit in any job · **Where:** [`src/hscaffold/module/ticket/push/pipeline/pipeline.py:65-135`](../../../src/hscaffold/module/ticket/push/pipeline/pipeline.py#L65-L135) · **Source:** plan, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Conservative reading of the CI files | Satisfies criterion 8 and D47; reuses the three existing protection readers | Substring match and no trigger check (see the follow-ups) |
| Reuse without asking about CI | No reading of CI files | Breaks criterion 8: a moved base would go unverified |

**Trade-off:** a project whose CI cannot be read pays a full run.

**Revisit when:** the follow-up on a token-aware match and a trigger check is taken.

## <a id="d2"></a>📜 D2: What the checks' own code is

**Chosen:** engine version (or `unknown`), each pack's ID, interface version, toolchain and commands, the harness file, the overrides folder and the files matching the packs' configuration patterns · **Where:** [`src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py:105-144`](../../../src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py#L105-L144) · **Source:** plan (criterion 6, proposed)

| Option | For | Against |
| --- | --- | --- |
| ✅ The proposed definition | Follows criterion 6; the patterns come from the packs, so no file list is written in Python | Any change to those files forces a full run |
| Toolchain name only | Smaller digest | A changed command with the same toolchain would go unseen |

**Trade-off:** full runs on some harmless configuration edits.

**Revisit when:** the owner confirms or changes the proposed items of REQ-T06-32.

## <a id="d3"></a>📜 D3: Which runs may reuse a moved base

**Chosen:** only the push run; other runs also need an unchanged suite, which is stricter than before · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:243-248`](../../../src/hscaffold/module/ticket/done/check/check.py#L243-L248) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Push run only | Matches the ticket's scope; the fixup flow and the bootstrap harness keep their behaviour | The rules differ by run |
| Refuse or allow it for every run | One rule | Refusing misses criterion 1; allowing goes beyond the ticket |

**Trade-off:** one extra argument, `push`, to keep the speed-up where the person has approved the push.

**Revisit when:** a later ticket wants the fixup flow to reuse as well.

## <a id="d4"></a>📜 D4: What still runs on a push reuse

**Chosen:** the merge verdict, each pack's install and convention suite, and the documents; a pack without a suite gets no step · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:492-503`](../../../src/hscaffold/module/ticket/done/check/check.py#L492-L503) · **Source:** plan (criteria 2 to 4)

| Option | For | Against |
| --- | --- | --- |
| ✅ Merge, conventions, documents | Criteria 2 to 4; no linter runs again (criterion 1) | TypeScript packs have no suite, so nothing runs for them |
| Documents only, as a same-base reuse did | Fastest | Misses conflicts and convention failures on the merged tree |

**Trade-off:** convention rules that name a linter are left to CI.

**Revisit when:** a pack without a suite gets one.

## <a id="d5"></a>📜 D5: How a reuse is recorded

**Chosen:** each run is named by its UTC time; a reused record names the original full run and the merge commit in `reuse`; the event keeps its text and gets a suffix · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:317-329`](../../../src/hscaffold/module/ticket/done/check/check.py#L317-L329) · **Source:** plan (criterion 9)

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional fields and a suffix | No public name changes for callers | The specifications do not say what identifies a run, so the UTC time is an assumption |
| A new event text | Free wording | Changes an existing constant its readers match |

**Trade-off:** a second push run still names the first full run, not the previous push run.

**Revisit when:** the specifications define a run identifier.

## <a id="d6"></a>📜 D6: Records written before this ticket

**Chosen:** a record with no suite digest or run ID is never reused · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:221-223`](../../../src/hscaffold/module/ticket/done/check/check.py#L221-L223) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse it | Criterion 7, D47 | The first push run after the upgrade runs everything |
| Accept a missing suite | No extra run | Cannot show the checks are unchanged |

**Trade-off:** one full run per ticket, once.

**Revisit when:** never expected.

## <a id="d7"></a>📜 D7: How the suite parts are hashed

**Chosen:** one JSON array, then SHA-256 · **Where:** [`src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py:133-144`](../../../src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py#L133-L144) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ JSON array | Escaping keeps field boundaries, argument lists included; no new model file | The digest depends on the standard JSON encoding |
| Null-byte separators | No encoder | Boundaries of nested lists are easy to get wrong |
| A Pydantic model hashed as JSON | Typed | A new model outside the task's files |

**Trade-off:** an encoding dependency for an unambiguous input.

**Revisit when:** the digest must be computed by another language.

## <a id="d8"></a>📜 D8: Where configuration files are matched

**Chosen:** each pack's patterns in the root and that pack's folders · **Where:** [`src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py:91-99`](../../../src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py#L91-L99) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Per pack | One language's pattern does not pull in another's folder | A root file is covered if any pack's pattern matches |
| Pool all patterns over all folders | Simpler | Unrelated files force full runs |

**Trade-off:** files deeper than those folders are not seen.

**Revisit when:** a pack keeps its check configuration in a nested folder.

## <a id="d9"></a>📜 D9: How the CI files are read

**Chosen:** all are read before any test step is looked at; one bad file gives "not covered" · **Where:** [`src/hscaffold/module/ticket/push/pipeline/pipeline.py:97-114`](../../../src/hscaffold/module/ticket/push/pipeline/pipeline.py#L97-L114) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Read all, refuse on a bad one | Doubt means no (D47) | An unrelated broken workflow costs a re-run |
| Stop once every command is found, or skip bad files | Fewer reads and re-runs | Trusts a CI setup the engine could not fully read |

**Trade-off:** a few more reads.

**Revisit when:** unrelated broken workflows cause frequent re-runs.

## <a id="d10"></a>📜 D10: How `covers` is structured

**Chosen:** three helpers, with `None` meaning not covered · **Where:** [`src/hscaffold/module/ticket/push/pipeline/pipeline.py:152-156`](../../../src/hscaffold/module/ticket/push/pipeline/pipeline.py#L152-L156) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Three helpers | Each is short and logs its own decision; one `INFO` line | The rules are spread over three methods |
| One method with early returns | Rules read in one place | A long method |

**Trade-off:** reading across methods.

**Revisit when:** the rules change enough to need a table.

## <a id="d11"></a>📜 D11: Where the suite folder name lives

**Chosen:** `PackRuleCatalog.TARGET_ROOT` · **Where:** [`src/hscaffold/module/ticket/done/check/convention/convention.py:31`](../../../src/hscaffold/module/ticket/done/check/convention/convention.py#L31) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ The catalogue constant | Defined once, where packs generate the suite; module may import extension | One more import |
| A literal, as the interface shows | Reads directly | Two places to change |

**Trade-off:** an indirection.

**Revisit when:** packs get different suite folders.

## <a id="d12"></a>📜 D12: Shape of the convention selection

**Chosen:** a `_steps` helper per pack · **Where:** [`src/hscaffold/module/ticket/done/check/convention/convention.py:48-74`](../../../src/hscaffold/module/ticket/done/check/convention/convention.py#L48-L74) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper | Each no-step case returns early with its own `DEBUG` line | One more method |
| One loop in `select` | Fewer methods | Branching mixed with building results |

**Trade-off:** one more method.

**Revisit when:** not expected.

## <a id="d13"></a>📜 D13: One path for the three cases

**Chosen:** `selected` holds the steps that run (all, the convention steps, or none) · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:492-498`](../../../src/hscaffold/module/ticket/done/check/check.py#L492-L498) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ One merge and gate path | No duplicated gate or record code | The meaning of `selected` changes after the decision |
| A helper for the push reuse | Clearer names | Duplicated code |

**Trade-off:** a variable with two meanings.

**Revisit when:** a fourth kind of run appears.

## <a id="d14"></a>📜 D14: Where the reuse rules sit

**Chosen:** `_reusable` compares the record, `_base_allows` the starting commit and CI · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:197-248`](../../../src/hscaffold/module/ticket/done/check/check.py#L197-L248) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Two helpers | CI files are read only when the record is otherwise reusable and the base moved | Two methods |
| One helper with every input | One place | A long signature |

**Trade-off:** one more method.

**Revisit when:** not expected.

## <a id="d15"></a>📜 D15: Building the reused record

**Chosen:** merge fresh verdicts into the previous ones by name and keep the previous check objects for what did not run · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:261-267`](../../../src/hscaffold/module/ticket/done/check/check.py#L261-L267) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep and overlay | Kept checks keep their commands and output paths | Two lookups by name |
| Rebuild every check from its verdict | One conversion | Loses that information |

**Trade-off:** a little more code for a faithful record.

**Revisit when:** verdicts carry their command and output.

## <a id="d16"></a>📜 D16: How `show` learns the source run

**Chosen:** the attribute `DoneCheck.reused_run` · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:526`](../../../src/hscaffold/module/ticket/done/check/check.py#L526) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Attribute | No other file changes | Works only for a report this instance made |
| A field on `DoneReport` | Travels with the report | A file outside the task |
| Read `verdict.json` | Always right | Needs the common Git directory, found asynchronously |

**Trade-off:** a coupling between `check` and `show`.

**Revisit when:** reports are shown by another object.

## <a id="d17"></a>📜 D17: Where `MergePipeline` is built for the finish

**Chosen:** inside `TicketFinish._check` · **Where:** [`src/hscaffold/module/ticket/finish/finish.py:192`](../../../src/hscaffold/module/ticket/finish/finish.py#L192) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Build it there | Constructor and attributes unchanged | Tests steer it through the host adapter |
| Inject it in the constructor, or build it in `initialize` | Replaceable | More surface for one use |

**Trade-off:** less direct testing.

**Revisit when:** a second flow of the finish needs it.

## <a id="d18"></a>📜 D18: Run ID pattern of the record

**Chosen:** `VerdictReuse.RUN_PATTERN` · **Where:** [`src/hscaffold/model/module/ticket/verdict/record/record.py:259`](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L259) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Use the reuse model's | Defined once | The record's check depends on that model |
| A copy on the record | Independent | Two patterns to keep alike |

**Trade-off:** a dependency between two models.

**Revisit when:** run IDs are used beyond verdicts.

## <a id="d19"></a>📜 D19: Errors for a refused `reuse`

**Chosen:** the inner exception's cause is quoted; a missing or extra key names the two keys · **Where:** [`src/hscaffold/model/module/ticket/verdict/record/record.py:284-295`](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L284-L295) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Two messages | Names the bad field, as `validate_checks` does | Two except branches |
| One generic message | Shorter | Hides what is wrong |

**Trade-off:** a few lines.

**Revisit when:** not expected.

## <a id="d20"></a>📜 D20: Who validates `suite` and `run`

**Chosen:** the model alone; `reuse` is left to its default, and the existing `DEBUG` line is extended · **Where:** [`src/hscaffold/module/ticket/verdict/record/record.py:137-149`](../../../src/hscaffold/module/ticket/verdict/record/record.py#L137-L149) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Model only | Each rule in one place | No `ERROR` log in the builder; the line is logged before validation |
| Validate in the builder too, or pass `reuse=None` | Earlier message | Duplicated rules |

**Trade-off:** the failure surfaces from the model.

**Revisit when:** not expected.

## <a id="d21"></a>📜 D21: Tests of the new model fields

**Chosen:** a missing required field asserts `ValidationError` of type `missing`; refused `reuse` values are cases of the existing table · **Where:** [`tests/model/module/ticket/verdict/reuse/test_reuse.py:28-39`](../../../tests/model/module/ticket/verdict/reuse/test_reuse.py#L28-L39), [`tests/model/module/ticket/verdict/record/test_record.py:174-182`](../../../tests/model/module/ticket/verdict/record/test_record.py#L174-L182) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ As chosen | Matches the pinned interface; one table per behaviour | Departs from the brief's wording; `raise from` chaining is not asserted |
| Expect the field's `SE` exception | Same shape as other fields | Needs a validator or default the interface does not have |
| Accept either exception, or a separate wrapping test | Flexible, checks the cause | A tuple asserts nothing specific; more tests |

**Trade-off:** chaining is unchecked.

**Revisit when:** the interface gains defaults.

## <a id="d22"></a>📜 D22: New imports in the existing builder test file

**Chosen:** import the two new exceptions at the top · **Where:** [`tests/module/ticket/verdict/record/test_record.py:13-14`](../../../tests/module/ticket/verdict/record/test_record.py#L13-L14) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Top of the file | One test class per subject | The whole file fails to collect before the code lands |
| A second test file | Old tests keep collecting | Splits the subject |

**Trade-off:** a red wave 1.

**Revisit when:** not expected.

## <a id="d23"></a>📜 D23: Stand-ins of the suite fingerprint tests

**Chosen:** classes nested in helper methods · **Where:** [`tests/module/ticket/verdict/fingerprint/suite/test_suite.py:48-57`](../../../tests/module/ticket/verdict/fingerprint/suite/test_suite.py#L48-L57) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Nested classes | One top-level class per file, as other tests do | Not reusable elsewhere |
| A helpers file | Reusable | Outside the task's files |
| Point the version reader at another distribution | No subclass | Depends on what is installed |

**Trade-off:** local stand-ins.

**Revisit when:** another file needs them.

## <a id="d24"></a>📜 D24: What the fingerprint tests vary

**Chosen:** a pack subclass adds an argument; toolchain and version come from a passed value over an unchanged tree · **Where:** [`tests/module/ticket/verdict/fingerprint/suite/test_suite.py:100-111`](../../../tests/module/ticket/verdict/fingerprint/suite/test_suite.py#L100-L111) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Vary the inputs | Shows commands and toolchain are hashed | The implementation must call `PackSet.packs` |
| Rewrite the harness file | Closer to a real change | Its bytes would change the digest and hide the toolchain |

**Trade-off:** one constraint on the implementation.

**Revisit when:** the fingerprint stops using `PackSet`.

## <a id="d25"></a>📜 D25: Fixtures of the pipeline tests

**Chosen:** one `ci_text` generator over the three hosts, plain Git's adapter for a degraded host, and cases beyond the brief · **Where:** [`tests/module/ticket/push/pipeline/test_pipeline.py:47-64`](../../../tests/module/ticket/push/pipeline/test_pipeline.py#L47-L64) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ As chosen | Every rule is checked against all three real readers; no extra file | Only simple pipeline shapes; the host passed differs from the configured one |
| Literal YAML, GitHub only, or a new host stand-in | Richer or more exact | More text, less coverage, or a stand-in of a whole interface |

**Trade-off:** realistic shapes are not exercised.

**Revisit when:** the match becomes token-aware (follow-up).

## <a id="d26"></a>📜 D26: Making the broken-CI warning test stable

**Chosen:** set `DEBUG` on the module logger and assert one record at `WARNING` or above; production logs kept · **Where:** [`tests/module/ticket/push/pipeline/test_pipeline.py:141-150`](../../../tests/module/ticket/push/pipeline/test_pipeline.py#L141-L150) · **Source:** K04, K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Filter by level | Same result alone and in the full suite; a second warning still fails | `DEBUG` and `INFO` lines are not checked |
| Remove the `DEBUG` and `INFO` logs | Old assertion passes | [`AGENT.md`](../../../AGENT.md) asks for them |
| Keep comparing every record, or find what lowers the level elsewhere | Stricter | Fragile, or outside the task's files |

**Trade-off:** weaker assertion on low levels.

**Revisit when:** the source of the level change in the full suite is found; it is an open point.

## <a id="d27"></a>📜 D27: Assertions of the convention tests

**Chosen:** compare whole `DoneStep` and `DonePack` values, with a sub-folder and a root-only case · **Where:** [`tests/module/ticket/done/check/convention/test_convention.py:44`](../../../tests/module/ticket/done/check/convention/test_convention.py#L44), [`tests/module/ticket/done/check/convention/test_convention.py:117`](../../../tests/module/ticket/done/check/convention/test_convention.py#L117) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole values and two cases | Pins every field and rejects a root-only lookup | Larger failure diffs |
| Field by field, positive case only | Smaller messages | Lets a wrong implementation pass |

**Trade-off:** noisier failures.

**Revisit when:** not expected.

## <a id="d28"></a>📜 D28: The stand-in suite of the push and finish tests

**Chosen:** a `SuitePack` subclass overrides `QUIET_CODE` in its own file; the finish test reuses it through `a_pack` · **Where:** [`tests/module/ticket/done/check/push/suite_pack.py:8-15`](../../../tests/module/ticket/done/check/push/suite_pack.py#L8-L15), [`tests/module/ticket/finish/finish/check/test_reuse.py:31`](../../../tests/module/ticket/finish/finish/check/test_reuse.py#L31) · **Source:** K06, K07, fix of both

| Option | For | Against |
| --- | --- | --- |
| ✅ Typed subclass | Types stay honest; the shared stand-in is unchanged; one suite for two tests | `push/` reaches five files; the finish test imports from `push/` |
| `setattr` on the instance or class, or a type ignore | No new file | The first versions did this and had a type error |
| A constructor argument on the shared pack, or a second subclass | Cleaner API, or no cross-folder import | A file no task owned, or two near-identical stand-ins |
| A real pytest suite | Closest to reality | Slower runs |

**Trade-off:** a cross-folder test import.

**Revisit when:** `push/` needs a sixth file.

## <a id="d29"></a>📜 D29: How the push tests move the base branch

**Chosen:** commit from a fresh clone, fetch and fast-forward the ticket branch · **Where:** [`tests/module/ticket/done/check/push/helpers.py:63-87`](../../../tests/module/ticket/done/check/push/helpers.py#L63-L87) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Fresh clone | Matches a branch brought up to date with develop, and repeats | One clone per commit |
| `push_to_origin` alone, or commit on the shared branch and push | Less setup | The merge base does not move, works once per test, or differs from real use |

**Trade-off:** slower setup.

**Revisit when:** these tests become slow.

## <a id="d30"></a>📜 D30: Proving that only `push` allows the moved base

**Chosen:** a new test in `push/` runs an ordinary check with a covering CI and a moved base · **Where:** [`tests/module/ticket/done/check/push/test_pipeline.py:78`](../../../tests/module/ticket/done/check/push/test_pipeline.py#L78) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ New test | The older test stays as it was | One more test |
| Add a CI file to the existing reuse test | No new test | Changes what it proves |

**Trade-off:** one more run.

**Revisit when:** not expected.

## <a id="d31"></a>📜 D31: Host and assertions of the finish test

**Chosen:** patch the stand-in host with the real `pipeline_files`, and call `_nothing_published` of the other test class · **Where:** [`tests/module/ticket/finish/finish/check/test_reuse.py:51-55`](../../../tests/module/ticket/finish/finish/check/test_reuse.py#L51-L55) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Patch and reuse | One file, real code, no copied assertions | Patches an instance and calls a private method |
| A host subclass, or copied assertions | Cleaner or self-contained | A new file, or four repeated assertions |

**Trade-off:** recorded as a follow-up.

**Revisit when:** the stand-in host gets a real pipeline.

## <a id="d32"></a>📜 D32: How the ticket README explains the reuse

**Chosen:** a decision node per kind of run in the flowchart, the refusals as a list matching the code, and two fingerprints plus the file list · **Where:** [`src/hscaffold/module/ticket/README.md:892-935`](../../../src/hscaffold/module/ticket/README.md#L892-L935) · **Source:** K15, review

| Option | For | Against |
| --- | --- | --- |
| ✅ As chosen | Easy to check against the code | A longer diagram and bullet |
| One reuse node, or refusals in prose, or "three fingerprints" | Shorter | Hides the push run difference; the first wording was found wrong in review |

**Trade-off:** length.

**Revisit when:** the diagram follow-up is taken.

## <a id="d33"></a>📜 D33: The parity page

**Chosen:** a section for built speed-ups; code linked by GitHub URLs on `develop` · **Where:** [`docs/technical/parity.md:145-155`](../../../docs/technical/parity.md#L145-L155) · **Source:** K16

| Option | For | Against |
| --- | --- | --- |
| ✅ New section, absolute links | The checklist table keeps only bootstrap items; mkdocs builds without warnings | A one-entry section; links resolve only after the merge; the next intro count is stale |
| A "built" suffix on the bullet, or a table row | Less text | Mixes built and to build |
| Relative links to the code | Work in a checkout | mkdocs warns on paths outside the documentation |

**Trade-off:** links that wait for the merge.

**Revisit when:** the follow-up on this page is taken.

## <a id="d34"></a>📜 D34: Reported failures that did not reproduce or were not theirs

**Chosen:** K11 and K13 left their code unchanged · **Where:** [`src/hscaffold/module/ticket/done/check/check.py`](../../../src/hscaffold/module/ticket/done/check/check.py), [`src/hscaffold/module/ticket/push/pipeline/pipeline.py`](../../../src/hscaffold/module/ticket/push/pipeline/pipeline.py) · **Source:** K11, K13

| Option | For | Against |
| --- | --- | --- |
| ✅ No change | The failures were not caused by these files or were already fixed elsewhere | An empty hand-off; the evidence was stale until the checks ran again |
| Edit anyway | Answers the report | A change with nothing to fix |

**Trade-off:** none in the code; the evidence was written again and passes.

**Revisit when:** a failure reproduces.

## 🧐 Assumptions behind the choices

None.
