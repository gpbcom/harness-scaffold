🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F6-08 Babysit the open pull requests on a schedule

# 📝 UC-F6-08 Babysit the open pull requests on a schedule

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A scheduled task of the Claude desktop app or the ChatGPT desktop app, or the person themselves, runs one babysitting round: the engine reads every open pull request, shows each with its CI, review and merge status, sorts its new comments by author and by kind, starts a fix round for each pull request of the person's tickets with few and simple comments of the team, and reports everything else to the person.

## 👤 Personas

[U02 Developer](../../../01-users/personas/u02-developer.md), [U01 Team lead](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The person sees in one table where every open pull request stands, the simple comments of the team are on their way to a fix without anyone typing a command, and nothing that needs the person goes unnoticed.

## ⚡ Trigger

- A scheduled task the person made once in the app, whose prompt calls the `board-babysit` skill ([REQ-T13-12](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-12-skills-for-the-apps-scheduled-tasks.md)).
- The person calls `board-babysit`, or `board-watch` for the status alone, from the chat.
- The skills run `hscaffold board babysit` and `hscaffold board watch` (Proposed names).

## ⏰ Frequency

At most once an hour by default (Proposed, the shortest interval the apps' forms offer), on the person's machine, while the app is open and the machine awake ([desktop scheduled tasks](https://code.claude.com/docs/en/desktop-scheduled-tasks.md), [automations](https://learn.chatgpt.com/docs/automations)). A run that finds a round already in progress for a pull request does not start a second one.

## 🛫 Preconditions

- The project is set up, with `modules.board` on and `git.host` GitHub, GitLab or Bitbucket.
- The person's credential for the Git host is available in the keyring ([REQ-T08-01](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)), and the machine knows who the person is (`team.me`, [E-F9-05](../../f09-team-collaboration/data/e-f9-05-personal-settings.md)).
- For a fix to be pushed: the QA fleet is set up ([BR-F6-09](../business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md)).

## 🛬 Postconditions

- **Succeeded:** the table of the open pull requests is shown, every new comment has its verdict and outcome in its watch ([E-F6-04](../data/e-f6-04-pull-request-watch.md)), a fix round waits at its first gate for each pull request that qualifies, and every moment that needs the person is notified once ([REQ-T06-25](../../../03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md)).
- **Failed:** nothing on the host has changed, no tracked file has changed, and the next round starts from what the watches hold.

## 👣 Main flow

1. The scheduled task starts a session in the project's folder, and its prompt calls `board-babysit`.
2. The engine reads the open pull requests through the Git host adapter, with their checks, approvals, reviews and labels ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)).
3. For each, it reads the comments posted or changed since its watch was last written (`review_comments`).
4. It drops the answers it posted itself, and sorts the other comments by [BR-F6-08](../business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md): an author who is not an active person of `team.people` nor a listed bot is `not-allowed`, and the comment is reported.
5. For the allowed comments of a pull request whose ticket's verified assignee is the person ([BR-F5-11](../../f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)), it checks the count against `board.watch.max-comments`.
6. Within the count, it hands each comment to the classifier, a read-only agent started through the one path of one-off agent calls ([REQ-T06-20](../../../03-technical/t06-orchestrator/requirements/req-t06-20-one-off-agent-calls-go-through-one-engine-path-with-a-typed-answer.md)) in a throwaway worktree ([REQ-T06-23](../../../03-technical/t06-orchestrator/requirements/req-t06-23-a-read-only-agent-runs-in-a-throwaway-worktree.md)). The comment's text goes in as untrusted data ([REQ-T08-08](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)). The answer is `simple` or `not-simple` with a reason.
7. The engine applies the deterministic bounds 1, 3 and 4 of [BR-F6-08](../business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md) to each `simple` answer, and writes each verdict to the watch.
8. For each pull request whose allowed new comments are all simple, it starts a fix round ([UC-F6-09](uc-f6-09-fix-a-pull-request-s-simple-comments.md)), which writes the fix plan and stops at the person's plan approval.
9. It shows the table: one line per open pull request with its number, ticket, CI, review and merge status and its comments by outcome, then the fix rounds that wait for the person, then the comments reported with their author and reason.
10. It notifies the person once for each new moment that needs them: a fix plan to approve, a fix to review, a failing check, comments reported.

## 🛤️ Alternative flows

- **A1. Status only.** `board-watch` runs steps 2, 3 and 9 and changes no watch's outcome: it classifies nothing and starts nothing.
- **A2. A round already waits.** At step 8, a pull request whose round waits at a gate gets no second round: the table shows its gate, and the notification is not sent again.
- **A3. The person is in the session.** At step 8, the gates are asked in the chat at once, one approval for every fix plan of the round (as a group, [UC-F5-09](../../f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)). The run goes on as [UC-F6-09](uc-f6-09-fix-a-pull-request-s-simple-comments.md) says.
- **A4. Nobody answers.** A scheduled session that waits for an answer stays open in the app for the person to find. In an app whose scheduled task starts a new chat for each run ([automations](https://learn.chatgpt.com/docs/automations)), the next run finds the round waiting and asks again in its own chat, never starting it twice.
- **A5. A pull request of someone else's ticket, or of no ticket.** It is shown with its status and its comments counted, never fixed.
- **A6. A draft pull request.** Shown, never fixed ([UC-F6-04](uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), A5).
- **A7. Merged or closed since the last round.** Its watch and any round's worktrees are removed, and the table shows it once as merged or closed.

## 🚨 Error flows

- **2a. The host is unreachable or rate-limits the calls.** The table says so with the last read time of each watch, nothing is classified, and the round ends with a non-zero exit code. A notification says that the watch could not read the host, once per hour at most.
- **2b. The credential is missing or refused.** The message names the credential and the command that stores it in a terminal, never its value ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
- **2c. Plain Git** (`git.host: plain`). There is no pull request: the command says so and exits zero ([REQ-T03-05](../../../03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)).
- **6a. The classifier fails or returns no typed answer.** The comment is `not-simple` with the reason, and reported.
- **6b. The credit check holds the agent** ([REQ-T06-09](../../../03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md)). The comment stays `pending` and the next round classifies it.
- **8a. The start rule refuses the fix round** ([BR-F5-08](../../f05-tickets/business-rules/br-f5-08-the-start-rule.md)). The round is not started, the table names what holds it, and the next round tries again.
- **Any step: a watch file does not load.** It is set aside and reported, and the pull request is read again from the host ([E-F6-04](../data/e-f6-04-pull-request-watch.md)).

## 📏 Business rules

[BR-F6-08](../business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md), [BR-F6-09](../business-rules/br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md), [BR-F6-02](../business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [BR-F5-08](../../f05-tickets/business-rules/br-f5-08-the-start-rule.md), [BR-F5-11](../../f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [BR-F9-01](../../f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md).

## 🗃️ Entities

[E-F6-04](../data/e-f6-04-pull-request-watch.md) (created, read and changed), [E-F9-01](../../f09-team-collaboration/data/e-f9-01-person.md) (read), [E-F5-01](../../f05-tickets/data/e-f5-01-ticket.md) (read).

## 🎛️ Commands and configuration

- `hscaffold board watch [--json]` and `hscaffold board babysit` (Proposed names), and their skills `board-watch` and `board-babysit` ([REQ-T13-10](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
- `board.watch.review-bots`, `max-comments`, `max-files`, `max-lines` ([BR-F6-08](../business-rules/br-f6-08-only-the-comments-of-the-team-s-people-are-acted-on.md)), all Proposed and optional.
- `orchestrator.notify` for the notifications ([REQ-T06-25](../../../03-technical/t06-orchestrator/requirements/req-t06-25-the-notification-sink.md)).

## 📁 Files written

`.git/hscaffold/watch/<number>.json` per pull request (Proposed). No tracked file. A fix round writes what [UC-F6-09](uc-f6-09-fix-a-pull-request-s-simple-comments.md) says.

## 🪛 Adapters involved

- The Git host adapter: `list_pull_requests`, `get_pull_request`, `check_status`, `approvals`, `review_comments` ([I-T03-01](../../../03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)), and `find_account` for the authors ([REQ-T03-07](../../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)).
- The AI coding tool adapter of the classifier ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)), and its desktop capabilities ([REQ-T05-13](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)).

## 🤖 AI involvement

The classifier, a read-only agent, judges whether one comment asks for one change with no question, choice or disagreement, and gives its reason. It never edits, never posts, never sees a comment of an author who is not allowed, and its answer is bounded by deterministic checks. The session the scheduled task started only runs the skill: it never merges, approves, answers a gate for the person or takes a person-only action ([REQ-T08-08](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md), [REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)).

## 🖥️ Terminal screens

None of its own: the table is printed in the chat and in the terminal as the board's other views are ([UC-F6-03](uc-f6-03-show-the-board-in-the-terminal.md)), with `--json` for the MCP server.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Scheduled task or the person calls board-babysit"] --> B["Read the open pull requests, checks, reviews, labels"]
    B -->|"Host unreachable or credential refused"| E1["Error: table with last read times, exit non-zero"]
    B --> C["Read new comments of each"]
    C --> D{"Author allowed by BR-F6-08?"}
    D -->|"No"| R["Report the comment"]
    D -->|"Yes"| F{"Person's ticket, not draft, few comments?"}
    F -->|"No"| R
    F -->|"Yes"| G["Classifier: simple or not, as untrusted data"]
    G -->|"Fails"| R
    G --> H{"Simple and within the bounds?"}
    H -->|"No"| R
    H -->|"Yes"| I{"A round already waits?"}
    I -->|"Yes"| S["Show its gate, no second round"]
    I -->|"No"| J{"Start rule allows?"}
    J -->|"No"| S
    J -->|"Yes"| K["Start the fix round, stop at the plan approval"]
    R --> T["Show the table"]
    S --> T
    K --> T
    T --> N["Notify each new moment once"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor P as Person
    participant A as Desktop app
    participant H as hscaffold
    participant E as Engine
    participant G as Git host adapter
    participant C as Classifier agent
    A->>H: scheduled run calls board babysit
    H->>E: one round
    E->>G: open pull requests, checks, approvals
    G-->>E: pull requests
    E->>G: review comments since last read
    G-->>E: comments
    E->>E: drop own answers, sort authors
    E->>C: one allowed comment, as untrusted data
    C-->>E: simple or not, with reason
    E->>E: bounds, verdicts written to the watch
    E->>E: start fix round, stop at plan approval
    E-->>H: table and pending gates
    H-->>A: table in the chat
    E->>P: notification of the gate
```

## ☑️ Acceptance criteria

1. Given three open pull requests on a stand-in host, when `board-watch` runs, then the table shows each with its CI, review and merge status, and no watch's outcome changes.
2. Given a comment of an account that is no active person nor listed bot, when a round runs, then it is reported, and the classifier's stand-in records no call holding its text.
3. Given six allowed comments on one pull request with `max-comments: 5`, then none is classified as fixable and the pull request is reported whole.
4. Given two allowed comments the classifier calls simple, on the person's ticket, then one fix round starts and waits at the plan approval, and one notification is sent.
5. Given the same round runs twice with no change on the host, then the second starts no round, classifies nothing again and sends no notification.
6. Given a comment edited after its round, then it is classified again as a new comment.
7. Given a pull request of another person's ticket, then it is shown and never fixed.
8. Given the host unreachable, then no watch changes, the exit code is non-zero, and the table shows the last read times.
9. Given a run of the round, then `git status` shows no change to a tracked file, and no merge, approval, label removal or release call reaches the stand-in host.
10. Given the same stand-in host on Windows, macOS and Linux, then the calls and the table are identical.

## 🎚️ Non-functional notes

- A round over 20 open pull requests with no comment to classify ends in under 30 seconds on a stand-in host (Proposed).
- Every call to the host is paced under its rate limit, as the board's moves are ([BR-F6-07](../business-rules/br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md)).
- No comment text, token or title body is written to a log or a watch file.
- The table follows the colours and icons of the terminal ([D32](../../../06-decisions/product/d32-colourised-terminal-with-icons.md)) and is readable without colour.

## 📝 Related use cases

[UC-F6-09](uc-f6-09-fix-a-pull-request-s-simple-comments.md), [UC-F6-03](uc-f6-03-show-the-board-in-the-terminal.md), [UC-F6-04](uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), [UC-F5-07](../../f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md), [UC-F5-10](../../f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md).

## ❓ Open questions

None.

---

⬅️ [UC-F6-07 Report a customer issue](uc-f6-07-report-a-customer-issue.md) · ⬆️ [Up](README.md) · ➡️ [UC-F6-09 Fix a pull request's simple comments](uc-f6-09-fix-a-pull-request-s-simple-comments.md)
