# 🎫 T6.13: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Every person command has its skill in each chosen tool, listed in the manifest, passing arguments through ([TICKET.md](../../../docs/tickets/T6.13/TICKET.md), AC1 to AC3; [REQ-T13-10](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
- A confirmation is asked in the chat, and `init`, `adopt` and the install stay terminal commands ([D40](../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)).
- An agent never confirms a write for the person ([REQ-T08-07](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), proposed).
- What a tool lacks is degraded and reported ([REQ-T05-07](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
- YAML and templates live in the conf folder, one section of app.yaml per catalogue; a layer imports only those below it; similar logic is written once in a base class ([AGENT.md](../../../AGENT.md)).
- A running ticket's files are not touched by another (TKT-16).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the harness commands are declared | One `harness-commands` catalogue in app.yaml | A list derived from the Typer registration | The list can drift from the registered commands |
| [📜 D2](#d2) | Which commands ask their confirmation in the chat | `tickets-approve` confirms, with the same paragraph as the other three | Leave the flag false, as the approved plan listed it | A generic paragraph that does not name the approval question |
| [📜 D3](#d3) | One template for all tools or one copy per adapter | One shared template per command | One copy per adapter folder, as other skills have | The same text for every tool |
| [📜 D4](#d4) | Where the command skills enter an adapter | Methods on the base class, outside `TEMPLATES` | Rows in each adapter's own file table | Two sources of an adapter's files |
| [📜 D5](#d5) | What a tool without skills gets | A custom command, otherwise a reported lack | Report the lack as soon as skills are missing | A fallback that no shipped adapter uses |
| [📜 D6](#d6) | How Cursor and Grok Build are served | Two copies from the one `cursor` adapter | One copy, in `.cursor/skills/` | 28 files for 14 commands |
| [📜 D7](#d7) | Where the check lives and who calls it | A class in `engine/skill/`, not wired into doctor | Wire it into `hscaffold doctor` now | The person never sees its problems yet |
| [📜 D8](#d8) | How the check decides that a skill runs its command | The command line appears somewhere in the file | Compare the shell line exactly | A longer command passes for a shorter one |
| [📜 D9](#d9) | What the common layer writes beside a full adapter | Leave out the command files a full adapter writes | Keep the base list | One more override to maintain |
| [📜 D10](#d10) | How the generation test is run | Generate once per class with all six tools, assertions per tool | One generation per tool, or one looping test | One failed generation fails all six cases |
| [📜 D11](#d11) | At which level the generation test drives the engine | `SetupGeneration` directly, with an in-memory console | The `hscaffold` command through Typer's CliRunner | The command layer is not covered |
| [📜 D12](#d12) | The split error message in `target_path` | The message stands on two f-string lines | Leave the line as it was | A change unrelated to the ticket in the diff |
| [📜 D13](#d13) | How a failure of the generation test reports | Collect every problem of a tool, assert once | Assert inside the loop, or one case per tool and command | One list instead of one case per command |
| [📜 D14](#d14) | Which side to fix when a README and the code disagreed | Change the README prose | Rename the template ids or copy names in the code | None beyond the wording |
| [📜 D15](#d15) | How the Grok template id is written in the Cursor README | Every id is `cursor-command-` followed by the copy | A `grok-command-` prefix for the Grok copy | `cursor-command-grok-<name>` may look odd to a reader |
| [📜 D16](#d16) | How the skills are named | Group and action in kebab-case, with `board-show` and `board-release` for the two bare commands | Name each skill exactly after its words | Two names do not mirror their command line |

## <a id="d1"></a>📜 D1: How the harness commands are declared

**Chosen:** a validated catalogue in one section of app.yaml · **Where:** [`src/hscaffold/conf/app.yaml:8189`](../../../src/hscaffold/conf/app.yaml#L8189), [`src/hscaffold/core/skill/catalog/catalog.py:42`](../../../src/hscaffold/core/skill/catalog/catalog.py#L42) · **Source:** plan (assumptions, K02, K08)

| Option | For | Against |
| --- | --- | --- |
| ✅ Catalogue section of app.yaml | Follows AGENT.md's one section of app.yaml per catalogue and keeps data out of Python. It holds what Typer does not: skill name, kind and whether the command confirms. | Only one direction is tested: each entry names a registered command, [`tests/core/skill/catalog/test_registration.py:28`](../../../tests/core/skill/catalog/test_registration.py#L28). A new command can be missed, as `board sync` was. |
| Derive the list from the Typer registration | No second list to keep in step. | The skill names (`board-show`, `board-release`), the confirmation flag and the person or terminal kind would still need declaring somewhere. |

**Trade-off:** a second list is maintained by hand, to get names and flags that the command line does not carry.

**Revisit when:** the reverse test of the follow-up is written, or the commands themselves can declare their skill metadata.

## <a id="d2"></a>📜 D2: Which commands ask their confirmation in the chat

**Chosen:** `confirms: true` for `tickets-approve`, with the confirmation paragraph of `tickets-plan` word for word, the catalogue summary unchanged · **Where:** [`src/hscaffold/conf/app.yaml:8202`](../../../src/hscaffold/conf/app.yaml#L8202), [`src/hscaffold/conf/templates/adapter/ai/command/tickets-approve.md:14`](../../../src/hscaffold/conf/templates/adapter/ai/command/tickets-approve.md#L14) · **Source:** fix task of K02, K04, K08 and K09; review

| Option | For | Against |
| --- | --- | --- |
| ✅ Flag true, shared paragraph | [D40](../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md) says a command that asks a confirmation asks it in the chat, and [REQ-T08-07](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) that only the person confirms. The summary itself says the command asks one question. One tested text serves every command that confirms. The person had the [PLAN.md](PLAN.md) graph corrected to match, so it now says four commands confirm. | Does not name the approval question. The plan as first approved listed `confirms: false`. |
| A paragraph written for approval | Could name the question. | A second wording to test and keep in step. |
| Flag false, rely on the command's own question | Matches the plan as approved. | The skill would not tell the tool to wait for the person, against [D40](../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md) and [REQ-T08-07](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md). |

**Trade-off:** one generic paragraph, so that an agent is told never to answer the approval itself. The plan's first entry was wrong and was corrected after the code.

**Revisit when:** the hook that refuses an agent's `--yes` (T3.30) exists, or a command needs its own wording.

## <a id="d3"></a>📜 D3: One template for all tools or one copy per adapter

**Chosen:** one Markdown template per person command in the shared command folder, rendered by every adapter · **Where:** [`src/hscaffold/extension/adapter/ai/tool.py:697-702`](../../../src/hscaffold/extension/adapter/ai/tool.py#L697-L702) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Shared templates | Fourteen files to keep, one place to fix a wording; the call is the same `hscaffold` line everywhere. | No tool can word its skill differently without a new mechanism. |
| A copy in each adapter folder | Follows the existing per-adapter skill templates and allows tool-specific front matter. | Six copies of each of fourteen near-identical files. |

**Trade-off:** tool-specific wording is given up for one source.

**Revisit when:** a tool needs a front matter or a confirmation form of its own.

## <a id="d4"></a>📜 D4: Where the command skills enter an adapter

**Chosen:** `command_form`, `command_templates`, `command_files` and `command_paths` on `AiToolAdapter`, appended to `files()` · **Where:** [`src/hscaffold/extension/adapter/ai/tool.py:668-759`](../../../src/hscaffold/extension/adapter/ai/tool.py#L668-L759), [`src/hscaffold/extension/adapter/ai/tool.py:514`](../../../src/hscaffold/extension/adapter/ai/tool.py#L514) · **Source:** plan (K10)

| Option | For | Against |
| --- | --- | --- |
| ✅ In the base class | AGENT.md asks for similar logic once, in a base class. Gemini and Antigravity get the skills with no change, and a new adapter gets them from its declared capabilities. | An adapter that overrides `templates()` must remember to add the command templates, as at [`src/hscaffold/extension/adapter/ai/claude/claude.py:361`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py#L361). Existing tests with exact file lists had to change. |
| Rows in each adapter's table | Each adapter's files stay in one list. | Fourteen rows copied per adapter, and each catalogue change edits all of them. |

**Trade-off:** an adapter's files now come from its table and from the catalogue.

**Revisit when:** an adapter needs only some of the commands.

## <a id="d5"></a>📜 D5: What a tool without skills gets

**Chosen:** skill, then custom command, then a `SKILLS` lack · **Where:** [`src/hscaffold/extension/adapter/ai/tool.py:668-684`](../../../src/hscaffold/extension/adapter/ai/tool.py#L668-L684), [`src/hscaffold/extension/adapter/ai/tool.py:793-795`](../../../src/hscaffold/extension/adapter/ai/tool.py#L793-L795) · **Source:** plan (K03, K10)

| Option | For | Against |
| --- | --- | --- |
| ✅ Degrade, then report | [REQ-T05-07](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) asks for the closest thing the tool can do and for the lack to be reported; AC5 of the ticket allows both. | Only test adapters exercise the two lower branches, [`tests/contract/ai/skill/test_lack.py:12`](../../../tests/contract/ai/skill/test_lack.py#L12). |
| Report the lack at once | Less code. | A tool with custom commands would get nothing, against [REQ-T05-07](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md). |

**Trade-off:** two branches are kept for tools that are not shipped yet.

**Revisit when:** the form names or folders of custom commands differ from what `target_path` gives.

## <a id="d6"></a>📜 D6: How Cursor and Grok Build are served

**Chosen:** `cursor-<name>` and `grok-<name>` copies, placed in the editor's and the command line's folders · **Where:** [`src/hscaffold/extension/adapter/ai/cursor/cursor.py:225-235`](../../../src/hscaffold/extension/adapter/ai/cursor/cursor.py#L225-L235), [`src/hscaffold/extension/adapter/ai/cursor/cursor.py:207-213`](../../../src/hscaffold/extension/adapter/ai/cursor/cursor.py#L207-L213) · **Source:** plan (K14)

| Option | For | Against |
| --- | --- | --- |
| ✅ Two copies | REQ-T13-09 gives both folders, and one adapter serves both surfaces while Q14 is open. | Twice the files, and a name prefix that the path function strips. |
| One copy | Half the files. | The `grok` command line reads `.grok/`, so it would have no skill. |

**Trade-off:** duplicated files, for both surfaces to have the commands.

**Revisit when:** Q14 is answered or the two surfaces get adapters of their own.

## <a id="d7"></a>📜 D7: Where the check lives and who calls it

**Chosen:** `CommandSkillCheck` in the engine layer, with no caller in `hscaffold` · **Where:** [`src/hscaffold/engine/skill/check.py:20`](../../../src/hscaffold/engine/skill/check.py#L20) · **Source:** plan (assumptions, K15)

| Option | For | Against |
| --- | --- | --- |
| ✅ Class only | The lifecycle module and its README were held by T7.05, and two running tickets may not share files (TKT-16). The class is tested on its own. | AC4 holds for the class, not for any command a person runs. |
| Wire it into doctor | The person would see the problems. | It needed files another ticket held. |

**Trade-off:** the check is delivered before it is reachable.

**Revisit when:** T7.05 is merged: a later ticket wires it in.

## <a id="d8"></a>📜 D8: How the check decides that a skill runs its command

**Chosen:** a substring test on the file's text, an unreadable file counting as not running it · **Where:** [`src/hscaffold/engine/skill/check.py:100-110`](../../../src/hscaffold/engine/skill/check.py#L100-L110) · **Source:** plan (K05, K15) and review

| Option | For | Against |
| --- | --- | --- |
| ✅ Substring | Simple, and indifferent to how a tool's file is laid out. | `hscaffold board branches` satisfies the check for `hscaffold board`. |
| Match the shell line up to `<arguments>` | Catches that case. | Ties the check to the layout of the templates. |

**Trade-off:** a narrow false pass is accepted for now; an earlier review round noted it.

**Revisit when:** the check is wired into doctor.

## <a id="d9"></a>📜 D9: What the common layer writes beside a full adapter

**Chosen:** an override of `command_files` that drops the paths in `left_paths` · **Where:** [`src/hscaffold/extension/adapter/ai/common/md.py:258-273`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L258-L273) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Filter by `left_paths` | Codex and the common layer both use `.agents/skills/`; the layer already drops such paths from its own files, [`src/hscaffold/extension/adapter/ai/common/md.py:209`](../../../src/hscaffold/extension/adapter/ai/common/md.py#L209). | A second filter beside the first. |
| Keep the base `command_files` | No override. | With both chosen, one path would be listed by two adapters. |

**Trade-off:** a few lines, to keep one writer per path.

**Revisit when:** the base class applies the filter to every file it lists.

## <a id="d10"></a>📜 D10: How the generation test is run

**Chosen:** a class-scoped fixture, parametrised by tool · **Where:** [`tests/contract/ai/skill/test_generation.py:29-50`](../../../tests/contract/ai/skill/test_generation.py#L29-L50) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ One generation, parametrised | Quicker, matches AC1 (every tool chosen), and each tool reports on its own. | A failed generation fails every case, and the instance-method fixture raises a pytest 10 deprecation warning. |
| One generation per tool | Failures are isolated. | Six generations, and not the situation of AC1. |
| A single test looping over the tools | One generation. | Tools do not report separately. |

**Trade-off:** isolation is given up for speed and closeness to AC1.

**Revisit when:** pytest 10 is adopted: the fixture moves first.

## <a id="d11"></a>📜 D11: At which level the generation test drives the engine

**Chosen:** calling the generation module with a `ModeProbe` on a string buffer · **Where:** [`tests/contract/ai/skill/test_generation.py:42-44`](../../../tests/contract/ai/skill/test_generation.py#L42-L44) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ `SetupGeneration` | Runs the real generation pipeline with less set-up. | Does not cover the command layer. |
| CliRunner | Covers the command a person runs. | More set-up, for a layer this ticket does not change. |

**Trade-off:** no end-to-end proof from the command line.

**Revisit when:** the generation command changes.

## <a id="d12"></a>📜 D12: The split error message in `target_path`

**Chosen:** two f-strings with the same text · **Where:** [`src/hscaffold/extension/adapter/ai/tool.py:487-492`](../../../src/hscaffold/extension/adapter/ai/tool.py#L487-L492) · **Source:** read from the diff; review round 3

| Option | For | Against |
| --- | --- | --- |
| ✅ Split over two lines | Same text, every check passes. | Not part of the ticket or of any finding. |
| Leave the line as it was | Smaller diff, and the review's follow-up asks to put it back on one line. | Nothing known against it, unless the line length forced the split. |

**Trade-off:** open point: no agent gave a reason for this change, so none is stated here.

**Revisit when:** the follow-up of the review is handled: put the message back on one line unless the line length forced the split.

## <a id="d13"></a>📜 D13: How a failure of the generation test reports

**Chosen:** a list of problems asserted empty · **Where:** [`tests/contract/ai/skill/test_generation.py:58-71`](../../../tests/contract/ai/skill/test_generation.py#L58-L71) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Collect then assert | One run shows every missing or unlisted skill of a tool. | The failure is a list, not a case per command. |
| Assert inside the loop | Simplest. | Stops at the first problem. |
| Parametrise by tool and command | One case per command. | Many more cases for the same information. |

**Trade-off:** finer test names are given up.

**Revisit when:** the list becomes hard to read.

## <a id="d14"></a>📜 D14: Which side to fix when a README and the code disagreed

**Chosen:** the prose of the adapter READMEs matches the code · **Where:** [`src/hscaffold/extension/adapter/ai/cursor/README.md:51`](../../../src/hscaffold/extension/adapter/ai/cursor/README.md#L51), [`src/hscaffold/extension/adapter/ai/README.md:256-259`](../../../src/hscaffold/extension/adapter/ai/README.md#L256-L259) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Fix the documentation | Stays within the files of the task; the ids stay as tests and templates expect. | None recorded. |
| Rename in the code | Names could read as the README first had them. | Moves code and tests from a documentation task. |

**Trade-off:** the code's names are kept as they are.

**Revisit when:** the ids are redesigned.

## <a id="d15"></a>📜 D15: How the Grok template id is written in the Cursor README

**Chosen:** both ids spelt out as the code builds them · **Where:** [`src/hscaffold/extension/adapter/ai/cursor/README.md:51`](../../../src/hscaffold/extension/adapter/ai/cursor/README.md#L51) · **Source:** K17, confirmed by review round 3

| Option | For | Against |
| --- | --- | --- |
| ✅ State the real ids | Matches [`src/hscaffold/extension/adapter/ai/tool.py:699`](../../../src/hscaffold/extension/adapter/ai/tool.py#L699), where the prefix is the adapter's id. | The Grok copy's id sits under the cursor prefix. |
| Describe a `grok-command-` prefix | Reads more naturally. | The code does not produce it. |

**Trade-off:** accuracy over how it reads.

**Revisit when:** Grok Build gets its own adapter.

## <a id="d16"></a>📜 D16: How the skills are named

**Chosen:** names built from the command group and its action; `board-release` runs the top-level `hscaffold release` · **Where:** [`src/hscaffold/conf/app.yaml:8189`](../../../src/hscaffold/conf/app.yaml#L8189), [`src/hscaffold/conf/app.yaml:8244-8249`](../../../src/hscaffold/conf/app.yaml#L8244-L8249) · **Source:** plan assumption; plan change approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ Group and action | Follows [D40](../../../docs/specs/06-decisions/product/d40-every-harness-command-is-a-skill.md) and the names of the bootstrap harness skills. | `board-show` and `board-release` do not mirror the words typed. |
| Exactly the words (`board`, `release`) | Mirrors the command line. | `board` and `release` are already the names of existing skills in some adapters, which the plan keeps unchanged. |

**Trade-off:** two skill names differ from their command line.

**Revisit when:** the names, marked Proposed in the ticket, are confirmed otherwise.

## 🧐 Assumptions behind the choices

- The templates follow the repository layout, in [`src/hscaffold/conf/templates/adapter/ai/command/`](../../../src/hscaffold/conf/templates/adapter/ai/command/), not the roadmap row's adapter folder: supports [D3](#d3).
- The catalogue holds the person commands the plan named, with `init`, `adopt` and `install` as terminal commands; `board sync` came later: supports [D1](#d1).
- The Proposed skill names are kebab-case from command and action, and the existing skills are kept: supports [D16](#d16).
- The tool folder paths of REQ-T13-09 are Proposed and match the adapters' existing skill folders: supports [D6](#d6).
- One `cursor` adapter serves Cursor and Grok Build while Q14 is open: supports [D6](#d6).
- `CommandSkillCheck` is not wired into `hscaffold doctor` because T7.05 holds the lifecycle module: supports [D7](#d7).
