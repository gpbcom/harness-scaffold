# 🎫 T9.42: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A guard of a tool with a fail-closed form refuses when it fails or times out, and a tool without one is a reported lack (criteria 1 and 2 of [TICKET.md](TICKET.md), [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- The commands block holds at most ten lines of commands and done, and carries the untrusted-content line ([REQ-T13-13](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md), [REQ-T08-09](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
- A rule set over a tool's cap is refused with file, size and cap, never cut silently ([BR-F7-02](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
- A project with no capped tool keeps today's budget ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The person's overrides still apply after an upgrade (criterion 8 of [TICKET.md](TICKET.md)).
- Layers only import downwards, a folder holds at most five Python files, and similar logic is written once ([`AGENT.md`](../../../AGENT.md)).
- The budget measure takes under 1 second and the shipped templates generate in under 5 seconds ([performance](../../specs/05-non-functional/performance.md#measure)). No measurement of these two was made for this ticket beyond the test suite.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Which bytes a cap holds | All session files against the smallest cap | Each tool's own files against its own cap | Other tools' files count against Codex's cap |
| [📜 D2](#d2) | Over a cap | Refuse in the budget | Cut the rules to the cap | The person must shorten the rules |
| [📜 D3](#d3) | Where the commands block comes from | A marked block placed by the engine | Edit each instruction template | A second marker pair in each file |
| [📜 D4](#d4) | Where the fail-closed form lives | On each hook mapping, with its own lack method | Add it to `hook_lacks()` | Two places report lacks of hooks |
| [📜 D5](#d5) | Which hooks fail closed | Guards only, key last | Every hook | Other hooks still let the session go on |
| [📜 D6](#d6) | Wording of the done check | `hscaffold ticket run <ID>` | Not named in the sources | The wording is an assumption to confirm |
| [📜 D7](#d7) | How a cap is carried | A frozen `SessionCap` model | A plain dictionary | A model, exceptions and a folder more |
| [📜 D8](#d8) | How the refusal is reported | A new finding kind | Reuse the session finding | One more enum member and report case |
| [📜 D9](#d9) | The Codex cap value | 32,768 bytes, marked proposed | Wait for the vendor check | It may need correcting |
| [📜 D10](#d10) | Picking the binding cap | `min()` with a default | Filter then minimum, or a loop | None of note |
| [📜 D11](#d11) | Session limit property | Computed from limit and caps | Derive from `binding_cap` | Caps scanned twice |
| [📜 D12](#d12) | Placing the marked span | Own `place()` | Share with `RuleLayout` | Logic written twice |
| [📜 D13](#d13) | Base class for the renderer | None | A generic renderer base | Departs from the shared-method-name rule |
| [📜 D14](#d14) | When the block is built | Only if a target file exists | Build first | An invalid pack goes unreported there |
| [📜 D15](#d15) | Packs of the default renderer | The step's own packs | Its own new set | An injected renderer keeps its packs |
| [📜 D16](#d16) | Where setup places the block | After templates, before rules | Inside the templates, or after rules | No manifest origin of its own |
| [📜 D17](#d17) | Each tool once | Check the result list | A separate set | Linear scan |
| [📜 D18](#d18) | Logging a refusal | A WARNING with sizes and path | The final INFO only | One more log line |
| [📜 D19](#d19) | Logging the guard lack | WARNING with the tool id | Full text, or nothing when fine | Full text only in the `Lack` |
| [📜 D20](#d20) | Where the line count lives | A class of its own | Inside `Doctor` | One more file and folder |
| [📜 D21](#d21) | An adapter that cannot list files | Count the layout file only | Let the error through | Some files go uncounted |
| [📜 D22](#d22) | Listing the files | Private `_paths` with `dict.fromkeys` | Inline loop, or a set | One more method |
| [📜 D23](#d23) | The upgrade render change | Reuse the first attempt's patch | Rewrite it | None of note |
| [📜 D24](#d24) | Flaky speed test | CPU time, same limit | CI margin, or run apart | The test is weaker |
| [📜 D25](#d25) | Reading the templates | Public helpers over one walk | Parse again in the test | Two more methods |
| [📜 D26](#d26) | What `guard_entries` returns | The parsed objects | Copies from a path | Caller reads the file |
| [📜 D27](#d27) | Malformed templates | Assert each shape | Skip, or cast | A few more lines |
| [📜 D28](#d28) | Expected form per tool | Pinned in the test | Skips only | Values repeated |
| [📜 D29](#d29) | Losing the setting | Remove one entry at a time | All at once | More suite calls |
| [📜 D30](#d30) | Reaching shipped mappings | `HookContract().discover()` | Repeat the registry loop | Unit test depends on the contract helper |
| [📜 D31](#d31) | Expected lack text | Literals in the test | Read the constant | Wording in two places |
| [📜 D32](#d32) | `hook_lacks()` unchanged | Compare two stand-ins | Fixed list again | Relies on another test for content |
| [📜 D33](#d33) | Tools without a cap | Parametrise over all others | Name gemini and cursor | A new cap needs test edits |
| [📜 D34](#d34) | Codex never cut | A separate guard test | Combine assertions | A test that passed early |
| [📜 D35](#d35) | Missing field assertion | Own or pydantic error, matched by field | Own only | Slightly looser |
| [📜 D36](#d36) | New label test | A method of its own | Add a parametrise pair | One more method |
| [📜 D37](#d37) | Comparing caps | By their fields | Import `SessionCap` | Result class not asserted |
| [📜 D38](#d38) | Testing rule check | `RuleCheck` in process, empty index | Full project or child process | Not exercised beside an index |
| [📜 D39](#d39) | Boundaries | 32,768 and 32,769, and equal budget | 40,000 only | Some cases passed early |
| [📜 D40](#d40) | No-command packs | The shipped generic pack | A stand-in registered class | Depends on the pack |
| [📜 D41](#d41) | Several silent languages | Stand-ins of another folder | A new file, or untested | Coupled folders |
| [📜 D42](#d42) | Expected command lines | Literal lines | Build from packs | Sensitive to pack changes |
| [📜 D43](#d43) | Doctor test adapters | Real classes, absent executable | Default lookup, or echo adapter | Registry loading not exercised |
| [📜 D44](#d44) | Files over 200 lines | Two paths parametrised | Only the Claude file | One more case |
| [📜 D45](#d45) | Negative guard test | Also assert the tool was examined | Absence only | None of note |
| [📜 D46](#d46) | Expected commands in setup | Computed from real packs | Hard-coded | Repeats the Check selection |
| [📜 D47](#d47) | Block texts in setup tests | Literals | Import the constants | Change in two places |
| [📜 D48](#d48) | Override cases | Extending and replacing | Replacing only | A test that passed early |
| [📜 D49](#d49) | Upgrade preview test | Real upgrade, dry run | Echo adapter, or render only | Own setup code |
| [📜 D50](#d50) | Settings test | Branch on `guard-` | A column, or separate test | One branch in the test |
| [📜 D51](#d51) | Expected text in upgrade tests | Built with `CommandRender` | Literal or markers only | Helper duplicated |
| [📜 D52](#d52) | Lack in adapter READMEs | Prose paragraph | Table row only | Longer section |
| [📜 D53](#d53) | Codex cap in its README | A Rule size section | In the lacks table | One more heading |
| [📜 D54](#d54) | Conf hook table | Text in Claude cells | A new column | State read from text |
| [📜 D55](#d55) | Contract README | A sixth list item | A new section | Tree not updated |
| [📜 D56](#d56) | Bounds in the interface page | Three bullets under Lacks | A section or table | Bounds sit under Lacks |
| [📜 D57](#d57) | Block in the rule README | In the byte budget section | Own section | Harder to find |
| [📜 D58](#d58) | Caps in the rule README | Bullets and a step | Diagram and prose, or table | None of note |
| [📜 D59](#d59) | `SessionCap` in the model README | List item and table row | Own section, or no row | Detail only in the list |
| [📜 D60](#d60) | Budget in the configuration page | Under rules | New subsection | A longer section |
| [📜 D61](#d61) | Doctor warnings in the lifecycle README | Bullets in Doctor | Subsection or table row | Less easy to find |
| [📜 D62](#d62) | Render order in two READMEs | Prose | Diagram | None of note |
| [📜 D63](#d63) | Component table and tree | Add the length folder | Leave unchanged | Two lines to maintain |
| [📜 D64](#d64) | Length sample line | Name adapter and count | Change the code | Sample less readable |
| [📜 D65](#d65) | Guard warning in the README | Say what the line carries | Change the doctor line | Replacement not shown |

## <a id="d1"></a>📜 D1: Which bytes a cap holds

**Chosen:** all the session files of the chosen tools against the smallest cap · **Where:** [`src/hscaffold/model/module/rule/budget/measure/measure.py:198-219`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py#L198-L219) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Smallest cap over everything | It is what BR-F7-02 and criterion 6 of [TICKET.md](TICKET.md) say, and the plan calls it the conservative reading | Files Codex may not load count against its cap |
| Each tool's files against its own cap | Closer to what each tool loads | It departs from the wording of the specification |

**Trade-off:** a project with several tools may be refused earlier than Codex itself would truncate.

**Revisit when:** the specification is changed to hold each tool apart.

## <a id="d2"></a>📜 D2: What happens over a cap

**Chosen:** the budget refuses; Codex's `BYTES_MAX` stays `None` · **Where:** [`src/hscaffold/extension/adapter/ai/codex/rule/layout.py:26-27`](../../../src/hscaffold/extension/adapter/ai/codex/rule/layout.py#L26-L27) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse with file, bytes and cap | Criterion 5 asks it, and nothing is lost unseen | `rule check` fails until the rules shrink |
| Set `BYTES_MAX` so the renderer cuts | The file would always fit | Criterion 5 says never cut silently |

**Trade-off:** more work for the person, no hidden loss.

**Revisit when:** the specification accepts a reported cut.

## <a id="d3"></a>📜 D3: Where the commands block comes from

**Chosen:** a marked block placed by `CommandRender` in instruction files and rule layout files · **Where:** [`src/hscaffold/module/rule/render/command/command.py:189-227`](../../../src/hscaffold/module/rule/render/command/command.py#L189-L227) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Engine-placed marked block | Covers every file with one code path, and the instruction templates are not edited | Another pair of markers |
| Add the lines to each instruction template | The text is visible in the template | Rule layout files are not templates of that kind, and each template would repeat the lines |

**Trade-off:** global-scope files get no project commands.

**Revisit when:** a tool needs the commands worded differently.

## <a id="d4"></a>📜 D4: Where the fail-closed form lives

**Chosen:** `FAIL_CLOSED` on each mapping and a separate `fail_closed_lack()` · **Where:** [`src/hscaffold/extension/adapter/ai/hook.py:227-239`](../../../src/hscaffold/extension/adapter/ai/hook.py#L227-L239) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate method | `hook_lacks()` stays unchanged, and the doctor and contract read one constant | Two places give lacks of the hooks |
| Append to `hook_lacks()` | One list of lacks | Changes what existing tests of the list expect |

**Trade-off:** a caller that reads only `hook_lacks()` misses this one.

**Revisit when:** another reader of lacks needs it.

## <a id="d5"></a>📜 D5: Which hooks fail closed, and where the key sits

**Chosen:** `"onFailure": "block"` as the last key of each guard item only · **Where:** [`src/hscaffold/conf/templates/adapter/ai/claude/settings.json:24`](../../../src/hscaffold/conf/templates/adapter/ai/claude/settings.json#L24) · **Source:** task K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Guards only, after `timeout` | Existing key order kept; format, check, sync and notify hooks do not block | None of note |
| Before `timeout` | Same effect | Reorders nothing useful |
| Every hook | Uniform | A failing formatter would block the session |

**Trade-off:** only guards are protected.

**Revisit when:** a new hook must block on failure.

## <a id="d6"></a>📜 D6: Wording of the done check and of done

**Chosen:** "Done check: `hscaffold ticket run <ID>` ..." and "Done means the done check passes: every check of its verdict file is green." · **Where:** [`src/hscaffold/module/rule/render/command/command.py:50-52`](../../../src/hscaffold/module/rule/render/command/command.py#L50-L52) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ These wordings | The plan ties done to the verdict file (REQ-T06-12) | No source names a command a person runs as the done check |
| Another wording | Could be exact once known | None is named anywhere |

**Trade-off:** open point. The plan asks the person to confirm both lines.

**Revisit when:** the person corrects them, or the engine names the command.

## <a id="d7"></a>📜 D7: How a cap is carried

**Chosen:** a frozen `SessionCap` model held in `BudgetMeasure.caps` · **Where:** [`src/hscaffold/model/module/rule/budget/cap/cap.py:16-31`](../../../src/hscaffold/model/module/rule/budget/cap/cap.py#L16-L31) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ A model | [`AGENT.md`](../../../AGENT.md) wants Pydantic models and forbids a public method returning a raw dictionary | A new folder, model and exceptions |
| A dictionary of tool to bytes | Shorter | Forbidden as a public return, and loses the path |

**Trade-off:** more code for a typed value.

**Revisit when:** not expected.

## <a id="d8"></a>📜 D8: How the refusal is reported

**Chosen:** a new `BUDGET_CAP_EXCEEDED` kind, in place of the session finding when a cap binds · **Where:** [`src/hscaffold/module/rule/budget/budget.py:259-275`](../../../src/hscaffold/module/rule/budget/budget.py#L259-L275) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ New kind | The subject names the tool and its cap, and the finding names the largest file | One more enum member and `match` case |
| Reuse `BUDGET_SESSION_EXCEEDED` | No enum change | The person could not tell a tool cap from their own budget |

**Trade-off:** when the project budget is at or below the cap, the old finding is given.

**Revisit when:** both should be reported together.

## <a id="d9"></a>📜 D9: The value of the Codex cap

**Chosen:** 32,768 bytes, noted as proposed · **Where:** [`src/hscaffold/extension/adapter/ai/codex/rule/layout.py:16-21`](../../../src/hscaffold/extension/adapter/ai/codex/rule/layout.py#L16-L21) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Take the specification's proposed value | REQ-T13-13 gives it, and the plan asks the person to confirm it | It was not checked against the vendor's page in the ticket's evidence |
| Hold the ticket until checked | Certain | Delays the rest of the ticket |

**Trade-off:** open point until confirmed.

**Revisit when:** the vendor's page gives another value.

## <a id="d10"></a>📜 D10: Picking the binding cap

**Chosen:** `min()` with `default=None`, then compare with the limit · **Where:** [`src/hscaffold/model/module/rule/budget/measure/measure.py:215`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py#L215) · **Source:** task K12

| Option | For | Against |
| --- | --- | --- |
| ✅ `min()` | One expression; the first item wins a tie, which gives list order | The comparison is a second step |
| Filter below the limit first | Same result | Two passes |
| Explicit loop | Visible | Longer |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d11"></a>📜 D11: The session limit property

**Chosen:** computed from the limit and every cap · **Where:** [`src/hscaffold/model/module/rule/budget/measure/measure.py:198-206`](../../../src/hscaffold/model/module/rule/budget/measure/measure.py#L198-L206) · **Source:** task K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Direct minimum | Follows the interface's definition, no `None` branch | Caps scanned by two properties |
| Derive from `binding_cap` | One scan | Needs a branch |

**Trade-off:** a tiny repeated scan.

**Revisit when:** not expected.

## <a id="d12"></a>📜 D12: Placing the marked span

**Chosen:** `CommandRender.place` is its own · **Where:** [`src/hscaffold/module/rule/render/command/command.py:162-187`](../../../src/hscaffold/module/rule/render/command/command.py#L162-L187) · **Source:** task K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Own method | No file outside the task touched | The replacement is written twice, against "similar logic is written once" |
| Subclass `RuleLayout` | Reuses `place` | Needs a tool ID, a path and a frame that mean nothing here |
| Shared marked-span base | Meets the rule | Touches files outside the task |

**Trade-off:** duplication, listed as a follow-up in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** a third marked span appears, or the follow-up is taken.

## <a id="d13"></a>📜 D13: A base class for the renderer

**Chosen:** none, though `lines`, `renderings` and `place` are shared names · **Where:** [`src/hscaffold/module/rule/render/command/command.py:113`](../../../src/hscaffold/module/rule/render/command/command.py#L113) · **Source:** task K14

| Option | For | Against |
| --- | --- | --- |
| ✅ No base | The signatures differ and the interface fixes them | Departs from the review-only rule on shared method names |
| Generic renderer base | Meets the rule | Would add little |

**Trade-off:** a rule kept by review is not met.

**Revisit when:** the signatures converge.

## <a id="d14"></a>📜 D14: When the block is built

**Chosen:** only when a target file is among the texts · **Where:** [`src/hscaffold/module/rule/render/command/command.py:217-221`](../../../src/hscaffold/module/rule/render/command/command.py#L217-L221) · **Source:** task K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Build late | No pack is loaded for nothing | An invalid pack is not reported by `renderings()` then |
| Build first | Always validates packs | Loads packs needlessly |

**Trade-off:** later detection of a bad pack in that case.

**Revisit when:** packs must be validated on every render.

## <a id="d15"></a>📜 D15: The packs of the default renderer

**Chosen:** `CommandRender(self.packs)` · **Where:** [`src/hscaffold/module/setup/generation/step/file/file.py:88`](../../../src/hscaffold/module/setup/generation/step/file/file.py#L88) · **Source:** task K15, interface

| Option | For | Against |
| --- | --- | --- |
| ✅ The step's packs | The files and the block read one pack set | An injected renderer keeps its own packs |
| A new set | Independent | Could differ from the step's |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d16"></a>📜 D16: Where setup places the block

**Chosen:** a separate loop after the templates and before the rules, with no origins entry · **Where:** [`src/hscaffold/module/setup/generation/step/file/file.py:305-307`](../../../src/hscaffold/module/setup/generation/step/file/file.py#L305-L307) · **Source:** task K15, interface

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate loop | The rules' limit counts the block, and overrides merge last | A path keeps its template's id in the manifest |
| Inside each adapter's templates | Visible | Repeats it per adapter |
| After the rules | Simple | The rules' limit would not count it |

**Trade-off:** the manifest does not name the block.

**Revisit when:** the block needs its own drift tracking.

## <a id="d17"></a>📜 D17: Each tool once in the caps

**Chosen:** check the tool IDs already in the result · **Where:** [`src/hscaffold/module/rule/budget/budget.py:229`](../../../src/hscaffold/module/rule/budget/budget.py#L229) · **Source:** task K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Scan the list | No extra state; holds even if the configuration repeats a tool | Linear, on a very small list |
| A set of seen IDs | Constant lookup | More state |
| Trust the lookup | Shortest | Does not guarantee it |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d18"></a>📜 D18: Logging a refusal

**Chosen:** a WARNING with sizes and the largest path · **Where:** [`src/hscaffold/module/rule/budget/budget.py:262`](../../../src/hscaffold/module/rule/budget/budget.py#L262) · **Source:** task K13

| Option | For | Against |
| --- | --- | --- |
| ✅ WARNING | [`AGENT.md`](../../../AGENT.md) uses WARNING for a degraded result | One more line |
| Only the INFO count | Quieter | The cause is not logged |

**Trade-off:** one more log line.

**Revisit when:** not expected.

## <a id="d19"></a>📜 D19: Logging the guard lack

**Chosen:** WARNING with the tool id, DEBUG when the tool fails closed · **Where:** [`src/hscaffold/extension/adapter/ai/hook.py:234-238`](../../../src/hscaffold/extension/adapter/ai/hook.py#L234-L238) · **Source:** task K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Id only | Short, and the text is in the returned `Lack` | Log readers do not see the replacement |
| Full text in the log | Self-contained | Long line |
| No log when fine | Quieter | [`AGENT.md`](../../../AGENT.md) asks a method of several statements to log |

**Trade-off:** brevity over detail.

**Revisit when:** support needs the text in logs.

## <a id="d20"></a>📜 D20: Where the line count lives

**Chosen:** a class `InstructionLength` in its own folder, injected into `Doctor` · **Where:** [`src/hscaffold/module/lifecycle/doctor/length/length.py:21`](../../../src/hscaffold/module/lifecycle/doctor/length/length.py#L21) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Own class | Same shape as the doctor's other checks | A folder and a file more |
| Methods in `Doctor` | No new file | Grows a long class, against one class per entity |

**Trade-off:** more files.

**Revisit when:** not expected.

## <a id="d21"></a>📜 D21: An adapter that cannot list its files

**Chosen:** catch `SEError` and count the layout's file only · **Where:** [`src/hscaffold/module/lifecycle/doctor/length/length.py:67-72`](../../../src/hscaffold/module/lifecycle/doctor/length/length.py#L67-L72) · **Source:** task K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Fall back | The doctor never stops on a bad pack | Other files go uncounted, with only a WARNING log |
| Let the error through | Nothing hidden | The whole diagnosis stops |
| Skip the adapter | Simple | Counts even less |

**Trade-off:** a partial count.

**Revisit when:** the doctor should report the failure as a check.

## <a id="d22"></a>📜 D22: Listing the files to count

**Chosen:** a private `_paths` with `dict.fromkeys` · **Where:** [`src/hscaffold/module/lifecycle/doctor/length/length.py:52-73`](../../../src/hscaffold/module/lifecycle/doctor/length/length.py#L52-L73) · **Source:** task K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Helper, ordered | Stable report order, short `checks()` | One more method |
| Inline loop | One method | Longer `checks()` |
| A set | Removes duplicates | Unstable order |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d23"></a>📜 D23: The upgrade render change

**Chosen:** reuse the first attempt's patch after checking it · **Where:** [`src/hscaffold/module/lifecycle/upgrade/render/render.py:92`](../../../src/hscaffold/module/lifecycle/upgrade/render/render.py#L92) · **Source:** task K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | It already matched the interface | Relies on that check |
| Rewrite | Fresh | Same result for more work |

**Trade-off:** none of note. Round 2 of the review restored the formatting of one method of this file.

**Revisit when:** not expected.

## <a id="d24"></a>📜 D24: The speed test that failed under load

**Chosen:** `time.process_time`, keeping the 10 s limit · **Where:** [`tests/module/spec/contradiction/search/test_speed.py:36-41`](../../../tests/module/spec/contradiction/search/test_speed.py#L36-L41) · **Source:** fix task

| Option | For | Against |
| --- | --- | --- |
| ✅ CPU time | Waiting for a CPU no longer counts; the figure is unchanged | NFR-PERF-03 is elapsed time; disk waits and child processes are not counted |
| Raise the limit to 15 s | The 50 percent CI margin of [performance](../../specs/05-non-functional/performance.md#measure) | Changes the figure |
| Best of several runs | Stays elapsed time | Slower |
| Run speed tests apart | Keeps the measure | Needs files outside the task |

**Trade-off:** a weaker test, outside this ticket's subject. CPU time can still rise on a busy machine, and the other speed tests still use elapsed time.

**Revisit when:** now: the first follow-up of [EXPLAIN.md](EXPLAIN.md) asks to undo it if possible.

## <a id="d25"></a>📜 D25: Reading the templates in the contract

**Chosen:** public `template_paths` and `guard_entries` over one walk that `_calls` shares · **Where:** [`tests/contract/hook/contract.py:265-277`](../../../tests/contract/hook/contract.py#L265-L277) · **Source:** task K03

| Option | For | Against |
| --- | --- | --- |
| ✅ One walk | The Claude and Cursor shapes are read in one place | Two more methods |
| Parse again in the test | No change to the contract | Second reader of the shapes |
| A second walker for guards | Focused | Same duplication |

**Trade-off:** a larger contract class.

**Revisit when:** a third settings shape appears.

## <a id="d26"></a>📜 D26: What `guard_entries` returns

**Chosen:** the entry objects inside the parsed content · **Where:** [`tests/contract/hook/contract.py:270`](../../../tests/contract/hook/contract.py#L270) · **Source:** task K03

| Option | For | Against |
| --- | --- | --- |
| ✅ The objects | A test can change one and write the content back | The caller reads the file |
| Take a path, return copies | Simpler to call | The test could not mutate the content |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d27"></a>📜 D27: Malformed templates in the contract

**Chosen:** `isinstance` assertions that name the bad part · **Where:** [`tests/contract/hook/contract.py:100-118`](../../../tests/contract/hook/contract.py#L100-L118) · **Source:** task K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Assert | A bad template still fails; dictionaries stay the parsed objects | A few more lines |
| Skip with filters | Shorter | Hooks ignored while the suite passes |
| `typing.cast` or ignore comment | Quiets mypy | Checks nothing |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d28"></a>📜 D28: Expected fail-closed value per tool

**Chosen:** pinned in the contract test · **Where:** [`tests/contract/hook/failure/test_failure.py:41-53`](../../../tests/contract/hook/failure/test_failure.py#L41-L53) · **Source:** task K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Pin | A mapping left at `None` by mistake cannot pass through skips | Values repeated |
| Skips driven by `FAIL_CLOSED` | No repetition | That mistake passes |

**Trade-off:** edit the test when a tool changes.

**Revisit when:** a tool gains or loses a form.

## <a id="d29"></a>📜 D29: Testing a template that loses the setting

**Chosen:** remove the key from one guard entry at a time, in every template, after checking the unchanged copy passes · **Where:** [`tests/contract/hook/failure/test_failure.py:80-99`](../../../tests/contract/hook/failure/test_failure.py#L80-L99) · **Source:** task K03

| Option | For | Against |
| --- | --- | --- |
| ✅ One at a time | Catches a check that reads only the first entry or template | More suite calls |
| Strip every entry at once | Fewer calls | Misses that fault |

**Trade-off:** slower test.

**Revisit when:** the templates grow enough to slow it.

## <a id="d30"></a>📜 D30: Reaching the shipped mappings in the unit test

**Chosen:** `HookContract().discover()` · **Where:** [`tests/extension/adapter/ai/hook/test_failure.py:65`](../../../tests/extension/adapter/ai/hook/test_failure.py#L65) · **Source:** task K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Contract helper | No duplicated discovery | Depends on a helper another task extended |
| Repeat the registry loop | Self-contained | Duplication |

**Trade-off:** a cross-folder dependency.

**Revisit when:** the helper changes shape.

## <a id="d31"></a>📜 D31: Expected text of the lack

**Chosen:** literals on the test class · **Where:** [`tests/extension/adapter/ai/hook/test_failure.py:20-21`](../../../tests/extension/adapter/ai/hook/test_failure.py#L20-L21) · **Source:** task K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals | A wrong text in the source is caught | Wording in two places |
| Read `FAIL_CLOSED_LACK` | One place | The test would agree with any text |

**Trade-off:** two edits per wording change.

**Revisit when:** not expected.

## <a id="d32"></a>📜 D32: Showing `hook_lacks()` is unchanged

**Chosen:** compare a mapping with and without a form, and check absence from the list · **Where:** [`tests/extension/adapter/ai/hook/test_failure.py:46-51`](../../../tests/extension/adapter/ai/hook/test_failure.py#L46-L51) · **Source:** task K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Compare | Does not repeat the list another test owns | Relies on that test for the content |
| Assert the list again | Self-contained | Duplication |

**Trade-off:** as chosen.

**Revisit when:** the other test is removed.

## <a id="d33"></a>📜 D33: Which tools must declare no cap or limit

**Chosen:** parametrise over every registered tool but the allowed one · **Where:** [`tests/extension/adapter/ai/layout/test_cap.py:46-56`](../../../tests/extension/adapter/ai/layout/test_cap.py#L46-L56) · **Source:** task K01

| Option | For | Against |
| --- | --- | --- |
| ✅ All others | A new adapter is covered and a failure names the tool | A new vendor cap needs a test edit on purpose |
| Name gemini and cursor | Explicit | New tools not covered |
| Compare the set of capping tools with codex | One test | Failure does not name the case as clearly |

**Trade-off:** deliberate edits.

**Revisit when:** a second tool documents a cap.

## <a id="d34"></a>📜 D34: Guarding that Codex is never cut

**Chosen:** a separate test that `BYTES_MAX` is `None` · **Where:** [`tests/extension/adapter/ai/layout/test_cap.py:30-31`](../../../tests/extension/adapter/ai/layout/test_cap.py#L30-L31) · **Source:** task K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate | One assertion per test, and the rule is named | Passed before the implementation |
| Combine with the 32,768 assertion | One test | Mixes two rules |

**Trade-off:** as chosen.

**Revisit when:** not expected.

## <a id="d35"></a>📜 D35: Asserting a missing `SessionCap` field

**Chosen:** the field's exception or `ValidationError`, matched by field name · **Where:** [`tests/model/module/rule/budget/cap/test_cap.py:34-35`](../../../tests/model/module/rule/budget/cap/test_cap.py#L34-L35) · **Source:** task K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Either | Holds for both implementations and follows an existing repository precedent | Looser |
| Own exception only | Strict | Forces a model validator the interface does not describe |
| `ValidationError` only | Simple | Refuses an implementation raising its own |

**Trade-off:** looseness.

**Revisit when:** the model gains a model validator.

## <a id="d36"></a>📜 D36: Testing the new label

**Chosen:** its own test method · **Where:** [`tests/model/module/rule/test_enums.py:111-112`](../../../tests/model/module/rule/test_enums.py#L111-L112) · **Source:** task K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Own method | The file still loaded before the member existed | One more method |
| A new parametrise pair | Consistent | The whole file failed to collect in wave 1 |

**Trade-off:** slight inconsistency.

**Revisit when:** it can be folded into the list now the member exists.

## <a id="d37"></a>📜 D37: Comparing caps in the budget test

**Chosen:** by tool, path and bytes, without importing `SessionCap` · **Where:** [`tests/module/rule/budget/cap/test_cap.py:48-55`](../../../tests/module/rule/budget/cap/test_cap.py#L48-L55) · **Source:** task K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Fields | Collection works before the model exists | The result's class is not asserted |
| Import and compare objects | Stricter | The budget test run would not collect in wave 1 |

**Trade-off:** weaker type check.

**Revisit when:** any later edit of the test.

## <a id="d38"></a>📜 D38: Testing that `rule check` shows the refusal

**Chosen:** `RuleCheck` in process on a project with no rules index · **Where:** [`tests/module/rule/budget/cap/test_cap.py:115-123`](../../../tests/module/rule/budget/cap/test_cap.py#L115-L123) · **Source:** task K05

| Option | For | Against |
| --- | --- | --- |
| ✅ In process, empty index | Short; the last line proves the cap is the only finding | Not exercised beside a non-empty index |
| A full rules project | Realistic | Much more setup |
| The command as a child process | Includes the command layer | Slower |

**Trade-off:** less realism.

**Revisit when:** the index and the cap interact.

## <a id="d39"></a>📜 D39: Boundary cases

**Chosen:** 32,768 and 32,769 bytes, and a budget equal to the cap · **Where:** [`tests/module/rule/budget/cap/test_cap.py:70-75`](../../../tests/module/rule/budget/cap/test_cap.py#L70-L75) · **Source:** task K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Boundaries, with [`tests/module/rule/budget/cap/test_cap.py:94-102`](../../../tests/module/rule/budget/cap/test_cap.py#L94-L102) | Catches off-by-one and a non-strict `binding_cap` | A few cases passed before the feature |
| Only 40,000 bytes | Just the brief | Misses the edge |

**Trade-off:** more cases.

**Revisit when:** not expected.

## <a id="d40"></a>📜 D40: Testing a pack with no command

**Chosen:** the shipped generic pack with a bare entry or declared commands · **Where:** [`tests/module/rule/render/command/test_command.py:75-86`](../../../tests/module/rule/render/command/test_command.py#L75-L86) · **Source:** task K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Real pack | No extra file | Depends on the generic pack declaring nothing for a bare entry |
| A stand-in registered class | Independent | More code |

**Trade-off:** coupling to a pack.

**Revisit when:** the generic pack gains defaults.

## <a id="d41"></a>📜 D41: Joining several silent languages

**Chosen:** the stand-ins of the setup summary tests · **Where:** [`tests/module/rule/render/command/test_command.py:88-97`](../../../tests/module/rule/render/command/test_command.py#L88-L97) · **Source:** task K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | No new helper | Couples two test folders |
| New stand-in file | Independent | One more file |
| Leave untested | Less code | Only one shipped pack declares no command, so the join is never run |

**Trade-off:** coupling.

**Revisit when:** those stand-ins change.

## <a id="d42"></a>📜 D42: Expected command lines

**Chosen:** the literal lines of the python and typescript packs · **Where:** [`tests/module/rule/render/command/test_command.py:45-56`](../../../tests/module/rule/render/command/test_command.py#L45-L56) · **Source:** task K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals | Does not mirror the code under test | Breaks when a pack's command changes |
| Build from `pack.commands()` | Robust to packs | Mirrors the implementation |

**Trade-off:** maintenance.

**Revisit when:** pack commands change often.

## <a id="d43"></a>📜 D43: Adapters of the doctor guard test

**Chosen:** real adapter classes with an executable that does not exist, through `FixedLookup` · **Where:** [`tests/module/lifecycle/doctor/guard/test_guard.py:27-35`](../../../tests/module/lifecycle/doctor/guard/test_guard.py#L27-L35) · **Source:** task K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Real classes, absent program | Same on every machine | Registry loading not exercised here |
| Default lookup | Realistic | Would run installed tools |
| Echo adapter | Existing helper | Has no hook mapping |

**Trade-off:** less integration.

**Revisit when:** not expected.

## <a id="d44"></a>📜 D44: Which files the 201-line case covers

**Chosen:** parametrise over the Claude instruction file and the layout's rule index · **Where:** [`tests/module/lifecycle/doctor/length/test_length.py:45-49`](../../../tests/module/lifecycle/doctor/length/test_length.py#L45-L49) · **Source:** task K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Both | Covers the branch for the layout's path | One more case |
| Only the instruction file, as the brief lists | Smaller | Branch untested |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d45"></a>📜 D45: The no-warning guard case

**Chosen:** also assert the tool appears among the checks · **Where:** [`tests/module/lifecycle/doctor/guard/test_guard.py:52`](../../../tests/module/lifecycle/doctor/guard/test_guard.py#L52) · **Source:** task K07

| Option | For | Against |
| --- | --- | --- |
| ✅ With presence | The test cannot pass if the adapter was never examined | One more assertion |
| Absence only | Shorter | Can pass vacuously |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d46"></a>📜 D46: Expected commands in the setup test

**Chosen:** computed from the real packs and compared with parsed pairs · **Where:** [`tests/module/setup/generation/practice/test_instruction.py:67-80`](../../../tests/module/setup/generation/practice/test_instruction.py#L67-L80) · **Source:** task K08

| Option | For | Against |
| --- | --- | --- |
| ✅ From packs | A pack change needs no edit, and it does not use the code under test | Repeats the Check selection |
| Hard-code strings | Exact | Brittle |
| Call `CommandRender.lines` | Short | Tests the code with itself |

**Trade-off:** one rule repeated.

**Revisit when:** the Check names change.

## <a id="d47"></a>📜 D47: Markers and sentences in the setup tests

**Chosen:** literal strings; `CommandRender` not imported · **Where:** [`tests/module/setup/generation/practice/test_instruction.py:24-28`](../../../tests/module/setup/generation/practice/test_instruction.py#L24-L28) · **Source:** task K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Literals | Loaded before the class existed and pin the published text | Wording in two places |
| Use the class constants | One place | The file would not load in wave 1 |

**Trade-off:** two edits per change.

**Revisit when:** wording is confirmed and stable.

## <a id="d48"></a>📜 D48: Override cases

**Chosen:** an extending and a replacing override of the Claude instruction file; the upgrade test uses the extending one · **Where:** [`tests/module/setup/generation/practice/test_instruction.py:129-147`](../../../tests/module/setup/generation/practice/test_instruction.py#L129-L147), [`tests/module/lifecycle/upgrade/practice/test_preview.py:107-119`](../../../tests/module/lifecycle/upgrade/practice/test_preview.py#L107-L119) · **Source:** task K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Both forms | The extending one shows the override applied to changed text | The replacing test passed already |
| Replacing only | One test | Leaves the file unchanged in the preview, so it shows nothing |

**Trade-off:** as chosen.

**Revisit when:** not expected.

## <a id="d49"></a>📜 D49: The upgrade preview test

**Chosen:** a real `Upgrade` in dry run with real adapters · **Where:** [`tests/module/lifecycle/upgrade/practice/test_preview.py:69-91`](../../../tests/module/lifecycle/upgrade/practice/test_preview.py#L69-L91) · **Source:** task K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Real run | Covers real templates, the key-managed settings included | Its own small setup code |
| Echo adapter and `build_upgrade` | Reuses fixtures | Not the real templates |
| `ScopeRender` output only | Simple | Not the preview |

**Trade-off:** some repeated setup.

**Revisit when:** the upgrade helpers accept real adapters.

## <a id="d50"></a>📜 D50: The settings timeout test

**Chosen:** add `onFailure` to the expected entry when the name starts with `guard-` · **Where:** [`tests/extension/adapter/ai/claude/claude/settings/test_settings.py:89-91`](../../../tests/extension/adapter/ai/claude/claude/settings/test_settings.py#L89-L91) · **Source:** task K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Branch | Small; also asserts other hooks carry no extra key | A branch in a test |
| A column in the list | No branch | Larger diff |
| A separate test | Isolated | More code |

**Trade-off:** as chosen.

**Revisit when:** a guard is not named `guard-`.

## <a id="d51"></a>📜 D51: Expected text in the older upgrade tests

**Chosen:** build it with `CommandRender.block` and `place` · **Where:** [`tests/module/lifecycle/upgrade/upgrade/test_write.py:42-46`](../../../tests/module/lifecycle/upgrade/upgrade/test_write.py#L42-L46), [`tests/module/lifecycle/upgrade/upgrade/test_confirmation.py:40-44`](../../../tests/module/lifecycle/upgrade/upgrade/test_confirmation.py#L40-L44), [`tests/module/lifecycle/upgrade/render/test_scope_render.py:37-40`](../../../tests/module/lifecycle/upgrade/render/test_scope_render.py#L37-L40) · **Source:** task K16

| Option | For | Against |
| --- | --- | --- |
| ✅ Build with the class | Whole files still compared byte for byte, wording left to its own tests | Small helper duplicated |
| Paste the block | Independent | Wording repeated in three files |
| Assert prefix and markers | Short | Weaker |
| Shared helper | No duplication | The helper file was outside the task |

**Trade-off:** duplication.

**Revisit when:** a shared helper is added.

## <a id="d52"></a>📜 D52: The lack in the Codex and Gemini READMEs

**Chosen:** a prose paragraph saying `fail_closed_lack()` is kept apart from `hook_lacks()` · **Where:** [`src/hscaffold/extension/adapter/ai/codex/README.md:205-207`](../../../src/hscaffold/extension/adapter/ai/codex/README.md#L205-L207), [`src/hscaffold/extension/adapter/ai/gemini/README.md:280-283`](../../../src/hscaffold/extension/adapter/ai/gemini/README.md#L280-L283) · **Source:** task K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Paragraph | A reader sees the lack and its separation | A longer section |
| A lacks-table row only | Compact | Would not say it is apart |
| Only the interface page | One place | Not beside the adapter |

**Trade-off:** K18 also reported a row in each lacks table, but the diff of these two pages adds only the paragraphs.

**Revisit when:** the lacks tables are next edited.

## <a id="d53"></a>📜 D53: The Codex cap in its README

**Chosen:** a "Rule size" section · **Where:** [`src/hscaffold/extension/adapter/ai/codex/README.md:273-279`](../../../src/hscaffold/extension/adapter/ai/codex/README.md#L273-L279) · **Source:** task K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Own section | Accurate to the adapter's code | One more heading |
| In the lacks table | Compact | A cap is not a lack |
| Claim `rule check` enforces it | As the brief worded it | When K18 wrote, the code only declared the constant |

**Trade-off:** the section does not name `rule check`, although the budget now reads the constant.

**Revisit when:** the page is next edited.

## <a id="d54"></a>📜 D54: The fail-closed key in the conf hook table

**Chosen:** add `onFailure` `block` to the Claude Code cells · **Where:** [`src/hscaffold/conf/README.md:439-445`](../../../src/hscaffold/conf/README.md#L439-L445) · **Source:** task K18

| Option | For | Against |
| --- | --- | --- |
| ✅ In the cells | Small change | State read from text |
| A column for four tools | Scannable | Wider table |
| A separate table | Clear | More to maintain |

**Trade-off:** as chosen.

**Revisit when:** more tools gain a form.

## <a id="d55"></a>📜 D55: The contract suite in its README

**Chosen:** a sixth numbered item · **Where:** [`tests/contract/README.md:757-759`](../../../tests/contract/README.md#L757-L759) · **Source:** task K18

| Option | For | Against |
| --- | --- | --- |
| ✅ List item | Matches the existing list | The structure tree is not updated |
| A new section | More room | Longer page |
| A tree entry only | Minimal | Says nothing of the behaviour |

**Trade-off:** the tree is incomplete.

**Revisit when:** the page is next edited.

## <a id="d56"></a>📜 D56: The bounds in the interface page

**Chosen:** bullets in the Lacks section, saying `fail_closed_lack()` is not one of `hook_lacks()` · **Where:** [`docs/technical/interfaces/ai-tool.md:160-169`](../../../docs/technical/interfaces/ai-tool.md#L160-L169) · **Source:** task K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Under Lacks | Keeps the page's structure | Two of the constants are bounds, not lacks |
| A "Bounds" section | Clearer | New structure |
| A table | Compact | Little room for the conditions |

**Trade-off:** as chosen.

**Revisit when:** more bounds are added.

## <a id="d57"></a>📜 D57: The commands block in the rule README

**Chosen:** a paragraph in the byte budget section · **Where:** [`src/hscaffold/module/rule/README.md:121-131`](../../../src/hscaffold/module/rule/README.md#L121-L131) · **Source:** task K19

| Option | For | Against |
| --- | --- | --- |
| ✅ With the budget | Keeps together what the brief grouped | Harder to find |
| A top-level section | Visible | Splits the two |
| A README under render | Close to the code | Another page |

**Trade-off:** discoverability.

**Revisit when:** the block grows.

## <a id="d58"></a>📜 D58: The caps and refusal in the rule README

**Chosen:** bullets in Business logic and a step in The byte budget · **Where:** [`src/hscaffold/module/rule/README.md:556-566`](../../../src/hscaffold/module/rule/README.md#L556-L566) · **Source:** task K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Bullets and step | Each rule where a reader looks, in the requirement's wording | Said twice |
| Diagram and prose only | Shorter | Rules harder to find |
| A table of caps | Scannable | One row only today |

**Trade-off:** none of note.

**Revisit when:** a second tool has a cap.

## <a id="d59"></a>📜 D59: `SessionCap` in the model README

**Chosen:** a numbered item and a mention in the folder table · **Where:** [`src/hscaffold/model/module/rule/README.md:525-532`](../../../src/hscaffold/model/module/rule/README.md#L525-L532), [`src/hscaffold/model/module/rule/README.md:105`](../../../src/hscaffold/model/module/rule/README.md#L105) · **Source:** task K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Item and row | Table stays short | Detail only in the list |
| Own section | Room | Longer page |
| No row | Less change | Table incomplete |

**Trade-off:** none of note.

**Revisit when:** not expected.

## <a id="d60"></a>📜 D60: The budget in the configuration page

**Chosen:** a paragraph under the rules section with the D47 link · **Where:** [`docs/technical/configuration.md:155-161`](../../../docs/technical/configuration.md#L155-L161) · **Source:** task K19

| Option | For | Against |
| --- | --- | --- |
| ✅ In rules | Rules settings stay together | A longer section |
| New subsection | Visible | Splits rules |
| A link to the README only | No repetition | The page would not say what binds |

**Trade-off:** a follow-up of [EXPLAIN.md](EXPLAIN.md) asks to clarify one sentence of it.

**Revisit when:** that follow-up is taken.

## <a id="d61"></a>📜 D61: The doctor warnings in the lifecycle README

**Chosen:** a bullet list in the Doctor section · **Where:** [`src/hscaffold/module/lifecycle/README.md:296-310`](../../../src/hscaffold/module/lifecycle/README.md#L296-L310) · **Source:** task K20

| Option | For | Against |
| --- | --- | --- |
| ✅ In Doctor | One flow for the reader | Less easy to find |
| New subsection | Visible | Duplicates the lacks prose |
| A table row only | Short | No explanation |

**Trade-off:** as chosen.

**Revisit when:** more warnings are added.

## <a id="d62"></a>📜 D62: The render order in the lifecycle and setup READMEs

**Chosen:** prose after the kinds of change, and in setup's step 6 · **Where:** [`src/hscaffold/module/lifecycle/README.md:233-238`](../../../src/hscaffold/module/lifecycle/README.md#L233-L238), [`src/hscaffold/module/setup/README.md:536-542`](../../../src/hscaffold/module/setup/README.md#L536-L542) · **Source:** task K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Prose | Enough for one ordering fact | No picture |
| Sequence diagram | Visual | A new graph for no structural gain |
| Note in the upgrade flow | Local | Misses setup |

**Trade-off:** none of note.

**Revisit when:** the order gains more steps.

## <a id="d63"></a>📜 D63: The component table and tree

**Chosen:** add `InstructionLength` and its folder · **Where:** [`src/hscaffold/module/lifecycle/README.md:594`](../../../src/hscaffold/module/lifecycle/README.md#L594), [`src/hscaffold/module/lifecycle/README.md:705-706`](../../../src/hscaffold/module/lifecycle/README.md#L705-L706) · **Source:** task K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Add | A complete map of the doctor | Two lines to maintain |
| Leave | Less work | Incomplete |

**Trade-off:** maintenance.

**Revisit when:** not expected.

## <a id="d64"></a>📜 D64: The sample of the length warning

**Chosen:** describe it as naming the adapter and the file's count · **Where:** [`src/hscaffold/module/lifecycle/README.md:300-301`](../../../src/hscaffold/module/lifecycle/README.md#L300-L301) · **Source:** task K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Match the code | True, with no code change | The sample is split and less readable |
| Keep the old sentence and change `DETAIL` | Reads better | A code change |
| Put the replacement in the doctor line | More helpful | Changes the doctor and its test |

**Trade-off:** readability; a follow-up of [EXPLAIN.md](EXPLAIN.md) asks to quote the whole line.

**Revisit when:** that follow-up is taken.

## <a id="d65"></a>📜 D65: What the guard warning carries

**Chosen:** the README says the line carries the lack's message and the replacement stays in the `Lack` · **Where:** [`src/hscaffold/module/lifecycle/README.md:304-306`](../../../src/hscaffold/module/lifecycle/README.md#L304-L306) · **Source:** task K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Say what it does | Matches the approved plan (`detail=lack.message`) | The doctor report does not show the replacement |
| Change the doctor to name the replacement | The person sees what covers the gap | Changes the doctor and its test |

**Trade-off:** less information in the report.

**Revisit when:** the person wants the replacement in the report.

## 🧐 Assumptions behind the choices

None.
