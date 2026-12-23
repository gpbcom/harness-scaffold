# 🎫 T6.11: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Only a person holding a role of `team.approvers` approves ([BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), criteria 1, 3 and 4 of [TICKET.md](TICKET.md)).
- Every approval records who and when, and is never rewritten ([BR-F9-03](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md), [E-F9-04](../../specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md), criteria 2 and 5).
- A plan changed after it was shown cannot be approved (criterion 6 of [TICKET.md](TICKET.md)).
- An agent never approves ([REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), criterion 7).
- The person is found through the Git host adapter ([REQ-T03-07](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)).
- The tests pass on Linux, macOS and Windows ([platforms](../../specs/05-non-functional/platforms.md), criterion 8).
- The layers, one class per file, the async order and the typing rules of [`AGENT.md`](../../../AGENT.md).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | What a plan and a push approval cover | Plan's task-graph digest | Tree of the push | Changed code stays covered |
| [📜 D2](#d2) | Who approves a release that runs on the host | Ask the person only | Pass the record to the workflow | Record needs a manual commit |
| [📜 D3](#d3) | How the host's release job is recognised | `--local` and `CI_FLAG` | Generic `CI` variable | Can be set on purpose |
| [📜 D4](#d4) | How the person behind an approval is found | Host account, then Git email | Verified account only | Fallback is unverified |
| [📜 D5](#d5) | What a project without a team does | Unchanged from F5 | Record for everyone | No author without a team |
| [📜 D6](#d6) | Whether an existing record is reused | Reuse if person still holds the role | Append every time | Past role not checked |
| [📜 D7](#d7) | Order of record and status in `ticket approve` | Record, then status | Check before asking | Refusal after the yes |
| [📜 D8](#d8) | Where the check methods run | Coroutines | Synchronous | Tests rewritten |
| [📜 D9](#d9) | What a release approval hashes and where it is kept | Head commit, notes folder | Hash of the notes | Notes not covered |
| [📜 D10](#d10) | When a release is approved | Before suites | After suites | Approves unseen results |
| [📜 D11](#d11) | Which role is recorded | First listed role | All roles | One role only |
| [📜 D12](#d12) | Where the plan gate holds the author logic | `_author` helper | Inline | One more method |
| [📜 D13](#d13) | A guard that returns no record with a team | Plain event | Raise | Unreached branch |
| [📜 D14](#d14) | Capitalisation of the [`PROGRESS.md`](PROGRESS.md) event | Capitalised | Lower case | Differs from the example |
| [📜 D15](#d15) | How the release README shows the approval | A node per path | One node | Larger chart |
| [📜 D16](#d16) | Where the release README explains the approval | Paragraph | Numbered step | Not numbered |
| [📜 D17](#d17) | Whether the release README has a business logic row | A row | No row | One more row |
| [📜 D18](#d18) | How the ticket README draws the approval flow | Sequence and subgraph | Subgraph only | Two diagrams |
| [📜 D19](#d19) | Where the ticket README lists the refusals | Own table | Shared table | Second table |
| [📜 D20](#d20) | How the host line reaches the person | Print the path | Document only | One more line |
| [📜 D21](#d21) | How tests build a record so that mypy passes | `model_validate` | `type: ignore` | No keyword call |
| [📜 D22](#d22) | How the error family list is typed in its test | Annotation | `cast` | One more line |
| [📜 D23](#d23) | How the guard test data avoids invariance errors | Copy and `JsonValue` | `cast` | Wider type |

## <a id="d1"></a>📜 D1: What a plan and a push approval cover

**Chosen:** The plan's task-graph digest for both · **Where:** [`src/hscaffold/module/ticket/push/approval/gate.py:143`](../../../src/hscaffold/module/ticket/push/approval/gate.py#L143) · **Source:** PLAN.md, K18

| Option | For | Against |
| --- | --- | --- |
| ✅ The digest of the plan's task graph, `plan.digest()` | The gates already compare this fingerprint ([`src/hscaffold/module/ticket/plan/approval/gate.py:185-190`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L185-L190)); one hash function serves both gates | A push approval does not cover the code or the text of the push line, so code changed after it is still covered |
| A hash of the tree of the push, as E-F9-04 names it (Proposed) | The record would stop covering changed code | Needs `PushApprovalGate._author` changed; not built in this ticket |
| Leave the README wording as it was | No documentation change | The README would not match the code |

**Trade-off:** A known gap against E-F9-04, stated in [`src/hscaffold/module/ticket/README.md:172-176`](../../../src/hscaffold/module/ticket/README.md#L172-L176) and listed as a follow-up. The reviewer did not record it as an assumption.

**Revisit when:** E-F9-04 is confirmed as written: a later ticket must then hash the tree of the push.

## <a id="d2"></a>📜 D2: Who approves a release that runs on the host

**Chosen:** The person, on their terminal, before the workflow starts; the host job records nothing · **Where:** [`src/hscaffold/module/board/release/release.py:429-437`](../../../src/hscaffold/module/board/release/release.py#L429-L437) · **Source:** FIX-K16+K08+K19

| Option | For | Against |
| --- | --- | --- |
| ✅ The host job asks and records nothing | No template change; exactly one question, from the person; nobody is credited with an approval they never gave (BR-F9-03) | The record needs the person's commit to join the release; a hand-started workflow is guarded only by the host's rights |
| Carry the person's record to the workflow as an input and reuse it with `guard.covering` | The release branch would hold the record | Not taken in this ticket; kept as a follow-up |
| Commit the record from the person's machine before starting the workflow | The record would reach the release with no manual step | Committing from the command would break BR-F6-03 |

**Trade-off:** The record stays in the person's working tree until they commit it.

**Revisit when:** A later ticket carries the record to the workflow.

## <a id="d3"></a>📜 D3: How the host's release job is recognised

**Chosen:** A `--local` run in which the adapter's `CI_FLAG` is set in the console probe's environment · **Where:** [`src/hscaffold/module/board/release/release.py:179-188`](../../../src/hscaffold/module/board/release/release.py#L179-L188) · **Source:** FIX-K16+K08+K19

| Option | For | Against |
| --- | --- | --- |
| ✅ `--local` plus `CI_FLAG` | Harder to set by accident than `CI`; no template change | Can still be set on purpose, which skips the approval of a local release |
| The generic `CI` variable | Set by most CI systems | Easier to set by accident |
| A new option or variable set by the templates | Explicit | Needs a template change |

**Trade-off:** A person who sets the host's variable on their own machine gets a local release with no record.

**Revisit when:** The job can check `ci_actor()` or find a covering record.

## <a id="d4"></a>📜 D4: How the person behind an approval is found

**Chosen:** The verified host account, else the Git user's email · **Where:** [`src/hscaffold/module/ticket/approval/approver/approver.py:170-184`](../../../src/hscaffold/module/ticket/approval/approver/approver.py#L170-L184) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Host account, with a fallback to `git config user.email` | The account is verified (REQ-T03-07); plain Git and an unreachable host still work (UC-F9-05 2a, BR-F9-03 Proposed) | A Git user email is whatever the machine says; the record states `git config` |
| Refuse whenever the host cannot name the account | Every record would rest on a verified account | A host without the `accounts` capability could not approve at all, against UC-F9-05 2a |
| Fall back also on a missing or refused credential | Fewer refusals | It would hide a broken credential; it is refused and points to `hscaffold credentials set` |

**Trade-off:** Weaker proof of identity on the fallback path.

**Revisit when:** The owner rejects the Proposed fallback of BR-F9-03.

## <a id="d5"></a>📜 D5: What a project without a team does

**Chosen:** Nothing changes from F5: no role check and no `approvals.json` · **Where:** [`src/hscaffold/module/ticket/approval/guard.py:244-247`](../../../src/hscaffold/module/ticket/approval/guard.py#L244-L247) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ No check and no record | BR-F9-02 says a one-person project changes nothing from F5 | No record of who approved |
| Record the Git user for everyone | Every project would have an audit trail | Changes F5 behaviour, against BR-F9-02 |

**Trade-off:** One-person projects keep the unattributed event. The agent refusal still applies.

**Revisit when:** The specification asks records for one-person projects.

## <a id="d6"></a>📜 D6: Whether an existing record is reused

**Chosen:** A record that still covers the subject is reused; a hand-written line is checked at the next run · **Where:** [`src/hscaffold/module/ticket/plan/approval/gate.py:132-134`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L132-L134) · **Source:** PLAN.md and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the last covering record, only while its person is active and holds that named role | No second record for the same approval; a person who loses the role no longer covers it | One more read of the file at each unrecorded check |
| Always ask the guard and append | Simpler gate | After `ticket approve` wrote its record, the gate would record the same approval again |
| Accept any record with the same hash | Fewer refusals | A person removed from the role would still count, against BR-F9-02 |

**Trade-off:** A record is judged by the team as it is now, not as it was when written. E-F9-04 asks to report a role not held at the time, which is not built.

**Revisit when:** A check of the past role is asked for.

## <a id="d7"></a>📜 D7: Order of record and status in `ticket approve`

**Chosen:** The record first, then the status line; the role is checked for each plan after one yes · **Where:** [`src/hscaffold/module/ticket/group/approval/approval.py:140-162`](../../../src/hscaffold/module/ticket/group/approval/approval.py#L140-L162) · **Source:** PLAN.md, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ One question for the group, then check and record per plan | A refusal is listed per ticket (UC-F9-05 1b); no plan is marked approved without its record | A person who is refused has already answered yes |
| Check identity and role once, before the question | Refusal comes earlier | The plan keeps the single question and lists refusals per ticket; this option was not taken |
| Write the status line first | No change to the F5 order | A refusal would leave an approved plan with no record |

**Trade-off:** A late refusal for the person.

**Revisit when:** The people find the late refusal confusing.

## <a id="d8"></a>📜 D8: Where the check methods run

**Chosen:** `PlanApprovalGate.check` and `PushApprovalGate.check` become coroutines · **Where:** [`src/hscaffold/module/ticket/plan/approval/gate.py:144`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L144) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Coroutines awaited by their callers | Reading the Git user runs Git, and only the asynchronous `GitProcess` may start a process (AGENT.md, `process-runnable`); the callers were already asynchronous | Every test of the two gates had to change |
| Keep them synchronous | No test change | Could not read the Git user through `GitProcess` |

**Trade-off:** A wider test diff.

**Revisit when:** Not expected.

## <a id="d9"></a>📜 D9: What a release approval hashes and where it is kept

**Chosen:** The head commit of the development branch, in `docs/releases/v<version>/approvals.json` · **Where:** [`src/hscaffold/module/board/release/release.py:244-246`](../../../src/hscaffold/module/board/release/release.py#L244-L246) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Head commit, release notes folder | The notes do not exist yet at approval time; E-F9-04 places the record with the release notes; `ReleaseDocuments.NOTES_FOLDER` gives the folder | E-F9-04 names the release notes as what is hashed (Proposed) |
| Hash the release notes | Follows the Proposed wording | The notes are written after the approval |
| Read a `release.notes-dir` key | Follows E-F9-04's name for the folder | No such key is read yet |

**Trade-off:** The hash covers the code being released, not the notes.

**Revisit when:** `release.notes-dir` is introduced, or the notes are approved after they are written.

## <a id="d10"></a>📜 D10: When a release is approved

**Chosen:** Before any suite or workflow; on the host, after the confirmation · **Where:** [`src/hscaffold/module/board/release/release.py:269-272`](../../../src/hscaffold/module/board/release/release.py#L269-L272) · **Source:** PLAN.md, FIX-K16+K08+K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Ask early | A refusal costs no suite run or workflow | A person approves before seeing the test results |
| Ask after the suites | The approver would see the verdict | Suites or a workflow would run for someone who may not release |

**Trade-off:** The approval says nothing about the results.

**Revisit when:** UC-F9-05 asks to approve the results.

## <a id="d11"></a>📜 D11: Which role is recorded

**Chosen:** The first role of `team.approvers.<kind>`, in its listed order, that the person holds · **Where:** [`src/hscaffold/module/ticket/approval/guard.py:250-251`](../../../src/hscaffold/module/ticket/approval/guard.py#L250-L251) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ First named role the person holds | One deterministic value for the single `role` field of E-F9-04 | Other roles the person holds are not recorded |
| Record every matching role | Fuller record | E-F9-04 has one `role` field |

**Trade-off:** Only one role in the record.

**Revisit when:** E-F9-04 changes.

## <a id="d12"></a>📜 D12: Where the plan gate holds the author logic

**Chosen:** An async helper `_author` returns the start of the event; `check` adds the digest · **Where:** [`src/hscaffold/module/ticket/plan/approval/gate.py:107-138`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L107-L138) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper | `check` stays short and has the shape of `PushApprovalGate._author` | One more method |
| Inline in `check` | No extra method | A longer `check` |

**Trade-off:** One more method.

**Revisit when:** Not expected.

## <a id="d13"></a>📜 D13: A guard that returns no record with a team

**Chosen:** Record the plain 'Plan approved' event · **Where:** [`src/hscaffold/module/ticket/plan/approval/gate.py:135-137`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L135-L137) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Plain event | Satisfies mypy and matches the push gate | A branch that an active guard never reaches |
| Raise an error | Would flag a broken guard | An error path for a case that does not happen |
| Silence the `Optional` with a cast | No branch | Hides the signature of the guard |

**Trade-off:** An unreached branch.

**Revisit when:** `approve` stops returning `Optional` for an active guard.

## <a id="d14"></a>📜 D14: Capitalisation of the [`PROGRESS.md`](PROGRESS.md) event

**Chosen:** Keep the capitalised prefix, such as 'Plan approved by ana (lead) at ...' · **Where:** [`src/hscaffold/module/ticket/approval/guard.py:43-44`](../../../src/hscaffold/module/ticket/approval/guard.py#L43-L44) · **Source:** PLAN.md

| Option | For | Against |
| --- | --- | --- |
| ✅ Capitalised event, lower case printed line | The events already written are still recognised by the gates ([`src/hscaffold/module/ticket/plan/approval/gate.py:75`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L75)) | BR-F9-03's example is in lower case |
| Lower case, as BR-F9-03's example | Matches the specification text | Events already written would no longer be recognised |

**Trade-off:** A difference in case from the example.

**Revisit when:** The events are migrated.

## <a id="d15"></a>📜 D15: How the release README shows the approval

**Chosen:** One `ApprovalGuard` node on each of the local and host paths · **Where:** [`src/hscaffold/module/board/README.md:442-449`](../../../src/hscaffold/module/board/README.md#L442-L449) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ A node on each path | Matches the two timings exactly | One more node on each path |
| One node before the split | Smaller diagram | Would show the wrong timing on the host |
| A separate diagram | Keeps the release chart unchanged | Splits one flow in two |

**Trade-off:** A larger chart.

**Revisit when:** The two paths ask at the same moment.

## <a id="d16"></a>📜 D16: Where the release README explains the approval

**Chosen:** A paragraph 'The approval.' before the host's release job, with links to UC-F9-05 1c and BR-F9-02 · **Where:** [`src/hscaffold/module/board/README.md:479-487`](../../../src/hscaffold/module/board/README.md#L479-L487) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Paragraph | Keeps the numbered steps, so other tickets' edits do not renumber them | Not part of the numbered sequence |
| A step 7 after 'On the host' | Reads in order | Would sit among steps that other open tickets edit |
| Only the table row | Least text | Does not explain the flow |

**Trade-off:** The step is outside the numbering.

**Revisit when:** The other open tickets on this README are merged.

## <a id="d17"></a>📜 D17: Whether the release README has a business logic row

**Chosen:** A row for the approval, linking BR-F9-02 · **Where:** [`src/hscaffold/module/board/README.md:96`](../../../src/hscaffold/module/board/README.md#L96) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ A row | A reader finds it in the business logic section | One more row |
| No row | Shorter table | The rule is only in the prose |

**Trade-off:** One more row.

**Revisit when:** Not expected.

## <a id="d18"></a>📜 D18: How the ticket README draws the approval flow

**Chosen:** A sequence diagram and a flow chart subgraph · **Where:** [`src/hscaffold/module/ticket/README.md:365`](../../../src/hscaffold/module/ticket/README.md#L365) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Sequence diagram and subgraph | Shows who calls whom at run time, which the identity step needs; the refusals stay with the plan gate | Two diagrams to keep up to date |
| Only a flow chart subgraph | One diagram | Does not show the calls |
| A class diagram of `ApprovalGuard`, `Approver` and `ApprovalFile` | Shows the structure | Does not show the run time order |

**Trade-off:** Two diagrams.

**Revisit when:** The flow changes often enough to make two a burden.

## <a id="d19"></a>📜 D19: Where the ticket README lists the refusals

**Chosen:** Their own table, apart from the `SETicketError` table · **Where:** [`src/hscaffold/module/ticket/README.md:971-981`](../../../src/hscaffold/module/ticket/README.md#L971-L981) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Own table | `SEApprovalError` derives from `SEError`, not `SETicketError`, so the tables stay correct | A second table |
| Rows in the `SETicketError` table | One table | Would misstate the base class |

**Trade-off:** A second table.

**Revisit when:** The approval errors join the ticket family.

## <a id="d20"></a>📜 D20: How the host line reaches the person

**Chosen:** Print the path of `approvals.json` to commit · **Where:** [`src/hscaffold/module/board/release/release.py:436-437`](../../../src/hscaffold/module/board/release/release.py#L436-L437) · **Source:** FIX-K16+K08+K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Print the path | The record is not left untracked without the person knowing | One more output line |
| Only document it in the README | No new output | The person could leave the record untracked |

**Trade-off:** One more line.

**Revisit when:** The record is carried to the workflow.

## <a id="d21"></a>📜 D21: How tests build a record so that mypy passes

**Chosen:** `model_validate` on a dictionary keyed `subject-hash` or `subject_hash` · **Where:** [`tests/model/module/ticket/approval/record/test_record.py:66-70`](../../../tests/model/module/ticket/approval/record/test_record.py#L66-L70) · **Source:** K01, K02

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validate` on a dictionary | mypy passes with no ignore comment and the model is unchanged; the on-disk key is exercised ([`tests/module/ticket/approval/file/test_file.py:20-26`](../../../tests/module/ticket/approval/file/test_file.py#L20-L26)) | The constructor is not called with keyword arguments |
| A `type: ignore` on the constructor | Keeps the keyword call | A suppression in the tests |
| Use `validation_alias` and `serialization_alias` in the model | Keyword construction would type-check | Another task's file, and the pinned interface uses `alias` |
| Enable the pydantic mypy plugin | Types the constructor | [`pyproject.toml`](../../../pyproject.toml) was outside the task's files |

**Trade-off:** Construction by field name is covered only by the model's own test.

**Revisit when:** The pydantic mypy plugin is enabled.

## <a id="d22"></a>📜 D22: How the error family list is typed in its test

**Chosen:** `List[Type[SEApprovalError]]` · **Where:** [`tests/module/ticket/approval/exception/test_approval_errors.py:54`](../../../tests/module/ticket/approval/exception/test_approval_errors.py#L54) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate the list | mypy infers the element type with no suppression | One more line |
| `cast` | Short | Asserts the type instead of checking it |
| `type: ignore[attr-defined]` | Short | Hides the error |

**Trade-off:** One more line.

**Revisit when:** Not expected.

## <a id="d23"></a>📜 D23: How the guard test data avoids invariance errors

**Chosen:** Copy the people list (`[*people]`) and type `ROLES` and `APPROVERS` with `JsonValue` · **Where:** [`tests/module/ticket/approval/guard/helpers.py:27-33`](../../../tests/module/ticket/approval/guard/helpers.py#L27-L33) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ New list display and `JsonValue` types | No cast and no ignore comment | The `approvers` argument of `a_config` is typed more widely |
| Type `PEOPLE` as `List[JsonValue]` | One type for all | `test_covering.py` could no longer unpack each person ([`tests/module/ticket/approval/guard/test_covering.py:58`](../../../tests/module/ticket/approval/guard/test_covering.py#L58)) |
| `cast` or `type: ignore` | No data change | A suppression |
| `Dict[str, object]` | Accepts the values | AGENT.md forbids `object` |

**Trade-off:** A wider type in a test helper.

**Revisit when:** Not expected.

## 🧐 Assumptions behind the choices

- The host's release job is a `--local` run with the adapter's `CI_FLAG` set; its identity is never the person who approved, so it records nothing: supports [D2](#d2) and [D3](#d3).
- The flow never commits (BR-F6-03), so the person commits `approvals.json`: supports [D2](#d2) and [D20](#d20).
