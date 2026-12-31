🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-09 Every Git call runs untranslated and never prompts

# 📌 REQ-T03-09 Every Git call runs untranslated and never prompts

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Every Git command the engine runs, in the engine, its modules and the Git host adapters, must go through one class of
`core`, which starts Git as a list of arguments with no shell and no standard input, with prompts turned off and its
messages untranslated, so that what the engine reads from Git is the same on every machine.

## 💭 Why

The engine reads Git's output: a worktree retried on a transient error, a `fatal:` line quoted in a message, a branch's
state. Those texts are English only when Git does not translate them. On a machine whose locale translates Git's
messages, the engine's matches would silently fail (lesson L-193, TKT-16 of the bootstrap harness), and a Git call that
asks for a password would hang a run in the background. The engine's `GitCommand` already sets `LC_ALL=C`,
`LANGUAGE=C` and `GIT_TERMINAL_PROMPT=0`, but several modules still start `git` by themselves, and no specification
requires it. [D63](../../../06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
records it as a requirement.

## ☑️ Acceptance criteria

1. Given any Git call of `src/hscaffold/`, when it is started, then it goes through the one Git command class of
   `core`, and a test fails on a module that starts `git` in any other way.
2. Given a Git call, when it runs, then its environment holds `LC_ALL=C`, `LANGUAGE=C` and `GIT_TERMINAL_PROMPT=0`
   over the process's variables and the ones the caller gives, and it has no standard input.
3. Given a machine whose locale translates Git's messages (for example `LANG=fr_FR.UTF-8`), when a Git call fails,
   then the engine recognises the same error as under the `C` locale and quotes the same line.
4. Given a file name with non-ASCII characters, when Git lists it, then the engine reads it with its UTF-8 bytes
   unchanged (`core.quotepath=false`).
5. Given a Git call that would ask for a credential, when it runs, then it fails at once with Git's message, never
   waits, and the engine names the credential to set ([REQ-T08-03](../../t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
6. Given the person's own Git commands, typed in their terminal, when the engine runs, then their locale and their
   prompts are untouched: only the engine's own calls are fixed.

## 📊 Measure

Git calls of `src/hscaffold/` started outside the one class: 0. Errors the engine reads differently under a translated
locale: 0.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F5 Tickets](../../../02-functional/f05-tickets/README.md), [F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md),
[F2 Project adoption](../../../02-functional/f02-project-adoption/README.md).

## 🧪 Tests

`tests/core/git/command/` runs a failing Git call under a translated locale and checks the line read; a convention
test lists every module of `src/hscaffold/` that starts a process named `git` and fails on one outside `core/git/`. On
Windows, macOS and Linux.

## ❓ Open questions

None.

---

⬅️ [REQ-T03-08 Pipelines of projects with images, an API or front ends](req-t03-08-pipelines-of-projects-with-images-an-api-or-front-ends.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T03-10 The test job of a generated pipeline split into shards](req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md)
