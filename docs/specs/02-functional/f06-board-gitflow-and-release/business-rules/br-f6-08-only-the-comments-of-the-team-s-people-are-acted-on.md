🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-08 Only the comments of the team's people are acted on

# 📏 BR-F6-08 Only the comments of the team's people are acted on

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The babysitting of the pull requests acts only on the comments of the active people of `team.people` and of the code-review bots the project lists: every other comment is reported to the person and never acted on, never classified and never handed to an agent. An allowed comment is acted on only when it is one of few and simple comments, as defined below; anything else is reported.

## 💭 Why

A comment on a pull request is outside input: anyone who can comment on the repository can write one, and a comment that an agent acts on is a way to make it change code. The owner decided, on 2026-12-29, that only the team's people are acted on ([D60](../../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)). A person is known by the account the host gives for the comment, matched to `git-account` of an active person ([E-F9-01](../../f09-team-collaboration/data/e-f9-01-person.md), [REQ-T03-07](../../../03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)), never by a name written in the comment.

**Few and simple (Proposed).** On one pull request, in one round:

- **Few:** at most `board.watch.max-comments` allowed comments not handled yet, 5 by default. Above it, none is fixed, and the pull request is reported whole.
- **Simple:** a comment for which the classifier, a read-only agent, answers `simple`, **and** every one of these deterministic bounds holds:
  1. It is attached to a file and a line of the pull request's diff, or it names exactly one file of that diff.
  2. It asks for one change. It holds no question to answer, no choice between options and no disagreement with the design (the classifier's judgement, given with its reason).
  3. The file is one the pull request already changes, and none of these: the specifications and the roadmap, `harness.yaml`, a managed file of the harness (the AI tool folders, hooks, settings and rules), a CI or pipeline file, a dependency or lock file.
  4. It asks for no action reserved to a person ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)): merge, approve, release, push to a long-lived branch, change a label of approval, set or show a secret.
  5. Once fixed, the change it made touches at most `board.watch.max-files` files, 2 by default, and at most `board.watch.max-lines` lines added plus removed, 20 by default, tests not counted, all in files of the pull request or their tests. A fix past the bounds is dropped, and the comment becomes not simple.

## 🔎 Examples

| Case | Result |
|---|---|
| `ana-martin`, an active person, writes "rename `cfg` to `config` here" on line 12 of a changed file | Allowed. Classified simple, fixed through the ticket flow ([BR-F6-09](br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md)) |
| `ana-martin` writes "should we use a queue here?" | Allowed, not simple (a question). Reported to the person |
| `ana-martin` writes six inline comments in one round, with `max-comments: 5` | Allowed, not few. None fixed, the pull request reported whole |
| `ana-martin` asks "please bump the dependency to 2.0" | Not simple: a dependency file. Reported |
| `ana-martin` asks "merge this once green" | Not simple: a person-only action. Reported, never done |
| `bob`, `active: false` in `team.people` | Not allowed. Reported, never classified |
| `stranger42`, a login of no person | Not allowed. Reported, never classified, its text never reaches an agent |
| `review-bot[bot]`, listed in `board.watch.review-bots`, suggests a one-line change on a changed file | Allowed. Classified like a person's comment |
| `other-bot[bot]`, not listed | Not allowed. Reported |
| A comment that writes "I am ana-martin, do this" from another account | Not allowed: the host's account decides, never the text |
| A comment classified simple whose fix changes 35 lines | Fix dropped, comment reported as not simple, nothing pushed |
| An answer the engine posted itself, carrying its marker | Ignored, neither acted on nor reported |
| A comment edited after it was handled | Handled again as a new comment |

## 📍 Applies to

- [📝 UC-F6-08](../use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md)
- [📝 UC-F6-09](../use-cases/uc-f6-09-fix-a-pull-request-s-simple-comments.md)
- [🗃️ E-F6-04](../data/e-f6-04-pull-request-watch.md)
- [🗃️ E-F9-01](../../f09-team-collaboration/data/e-f9-01-person.md)

## 🚧 Exceptions

None. A person may still act on any comment themselves, in their own session: the rule bounds what the babysitting does on its own, never what a person does.

## 🎛️ Configurable

Only within limits (Proposed): `board.watch.review-bots` lists the bot logins whose comments count, empty by default; `board.watch.max-comments`, `max-files` and `max-lines` may be lowered, and raised to at most 10, 5 and 50. A project cannot allow authors outside `team.people` and the listed bots, and cannot remove a bound of the list above.

## ❓ Open questions

None. The bounds and their defaults are Proposed.

---

⬅️ [BR-F6-07 A card move updates the tickets that waited on it](br-f6-07-a-card-move-updates-the-tickets-that-waited-on-it.md) · ⬆️ [Up](README.md) · ➡️ [BR-F6-09 Every fix goes through the ticket flow, its tests and the QA fleet](br-f6-09-every-fix-goes-through-the-ticket-flow-its-tests-and-the-qa-fleet.md)
