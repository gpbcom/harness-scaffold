# 🎫 T9.37: The skills for the apps' scheduled tasks, and the scheduled mark

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.37](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S30](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30), no fixed dates (sprints are ordering groups): the rate-limit answers of the AI tools, the skills of the apps' scheduled tasks, pack kinds for skills, hooks and MCP servers, and the personal level
- **Epic:** [E9.5 Claude Desktop and ChatGPT Desktop](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the desktop capabilities, the notification sink, the read-only MCP server, one plugin bundle with its setup skill, and the open pull requests babysat on a schedule, their simple comments fixed through the ticket flow and the person's code review

## 🔭 What it delivers

- The skills `board-babysit`, `board-watch` and `board-schedule`, rendered for Claude Code and Codex as managed files, as [REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) states.
- The set up of the apps' scheduled tasks: each app's steps printed from its desktop profile, a task created through the app's chat only after the person's yes, and cloud tasks refused, as [REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md) states.
- The mark of a scheduled run, under which the actions reserved to a person and `--yes` are refused and logged, as criteria 1 to 3 of [REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md) state.

## 📚 Features, use cases and business rules

- [📌 REQ-T13-12: Skills for the apps' scheduled tasks](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md): "The engine never writes a scheduler's files and never calls a scheduler's API".
- [📌 REQ-T08-08: Scheduled runs take no person-only action, and comments are untrusted data](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md): a run started by a schedule or a trigger is treated "as no person".
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): "Given a session started by a schedule or a trigger, when it runs a command, then the reserved actions are refused in it as for an agent".
- [📌 REQ-T08-07: An agent never confirms a write for the person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md): "a hook must refuse an agent's `--yes` on any command of `hscaffold`".
- [📝 UC-F6-08: Babysit the open pull requests on a schedule](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md): "A scheduled task the person made once in the app, whose prompt calls the `board-babysit` skill".
- [📏 BR-F5-04: Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md): the reason REQ-T13-12 gives for running the task in the project's folder, "since the engine makes its own worktrees".
- [📌 REQ-T05-13: The desktop capabilities of the adapters, each lack reported](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md): a lack of `scheduled-run` is "Replaced by `board-schedule`, which gives the steps and asks the app's chat after the person's yes".
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): how the lack of a tool without a desktop scheduler is reported.
- [📌 REQ-T13-10: Every harness command is a skill of each AI coding tool](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md): each command of the catalogue "has its skill in `.claude/skills/` and in Codex's skills folder".
- [📜 D60: Claude Desktop and ChatGPT Desktop](../../specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md): "the person schedules it once in the app" and scheduled runs "never merge, approve or take a person-only action".

## 🏗️ Technical pages it builds on

