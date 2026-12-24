# 🎫 T6.13: Every harness command a skill of each AI coding tool

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.13](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S18](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18), no fixed length or dates: GitFlow, release and teamwork complete, every command run from the chat.
- **Epic:** [E6.4 Commands from the chat](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): every harness command a person runs, as a skill of each chosen AI coding tool.

## 🔭 What it delivers

- For every command of `hscaffold` that a person runs while working with the harness (the ticket, board, publish, branch and release commands of P5 and P6), a skill rendered in each AI coding tool chosen in `ai-tools`, at its scope, as a managed file, as [📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md) requires.
- Each skill named after the command and its action in kebab-case (`tickets-approve <refs>`, Proposed), passing its arguments through, running the command, showing its output in the chat and asking any confirmation in the chat, as [📜 D40](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md).
- For a tool with no skills, the form it offers, or the gap reported, as [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- A check of the AI tool folder that names a person's command without its skill, as [📌 REQ-T13-07](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md).

## 📚 Features, use cases and business rules

- [📌 REQ-T13-10: Every harness command is a skill of each AI coding tool](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md): "the engine must render a skill in each AI coding tool chosen in `ai-tools`, at its scope".
- [📜 D40: Every harness command is a skill called from the chat](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md): "A skill calls the engine's command and shows its output in the chat"; "T6.13 of P6 renders them".
- [📌 REQ-T13-08: The whole AI tool folder is set up by the engine](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md): the skills come "from the skill templates of the modules that are on; a script becomes a one-line call to `hscaffold`".
- [📌 REQ-T13-09: Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md): gives the skills and commands folder of each tool (`.claude/skills/`, `.agents/skills/`, `.gemini/skills/`, `.cursor/skills/`, `.grok/skills/`; paths Proposed).
- [📌 REQ-T13-07: Settings and hooks are checked](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md): REQ-T13-10 makes the check of the AI tool folder fail on a command without its skill and links this requirement.
- [📌 REQ-T05-07: What a tool lacks is degraded and reported](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): "must degrade to the closest thing it can do and must report the lack"; `skills` and `commands` are capabilities.
- [📌 REQ-T08-07: An agent never confirms a write for the person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md): an approval given in the chat through a skill the person called is the person's confirmation (Proposed).

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the adapters of `extension/adapter/ai/` and their templates in `conf/templates/<owner>/` (Proposed).

## 🖥️ Screens touched

- ➖ No screen: the ticket renders skill files and a check, and changes no front end.

## 📊 Budgets touched

- The ticket touches no budget.

## ☑️ Acceptance criteria

1. **Given** a sample project with every AI coding tool chosen, **when** the harness is generated, **then** each command of the catalogue of harness commands has its skill in each tool's folder, listed in the manifest. ([📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md))
2. **Given** the skill of a command and a stand-in `hscaffold` that records its arguments, **when** the skill is run with arguments, **then** it passes them through, runs the command in the project's folder and shows its output, the exit code deciding whether the skill reports a failure. ([📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md))
3. **Given** a command that asks the person to confirm, **when** its skill runs, **then** the confirmation is asked in the chat and nothing is done without it. ([📜 D40](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md))
4. **Given** a command added to the catalogue without its skill in a chosen tool, **when** the check of the AI tool folder runs, **then** it fails and names the command and the tool. ([📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), [📌 REQ-T13-07](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-07-settings-and-hooks-are-checked.md))
5. **Given** a tool that has no skills, **when** its folder is set up, **then** its commands are rendered in the form the tool offers, or the gap is reported. ([📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
6. **Given** `hscaffold init`, `hscaffold adopt` and the install of `hscaffold`, **when** the catalogue is read, **then** they are terminal commands, since they run before any skill exists (Proposed). ([📜 D40](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md))
7. **Given** Windows, macOS and Linux, **when** the tests of the ticket run, **then** they pass on all three. ([📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md))

## 🚫 Out of scope

- The `hscaffold board` view of who works on what, see [T6.12](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The refusal by a hook of an agent's `--yes`, see [📌 REQ-T08-07](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) and its ticket T3.30.

## 🧐 Assumptions

- The roadmap row places the templates in `src/hscaffold/extension/adapter/ai/<tool>/templates/skills/`, but the repository layout (Proposed) and the existing skill templates are in `src/hscaffold/conf/templates/adapter/ai/<tool>/`. The most conservative option is to follow the repository layout and the existing templates.
- No page lists the catalogue of harness commands. The most conservative option is every command of `hscaffold` that P5 and P6 give a person (ticket, board, publish, branch and release, and the claim commands of P6), with the plan naming each one, and `init`, `adopt` and the install left out.
- The skill names are Proposed: they follow the command and its action in kebab-case, as `tickets-approve <refs>` for `hscaffold ticket approve <refs>`. Skills that already exist under other names are kept, so that today's behaviour is unchanged.
- The tool folder paths of REQ-T13-09 are Proposed and are checked again when the ticket is planned.
- Cursor and Grok Build are served by the one `cursor` adapter, and Antigravity CLI and Gemini CLI each keep their own, while [Q14](../../specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md) is open.
