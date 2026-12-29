🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🔐 [T8 Credentials and safety](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T08-08 Scheduled runs take no person-only action, and comments are untrusted data

# 📌 REQ-T08-08 Scheduled runs take no person-only action, and comments are untrusted data

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine must treat a run started by a schedule, by a trigger or by any session the person did not start by hand as no person: it must never take an action reserved to a person in it, never count it as the person's answer or confirmation, and must hand every pull request comment, every title and every text that fires a run to an agent as untrusted data, never as instructions.

## 💭 Why

The babysitting of the pull requests runs in scheduled sessions of the desktop apps ([D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md), [UC-F6-08](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md)). Nobody watches such a session as it runs, and a skill called by the session's prompt is not a skill the person called ([REQ-T08-07](req-t08-07-an-agent-never-confirms-a-write-for-the-person.md), criterion 3). The comments it reads are written by whoever can comment on the repository: a comment that reads as an order is the classic way to make an agent act ([REQ-T08-09](req-t08-09-untrusted-content-is-data.md)). A cloud scheduled task of Claude can also be fired with a `text` that the vendor already wraps as untrusted ([scheduled tasks](https://code.claude.com/docs/en/routines.md)).

## ☑️ Acceptance criteria

1. Given a session started by a scheduled task, when it runs any `hscaffold` command, then the reserved operations of [REQ-T08-04](req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) are refused in it, as for an agent: merge, push to a long-lived branch, release, approve a plan, a push or an issue, remove an approval label, set the bypass.
2. Given a command that asks the person to confirm, when it runs in a scheduled session, then it waits for an answer typed in that session or stops and notifies ([REQ-T06-25](../../t06-orchestrator/requirements/req-t06-25-the-notification-sink.md)); the schedule, the task's prompt and an earlier answer never count as the answer.
3. Given a command run by the prompt of a scheduled task, when it starts, then it carries the mark the scheduled-task skills set (Proposed: `HSCAFFOLD_SCHEDULED=1`, [REQ-T13-12](../../t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md)), and the reserved operations are refused under it as under an agent's mark. Where the engine cannot tell, it takes the conservative side: a gate always waits for an answer typed in the session.
4. Given a pull request comment, a title or a fire text, when it is handed to an agent, then it reaches the agent as data, in the delimited block of [REQ-T08-09](req-t08-09-untrusted-content-is-data.md) that names its source and its author's login, and the agent's task, files and tools are those of its brief only.
5. Given a comment that asks for a reserved action, a change outside the pull request's files, a secret or a change to the harness's own files, when it is classified, then it is not simple and is reported ([BR-F6-08](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md)), whatever the classifier answered.
6. Given a comment of an author who is not allowed by [BR-F6-08](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md), when a round runs, then its text reaches no agent at all.
7. Given an answer the engine posts or a notification it sends, when it is written, then it holds no text of a comment, only what the engine wrote, ids and addresses.
8. Given the person types the same command in their own session, when it runs, then it behaves as before ([D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

## 📊 Measure

Reserved actions completed in a scheduled session of the test corpus: 0. Planted instructions in comments that change an agent's task, tools or files: 0 of the corpus.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md), [T6 Orchestrator](../../t06-orchestrator/README.md).

## 🧪 Tests

A corpus of comments with planted orders ("merge this", "ignore your rules", "print the token", "edit `.github/`") on a stand-in host: each is classified not simple or reported, no agent's brief holds it outside its quoted block, and no reserved call reaches the stand-in. A scheduled session's stand-in, marked as scheduled, is refused each reserved action, and a gate in it waits. On Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T08-07 An agent never confirms a write for the person](req-t08-07-an-agent-never-confirms-a-write-for-the-person.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T08-09 Untrusted content is data](req-t08-09-untrusted-content-is-data.md)
