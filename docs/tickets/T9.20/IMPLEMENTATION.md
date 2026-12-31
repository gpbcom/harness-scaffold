# 🎫 T9.20: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A recorded rate-limit answer is marked, any other output is not, and a tool with no recording lists the lack, which `hscaffold doctor` prints with its replacement ([TICKET.md](TICKET.md), criteria 1 to 4).
- An adapter that neither marks nor lists fails the contract suite (criterion 5 of [TICKET.md](TICKET.md)).
- No silent degradation of an adapter ([reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- No invented fact (TKT-8), and recordings are not written by hand ([P9 risks](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#risks)).
- Outputs of the tool are never logged or quoted, as they may hold secrets ([`src/hscaffold/extension/adapter/ai/output.py:42`](../../../src/hscaffold/extension/adapter/ai/output.py#L42)).
- One engine path already reads the mark ([`src/hscaffold/engine/orchestrator/run/agent/call/call.py:420-423`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L420-L423)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where a rate-limit answer is detected | Patterns on the base reader, with an overridable hook | Each reader writes its own detection | Regular expressions may not fit a future answer |
| [📜 D2](#d2) | When the check runs | Before the exit code and the parse | After the exit code check | A pattern that matches a normal answer would hide it |
| [📜 D3](#d3) | What to do with no recorded answer | Mark nothing and list the lack | Write patterns by hand for each tool | No real tool is held on a rate limit yet |
| [📜 D4](#d4) | How the lack is declared | A new capability and an explicit last `LACKS` row per adapter | Derive the lack in the base adapter | The same text is repeated in each adapter |
| [📜 D5](#d5) | How the doctor says what replaces the lack | End the message with the replacement | Change the doctor to print the replacement | Message and replacement repeat one sentence |
| [📜 D6](#d6) | How the contract checks the rate limit | A separate `check_rate_limit` that asks the reader | Rely on the capability check alone | One more method and two more fakes |
| [📜 D7](#d7) | What the marked output carries | Only the rate-limit mark | Also read the delay of the answer | Every marked answer waits the default back-off |
| [📜 D8](#d8) | How the guide's sample row is written | Third string split over two lines | Put it on one line | One more line in the sample |

## <a id="d1"></a>📜 D1: Where a rate-limit answer is detected

**Chosen:** patterns on the base reader, searched by an overridable `_rate_limited` hook · **Where:** [`src/hscaffold/extension/adapter/ai/output.py:190-232`](../../../src/hscaffold/extension/adapter/ai/output.py#L190-L232) · **Source:** [PLAN.md](PLAN.md)

The roadmap row names the per-tool `output/` folders, but the mechanism sits once in the base reader, which every reader subclasses. A tool that needs more than a text search can override the hook, which is why it takes the exit code.

| Option | For | Against |
| --- | --- | --- |
| Patterns on the base reader (chosen) | Written once, as AGENT.md asks for similar logic. A new tool only lists its patterns | The hook takes an `exit_code` the base does not read |
| Each reader writes its own detection | Free to read a structured field of its tool | Seven copies of the same search, and no real reader has an answer to detect yet |

**Trade-off accepted:** a text search is assumed to be enough until a real answer says otherwise.

**Revisit when:** a recorded answer needs more than a pattern, such as a field of a JSON envelope.

## <a id="d2"></a>📜 D2: When the check runs

**Chosen:** before the exit code is checked and before the output is parsed · **Where:** [`src/hscaffold/extension/adapter/ai/output.py:230-232`](../../../src/hscaffold/extension/adapter/ai/output.py#L230-L232) · **Source:** [PLAN.md](PLAN.md)

A rate-limited tool may exit with a failure, or print something that is not the tool's usual JSON.

| Option | For | Against |
| --- | --- | --- |
| Check first (chosen) | A failed or unparsable rate-limited run is still marked | A normal answer whose text matches a pattern is marked too, since both outputs are searched |
| Check after the exit code and parse | A successful answer that quotes a limit message is never marked | A rate-limited run with a failure code would raise `SEAdapterOutputUnreadable` and reach no hold, against [REQ-T06-09](../../specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md) |

**Trade-off accepted:** patterns must be narrow enough not to match ordinary answer text.

**Revisit when:** the first real patterns are recorded: check them against normal answers.

## <a id="d3"></a>📜 D3: What to do with no recorded answer

**Chosen:** no real reader has patterns; each adapter reports the lack, and criteria 1 and 2 are tested on a stand-in reader · **Where:** [`tests/extension/adapter/ai/output/limited_reader.py:13`](../../../tests/extension/adapter/ai/output/limited_reader.py#L13) · **Source:** [TICKET.md](TICKET.md)

No recorded rate-limit answer of any tool was found. The [risks of P9](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#risks) say a tool with no recording reports its lack, and that none is written by hand (Proposed).

| Option | For | Against |
| --- | --- | --- |
| Report the lack (chosen) | No invented fact (TKT-8), and the degradation is reported, never silent ([REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) | A rate-limited run of a real tool ends as a failed run with no hold |
| Write patterns by hand, for instance for HTTP 429 | Some holds might work at once | Untested against any real tool, and forbidden by the risk row |

**Trade-off accepted:** the engine does not hold a provider on a real rate limit until a recording exists.

**Revisit when:** a rate-limit answer is recorded from a real account.

## <a id="d4"></a>📜 D4: How the lack is declared

**Chosen:** a new capability `rate-limit-answer` and an explicit last row in each `LACKS`, the common layer included · **Where:** [`src/hscaffold/model/extension/adapter/ai/enums.py:51`](../../../src/hscaffold/model/extension/adapter/ai/enums.py#L51), [`src/hscaffold/extension/adapter/ai/claude/claude.py:205-212`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L205-L212), [`src/hscaffold/extension/adapter/ai/common/md.py:136-140`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L136-L140) · **Source:** [PLAN.md](PLAN.md)

A `Lack` must carry an `AdapterCapability`, so the enum had to grow. The common layer starts no run, so its row has its own wording.

| Option | For | Against |
| --- | --- | --- |
| Explicit row (chosen) | An adapter with neither row nor capability fails the existing capability check. [`src/hscaffold/extension/adapter/ai/tool.py`](../../../src/hscaffold/extension/adapter/ai/tool.py) and the engine's stand-in adapters stay unchanged | The same replacement sentence is written in six adapters |
| Derive the lack in [`src/hscaffold/extension/adapter/ai/tool.py`](../../../src/hscaffold/extension/adapter/ai/tool.py), as for reasoning levels | The text is written once | A new adapter would get the lack without deciding anything about rate limits |

**Trade-off accepted:** repeated text, for a deliberate statement in every adapter.

**Revisit when:** most tools can tell the answer, or the sentence has to change.

## <a id="d5"></a>📜 D5: How the doctor says what replaces the lack

**Chosen:** each lack message ends with its replacement text, and the doctor is unchanged · **Where:** [`src/hscaffold/module/lifecycle/doctor/doctor.py:657-660`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L657-L660), [`src/hscaffold/extension/adapter/ai/codex/codex.py:173-178`](../../../src/hscaffold/extension/adapter/ai/codex/codex.py#L173-L178) · **Source:** [PLAN.md](PLAN.md)

The doctor prints only a lack's message, and criterion 4 asks that the report say what replaces the lack. The plan leaves the doctor alone, a file another open ticket (T9.41) held.

| Option | For | Against |
| --- | --- | --- |
| Message ends with replacement (chosen) | Meets criterion 4 with no change to the doctor | The sentence is stored twice in each row |
| Print `replacement` in the doctor | No repetition, and every lack would show its replacement | Changes a file held by T9.41 and the report of every lack |

**Trade-off accepted:** duplicated text in the rows.

**Revisit when:** the doctor is changed to print replacements for all lacks.

## <a id="d6"></a>📜 D6: How the contract checks the rate limit

**Chosen:** a separate `check_rate_limit` that compares the declared capability with `tells_rate_limit()` and the lacks · **Where:** [`tests/contract/ai/contract.py:143-159`](../../../tests/contract/ai/contract.py#L143-L159), [`src/hscaffold/extension/adapter/ai/output.py:207-213`](../../../src/hscaffold/extension/adapter/ai/output.py#L207-L213) · **Source:** [PLAN.md](PLAN.md)

The capability check only compares declarations. It cannot see that a declared answer has no pattern behind it.

| Option | For | Against |
| --- | --- | --- |
| Separate check (chosen) | Catches a claim with no patterns and patterns with no claim, and names the adapter and capability (criterion 5) | Needs `tells_rate_limit` and the fake [`tests/contract/ai/fake/claim_ai_tool.py`](../../../tests/contract/ai/fake/claim_ai_tool.py) |
| Capability check alone | Nothing new to maintain | An adapter could declare the capability and mark nothing |

**Trade-off accepted:** a little more contract code.

**Revisit when:** another capability needs the same reader-against-declaration check, and a general form is worth it.

## <a id="d7"></a>📜 D7: What the marked output carries

**Chosen:** only `rate_limited=True`: empty text, no tokens and no delay · **Where:** [`src/hscaffold/extension/adapter/ai/output.py:232`](../../../src/hscaffold/extension/adapter/ai/output.py#L232) · **Source:** [TICKET.md](TICKET.md)

The agent output has no field for a delay, and the row asks for none. The call reports the mark with no delay at [`src/hscaffold/engine/orchestrator/run/agent/call/call.py:421`](../../../src/hscaffold/engine/orchestrator/run/agent/call/call.py#L421).

| Option | For | Against |
| --- | --- | --- |
| Mark only (chosen) | No model change, and the policy back-off already covers it | A delay the provider gives is ignored, and the tokens of a marked run are not recorded |
| Add a delay field and read it | The hold could match what the provider asks | Changes the output model and the call, and no recorded answer shows what a delay looks like |

**Trade-off accepted:** the hold follows [`src/hscaffold/model/engine/orchestrator/limit/credit/policy/policy.py:31-32`](../../../src/hscaffold/model/engine/orchestrator/limit/credit/policy/policy.py#L31-L32), not the provider.

**Revisit when:** a recorded answer gives a delay.

## <a id="d8"></a>📜 D8: How the guide's sample row is written

**Chosen:** the message of the sample row is split over two lines as implicit concatenation · **Where:** [`docs/technical/guides/adapter.md:281-286`](../../../docs/technical/guides/adapter.md#L281-L286) · **Source:** worker K15

The sample is built and run by the contract suite from the guide, so it needs the row, within 120 columns, written like the rows above it.

| Option | For | Against |
| --- | --- | --- |
| Split the string (chosen) | Keeps the pinned literal exact within the line limit | One extra line |
| Put the whole string on one line | Easier to search | Named by the worker; a long line in a sample that people copy |
| Shorten the wording | Fits on one line | Named by the worker; the text is pinned by the plan interface and the tests |

**Trade-off accepted:** one extra line.

**Revisit when:** the replacement wording changes.
