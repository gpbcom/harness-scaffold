# 🎫 T9.59: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A verdict is reused only while the code is unchanged, one changed byte runs every check, and a changed code voids a passed verdict (acceptance criteria 1 and 2 of [TICKET.md](TICKET.md), [📝 UC-F5-05](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).
- Later review rounds only confirm the fixes, and a re-run after a stop is confirm-only from the last tree (criteria 3 and 4, [📝 UC-F5-06](../../specs/02-functional/f05-tickets/use-cases/uc-f5-06-review-a-ticket.md)).
- The documents exist with resolving links, the done check runs again and the run stops awaiting the code review (criterion 5, [📏 BR-F5-07](../../specs/02-functional/f05-tickets/business-rules/br-f5-07-a-person-reviews-the-code-before-the-push.md)).
- A second run on the same input changes no file, and temporary files are removed even on failure (NFR-REL-01 and NFR-REL-08, [reliability](../../specs/05-non-functional/reliability-and-repeatability.md)).
- The reviewing agents have no write tool (NFR-SEC-06, [security](../../specs/05-non-functional/security.md)).
- File shape: five Python files a folder at most, one class a file ([`AGENT.md`](../../../AGENT.md)), so new tests sit in sub-folders.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | When to reuse a verdict | Same fingerprint, file list and starting commit | Fingerprint of the code alone | A moved development branch runs everything again |
| [📜 D2](#d2) | What the fingerprint covers | Own files outside the ticket's folder, path and bytes | Every own file | A change outside the own files is seen only through the starting commit |
| [📜 D3](#d3) | How a stale pass is voided | On read, file left as it is | Rewrite the verdict file | The file on disk can say passed when it no longer stands |
| [📜 D4](#d4) | What a confirm review reads | Diff between Git trees from a temporary index | The whole diff again | Loose Git objects are written |
| [📜 D5](#d5) | Who writes the explanation documents | The agent answers, the engine writes | Give the agent write tools | One JSON answer holds two long documents |
| [📜 D6](#d6) | Order of the run after approval | Explain, check again, then push line | Check inside the explanation | A failed check leaves the documents and no push line |
| [📜 D7](#d7) | How the documents are checked | A `documents` verdict when a document exists | Check them only in the explanation | A link check of the engine's own to maintain |
| [📜 D8](#d8) | What a reused run records | Old record with the documents check replaced | Leave the record untouched | The verdict file is rewritten on reuse |
| [📜 D9](#d9) | Test configuration of the group runs | No language on disk, Python in the start rule | Keep Python and accept failures | Rule and disk configuration differ |
| [📜 D10](#d10) | Test configuration of the fix-round runs | Write, then restore the configuration around the run | Change shared helpers | The test rewrites its configuration |
| [📜 D11](#d11) | Editing the parity rows | Change two cells of each row in place | Regenerate the table | Relies on the pipe layout |
| [📜 D12](#d12) | README layout of the ticket module | Three new subsections | Fold into existing sections | A longer README |
| [📜 D13](#d13) | Stale status claims in other READMEs | Update them | Leave them | Goes beyond the brief |
| [📜 D14](#d14) | Old statements in the ticket README | Correct them | Document only in the new subsection | Touches sentences outside the new sections |
| [📜 D15](#d15) | Documenting the explainer prompt | A section with a placeholder table | A mention in the templates row | The table repeats part of the template |

## <a id="d1"></a>📜 D1: When to reuse a verdict

**Chosen:** the last record passed, with the same code fingerprint, file list and starting commit · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:175-199`](../../../src/hscaffold/module/ticket/done/check/check.py#L175-L199) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Fingerprint, files and starting commit | A development branch that has moved runs every check again, the conservative reading of UC-F5-05 | The checked tree is still built on every call |
| Fingerprint of the code alone | No tree to build before deciding | A merge that now breaks would be reported as passed |

**Trade-off:** building the tree costs time, in exchange for never reusing a verdict taken on another base.

**Revisit when:** the reuse key should also cover the pack commands and the engine version, which the review listed as a follow-up.

## <a id="d2"></a>📜 D2: What the fingerprint covers

**Chosen:** SHA-256 of the sorted relative POSIX path and exact bytes of each own file outside the ticket's folder · **Where:** [`src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py:61-86`](../../../src/hscaffold/module/ticket/verdict/fingerprint/fingerprint.py#L61-L86) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Own files outside the ticket's folder | Writing the documents keeps a verdict reusable, which the second done check needs | A change outside the own files is seen only when the starting commit moves |
| Every own file, ticket folder included | Covers everything the ticket owns | The documents and evidence written after a check would void it every time |

**Trade-off:** the documents are not part of the fingerprint; they are checked separately (see [D7](#d7)).

**Revisit when:** a check starts to read files that are neither own files nor part of the base.

## <a id="d3"></a>📜 D3: How a stale pass is voided

**Chosen:** reading the verdict gives `passed` False when the code changed, and the file is not rewritten · **Where:** [`src/hscaffold/module/ticket/verdict/verdict.py:210-212`](../../../src/hscaffold/module/ticket/verdict/verdict.py#L210-L212) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Void on read | A read writes nothing, so a second run changes no file (NFR-REL-01) | Anyone reading the raw file sees the old `passed` |
| Rewrite the verdict file | The file is truthful on disk | A read would change a file |

A record written before this ticket has no fingerprint, so it is never voided or reused.

**Trade-off:** consumers must read through `VerdictFile`, not the raw file.

**Revisit when:** something outside the engine reads the verdict file directly.

## <a id="d4"></a>📜 D4: What a confirm review reads

**Chosen:** a Git tree of the own files per review, made in a temporary index, kept in the review record, and diffed against the next one · **Where:** [`src/hscaffold/module/ticket/review/diff/diff.py:126-180`](../../../src/hscaffold/module/ticket/review/diff/diff.py#L126-L180) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Trees from a temporary index | The real index, `HEAD` and refs are never touched; the saved ID works across runs | Writes blob and tree objects; a killed run can leave the index file (follow-up) |
| Read the whole diff again | No snapshot code | Not the confirm-only review of UC-F5-06 |

The record reuses the field that held a diff fingerprint, so a value Git does not know as a tree gives the whole diff ([`src/hscaffold/module/ticket/review/diff/diff.py:173-176`](../../../src/hscaffold/module/ticket/review/diff/diff.py#L173-L176)). The snapshot is taken before the diff is read, so a change in between is read again, never missed ([`src/hscaffold/module/ticket/review/review.py:137`](../../../src/hscaffold/module/ticket/review/review.py#L137)).

**Trade-off:** extra Git processes, one per own path, for an exact scope.

**Revisit when:** large tickets make the per-path calls slow; the review proposes batching them.

## <a id="d5"></a>📜 D5: Who writes the explanation documents

**Chosen:** the explainer returns one JSON object holding both documents, with read-only tools; the engine checks the links and writes, after at most two attempts · **Where:** [`src/hscaffold/module/ticket/explanation/explanation.py:185-212`](../../../src/hscaffold/module/ticket/explanation/explanation.py#L185-L212) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Structured answer, engine writes | Same call as the reviewer, no write tool, nothing half written | The whole text travels in one answer |
| Agent writes the files itself | No large JSON answer | Needs write tools and a check after the fact |

**Trade-off:** when both attempts fail, no document is written and the run stops.

**Revisit when:** the documents grow too long for one answer.

## <a id="d6"></a>📜 D6: Order of the run after approval

**Chosen:** route the explainer, write the documents, run a fresh done check, and write the push line only when it passes · **Where:** [`src/hscaffold/module/ticket/run/run.py:322`](../../../src/hscaffold/module/ticket/run/run.py#L322) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ The run orders the steps | One place decides the order | A failed check leaves both documents in the tree with no push line, and the next run reviews and explains again |
| Done check inside `TicketExplanation` | The explanation checks its own output | The order would be split between two classes |
| Write the push line first, check afterwards | The person can review sooner | A push line would stand over unchecked documents |

**Trade-off:** a re-run repeats the review and explanation after a failure.

**Revisit when:** the follow-up to skip the review on an unchanged approved tree is taken up.

## <a id="d7"></a>📜 D7: How the documents are checked

**Chosen:** a `documents` verdict, added to every done check when at least one document exists, checking links and line fragments inside the project root with nothing fetched · **Where:** [`src/hscaffold/module/ticket/done/check/link/link.py:173-189`](../../../src/hscaffold/module/ticket/done/check/link/link.py#L173-L189) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A verdict of the done check | Applies to a reused verdict too; fix-round checks, with no document yet, are unchanged | A link parser to maintain |
| Check only when the explanation writes | Less code in the done check | The review document and later edits would go unchecked |

**Trade-off:** the parser is a set of regular expressions, not a Markdown parser.

**Revisit when:** reference-style links appear in the documents, which the pattern of inline links does not read.

## <a id="d8"></a>📜 D8: What a reused run records

**Chosen:** the previous record, its other checks, code and commit unchanged, with the documents check replaced and `passed` recomputed · **Where:** [`src/hscaffold/module/ticket/done/check/check.py:201-223`](../../../src/hscaffold/module/ticket/done/check/check.py#L201-L223) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Rewrite with the new documents check | The verdict file agrees with the report | The file is written on reuse |
| Leave the record untouched | Nothing written | A broken link would not appear in the verdict file |

**Trade-off:** a write on reuse for a truthful record. A failed documents check makes the record not passed, so the next run runs every check again.

**Revisit when:** open point: no evidence was taken of whether the rewrite leaves identical bytes on an unchanged second run.

## <a id="d9"></a>📜 D9: Test configuration of the group runs

**Chosen:** commit a `harness.yaml` with no language and give the group run a start rule configured with Python · **Where:** [`tests/module/ticket/group/run/test_run.py:46`](../../../tests/module/ticket/group/run/test_run.py#L46) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ No language on disk, Python in the rule | The start rule still sees Python's mergeable files and the runs need no tool | The rule's configuration differs from the one on disk |
| Keep Python | One configuration | The runs fail at the done check |
| Drop the language everywhere | One configuration | Breaks the two tests that need the sample project's Python project file to be mergeable |

**Trade-off:** two configurations in one test.

**Revisit when:** the sample repository can install its Python project.

## <a id="d10"></a>📜 D10: Test configuration of the fix-round runs

**Chosen:** write a no-language `harness.yaml` for the first run, then restore the Python one for the fix round · **Where:** [`tests/module/ticket/review/fix/test_fix.py:47`](../../../tests/module/ticket/review/fix/test_fix.py#L47), [`tests/module/ticket/review/fix/test_routing.py:51`](../../../tests/module/ticket/review/fix/test_routing.py#L51) · **Source:** K21

| Option | For | Against |
| --- | --- | --- |
| ✅ Rewrite around the run | No production or helper change | The test rewrites its configuration |
| Change the shared done-check helpers | One setup for all | Not a file of that task |
| Inject a stand-in pack into `TicketRun` | No rewrite | Not in the class's interface |

**Trade-off:** a little test complexity for an unchanged interface.

**Revisit when:** `TicketRun` accepts a pack set.

## <a id="d11"></a>📜 D11: Editing the parity rows

**Chosen:** a scripted split on the pipe separator, changing only the Engine feature and State cells of the five rows · **Where:** [`docs/technical/parity.md:61`](../../../docs/technical/parity.md#L61), [`docs/technical/parity.md:130`](../../../docs/technical/parity.md#L130) · **Source:** K22

| Option | For | Against |
| --- | --- | --- |
| ✅ In-place cell edit | Every other byte of the table stays | Relies on the pipe layout, asserted to read failing before the edit |
| Regenerate the table | One source | Rewrites rows of other tickets |
| Edit each row by hand | No script | Five long lines to retype exactly |

**Trade-off:** depends on the layout of the rows.

**Revisit when:** the table is generated by the engine.

## <a id="d12"></a>📜 D12: README layout of the ticket module

**Chosen:** three subsections with Mermaid flowcharts: reusing a verdict, confirming a review and explaining a ticket · **Where:** [`src/hscaffold/module/ticket/README.md:702`](../../../src/hscaffold/module/ticket/README.md#L702), [`src/hscaffold/module/ticket/README.md:976`](../../../src/hscaffold/module/ticket/README.md#L976), [`src/hscaffold/module/ticket/README.md:1003`](../../../src/hscaffold/module/ticket/README.md#L1003) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate subsections | One per mechanism, easy to find | A longer README |
| Fold into the check and review sections | Shorter | Mixes mechanisms |
| One combined section | One place for the flow | Harder to find one part |

**Trade-off:** length for findability.

**Revisit when:** the README is split.

## <a id="d13"></a>📜 D13: Stale status claims in other READMEs

**Chosen:** update the claims that contradict the code, beyond the strict brief · **Where:** [`src/hscaffold/README.md:19`](../../../src/hscaffold/README.md#L19), [`src/hscaffold/module/README.md:47`](../../../src/hscaffold/module/README.md#L47), [`src/hscaffold/module/README.md:176`](../../../src/hscaffold/module/README.md#L176) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ Update them | Folder READMEs agree with the run, review and done check (TKT-29) | Goes slightly past the brief |
| Leave them | Keeps to the brief | They would be wrong |
| Rewrite every status callout | Uniform | Far more than needed |

**Trade-off:** a little scope beyond the brief for accurate pages.

**Revisit when:** never needed, unless the status claims move to one place.

## <a id="d14"></a>📜 D14: Old statements in the ticket README

**Chosen:** correct the statement on done-check reuse and the place of the verdict file (the common Git directory, not the run folder) · **Where:** [`src/hscaffold/module/ticket/README.md:686`](../../../src/hscaffold/module/ticket/README.md#L686) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ Correct them | Removes the contradiction with the code | Touches sentences outside the new sections |
| Leave the old wording | No extra edit | Wrong |
| Document only in the new subsection | Smaller diff | Two places would disagree |

**Trade-off:** two edits outside the new sections.

**Revisit when:** the verdict file moves.

## <a id="d15"></a>📜 D15: Documenting the explainer prompt

**Chosen:** a section with a placeholder table, and the prompt listed in the templates row · **Where:** [`src/hscaffold/conf/README.md:383`](../../../src/hscaffold/conf/README.md#L383) · **Source:** K23

| Option | For | Against |
| --- | --- | --- |
| ✅ Section and table | The prompt's inputs are visible to readers | Repeats part of the template |
| Mention in the templates row only | No duplication | The inputs stay hidden |

**Trade-off:** a small duplication.

**Revisit when:** the placeholders change often enough that the table goes stale.

## 🧐 Assumptions behind the choices

- The code a verdict judges is the own files outside the ticket's folder: supports [D2](#d2).
- A verdict is reused only with the same fingerprint, files and starting commit: supports [D1](#d1).
- A passed verdict is voided on read without rewriting the file: supports [D3](#d3).
- The confirm review compares Git trees made in a temporary index: supports [D4](#d4).
- The explainer answers with one JSON object and is asked at most twice: supports [D5](#d5).
- A done check that fails after the documents stops the run with `SETicketRunDoneFailed`, whose wording is the agent's own: supports [D6](#d6).
- The other run tests commit a configuration with no language, because `uv` install fails on the sample repository: supports [D9](#d9) and [D10](#d10).
- The Engine feature cell takes the class named in the brief: supports [D11](#d11).
- The README corrections and placeholder table were checked against the code: supports [D14](#d14) and [D15](#d15).
