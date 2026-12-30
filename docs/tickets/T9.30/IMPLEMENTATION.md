# 🎫 T9.30: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- With no `orchestrator.notify` key nothing is started, written or sent ([TICKET.md](TICKET.md) criterion 16, [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The webhook's address is a secret: never in `harness.yaml`, a log or an error ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- A notification holds no comment text, code or secret ([REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).
- The engine writes no line into a configuration of the person ([REQ-T13-04](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)).
- A sink is waited for at most 10 seconds, and a failure never changes the run ([REQ-T06-25](../../specs/03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md)).
- Only an `AsyncRunnable`, built by a factory, starts a process, and the layers import downwards only ([AGENT.md](../../../AGENT.md)).
- Other open tickets held some files, which shaped what the plan touched ([PLAN.md](PLAN.md), TKT-16).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Telling a moment once | An id made from the event, the project, the ticket, the pull request and a moment key, recorded in a ledger | One id per ticket and event, with no moment key | Every caller must choose a moment key |
| [📜 D2](#d2) | Moment key of a run | A `uuid4` drawn at each launch | Process id with the launch time, or the time of the journal's launch event | The key cannot be traced to a journal event |
| [📜 D3](#d3) | Guard of `run-stopped` | A new `started` flag, set when `initialize` ends | `passed` alone | One more attribute, and no notification for an error late in `initialize` |
| [📜 D4](#d4) | Moment key of a plan | The digest of the plan's task graph | A SHA-256 of the whole [`PLAN.md`](PLAN.md) | A plan rewritten with the same tasks is not told again |
| [📜 D5](#d5) | Retry of a failed delivery | The ledger keeps the notification, not the sinks, and the retry goes to every accepting sink | Record the sinks already told, or retry only the failed ones | A sink that succeeded can be told twice |
| [📜 D6](#d6) | Order of the sinks | One after another, each waited for up to 10 seconds | Call them concurrently | The waits add up |
| [📜 D7](#d7) | Shape of the desktop capabilities | A `DesktopProfile` model returned by `desktop_profile()`, its lacks merged into `lacks()` | Teach the doctor to read the profile and print it | The doctor does not print the profile's `unknowns` |
| [📜 D8](#d8) | Default lack of the hook | `DEFAULT_LACKS` on `HookMapping` | Write the lack into each tool's mapping | The lack's wording is the same for every tool |
| [📜 D9](#d9) | HTTP client of the webhook | `urllib.request` run in `asyncio.to_thread` | Add an HTTP library to the project | A thread per post |
| [📜 D10](#d10) | Tables of the events | `ClassVar` dictionaries in `NotificationBuilder` | A catalogue in the YAML of the engine's `conf` | Data is in Python |
| [📜 D11](#d11) | Moments sent | `plan-to-approve`, `code-to-review`, `run-failed`, `run-stopped` and `tool-needs-input`; the rest are only defined | Also send `run-deadlocked` and `run-capped` from the progress report | Two run states are not told |
| [📜 D12](#d12) | Codex's notify line | Print the line REQ-T06-25 names, and write it nowhere | Word it without a promise that it forwards, or read the event passed as an argument | The printed line cannot forward anything |
| [📜 D13](#d13) | Manual update | Add `notify` to the `--list` block and the help's name line only | Add a sentence in the prose too | The prose does not mention `notify` |

## <a id="d1"></a>📜 D1: How a moment is told once

**Chosen:** An id made from the event, the project, the ticket, the pull request and a moment key, recorded in a ledger · **Where:** [`src/hscaffold/engine/orchestrator/notify/notification/notification.py:104-105`](../../../src/hscaffold/engine/orchestrator/notify/notification/notification.py#L104-L105), [`src/hscaffold/engine/orchestrator/notify/notify.py:124-127`](../../../src/hscaffold/engine/orchestrator/notify/notify.py#L124-L127) · **Source:** plan and review (round 1 finding)

| Option | For | Against |
| --- | --- | --- |
| ✅ Id with a moment key | A later failure of the same ticket is told again, and the same moment of one run only once. REQ-T06-25 asks for once per moment | `moment` defaults to `""` ([`src/hscaffold/module/ticket/notify/notify.py:76`](../../../src/hscaffold/module/ticket/notify/notify.py#L76)), so a caller that forgets it falls back to the next row |
| One id per ticket and event | Nothing for a caller to choose | A later failure, stop or code review of the same ticket was never told again; the review's first round refused it |

**Trade-off:** A new sender of a moment must think about what makes two moments different; the signature does not force it.

**Revisit when:** the comment fixer or the pull request watch add senders: make `moment` required then.

## <a id="d2"></a>📜 D2: What tells one run from another

**Chosen:** A `uuid4` drawn at each launch · **Where:** [`src/hscaffold/module/ticket/run/run.py:385-386`](../../../src/hscaffold/module/ticket/run/run.py#L385-L386) · **Source:** worker FIX-K20+K23+K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `uuid4` set beside the LAUNCH event | Cannot collide across processes or runs | Cannot be traced back to a journal event |
| Process id and launch time | Says which process sent it | Lost to the chosen option on collision safety |
| Time of the journal's launch event | Traceable to the journal | Lost to the chosen option on collision safety |

**Trade-off:** Traceability is given up for a key that needs no reading back of the journal.

**Revisit when:** a person or a tool needs to match a notification to a journal entry.

## <a id="d3"></a>📜 D3: When a closed run is reported as stopped

**Chosen:** A new `started` flag, set when `initialize` ends · **Where:** [`src/hscaffold/module/ticket/run/run.py:394`](../../../src/hscaffold/module/ticket/run/run.py#L394), [`src/hscaffold/module/ticket/run/run.py:432-434`](../../../src/hscaffold/module/ticket/run/run.py#L432-L434) · **Source:** worker FIX-K20+K23+K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `started` flag | A run refused by any gate sends nothing, a push still awaiting review included | A run cancelled after the LAUNCH event and before `initialize` returns sends no `run-stopped` |
| `passed` alone, as the review finding suggested | No new attribute | `passed` is set before the push gate ([`src/hscaffold/module/ticket/run/run.py:368`](../../../src/hscaffold/module/ticket/run/run.py#L368)), so a push awaiting review would still be reported as stopped |
| Set `passed` after the push gate | No new attribute | `passed` also decides whether worktrees are removed, so moving it changes that |

**Trade-off:** A small silent gap in `initialize` is accepted so that a refusal never pings the person.

**Revisit when:** the gap is met: set `started` after the LAUNCH event and clear it on a `SETicketPushAwaiting`.

## <a id="d4"></a>📜 D4: The moment key of `plan-to-approve`

**Chosen:** The digest of the plan's task graph · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:315-317`](../../../src/hscaffold/module/ticket/plan/planning.py#L315-L317) · **Source:** worker FIX-K20+K23+K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Task graph digest | Already computed by the plan file; the same graph is told once and a changed one again | A change of title or prose alone is not told |
| SHA-256 of the whole file | Any change of the text is told | The person approves the task graph, and the worker did not take a new wording of it as a new moment |

**Trade-off:** Prose changes are silent.

**Revisit when:** the person asks to be told of a rewritten plan whose tasks did not change.

## <a id="d5"></a>📜 D5: A delivery that fails, with several sinks

**Chosen:** The ledger keeps the notification, not the sinks, and the retry goes to every accepting sink · **Where:** [`src/hscaffold/engine/orchestrator/notify/notify.py:128-137`](../../../src/hscaffold/engine/orchestrator/notify/notify.py#L128-L137), [`src/hscaffold/model/engine/orchestrator/notify/ledger/ledger.py:31-33`](../../../src/hscaffold/model/engine/orchestrator/notify/ledger/ledger.py#L31-L33) · **Source:** read from the diff and the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Ledger holds no sink | The ledger stays three lists (`sent`, `dropped`, `retry`); the retry is one line of the same loop | With two sinks where one fails, the other receives the notification twice, against the once-per-moment aim |
| Record the sinks told in the retry entry | Each sink is told once | The ledger model and file grow a per-sink record; the review lists it as a follow-up |

**Trade-off:** A duplicate on one sink is accepted when another sink fails. Why the simpler ledger was preferred is not recorded (open point).

**Revisit when:** a project sets more than one sink for the same event.

## <a id="d6"></a>📜 D6: How the sinks of one notification are called

**Chosen:** One after another, each waited for up to 10 seconds · **Where:** [`src/hscaffold/engine/orchestrator/notify/notify.py:87-92`](../../../src/hscaffold/engine/orchestrator/notify/notify.py#L87-L92) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ In turn | A plain loop, and each sink's failure is caught on its own | Each slow sink, and each retried notification, adds up to 10 s to the caller; the `notify` hook is stopped after 15 s ([`src/hscaffold/module/rule/hook/notify/notify.py:45`](../../../src/hscaffold/module/rule/hook/notify/notify.py#L45), [`src/hscaffold/module/rule/hook/flow.py:253`](../../../src/hscaffold/module/rule/hook/flow.py#L253)) |
| Concurrently | The wait would be that of the slowest sink | More moving parts; no decision or measure records why it was not taken (open point) |

**Trade-off:** A run or a hook may be held longer than 10 s with several slow sinks. No measurement was made.

**Revisit when:** a project has two or more slow sinks, or the hook's time limit is hit.

## <a id="d7"></a>📜 D7: Where the desktop side of a tool is described

**Chosen:** A `DesktopProfile` model returned by `desktop_profile()`, its lacks merged into `lacks()` · **Where:** [`src/hscaffold/extension/adapter/ai/tool.py:1126-1141`](../../../src/hscaffold/extension/adapter/ai/tool.py#L1126-L1141), [`src/hscaffold/extension/adapter/ai/tool.py:1191-1196`](../../../src/hscaffold/extension/adapter/ai/tool.py#L1191-L1196), [`src/hscaffold/model/extension/adapter/ai/desktop/desktop.py:40-64`](../../../src/hscaffold/model/extension/adapter/ai/desktop/desktop.py#L40-L64) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Profile model merged into `lacks()` | The shape of I-T05-01; the base lacks all five, so Gemini CLI, Cursor and the others need little; the doctor prints the lacks with no change to it | The capability is declared twice, in `CAPABILITIES` and in the profile, so `desktop_gaps()` ([`src/hscaffold/extension/adapter/ai/tool.py:1143`](../../../src/hscaffold/extension/adapter/ai/tool.py#L1143)) is needed to compare them |
| Change the doctor to print profiles | Could show `unknowns` and what each tool has | The plan keeps the doctor's module out of the ticket, as another open ticket held it |

**Trade-off:** Facts that are not documented but belong to a capability the tool has, such as Codex's `.codex` folder, are stored and not shown.

**Revisit when:** the plugin bundle or MCP server tickets need the unknowns in a report.

## <a id="d8"></a>📜 D8: The `notify` hook for tools with no notification event

**Chosen:** `DEFAULT_LACKS` on `HookMapping` · **Where:** [`src/hscaffold/extension/adapter/ai/hook.py:55-60`](../../../src/hscaffold/extension/adapter/ai/hook.py#L55-L60), [`src/hscaffold/extension/adapter/ai/hook.py:193`](../../../src/hscaffold/extension/adapter/ai/hook.py#L193) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A default on the base class | Adding `NOTIFY` to `HookName` would otherwise make every mapping raise; only Claude Code wires it ([`src/hscaffold/extension/adapter/ai/claude/hook/mapping.py:36`](../../../src/hscaffold/extension/adapter/ai/claude/hook/mapping.py#L36)); the Codex, Cursor and Gemini mappings stay unchanged | A mapping added later is silently given the lack |
| A lack in each mapping | Each tool could say its own replacement | The same row repeated in several files, against the rule that similar logic is written once |

**Trade-off:** Explicitness per tool is given up.

**Revisit when:** a second tool gains a notification event, or one needs its own wording.

## <a id="d9"></a>📜 D9: Posting to the webhook

**Chosen:** `urllib.request` run in `asyncio.to_thread` · **Where:** [`src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py:77-95`](../../../src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py#L77-L95), [`src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py:112-119`](../../../src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py#L112-L119) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `urllib.request` in a thread | Standard library only; [`pyproject.toml`](../../../pyproject.toml) was held by another ticket and lists no HTTP library | Blocking call moved to a thread; no connection reuse |
| An async HTTP library | No thread | A new dependency and a change to a file the plan could not take |

**Trade-off:** Good enough for one small post per moment.

**Revisit when:** the engine gains an HTTP library for the Git hosts or another ticket.

## <a id="d10"></a>📜 D10: Where the summaries and skills of the events live

**Chosen:** `ClassVar` dictionaries in `NotificationBuilder` · **Where:** [`src/hscaffold/engine/orchestrator/notify/notification/notification.py:30-59`](../../../src/hscaffold/engine/orchestrator/notify/notification/notification.py#L30-L59) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `ClassVar` tables | Keeps `app.yaml`, held by other open tickets, out of this one; every `NotifyEvent` has its sentence beside the code | AGENT.md says data is not hard-coded in Python and goes in YAML |
| A YAML catalogue | Follows that rule; wording changes without code | Would touch `app.yaml` while other tickets held it |

**Trade-off:** A convention is bent to avoid a clash between open tickets.

**Revisit when:** the file is free: move the two tables to a catalogue.

## <a id="d11"></a>📜 D11: Which moments are sent now

**Chosen:** `plan-to-approve`, `code-to-review`, `run-failed`, `run-stopped` and `tool-needs-input`; the rest are only defined · **Where:** [`src/hscaffold/model/core/config/orchestrator/notify/enums.py:26-37`](../../../src/hscaffold/model/core/config/orchestrator/notify/enums.py#L26-L37) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Send what has a sender outside the report | No change to the report's synchronous loop; the watch and fixer moments belong to T9.32 and T9.33 | Criterion 11 of the ticket names deadlocked and capped, and nothing sends them here |
| Send them from the state judge | Covers both states | The judge runs only inside the progress report, whose loop is synchronous and was in another ticket's area |

**Trade-off:** `run-deadlocked`, `run-capped`, `checks-failed` and the comment and fix events exist in the enum and are never sent.

**Revisit when:** a ticket touches the progress report's loop, and T9.32 and T9.33 are built.

## <a id="d12"></a>📜 D12: What the doctor prints for Codex's notification

**Chosen:** Print the line REQ-T06-25 names, and write it nowhere · **Where:** [`src/hscaffold/extension/adapter/ai/codex/codex.py:174-182`](../../../src/hscaffold/extension/adapter/ai/codex/codex.py#L174-L182) · **Source:** plan and review

| Option | For | Against |
| --- | --- | --- |
| ✅ Print the line as criterion 8 of REQ-T06-25 gives it | Matches the specification; the engine writes nothing in the person's configuration (REQ-T13-04) | Codex passes its event as an argument and `hscaffold hook` takes one name and reads standard input ([`src/hscaffold/command/rule/hook.py`](../../../src/hscaffold/command/rule/hook.py)), so the line is refused |
| Change the wording | No false promise | Departs from the specification's text |
| Accept the argument payload | The line would work | Not built or tested here; a later ticket |

**Trade-off:** The person is told of a line that does not work yet; the review lists it as a follow-up.

**Revisit when:** before the line is advertised to users.

## <a id="d13"></a>📜 D13: The manual's page on rules

**Chosen:** Add `notify` to the `--list` block and the help's name line only · **Where:** [`docs/manual/f07-rules-and-enforcement.md:331`](../../../docs/manual/f07-rules-and-enforcement.md#L331), [`docs/manual/f07-rules-and-enforcement.md:344`](../../../docs/manual/f07-rules-and-enforcement.md#L344) · **Source:** worker K24

| Option | For | Against |
| --- | --- | --- |
| ✅ The two blocks only | Keeps the edit to the two blocks a test compares | The sentence about the hooks of the rules ([`docs/manual/f07-rules-and-enforcement.md:312-314`](../../../docs/manual/f07-rules-and-enforcement.md#L312-L314)) is incomplete |
| A sentence after it, or a pointer to the orchestrator chapter | The prose would be complete | More than the brief asked for |

**Trade-off:** The gap stays visible to the reviewer, who listed it as a follow-up.

**Revisit when:** the follow-up is taken.

## 🧐 Assumptions behind the choices

- A run that a gate refuses sends nothing, a push still awaiting its review included: supports [D3](#d3).
- `plan-to-approve` is deduplicated on the digest of the task graph: supports [D4](#d4).
