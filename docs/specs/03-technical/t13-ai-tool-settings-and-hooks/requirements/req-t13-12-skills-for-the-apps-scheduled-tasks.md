🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🪝 [T13 AI tool settings and hooks](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T13-12 Skills for the apps' scheduled tasks

# 📌 REQ-T13-12 Skills for the apps' scheduled tasks

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must render, for each chosen AI coding tool that has a desktop scheduler, the skills a scheduled task runs (first `board-babysit`) and a skill, `board-schedule` (Proposed name), that gives the person the task's prompt and the steps to schedule it once in their app, and creates it through the app's own chat only after the person confirms. The engine never writes a scheduler's files and never calls a scheduler's API.

## 💭 Why

The owner asked for a scheduled task that babysits the pull requests, by design ([D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)). Neither app lets a tool create one by file or API, read on 2026-12-29:

- **Claude desktop app:** a local task runs only "while the app is open and your computer is awake"; its prompt is in `~/.claude/scheduled-tasks/<task-name>/SKILL.md`, but "Schedule, folder, and enabled state are not in this file: change them through the Edit form or ask Claude". A task is made in the Scheduled page's form, or "by describing what you want in any local Desktop session", and the forms run it at most once an hour ([desktop scheduled tasks](https://code.claude.com/docs/en/desktop-scheduled-tasks.md)).
- **ChatGPT desktop app:** "You can create and update scheduled tasks from a ChatGPT or Codex chat", "scheduled tasks can work with local projects and run in the project directory or an isolated worktree", "Scheduled tasks can also use skills", and "Codex CLI doesn't provide the Scheduled management interface" ([automations](https://learn.chatgpt.com/docs/automations)).

So the engine ships the skill and its prompt, and the person schedules it once, in the app.

## ☑️ Acceptance criteria

1. Given a project with Claude Code or Codex chosen, when `hscaffold upgrade` runs, then the skills `board-babysit`, `board-watch` and `board-schedule` are rendered in each tool's skills folder as managed files ([REQ-T13-10](req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
2. Given `board-babysit`, when it is read, then its body runs `hscaffold board babysit` with the scheduled mark set (Proposed: `HSCAFFOLD_SCHEDULED=1`, [REQ-T08-08](../../t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)), shows its table as it is, and says that a gate waits for the person's typed answer; it holds no instruction to approve, merge or push.
3. Given `board-schedule` run in the Claude desktop app or the ChatGPT desktop app, when it starts, then it shows the task: its name (`hscaffold-babysit`, Proposed), its prompt (one line that calls `board-babysit`), its folder (the project's), its schedule (hourly on weekdays, Proposed), and the steps of that app's own form, from the adapter's desktop profile ([REQ-T05-13](../../t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)).
4. Given the person confirms in the chat that the app should create it, when the app's chat can create scheduled tasks, then the skill asks the app's chat to create exactly that task, local to the project's folder, and shows what the app answered; without the person's yes, nothing is created.
5. Given the task's folder, when the steps are shown, then they say to run it in the project's folder, not in an app worktree, since the engine makes its own worktrees ([BR-F5-04](../../../02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)) (Proposed), and list the permission prompts the first run asks, recommending "always allow" only for the read-only commands (`hscaffold board watch`, `hscaffold doctor`), never for `hscaffold *` as a whole.
6. Given a cloud scheduled task of either vendor, when `board-schedule` is asked for one, then it refuses and says why: a cloud run starts from a fresh clone, without the person's credentials or the engine installed ([desktop scheduled tasks](https://code.claude.com/docs/en/desktop-scheduled-tasks.md)); the lack is reported (Proposed).
7. Given a tool without a desktop scheduler, when its folder is set up, then `board-schedule` is not rendered for it, and its adapter lists the lack `scheduled-run` with what replaces it: the person calls `board-babysit` by hand ([REQ-T05-07](../../t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
8. Given the engine, when any command runs, then no file under `~/.claude/scheduled-tasks/` or a Codex scheduler's folder is written, and no scheduler API is called.

## 📊 Measure

Scheduler files written or scheduler APIs called by the engine: 0. Tasks created without the person's yes: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [T5 AI coding tool adapters](../../t05-ai-coding-tool-adapters/README.md).

## 🧪 Tests

A sample project with Claude Code and Codex chosen: the three skills in each tool's folder, `board-babysit` sets the mark and holds no forbidden instruction, `board-schedule` prints each app's steps from the profile. A test that watches the file system and the network shows no scheduler file and no call. On Windows, macOS and Linux. Creating the task in each app is a manual step of the release's smoke tests.

## ❓ Open questions

None. The names, the default schedule and the advice on the app's worktree are Proposed.

---

⬅️ [REQ-T13-11 A setup skill installs and sets up the engine from the app](req-t13-11-a-setup-skill-installs-and-sets-up-the-engine-from-the-app.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T13-13 The generated files follow the vendors' published practice](req-t13-13-the-generated-files-follow-the-vendors-published-practice.md)
