# 🎫 T9.80: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- No ticket is planned, approved, built or reviewed again because of the move ([BR-F2-09](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md)).
- Nothing is written without the person's confirmation, and no file changes without a backup ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [BR-F2-01](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-01-adoption-changes-no-existing-file-without-a-backup-and-a-confirmation.md)).
- A second run changes nothing ([REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
- No agent gives or carries an approval ([REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
- A public method returns no dictionary and no model field holds one, a command class holds no logic, and each layer uses only those below it ([`AGENT.md`](../../../AGENT.md)).
- A done ticket is one merged on `origin/develop` or whose issue is closed ([TKT-23](../../harness/rules/tkt-23.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Carried plan format | Rewrite in the engine's format, proven unchanged | Leave the plan as it was | Prose sections survive only in the backup |
| [📜 D2](#d2) | Run journals | Replay tasks through the recorder, never change one | Write the state file directly | Three recorder calls per task |
| [📜 D3](#d3) | Settling done | Board and Git each answer, combined | One optional boolean each | Two small helpers |
| [📜 D4](#d4) | Git calls for done | One per ticket | One listing for all | One process per ticket |
| [📜 D5](#d5) | Matching a pull request | Head branch, else commit subjects | Match on the title | Unfetched branches are missed |
| [📜 D6](#d6) | When plans are converted | After the lookup, only for tickets left | Before it, for all | Refusal reported after board and host reads |
| [📜 D7](#d7) | Backups and failure | Reuse the installation's backup | A carry-specific backup | Backup folder differs from the use case |
| [📜 D8](#d8) | Live run detection | File times and the journal | Read transcripts | A quiet live run is missed |
| [📜 D9](#d9) | Source tasks shape | Model with a list of entries | Dictionaries | One more model |
| [📜 D10](#d10) | What `--tickets` runs | The carry-over alone | Also the adoption steps | Two runs to do both |
| [📜 D11](#d11) | Message with only unsettled tickets | The report line | The nothing-to-carry line | Departs from the plan's wording |
| [📜 D12](#d12) | Validating `done` | Same shape as the other enum fields | A shared generic validator | Repeated lines |
| [📜 D13](#d13) | Testing Git checks | A real repository | A bare remote or a stand-in | No fetch exercised |
| [📜 D14](#d14) | Showing the injected Git is used | A missing executable | A recording subclass | Arguments not asserted |
| [📜 D15](#d15) | Lookup test layout | One class with private helpers | Several classes and a helpers file | A long file |
| [📜 D16](#d16) | Merged ticket in the sample | Always present | Added by one test | One more commit per test |
| [📜 D17](#d17) | The unsettled case | Delete the develop ref | No repository at all | Skipped without Git |
| [📜 D18](#d18) | Tests of `done` | Extend the existing tests | A separate set | Assertions spread out |
| [📜 D19](#d19) | Documenting the done check | Step 3 prose | A new subsection | A longer paragraph |
| [📜 D20](#d20) | Model README | Update list, diagram and tree | Prose only | A few more lines |

## <a id="d1"></a>📜 D1: The format of a carried plan

**Chosen:** rewrite the plan through the engine's plan file, after proving that each material field keeps its value · **Where:** [`src/hscaffold/module/adoption/ticket/plan/plan.py:216`](../../../src/hscaffold/module/adoption/ticket/plan/plan.py#L216) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Rewrite in the engine's format | The engine's next command can read the plan. An unknown field or a changed value refuses the run, in [`src/hscaffold/module/adoption/ticket/plan/plan.py:132`](../../../src/hscaffold/module/adoption/ticket/plan/plan.py#L132) | The other harness's summary and assumption sections are kept only in the backup |
| Leave the plan as it was | No file rewrite | The plan states that the engine's `ticket run` and `ticket approve` would not read it |
| Ask for approval again | No meaning check needed | BR-F2-09 forbids it |

**Trade-off:** the ticket folder changes, which acceptance criterion 4 leaves aside. The approval is written only on a plan proven unchanged (the exception of UC-F5-03). The `wave` key is ignored, since the engine computes waves from the dependencies.

**Revisit when:** the engine's task model gains or loses a field, or the other harness adds one.

## <a id="d2"></a>📜 D2: How run journals are written

**Chosen:** start, hand off and integrate each task through the journal recorder, and never change a journal that exists · **Where:** [`src/hscaffold/module/adoption/ticket/journal/journal.py:104-131`](../../../src/hscaffold/module/adoption/ticket/journal/journal.py#L104-L131) · **Source:** plan change of 2027-01-01, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Replay through the recorder | It writes every change atomically, and it integrates only a handed-off task | Three calls per task |
| Write the journal file directly | One write per ticket | It would repeat the recorder's format and atomic write |

**Trade-off:** stopped tickets get their integrated tasks marked, and tickets awaiting review or push get every task marked, as the code assumes all are done at those stages. An approved ticket that never ran gets no journal.

**Revisit when:** the recorder can import a finished state in one call.

## <a id="d3"></a>📜 D3: How done is settled

**Chosen:** the board and Git each give a `DoneCheck`, done winning over open, and open over not checked · **Where:** [`src/hscaffold/module/adoption/ticket/lookup/lookup.py:120-136`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py#L120-L136) · **Source:** K13, plan change of 2027-01-02

| Option | For | Against |
| --- | --- | --- |
| ✅ Two `DoneCheck` answers and one combining helper | Reuses the model's enum and states the precedence once | Two small helpers |
| An optional boolean for each source | Smaller types | A second way of saying the same three states |
| One method holding both checks and the precedence | One place | A longer method |

**Trade-off:** the settling sits in the lookup, so the reader stays files only. The reader therefore still reads done tickets, and an unreadable done ticket refuses the carry-over.

**Revisit when:** a third source of doneness appears.

## <a id="d4"></a>📜 D4: Git calls for the done check

**Chosen:** one `git ls-tree` per ticket folder, one after another · **Where:** [`src/hscaffold/module/adoption/ticket/lookup/lookup.py:195-218`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py#L195-L218) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ One call per ticket | Follows the pinned interface's arguments, and one warning per ticket | One Git process per ticket |
| One listing of all ticket folders | One process | Not the pinned interface |
| Concurrent calls with `asyncio.gather` | Less waiting | Same number of processes |

**Trade-off:** time on a project with many merged tickets. No measurement was made.

**Revisit when:** a source project holds hundreds of ticket folders (the first follow-up in [EXPLAIN.md](EXPLAIN.md)).

## <a id="d5"></a>📜 D5: Matching an open pull request

**Chosen:** the head branch `feature/<ID>`, else a commit subject holding the whole ticket id, with the log read once per remaining pull request · **Where:** [`src/hscaffold/module/adoption/ticket/lookup/lookup.py:244-269`](../../../src/hscaffold/module/adoption/ticket/lookup/lookup.py#L244-L269) · **Source:** K13, plan changes of 2027-01-01 and 2027-01-02

| Option | For | Against |
| --- | --- | --- |
| ✅ Head branch, then commit subjects | Finds a ticket finished on the shared `feature/tickets` branch, and a head match wins over a commit match | A branch never fetched yields no subjects |
| Head branch only | No Git log | The review found it misses the shared branch |
| Match on the title | Needs no Git history | The [`PullRequest`](../../../src/hscaffold/model/extension/adapter/git/pull/request/request.py#L29-L46) model has no title field |
| Read the log per ticket and pull request pair | Simpler loop | More Git processes |

**Trade-off:** a log is still read when every ticket is already matched, and an unfetched pull request is not matched.

**Revisit when:** the pull request model gains a title (the second follow-up).

## <a id="d6"></a>📜 D6: When plans are converted

**Chosen:** after the lookup, only for the tickets left to carry · **Where:** [`src/hscaffold/module/adoption/ticket/carry/carry.py:366-368`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L366-L368) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Convert after the lookup | A done or unsettled ticket whose plan would change no longer refuses the whole carry-over | Their plans are not checked, and the board and host are read before a refusal |
| Convert before the lookup, for every ticket with something to carry | Refuses earlier, without network reads | A done ticket could refuse the run |

**Trade-off:** network reads happen before a plan refusal. It is still before the preview and before any write.

**Revisit when:** a refusal must be reported without reading the board.

## <a id="d7"></a>📜 D7: Backups and a failed write

**Chosen:** reuse the installation's backup, restore on any write failure and remove the journals of the run · **Where:** [`src/hscaffold/module/adoption/ticket/carry/carry.py:310-331`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L310-L331) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The existing installation backup | Same copy and hash check as adoption | Its folder differs from the one the use case names |
| A backup written for the carry-over | Could use the use case's folder | A second implementation of the same thing |

**Trade-off:** the run state is only read, and is backed up only when the Git directory lies under the project root.

**Revisit when:** the owner confirms the use case's backup folder.

## <a id="d8"></a>📜 D8: Telling a live run

**Chosen:** a run state file changed in the last 1200 seconds, or an engine journal ending in a launch or start, an unreadable one counting as live · **Where:** [`src/hscaffold/module/adoption/ticket/live/live.py:33`](../../../src/hscaffold/module/adoption/ticket/live/live.py#L33) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Files only | Needs no process or transcript, and errs towards refusing | A run quiet for over 20 minutes counts as stopped |
| Read Claude Code's transcripts | Could see activity the state does not | The plan rejects it |

**Trade-off:** a long silent step of a live run is not seen.

**Revisit when:** the other harness writes an explicit run marker.

## <a id="d9"></a>📜 D9: The shape of a source task

**Chosen:** a `CarriedTask` model holding a list of entries · **Where:** [`src/hscaffold/model/module/adoption/ticket/task/task.py:15-28`](../../../src/hscaffold/model/module/adoption/ticket/task/task.py#L15-L28) · **Source:** plan change of 2027-01-01

| Option | For | Against |
| --- | --- | --- |
| ✅ A model of entries | Meets D66 and keeps keys in order | The runnable turns the entries back into a dictionary for the conversion |
| A list of dictionaries | Simpler | A public method may not return a dictionary |

**Trade-off:** one more model with its exceptions and tests.

**Revisit when:** D66 changes.

## <a id="d10"></a>📜 D10: What `--tickets` runs

**Chosen:** only the carry-over, whether or not the project is managed and whatever `--scan-only` and `--from` say · **Where:** [`src/hscaffold/module/adoption/flow/flow.py:227-228`](../../../src/hscaffold/module/adoption/flow/flow.py#L227-L228) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Alone | The use case never ties it to the other steps | The person runs adoption separately |
| Run it after the adoption steps | One command for the whole move | Would scan and ask for installation on a managed project |

**Trade-off:** other options are silently ignored with `--tickets`.

**Revisit when:** the switch rehearsal (T10.07) asks for one command.

## <a id="d11"></a>📜 D11: The message when only unsettled tickets remain

**Chosen:** show the report line with no ticket carried · **Where:** [`src/hscaffold/module/adoption/ticket/carry/carry.py:372-378`](../../../src/hscaffold/module/adoption/ticket/carry/carry.py#L372-L378) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ The report line | True: nothing was carried | Departs from the wording of step 6 of the brief |
| The nothing-to-carry line | Follows the brief | False for an unsettled ticket |

**Trade-off:** a dry run with unsettled tickets still shows the nothing-to-carry line, after naming each unsettled ticket.

**Revisit when:** the view gains a line of its own for this case.

## <a id="d12"></a>📜 D12: Validating `done`

**Chosen:** `None` becomes `NOT_CHECKED`, a member or its stripped value is accepted, anything else raises · **Where:** [`src/hscaffold/model/module/adoption/ticket/carried/carried.py:314-334`](../../../src/hscaffold/model/module/adoption/ticket/carried/carried.py#L314-L334) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ The same shape as the other enum fields | Consistent with source, stage and card | Repeats a few lines per field |
| Exact member or value, no stripping | Stricter | Unlike the other fields |
| One generic enum validator | No repetition | Changes the other fields too |

**Trade-off:** repetition for consistency.

**Revisit when:** another enum field is added to the model.

## <a id="d13"></a>📜 D13: Testing the Git checks

**Chosen:** a real repository with remote refs written by `git update-ref`, and the global and system configuration switched off · **Where:** [`tests/module/adoption/ticket/lookup/test_lookup.py:59-78`](../../../tests/module/adoption/ticket/lookup/test_lookup.py#L59-L78) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ A real repository | Real `ls-tree` and `log` output, without the person's Git settings | No fetch is exercised |
| A bare remote, cloned and fetched | Closer to real use | The lookup only reads refs |
| A stand-in Git process | Fast | Fixed output proves less |

**Trade-off:** fetching is untested, which the lookup does not do.

**Revisit when:** the lookup fetches.

## <a id="d14"></a>📜 D14: Showing that the given Git process is used

**Chosen:** pass a process with a missing executable · **Where:** [`tests/module/adoption/ticket/lookup/test_lookup.py:276`](../../../tests/module/adoption/ticket/lookup/test_lookup.py#L276) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Missing executable | Also covers the Git error path of both checks | Does not assert the arguments |
| A subclass that records calls | Asserts the arguments | Does not cover the error path |

**Trade-off:** the arguments are shown only through the results of the real repository tests.

**Revisit when:** an argument change goes unnoticed.

## <a id="d15"></a>📜 D15: The layout of the lookup tests

**Chosen:** one `TestCarryLookup` class with private Git helpers · **Where:** [`tests/module/adoption/ticket/lookup/test_lookup.py`](../../../tests/module/adoption/ticket/lookup/test_lookup.py) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ One class | Stays within the files of the brief | The file is long |
| A folder of classes with a helpers file | Smaller files, as [`AGENT.md`](../../../AGENT.md) allows | Files outside the brief |

**Trade-off:** length for staying in scope.

**Revisit when:** the file needs a second test class.

## <a id="d16"></a>📜 D16: A merged ticket in the sample repository

**Chosen:** the sample always holds a merged ticket, committed to `origin/develop` · **Where:** [`tests/module/adoption/ticket/carry/carry/helpers.py:175`](../../../tests/module/adoption/ticket/carry/carry/helpers.py#L175) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Always present | Every test checks it is left out, as the brief asked | One Git commit in each test's setup |
| Merge an open ticket inside the one test that needs it | Less setup | Only one test checks the rule |

**Trade-off:** slower setup. No measurement was made.

**Revisit when:** the suite's time becomes a problem.

## <a id="d17"></a>📜 D17: The unsettled case in the tests

**Chosen:** delete the `origin/develop` ref of a real repository · **Where:** [`tests/module/adoption/ticket/carry/carry/test_preview.py:84`](../../../tests/module/adoption/ticket/carry/carry/test_preview.py#L84) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Delete the ref | The situation the done-when names | Skipped where Git is not installed |
| Keep an empty Git folder that is not a repository | Needs no Git | Not the named situation |

**Trade-off:** coverage depends on Git being installed.

**Revisit when:** a platform runs the suite without Git.

## <a id="d18"></a>📜 D18: Tests of `done`

**Chosen:** extend the pinned enum table and the model's tests, with one parametrised test of each member and value · **Where:** [`tests/model/module/adoption/ticket/carried/test_carried.py`](../../../tests/model/module/adoption/ticket/carried/test_carried.py), [`tests/model/module/adoption/ticket/test_enums.py:25`](../../../tests/model/module/adoption/ticket/test_enums.py#L25) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Extend the existing tests | Keeps the model's six tests in one place | `done` assertions are spread out |
| A separate set for `done` | Grouped | Splits the model's tests |

**Trade-off:** grouping for the one-set convention of [`AGENT.md`](../../../AGENT.md).

**Revisit when:** `done` gains behaviour of its own.

## <a id="d19"></a>📜 D19: Documenting the done check

**Chosen:** describe it in step 3 of the run in the module README · **Where:** [`src/hscaffold/module/adoption/README.md:845-851`](../../../src/hscaffold/module/adoption/README.md#L845-L851) · **Source:** review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ Step 3 prose | Stays in the run list the brief pointed at | A longer paragraph |
| A separate subsection, or a row in the state table | Easier to find | Splits the description of one step |

**Trade-off:** paragraph length.

**Revisit when:** the step gains more rules.

## <a id="d20"></a>📜 D20: The model README

**Chosen:** add `DoneCheck` to the enum list and tree, and the `done` field to the class diagram · **Where:** [`src/hscaffold/model/module/adoption/README.md:545`](../../../src/hscaffold/model/module/adoption/README.md#L545) · **Source:** review fix

| Option | For | Against |
| --- | --- | --- |
| ✅ List, diagram and tree | They match the model's code | A few more lines |
| Prose list only | Smaller edit | The diagram would be out of date |

**Trade-off:** none of note.

**Revisit when:** the diagram is generated from the code.

## 🧐 Assumptions behind the choices

None.
