# 🎫 T9.54: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A healthy run is never stalled, a dead one is never live, a resumed one is running again ([TICKET.md](TICKET.md) criteria 1 to 3, [`docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-29-the-watch-follows-a-run-until-it-really-ends.md)).
- A command class holds no logic, layers import only downwards, and no method is named `start` or `stop` ([`AGENT.md`](../../../AGENT.md)).
- The code must work on Windows, macOS and Linux ([`docs/specs/05-non-functional/platforms.md`](../../../docs/specs/05-non-functional/platforms.md)).
- No secret or ticket text is logged or reported ([`docs/specs/05-non-functional/security.md`](../../../docs/specs/05-non-functional/security.md)).
- The person's request of 2026-12-30: show and guard the free inodes and bytes of the temporary folder's volume ([TICKET.md](TICKET.md) criteria 14 to 16).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where a run's launches, stops and ends are kept | An `events` list in the run journal, left out of the file while empty | Always write the key | The model carries a serialiser to keep old files unchanged. |
| [📜 D2](#d2) | How to tell that a session is alive | The pid of the last launch or start event, probed with psutil | `os.kill(pid, 0)` | A run started before this ticket, with no event, is shown stopped. |
| [📜 D3](#d3) | When a run is stalled | A running task keeps a live session live; stalled only with no running task and a journal unchanged for `stall-after-s` | Judge each agent by its last row time | A hung agent is not detected. |
| [📜 D4](#d4) | What the watch does with a run it cannot read | Leave it out of the round and count it as over | Keep it open for some rounds | A false end in a rare case, recorded in the follow-ups of [EXPLAIN.md](EXPLAIN.md). |
| [📜 D5](#d5) | Which volume the meter reads | The folder that holds the ticket's worktrees, where each run's scratch folder sits | `tempfile.gettempdir()` | The gates of the group run, the start rule and the board keep the default, since their files belonged to other tickets. |
| [📜 D6](#d6) | Where the 10 percent thresholds live | Constants of the machine reading model, no configuration key | A key of the orchestrator configuration | Fixed thresholds. |
| [📜 D7](#d7) | How far pull requests are read | An abstract source of pull-request lines, with no Git host connected | Connect the Git host adapters now | Criteria 5 and 6 are shown only at the engine level. |
| [📜 D8](#d8) | Where the review time is kept | Two timed events in the ticket's progress file | Events of the run journal | Second precision. |
| [📜 D9](#d9) | How `ticket status` asks Git for the common folder | Run the async Git call in its own thread and event loop | Make the helper and its callers async | A thread for each lookup. |
| [📜 D10](#d10) | The name of the method that opens a review | `begin`, paired with `end` | `start` | A small mismatch of words. |
| [📜 D11](#d11) | The help of the references argument of `ticket status` | Its own constant that offers ticket ids only | Make `status` expand epics and phases | A second constant. |
| [📜 D12](#d12) | How the new help is tested | Flatten the printed help, then assert what it says and what it must not say | Compare the whole help block | A narrow assertion. |
| [📜 D13](#d13) | How to correct four false claims of the module README | Reword the sentences in place, keeping the paragraphs | Remove the Watching and timing paragraph | More verbose text. |
| [📜 D14](#d14) | How the README describes `moments` and the launch and end events | `moments` as a progress-file reader used only by the review timer; launch and end as journal events only | Keep the brief's wording | A departure from the brief. |
| [📜 D15](#d15) | How the manual presents the status options | A bullet list under the prose, each option named once | Prose only | A small inconsistency of style. |
| [📜 D16](#d16) | How the manual's group help stays true | Keep the `ticket --help` block as the command prints it and update the count to eight | Leave the count at six | A hand-kept count. |

## <a id="d1"></a>📜 D1: Where a run's launches, stops and ends are kept

**Chosen:** An `events` list in the run journal, left out of the file while empty · **Where:** [`src/hscaffold/model/engine/orchestrator/run/journal/journal.py:199`](../../../src/hscaffold/model/engine/orchestrator/run/journal/journal.py#L199) · **Source:** K14, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Events in the journal, omitted when empty | The data page of the journal (E-F5-03) lists `events`; a journal without events is written byte for byte as before | A wrap serialiser is needed, and the event shape was chosen by the plan because the data page does not fix it |
| Always write the key | A simpler model | Every existing journal and its tests would change on the next write |

**Trade-off:** The model carries a serialiser to keep old files unchanged.

**Revisit when:** E-F5-03 fixes the shape of an event differently.

## <a id="d2"></a>📜 D2: How to tell that a session is alive

**Chosen:** The pid of the last launch or start event, probed with psutil · **Where:** [`src/hscaffold/engine/orchestrator/run/progress/session/session.py:30`](../../../src/hscaffold/engine/orchestrator/run/progress/session/session.py#L30) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ pid and psutil | psutil is already a dependency; no signal is sent; a killed session with no end event reads as stopped | A journal with no launch event cannot prove its session live, so its run is shown stopped |
| `os.kill(pid, 0)` | Standard library only | It ends the process on Windows, which the platforms page requires to work |

**Trade-off:** A run started before this ticket, with no event, is shown stopped.

**Revisit when:** A journal gains a heartbeat, or runs move to another machine than the reader.

## <a id="d3"></a>📜 D3: When a run is stalled

**Chosen:** A running task keeps a live session live; stalled only with no running task and a journal unchanged for `stall-after-s` · **Where:** [`src/hscaffold/engine/orchestrator/run/progress/timeline/timeline.py:164-171`](../../../src/hscaffold/engine/orchestrator/run/progress/timeline/timeline.py#L164-L171) · **Source:** K19, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Judge by task state and journal age | A healthy agent inside a long tool call is never stalled (REQ-T06-29 criterion 1) | A running task that hangs while its session lives is never reported as stalled |
| Judge each agent by its last row time | It would catch a hung agent | The journal holds no per-agent rows, so the source sets no `last_row_at` |

**Trade-off:** A hung agent is not detected.

**Revisit when:** The journal records per-agent activity.

## <a id="d4"></a>📜 D4: What the watch does with a run it cannot read

**Chosen:** Leave it out of the round and count it as over · **Where:** [`src/hscaffold/engine/orchestrator/run/progress/watch/watch.py:104-109`](../../../src/hscaffold/engine/orchestrator/run/progress/watch/watch.py#L104-L109) · **Source:** plan (K09, K22)

| Option | For | Against |
| --- | --- | --- |
| ✅ Count it as over | The watch always ends, and a removed journal does not keep it going | One transient read failure ends the watch with success while the run may still work |
| Keep it open for some rounds | Named by the review as a follow-up; survives a transient error | Needs a count and a rule for a journal that stays gone |

**Trade-off:** A false end in a rare case, recorded in the follow-ups of [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** A transient read failure is seen in use, notably on Windows.

## <a id="d5"></a>📜 D5: Which volume the meter reads

**Chosen:** The folder that holds the ticket's worktrees, where each run's scratch folder sits · **Where:** [`src/hscaffold/module/ticket/progress/status/status.py:91`](../../../src/hscaffold/module/ticket/progress/status/status.py#L91) · **Source:** K39, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ The worktree folder | It is the volume the run's temporary files fill | A meter built without a folder, as the group run and the board do, still reads the system temporary folder |
| `tempfile.gettempdir()` | No path to pass | A run points TEMP at a folder beside its worktree (REQ-T06-31), so it would measure the wrong volume |

**Trade-off:** The gates of the group run, the start rule and the board keep the default, since their files belonged to other tickets.

**Revisit when:** Those gates are changed by their own tickets.

## <a id="d6"></a>📜 D6: Where the 10 percent thresholds live

**Chosen:** Constants of the machine reading model, no configuration key · **Where:** [`src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/reading.py:47-48`](../../../src/hscaffold/model/engine/orchestrator/run/progress/machine/reading/reading.py#L47-L48) · **Source:** K36, K37, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Constants on `MachineReading` | One definition read by the gate and the report; `core/` may not import `engine/` (D54) | A person cannot change them |
| A key of the orchestrator configuration | Adjustable per project | No specification asks for one, and the configuration file was held by another ticket |

**Trade-off:** Fixed thresholds.

**Revisit when:** A project needs another share.

## <a id="d7"></a>📜 D7: How far pull requests are read

**Chosen:** An abstract source of pull-request lines, with no Git host connected · **Where:** [`src/hscaffold/engine/orchestrator/run/progress/pull/source/source.py:19`](../../../src/hscaffold/engine/orchestrator/run/progress/pull/source/source.py#L19) · **Source:** plan (K21, K24)

| Option | For | Against |
| --- | --- | --- |
| ✅ Abstract source, none by default | No adapter is changed; the counting is tested with a stand-in host | `ticket status --watch` prints no pull-request section today |
| Connect the Git host adapters now | The person would see checks and conflicts | The adapters do not report conflicts, and reading a host is left to T9.31 |

**Trade-off:** Criteria 5 and 6 are shown only at the engine level.

**Revisit when:** T9.31, the pull-request watch.

## <a id="d8"></a>📜 D8: Where the review time is kept

**Chosen:** Two timed events in the ticket's progress file · **Where:** [`src/hscaffold/module/ticket/timing/review/review.py:150`](../../../src/hscaffold/module/ticket/timing/review/review.py#L150) · **Source:** plan (K23)

| Option | For | Against |
| --- | --- | --- |
| ✅ Events of the progress file | UC-F5-07 names that file for the review time | Times are stamped to the second, so a start in the same second as the last end reads as not open |
| Events of the run journal | Precise times and an order | The review happens after the run, and the use case names the progress file |

**Trade-off:** Second precision.

**Revisit when:** The follow-up about event order is taken.

## <a id="d9"></a>📜 D9: How `ticket status` asks Git for the common folder

**Chosen:** Run the async Git call in its own thread and event loop · **Where:** [`src/hscaffold/module/ticket/progress/status/status.py:110-126`](../../../src/hscaffold/module/ticket/progress/status/status.py#L110-L126) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ A thread with its own loop | The helper stays synchronous and works inside and outside a running loop | One thread for one short command |
| Make the helper and its callers async | No thread | `sources` and `record_stop` were pinned as synchronous methods by the plan |

**Trade-off:** A thread for each lookup.

**Revisit when:** The signatures can become asynchronous.

## <a id="d10"></a>📜 D10: The name of the method that opens a review

**Chosen:** `begin`, paired with `end` · **Where:** [`src/hscaffold/module/ticket/timing/review/review.py:131`](../../../src/hscaffold/module/ticket/timing/review/review.py#L131) · **Source:** plan change approved by the person on 2026-12-30

| Option | For | Against |
| --- | --- | --- |
| ✅ `begin` | The `runnable-lifecycle` convention refuses a method named `start` or `stop` | It differs from the `--start` flag |
| `start` | Matches the flag | The convention test fails, and the rule is not to be exempted |

**Trade-off:** A small mismatch of words.

**Revisit when:** Not expected.

## <a id="d11"></a>📜 D11: The help of the references argument of `ticket status`

**Chosen:** Its own constant that offers ticket ids only · **Where:** [`src/hscaffold/command/ticket/ticket.py:65-67`](../../../src/hscaffold/command/ticket/ticket.py#L65-L67) · **Source:** FIX-K26+K41+K13

| Option | For | Against |
| --- | --- | --- |
| ✅ A separate `TICKET_REFS_HELP` | The help states exactly what the command accepts | One more help constant |
| Make `status` expand epics and phases | Same refs as `plan`, `approve` and `run` | It goes beyond the plan and the command line interface I-T01-01 |
| Reword the shared `REFS_HELP` | One constant | It could not fit all four commands |

**Trade-off:** A second constant.

**Revisit when:** `status` learns to expand groups.

## <a id="d12"></a>📜 D12: How the new help is tested

**Chosen:** Flatten the printed help, then assert what it says and what it must not say · **Where:** [`tests/command/ticket/ticket/test_status.py`](../../../tests/command/ticket/ticket/test_status.py) · **Source:** FIX-K26+K41+K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Check the flattened output | Tests what the person reads, whatever the line wrapping | Checks only the named words |
| Compare the whole help block | Catches any change | The manual transcript test already does it |
| Assert on the constant | Very simple | Says nothing about what is printed |

**Trade-off:** A narrow assertion.

**Revisit when:** The manual test stops comparing help blocks.

## <a id="d13"></a>📜 D13: How to correct four false claims of the module README

**Chosen:** Reword the sentences in place, keeping the paragraphs · **Where:** [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) · **Source:** K29

| Option | For | Against |
| --- | --- | --- |
| ✅ Reword in place | Keeps the README's shape and requirement links | Longer wording, some lines past the wrap width |
| Remove the Watching and timing paragraph | Shorter | The README would no longer describe the feature (TKT-29) |

**Trade-off:** More verbose text.

**Revisit when:** The README is next restructured.

## <a id="d14"></a>📜 D14: How the README describes `moments` and the launch and end events

**Chosen:** `moments` as a progress-file reader used only by the review timer; launch and end as journal events only · **Where:** [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) · **Source:** K29

| Option | For | Against |
| --- | --- | --- |
| ✅ Follow the code | Accurate | The placement of launches and ends in the report is no longer described as coming from `moments` |
| Keep the brief's wording | Matches the plan | It says the report places launches and ends from the progress file, which the code does not do |

**Trade-off:** A departure from the brief.

**Revisit when:** The report starts reading those times.

## <a id="d15"></a>📜 D15: How the manual presents the status options

**Chosen:** A bullet list under the prose, each option named once · **Where:** [`docs/manual/f05-tickets.md`](../../../docs/manual/f05-tickets.md) · **Source:** K41

| Option | For | Against |
| --- | --- | --- |
| ✅ Bullet list | Easy to scan for a command with several options | Departs from the prose style of the single-option sections |
| Prose only | Matches the approve and run sections | Harder to scan |
| A table | Compact | No reason given beyond being another layout: open point |

**Trade-off:** A small inconsistency of style.

**Revisit when:** The page adopts one layout.

## <a id="d16"></a>📜 D16: How the manual's group help stays true

**Chosen:** Keep the `ticket --help` block as the command prints it and update the count to eight · **Where:** [`docs/manual/f05-tickets.md:220`](../../../docs/manual/f05-tickets.md#L220) · **Source:** K41

| Option | For | Against |
| --- | --- | --- |
| ✅ Update the block and the count | The reader sees the same list as the command; the manual test compares the block | The count is kept in step by hand |
| Leave the count at six | No edit to prose | The sentence would be false |
| Describe `review` and `status` only in the group section | Less text | The intro would not name them |

**Trade-off:** A hand-kept count.

**Revisit when:** A new sub-command is added.

## 🧐 Assumptions behind the choices

None.
