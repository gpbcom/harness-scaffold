🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🔐 [T8 Credentials and safety](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T08-05 Least-privilege tokens documented per adapter

# 📌 REQ-T08-05 Least-privilege tokens documented per adapter

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Each Git host and project-management adapter must document the least-privilege token it needs, per feature, and `hscaffold doctor` must check the token against that list.

## 💭 Why

A team that gives an adapter an all-powerful token turns every leak into a disaster. The tokens' scopes differ by host (GitHub, GitLab, Bitbucket, Jira), so each adapter states the minimum it needs ([REQ-T03-01](../../../03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md), [REQ-T04-01](../../../03-technical/t04-project-management-adapters/requirements/req-t04-01-one-interface-for-every-project-management-tool.md)), and the person can give just that.

## ☑️ Acceptance criteria

1. Given an adapter, when it is asked, then it declares the token scopes each of its features needs (for example reading branch protection, setting a label, moving a card).
2. Given the adapters' declarations, when the documentation is built, then `docs/technical/` lists, for each adapter, each feature and the least-privilege token scopes (Proposed path), and a test fails when the page is not current.
3. Given a token and a host that lets a client read its scopes, when `hscaffold doctor` runs, then it reports the scopes that are missing for the features in use and the ones in excess.
4. Given a host that does not let a client read the scopes, or plain Git, or no credential, when `hscaffold doctor` runs, then the feature is listed as "not read" with the least-privilege token to give, and nothing is guessed.
5. Given a feature is refused by the host for lack of a scope, when the adapter fails, then the message names the credential, the feature and the scope to add, and no token value ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
6. Given a new adapter registers, when the contract suite runs, then it fails if the adapter declares no scopes for a feature that needs a credential.

## 📊 Measure

Features with a credential and no documented scope: 0. Adapters documented: 100 % of those registered.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md) (`doctor`), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F2 Project adoption](../../../02-functional/f02-project-adoption/README.md).

## 🧪 Tests

A contract test over every registered adapter checks the declarations; a test builds the page and compares it with the committed one; `doctor` is run against a recorded API of each host that returns scopes and one that does not, on Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T08-04 Agents never take the actions reserved to a person](req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T08-06 Skills and hooks scanned before they are written](req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)
