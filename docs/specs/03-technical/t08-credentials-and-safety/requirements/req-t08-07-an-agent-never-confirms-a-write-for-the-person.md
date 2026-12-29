🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🔐 [T8 Credentials and safety](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T08-07 An agent never confirms a write for the person

# 📌 REQ-T08-07 An agent never confirms a write for the person

**Status:** ✅ specified

## 🗣️ Statement

The engine must keep an agent from confirming a write for the person: a hook must refuse an agent's `--yes` on any command of `hscaffold`, so that a write is confirmed only by the person.

## 💭 Why

[D49](../../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md) makes the person's approval the only one that counts. A flag an agent can pass would turn a preview into a formality, and [REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) already reserves the person's actions to the person.

## ☑️ Acceptance criteria

1. Given an agent runs `hscaffold` with `--yes` or an equivalent flag, when a hook sees the command, then it is refused, the refusal is logged and the attempt is recorded as an event.
2. Given the person runs the same command in their own terminal, when it runs, then it works ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).
3. Given the person approves a preview in the chat through a skill they called ([D40](../../../06-decisions/product/d40-every-harness-command-is-a-skill.md)), when the skill runs the command, then it is the person's confirmation and not an agent's.
4. Given a tool with no hooks, when the harness is installed, then the engine marks the processes it starts for an agent with an environment variable and refuses `--yes` where it is set, and the lack of the hook is reported ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
5. Given the hook, when the catalogue of [REQ-T13-01](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md) is read, then it is listed there (`guard-confirm`).
6. Given a project, when it upgrades, then the hook only adds a refusal for an agent and changes nothing for a person ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Writes confirmed by an agent's `--yes`: 0. Refusals that are logged: 100 %.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [T13 AI tool settings and hooks](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md).

## 🧪 Tests

A stand-in agent runs each command with `--yes` through its tool's guard and through the environment marker, and the person's own run passes, on the three systems ([P3](../../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md), ticket T3.30).

## ❓ Open questions

[Q10](../../../07-questions/q10-hooks-on-windows.md): the language of the hook, on Windows too.

---

⬅️ [REQ-T08-06 Skills and hooks scanned before they are written](req-t08-06-skills-and-hooks-scanned-before-they-are-written.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T08-08 Scheduled runs take no person-only action, and comments are untrusted data](req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)
