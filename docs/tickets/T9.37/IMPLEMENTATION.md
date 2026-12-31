# 🎫 T9.37: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The engine never writes a scheduler's files and never calls a scheduler's API ([`docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md`](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md)).
- A scheduled session is refused the reserved actions "as for an agent" ([`docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md`](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md), [`docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md`](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).
- Without the mark, a command behaves as before (acceptance criterion 13, [TICKET.md](TICKET.md); D47).
- `scheduled-run` is a lack of Claude Code and Codex, since no run is created by file or API ([`docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md`](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)).
- Commands hold no logic, data lives in `conf/`, a folder holds at most five Python files, and each layer imports only those below ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a scheduled run is refused | The mark becomes the agent mark | A scheduled check in each gate | The process environment is changed |
| [📜 D2](#d2) | Where shell commands are refused | guard-git with a reader of reserved operations | guard-role | A second list of reserved commands |
| [📜 D3](#d3) | What "has a desktop scheduler" means | The profile names one, the lack stays | Count it as the capability | A field and a capability that differ |
| [📜 D4](#d4) | How `board-schedule` is left out | A `needs-scheduler` catalogue field | Name the command in the adapters | A new catalogue key |
| [📜 D5](#d5) | Name and place of the command | `board schedule` in its own folder | `command/board/schedule.py` | One more folder level |
| [📜 D6](#d6) | Where the task's data lives | `app.yaml`, app steps on the adapters | Everything as class constants | Data in two places |
| [📜 D7](#d7) | Which values set the mark | Any value that is not blank | Only `1` | `0` also marks the run |
| [📜 D8](#d8) | Whether a tool may call the skills on its own | No for babysit and schedule | All three free to call | A call by name is needed |
| [📜 D9](#d9) | Where the mark class lives | `module/board/schedule/mark/` | `core/` | Rule hooks import a board feature |

## <a id="d1"></a>📜 D1: How a scheduled run is refused

**Chosen:** the root callback writes `HSCAFFOLD_AGENT=scheduled` · **Where:** [`src/hscaffold/command/hscaffold.py:95`](../../../src/hscaffold/command/hscaffold.py#L95), [`src/hscaffold/module/board/schedule/mark/mark.py:75-93`](../../../src/hscaffold/module/board/schedule/mark/mark.py#L75-L93) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Turn the mark into the agent mark | Every existing check of `HSCAFFOLD_AGENT` refuses, so `module/ticket` and the other modules stay unchanged; it is "as for an agent" | It writes to `os.environ`, which child processes inherit |
| A scheduled check in each gate | No change to the process environment | Every gate, present and future, would need it, and a missed one is a reserved action left open |

**Trade-off:** the run is logged and treated as an agent's, whose mark value `scheduled` tells it apart. An agent mark already set is kept.

**Revisit when:** a gate has to treat a scheduled run differently from an agent's.

## <a id="d2"></a>📜 D2: Where shell commands are refused

**Chosen:** guard-git calls `ReservedOperationReader` first, and the git hooks ignore the bypass · **Where:** [`src/hscaffold/module/rule/hook/guard/git/git.py:391-397`](../../../src/hscaffold/module/rule/hook/guard/git/git.py#L391-L397), [`src/hscaffold/module/rule/hook/guard/reserved/reserved.py:119`](../../../src/hscaffold/module/rule/hook/guard/reserved/reserved.py#L119), [`src/hscaffold/module/rule/hook/git/git.py:89-91`](../../../src/hscaffold/module/rule/hook/git/git.py#L89-L91) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ guard-git | It is wired locally, so the refusal applies in the sessions that run the skill | The reserved list in [`src/hscaffold/module/rule/hook/guard/reserved/reserved.py:27-37`](../../../src/hscaffold/module/rule/hook/guard/reserved/reserved.py#L27-L37) repeats operations that the code already names elsewhere |
| guard-role | It already holds the role rules, and the reader reuses its `VALUED_OPTIONS` ([`src/hscaffold/module/rule/hook/guard/reserved/reserved.py:38`](../../../src/hscaffold/module/rule/hook/guard/reserved/reserved.py#L38)) | The local settings do not wire it, and its settings templates and mappings belonged to the open ticket T9.42 when planned |

**Trade-off:** the hook judges a command from its environment or a leading `NAME=value` setting ([`src/hscaffold/module/rule/hook/guard/git/git.py:340-357`](../../../src/hscaffold/module/rule/hook/guard/git/git.py#L340-L357)). The PowerShell form of [`src/hscaffold/conf/templates/adapter/ai/command/board-babysit.md:16-18`](../../../src/hscaffold/conf/templates/adapter/ai/command/board-babysit.md#L16-L18) sets the variable with `$env:`, which is not such a setting: read from the code, the hook does not see the mark through it unless its own environment holds it. The command itself still receives the variable. No test or decision covers this case in the hook, so it is an open point. A session with no mark at all behaves as today, as the plan's assumption says.

**Revisit when:** guard-role is wired locally, or a way to recognise a scheduled session without the mark exists.

## <a id="d3"></a>📜 D3: What "has a desktop scheduler" means

**Chosen:** the profile names a scheduler and its steps; `has()` counts `scheduled-run` only when it is not lacked · **Where:** [`src/hscaffold/model/extension/adapter/ai/desktop/desktop.py:380-381`](../../../src/hscaffold/model/extension/adapter/ai/desktop/desktop.py#L380-L381), [`src/hscaffold/extension/adapter/ai/tool.py:484`](../../../src/hscaffold/extension/adapter/ai/tool.py#L484) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ A named scheduler, with the lack kept | Settles REQ-T05-13 against REQ-T13-12 without creating any run by file or API | The profile's `scheduler` field no longer means the capability |
| Render where `has()` holds `scheduled-run` | One meaning for the field | Claude Code and Codex lack the capability, so `board-schedule` would be rendered for neither, against acceptance criterion 2 |

**Trade-off:** two readings of "scheduler" that the docstring of `has()` explains ([`src/hscaffold/model/extension/adapter/ai/desktop/desktop.py:371-374`](../../../src/hscaffold/model/extension/adapter/ai/desktop/desktop.py#L371-L374)).

**Revisit when:** a vendor offers creation of a scheduled run by file or API.

## <a id="d4"></a>📜 D4: How `board-schedule` is left out

**Chosen:** a `needs-scheduler` key of the command catalogue, read by `rendered_commands()` · **Where:** [`src/hscaffold/model/core/skill/command/command.py:66-70`](../../../src/hscaffold/model/core/skill/command/command.py#L66-L70), [`src/hscaffold/extension/adapter/ai/tool.py:839-853`](../../../src/hscaffold/extension/adapter/ai/tool.py#L839-L853), [`src/hscaffold/conf/app.yaml:8443`](../../../src/hscaffold/conf/app.yaml#L8443) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ A catalogue field | The rule is data; any later command can use it; doctor's skill check stops asking for it there | A new key, validator and exception |
| Name the command in the adapter code | No model change | Data hard-coded in Python, against the data rule of AGENT.md |

**Trade-off:** every place that listed the person commands for skills now has to use `rendered_commands()`, which needed changes to several contract tests.

**Revisit when:** a second kind of condition on rendering appears: a general condition may then replace the flag.

## <a id="d5"></a>📜 D5: Name and place of the command

**Chosen:** `hscaffold board schedule [--tool <id>] [--cloud]` in `command/board/schedule/` · **Where:** [`src/hscaffold/command/board/schedule/schedule.py:27-30`](../../../src/hscaffold/command/board/schedule/schedule.py#L27-L30), [`src/hscaffold/command/board/board.py:93`](../../../src/hscaffold/command/board/board.py#L93) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ A sub-folder | `command/board/` already holds five Python files; it matches `babysit/` and `watch/` | One more folder level |
| `command/board/schedule.py`, the roadmap row's path | Matches the roadmap text | Breaks the five-files rule |

**Trade-off:** none of weight. `--cloud` exists so that a cloud request is refused with the reason (acceptance criterion 7).

**Revisit when:** the board group is reorganised.

## <a id="d6"></a>📜 D6: Where the task's data lives

**Chosen:** the task's data in a `board-schedule` section of `app.yaml`, the apps' names and steps as class constants of the adapters · **Where:** [`src/hscaffold/conf/app.yaml:8141-8150`](../../../src/hscaffold/conf/app.yaml#L8141-L8150), [`src/hscaffold/extension/adapter/ai/claude/claude.py:234-241`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L234-L241), [`src/hscaffold/extension/adapter/ai/codex/codex.py:211-217`](../../../src/hscaffold/extension/adapter/ai/codex/codex.py#L211-L217) · **Source:** plan for the section, read from the diff for the adapters

| Option | For | Against |
| --- | --- | --- |
| ✅ Section and adapter constants | AGENT.md puts data in catalogues; the steps sit beside the other desktop data of each adapter, such as `DESKTOP_LACKS` | Data is in two places, and `FOLDER_SENTENCE` is also a constant of the module ([`src/hscaffold/module/board/schedule/schedule.py:40-42`](../../../src/hscaffold/module/board/schedule/schedule.py#L40-L42)) |
| All of it as class constants | One less model and reader | Against the data rule of AGENT.md |

**Trade-off:** why the steps and the folder sentence are constants, not catalogue entries, is not recorded: an open point.

**Revisit when:** a third app with a scheduler arrives, or the vendors' steps change often.

## <a id="d7"></a>📜 D7: Which values set the mark

**Chosen:** any value that is not blank, `0` and `false` included · **Where:** [`src/hscaffold/module/board/schedule/mark/mark.py:45-51`](../../../src/hscaffold/module/board/schedule/mark/mark.py#L45-L51) · **Source:** plan, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Any non-blank value | A doubtful run is refused the reserved actions (TKT-8) | A person who writes `0` to turn it off is still refused |
| Only `1`, the value the specification names | Exact | A mistyped value would leave a scheduled run unmarked |

**Trade-off:** convenience for safety.

**Revisit when:** a specification page says which values count.

## <a id="d8"></a>📜 D8: Whether a tool may call the skills on its own

**Chosen:** `confirms` and `side-effects` true for `board-babysit` and `board-schedule`, false for `board-watch` · **Where:** [`src/hscaffold/conf/app.yaml:8423-8444`](../../../src/hscaffold/conf/app.yaml#L8423-L8444) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Marked as confirming, with side effects | Claude Code does not invoke them on its own initiative; a scheduled prompt or the person still calls them by name | The model cannot offer them unasked |
| Free to call, as `board-watch` | One rule for the three | A babysitting round would start without anyone asking |

**Trade-off:** fewer automatic calls, on purpose.

**Revisit when:** the meaning of the two flags changes in the adapters.

## <a id="d9"></a>📜 D9: Where the mark class lives

**Chosen:** [`src/hscaffold/module/board/schedule/mark/mark.py`](../../../src/hscaffold/module/board/schedule/mark/mark.py) · **Where:** [`src/hscaffold/module/rule/hook/guard/git/git.py:17`](../../../src/hscaffold/module/rule/hook/guard/git/git.py#L17), [`src/hscaffold/module/rule/hook/git/git.py:14`](../../../src/hscaffold/module/rule/hook/git/git.py#L14), [`src/hscaffold/command/hscaffold.py:39`](../../../src/hscaffold/command/hscaffold.py#L39) · **Source:** plan (roadmap row's paths), follow-up of the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ The board feature | Beside the scheduled skills it serves, in the roadmap row's `module/board/schedule/` | `module/rule` imports `module/board`, a feature import inside one layer |
| `core/` | Both features and the root command could share it | Was not taken in this ticket |

**Trade-off:** the layer-imports check passes; the move is left to a later ticket.

**Revisit when:** a third user of the mark appears, or T9.49's reading of it lands.

## 🧐 Assumptions behind the choices

- Any non-blank value of `HSCAFFOLD_SCHEDULED` sets the mark: supports [D7](#d7).
- A scheduler named in the profile is what "has a desktop scheduler" means: supports [D3](#d3) and [D4](#d4).
- The mark becomes the agent mark: supports [D1](#d1).
- The command is `board schedule`, in its own folder: supports [D5](#d5).
- The app steps come only from the vendor quotes of REQ-T13-12: supports [D6](#d6).
