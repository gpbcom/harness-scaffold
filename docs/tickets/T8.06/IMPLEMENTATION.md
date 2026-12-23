# 🎫 T8.06: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The same inputs file each item once, and a second run creates no second item ([TICKET.md](TICKET.md) criterion 1, [reliability measures](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- Nothing filed or uploaded holds a secret ([TICKET.md](TICKET.md) criterion 2, [privacy measures](../../specs/05-non-functional/privacy.md#measure)).
- A new-item cap with a flag, a file sink without an adapter, refused unclassified bugs, a replay command per item, no write outside the adapter or the sink ([TICKET.md](TICKET.md) criteria 3 to 8, [BR-F8-05](../../specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-05-bugs-are-filed-through-the-project-management-adapter.md)).
- An unreachable tool is retried with a growing delay, the filing stops as resumable, and the report and ledger are still written ([UC-F8-05](../../specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md)).
- The adapter interface is used as it is: the plan changes neither it nor the configuration file, both held by other tickets ([PLAN.md](PLAN.md)).
- The existing bug report model fixes the form of a fingerprint ([`src/hscaffold/model/module/qa/bug/bug.py:78`](../../../src/hscaffold/model/module/qa/bug/bug.py#L78)) and the credential patterns ([`src/hscaffold/model/module/qa/bug/bug.py:88`](../../../src/hscaffold/model/module/qa/bug/bug.py#L88)).
- A runner is an asynchronous runnable built by a factory, and no new command is in the scope of the plan ([`AGENT.md`](../../../AGENT.md), [PLAN.md](PLAN.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | What decides that a finding was already filed | The local ledger | A lookup by fingerprint in the tool | Changes made only in the tool are partly missed |
| [📜 D2](#d2) | What to do in the tool for a known item | Record it locally, write nothing | Reopen or edit the item through existing operations | The team's item gets no occurrence and is not reopened |
| [📜 D3](#d3) | Form of the fingerprint | SHA-256 cut to 16 hex digits, with a kind prefix | The full digest | Fewer bits against collision |
| [📜 D4](#d4) | Where a filing may write | Two sink classes, any other refused | Call the adapter from the filing | A third destination needs a code change |
| [📜 D5](#d5) | What happens when the tool stops answering | Stop calling it, finish the report | Let the error end the run | Later known items are not read in that run |
| [📜 D6](#d6) | How the tool is retried | Three tries, synchronous sleep, in the sink | An asynchronous filing with `asyncio.sleep` | The event loop is blocked while waiting |
| [📜 D7](#d7) | Where the password pattern lives | In the redaction only | In the bug report model's patterns | The JSON copy of the file sink is not redacted for passwords |
| [📜 D8](#d8) | What to do with evidence files | Never send them to the tool | Add an upload operation to the interface | The tool item holds links, not files |
| [📜 D9](#d9) | Where the cap is set | A constructor argument, default 50 | A setting of the configuration | A person cannot change it yet |

## <a id="d1"></a>📜 D1: What decides that a finding was already filed

**Chosen:** the ledger, one file per fingerprint, plus a closed check on the tool · **Where:** [`src/hscaffold/module/qa/bug/filing/filing.py:266-283`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L266-L283) · **Source:** plan and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Ledger first | Works with the file sink and with no tool; the same report gives the same bytes ([`src/hscaffold/module/qa/bug/ledger/ledger.py:86-98`](../../../src/hscaffold/module/qa/bug/ledger/ledger.py#L86-L98)) | A won't fix or duplicate set only in the tool is not seen ([`src/hscaffold/module/qa/bug/filing/filing.py:226-230`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L226-L230)) |
| Ask the tool for each fingerprint (UC-F8-05 step 2) | Follows what the team did in the tool | The interface has no lookup by fingerprint, only filing once per fingerprint and reading by id, and the plan does not change the interface |

**Trade-off:** the ledger must be kept with the project, or known findings are sent again. **Open point, read from the code:** the ledger does not record which sink filed an entry. An entry filed by the file sink (a run with no tool; a dry run writes no ledger) has a reference such as `sink/<fingerprint>.md` and the state reported, so once a tool is configured [`the filing`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L234-L242) asks the tool about that reference and does not file the finding there. No test or decision covers this case.

**Revisit when:** the interface gains a lookup by fingerprint, or a project moves from the file sink to a tool.

## <a id="d2"></a>📜 D2: What to do in the tool for a known item

**Chosen:** record reopened and seen again in the ledger and the report only · **Where:** [`src/hscaffold/module/qa/bug/filing/filing.py:231-244`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L231-L244) · **Source:** reviewer (assumption accepted), after a round-1 blocking finding

| Option | For | Against |
| --- | --- | --- |
| ✅ Record locally | Claims nothing the code does not do; needs no new operation | UC-F8-05 asks for an added occurrence and a reopening, which the tool does not get |
| Use the existing operations to move or edit the item ([`move_item`](../../../src/hscaffold/extension/adapter/pm/tool.py#L299), [`update_item`](../../../src/hscaffold/extension/adapter/pm/tool.py#L224)) | The team would see the failure again in its tool; round 1 of the review offered this fix | There is no operation to add a comment or to reopen; the second review accepted the wording fix instead |

**Trade-off:** the team reopens items by hand, from the report.

**Revisit when:** the adapter interface gains a comment or reopen operation. The round-1 follow-up on repeated reopened entries in PROGRESS.md is to be settled then.

## <a id="d3"></a>📜 D3: Form of the fingerprint

**Chosen:** SHA-256 of the normalised parts, 16 hex digits, prefix by kind · **Where:** [`src/hscaffold/module/qa/bug/fingerprint/fingerprint.py:108-116`](../../../src/hscaffold/module/qa/bug/fingerprint/fingerprint.py#L108-L116) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ 16 hex digits with a prefix | Matches the pattern the bug report model already requires ([`src/hscaffold/model/module/qa/bug/bug.py:78`](../../../src/hscaffold/model/module/qa/bug/bug.py#L78)); short enough for a title and a label | 64 bits of the digest |
| Full digest | More bits | The existing pattern refuses it |

**Trade-off:** collision resistance for readability, within a form E-F8-04 and the existing model leave no room to widen.

**Revisit when:** the model's pattern changes. Changing the value later loses the match with every ledger file.

## <a id="d4"></a>📜 D4: Where a filing may write

**Chosen:** an abstract sink with a tool and a file subclass, and a class check · **Where:** [`src/hscaffold/module/qa/bug/sink/sink.py:12-19`](../../../src/hscaffold/module/qa/bug/sink/sink.py#L12-L19), [`src/hscaffold/module/qa/bug/filing/filing.py:105-110`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L105-L110) · **Source:** plan and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Two sinks behind one base | One filing flow for both; criterion 8 has a single refusal; the run picks the sink in one place | A new destination must also be added to the class check |
| Call the adapter from the filing and write files beside it | Fewer classes | Two flows to keep in step, and no single point where another writer is refused |

**Trade-off:** extensibility for a closed list of writers, which BR-F8-05 asks for.

**Revisit when:** a third destination is specified.

## <a id="d5"></a>📜 D5: What happens when the tool stops answering

**Chosen:** mark the filing interrupted, keep known items as seen again, record new ones as unfiled · **Where:** [`src/hscaffold/module/qa/bug/filing/filing.py:270-275`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L270-L275) · **Source:** round-1 blocking finding, then reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Stop calling the tool for the rest of the run | The report and ledger are written, as UC-F8-05 asks; no further waiting on a tool that is down | A closed item read after the stop shows as seen again until the next run |
| Retry each later item anyway | An item could still be read if the tool recovers | Each failure waits through all tries again; the accepted assumption rules it out |
| Let the error end the run | Simplest, and what the first version did when reading a known item | No report and no ledger for the remaining findings (round-1 finding) |

**Trade-off:** accuracy of this run's report for a run that always finishes.

**Revisit when:** runs are long enough that a short outage should not end the filing.

## <a id="d6"></a>📜 D6: How the tool is retried

**Chosen:** three tries, two seconds times the attempt number, in the tool sink · **Where:** [`src/hscaffold/module/qa/bug/sink/tool/tool.py:101-119`](../../../src/hscaffold/module/qa/bug/sink/tool/tool.py#L101-L119) · **Source:** plan (figures), read from the diff (synchronous sleep)

| Option | For | Against |
| --- | --- | --- |
| ✅ Synchronous retry in the sink | One retry serves both reading and filing; the adapter methods are synchronous | [`time.sleep`](../../../src/hscaffold/module/qa/bug/sink/tool/tool.py#L114) runs inside the asynchronous run ([`src/hscaffold/module/qa/report/run/run.py:165`](../../../src/hscaffold/module/qa/report/run/run.py#L165)) and blocks the event loop |
| Asynchronous filing that awaits the delay | Other runs of the engine wait this way ([`src/hscaffold/module/ticket/run/wave/wave.py:239`](../../../src/hscaffold/module/ticket/run/wave/wave.py#L239)) | The filing and sinks would have to become asynchronous around a synchronous adapter |

**Trade-off:** at most a few seconds of blocking per call. The specifications give no figures for the tries or the delay. **Open point:** no reason is recorded for choosing a synchronous sleep.

**Revisit when:** the report run shares an event loop with other work, or a tool needs longer delays.

## <a id="d7"></a>📜 D7: Where the password pattern lives

**Chosen:** the redaction adds it to the model's credential patterns · **Where:** [`src/hscaffold/module/qa/bug/redaction/redaction.py:28`](../../../src/hscaffold/module/qa/bug/redaction/redaction.py#L28) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Pattern added in the redaction | Leaves the model of an earlier ticket unchanged; the title, body and attachments are covered | The file sink writes its JSON copy from the raw report ([`src/hscaffold/module/qa/bug/sink/file/file.py:103`](../../../src/hscaffold/module/qa/bug/sink/file/file.py#L103)), so a password there is not redacted |
| Add it to the model's patterns (named in a round-1 follow-up) | One list for every consumer | Changes what the bug report model accepts or flags ([`src/hscaffold/model/module/qa/bug/bug.py:88`](../../../src/hscaffold/model/module/qa/bug/bug.py#L88)), outside this ticket's files |

**Trade-off:** a known gap in the local JSON copy, kept as a follow-up in PROGRESS.md. Why the model was left unchanged is not recorded.

**Revisit when:** that follow-up is taken up, or the sink folder is shared outside the machine.

## <a id="d8"></a>📜 D8: What to do with evidence files

**Chosen:** keep redacted copies in the file sink only; link them in the tool item and name what is left out · **Where:** [`src/hscaffold/module/qa/bug/filing/filing.py:315-327`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L315-L327), [`src/hscaffold/module/qa/bug/sink/tool/tool.py:196`](../../../src/hscaffold/module/qa/bug/sink/tool/tool.py#L196) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ No upload | No file the redaction cannot check reaches the tool; screenshots and non-UTF-8 files are left out | A person opens the run folder to see the evidence |
| Add an upload operation to the interface | Evidence beside the item | The interface belongs to another ticket in this plan, and a screenshot cannot be redacted by the text patterns |

**Trade-off:** convenience for safety: UC-F8-05 step 5 also names screenshots, which are left out rather than redacted.

**Revisit when:** the interface has an upload and screenshots can be redacted.

## <a id="d9"></a>📜 D9: Where the cap is set

**Chosen:** an argument of the filing and the run, with a class default · **Where:** [`src/hscaffold/module/qa/bug/filing/filing.py:88`](../../../src/hscaffold/module/qa/bug/filing/filing.py#L88) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Constructor argument | Touches no file held by another ticket; tests set it to 2 | The proposed setting `qa.max-new-items` does not exist yet |
| Add the setting to the configuration now | A person could change the cap | The file was held by T5.31, and no command of this ticket would read it |

**Trade-off:** configurability is left to the command that will call the factory.

**Revisit when:** the report command is built and passes the setting.

## 🧐 Assumptions behind the choices

- The interface has no reopen or add-occurrence operation, so reopened and seen again are recorded in the ledger and the report only: supports [D2](#d2).
- Won't fix and duplicate are read from the ledger only: supports [D1](#d1).
- Once one read fails every attempt, the tool is not asked again in the same run: supports [D5](#d5).