- [🏗️ AI tool adapter interface, command skills](../../technical/interfaces/ai-tool.md#command-skills): each skill of a command is rendered from the neutral skill pack by `skill_files()` and `command_files()`.
- [🏗️ AI tool adapter interface, desktop capabilities](../../technical/interfaces/ai-tool.md#desktop-capabilities): `desktop_profile()` describes the scheduler, and by default an adapter lacks all five capabilities.
- [📌 REQ-T13-01: One catalogue of hooks run through hscaffold](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md): the catalogue of the hooks that refuse, `guard-confirm` among them.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): the six layers, each using only the ones below it.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes no front end, and UC-F6-08 has no terminal screen of its own.

## 📊 Budgets touched

- [🔒 Security](../../specs/05-non-functional/security.md#measure): actions reserved to a person that an agent credential can take, 0.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.

## ☑️ Acceptance criteria

1. **Given** the roadmap row's end state, **when** the ticket is done, **then** the three skills are rendered for Claude Code and Codex, no scheduler file is written and no scheduler API is called, and each reserved action under the mark is refused and logged. ([REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), [REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md))
2. **Given** a project with Claude Code or Codex chosen, **when** `hscaffold upgrade` runs, **then** the skills `board-babysit`, `board-watch` and `board-schedule` are rendered in each tool's skills folder as managed files. ([REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), [REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md))
3. **Given** the skill `board-babysit`, **when** it is read, **then** its body runs `hscaffold board babysit` with the scheduled mark set, shows its table as it is, says that a gate waits for the person's typed answer, and holds no instruction to approve, merge or push. ([REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), [UC-F6-08](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md))
4. **Given** `board-schedule` run in the Claude desktop app or the ChatGPT desktop app, **when** it starts, **then** it shows the task's name (`hscaffold-babysit`), its prompt (one line that calls `board-babysit`), its folder (the project's), its schedule (hourly on weekdays) and the steps of that app's own form, from the adapter's desktop profile. ([REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), [REQ-T05-13](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md))
5. **Given** an app whose chat can create scheduled tasks, **when** the person confirms in the chat, **then** the skill asks the chat to create exactly that task, local to the project's folder, and shows what the app answered, and without the person's yes nothing is created. ([REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md))
6. **Given** the task's folder, **when** the steps are shown, **then** they say to run it in the project's folder, not in an app worktree, and list the permission prompts the first run asks, recommending "always allow" only for `hscaffold board watch` and `hscaffold doctor`, never for `hscaffold *` as a whole. ([REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), [BR-F5-04](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md))
7. **Given** a cloud scheduled task of either vendor, **when** `board-schedule` is asked for one, **then** it refuses, says why (a cloud run starts from a fresh clone, without the person's credentials or the engine installed) and the lack is reported. ([REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md))
8. **Given** a tool without a desktop scheduler, **when** its folder is set up, **then** `board-schedule` is not rendered for it, and its adapter lists the lack `scheduled-run` with what replaces it, the person calling `board-babysit` by hand. ([REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
9. **Given** the engine, **when** any command runs, **then** no file under `~/.claude/scheduled-tasks/` or a Codex scheduler's folder is written, and no scheduler API is called, shown by a test that watches the file system and the network. ([REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md))
10. **Given** a session started by a scheduled task, **when** it runs any `hscaffold` command, **then** the reserved operations (merge, push to a long-lived branch, release, approve a plan, a push or an issue, remove an approval label, set the bypass) are refused in it, as for an agent. ([REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md))
11. **Given** a command that asks the person to confirm, **when** it runs in a scheduled session, **then** it waits for an answer typed in that session or stops and notifies, and the schedule, the task's prompt and an earlier answer never count as the answer. ([REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), [UC-F6-08](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md))
12. **Given** a command run by the prompt of a scheduled task, **when** it starts, **then** it carries the mark the scheduled-task skills set (`HSCAFFOLD_SCHEDULED=1`), the reserved operations and `--yes` are refused under it as under an agent's mark, and where the engine cannot tell, a gate waits for an answer typed in the session. ([REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), [REQ-T08-07](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md))
13. **Given** the person types the same command in their own session, **when** it runs, **then** it behaves as before. ([REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md))
14. **Given** Windows, macOS and Linux, **when** the tests of the three skills, the app steps and the refusals run on each, **then** they pass. ([REQ-T13-12](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md), [REQ-T08-08](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md))

## 🚫 Out of scope

- The pull request watch, the commands `board watch` and `board babysit`, the sorting of comments and criteria 4 to 7 of REQ-T08-08, see [T9.32](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- The desktop capabilities of the adapters and the notification sink, see [T9.30](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- The comment fixer, see [T9.33](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s31).
- The plugin bundle for both desktop apps and the setup skill, see [T9.36](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The personal level, never applied in a scheduled run, see [T9.49](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30).

## 🧐 Assumptions

- REQ-T13-12, REQ-T08-08, UC-F6-08 and D60's details are proposed, waiting for the owner. Their Proposed names and values are taken as written: `board-schedule`, `hscaffold-babysit`, `HSCAFFOLD_SCHEDULED=1`, hourly on weekdays, the advice on the app's worktree and the report of the cloud lack.
- No page names the command behind `board-schedule`. The roadmap row's paths (`command/board/schedule.py`, `module/board/schedule/`) suggest `hscaffold board schedule`, and the plan says so for the person to approve.
- REQ-T05-13 lists `scheduled-run` as a lack of Claude Code and Codex (no creation by file or API), while REQ-T13-12 renders `board-schedule` for tools that have a desktop scheduler. "Has a desktop scheduler" is read as the two apps whose profile gives a scheduler's name and form steps, not as having the capability `scheduled-run`.
- The skills need entries in the catalogue of harness commands, and the desktop profiles may need the scheduler's steps completed. The row's paths name neither file, so the plan lists any file it changes outside them.
- No page says how the engine recognises a scheduled session without the mark. The conservative side of REQ-T08-08 criterion 3 is taken: a gate always waits for an answer typed in the session.
- T9.49, in the same sprint and not a prerequisite, also reads the scheduled mark. This ticket defines the mark, and T9.49 follows it.
- No page says which values of `HSCAFFOLD_SCHEDULED` other than `1` count as set. The plan takes the conservative side and records it.
