🏠 [Harness-Scaffold specifications](../../README.md) › ⚙️ [Technical capabilities](../README.md) › 🌿 T3 Git host adapters

# ⚙️ T3 Git host adapters

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P4 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

One interface for what the harness asks of a Git host: branches, pull requests, labels, automerge, CI status, branch protection, issue forms and the CI pipeline itself, implemented for GitHub, GitLab and Bitbucket, and by plain Git with the hosting features off (D5). The pipelines of projects with images, an API or front ends carry four more safeguards ([REQ-T03-08](../../03-technical/t03-git-host-adapters/requirements/req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md)), the test job of a pipeline can be split into shards ([REQ-T03-10](requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md)), and the account of a person is never guessed from `git config` (D44).

## 🔗 Used by

[F5 Tickets](../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../02-functional/f06-board-gitflow-and-release/README.md), [F2 Project adoption](../../02-functional/f02-project-adoption/README.md)

## 📜 Decisions

[D5](../../06-decisions/product/d5-git-hosts-of-the-first-release.md), [D44](../../06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [D67](../../06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📌 |  | [Requirements](requirements/README.md) | 🔄 |
| 🔌 |  | [Interfaces](interfaces/README.md) | ✅ |

---

⬅️ [T2 Language packs](../t02-language-packs/README.md) · ⬆️ [Up](../README.md) · ➡️ [T4 Project-management adapters](../t04-project-management-adapters/README.md)
