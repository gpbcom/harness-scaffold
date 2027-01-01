🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🌿 [T3 Git host adapters](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T03-10 The test job of a generated pipeline split into shards

# 📌 REQ-T03-10 The test job of a generated pipeline split into shards

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🗣️ Statement

The engine must be able to generate a pipeline whose test job is split into parallel shards, with a check that the
shards add up to the whole suite and an automerge gate that waits for every shard.

## 💭 Why

The whole suite on the merge is the net under the faster local checks ([D67](../../../06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)), so it must stay short enough to be run
before every merge. A test job that grows with the project ends past its time limit
([L-205](../../../../tickets/LESSONS.md#l-205)).

## ☑️ Acceptance criteria

1. Given no `git.test-shards` (Proposed key, default 1), or 1, when a pipeline is rendered, then it is byte for byte the one rendered today ([REQ-T03-06](req-t03-06-the-ci-pipeline-of-each-host.md), [D47](../../../06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
2. Given `git.test-shards` above 1, when the pipeline of GitHub, GitLab or Bitbucket is rendered, then the test step of each language pack runs in that number of parallel jobs, each running its own part of the suite, and the other steps run once.
3. Given the shards of one run, when they end, then a check compares the tests they ran with the tests a collection of the whole suite gives, and fails, naming them, when a test ran in no shard or in two.
4. Given a shard, or the check of criterion 3, that fails, is cancelled or does not run, when the pull request has the automerge label, then it is not merged: the gate waits for every shard and the check.
5. Given a language pack that cannot split its suite, when the pipeline is rendered, then its test step stays one job and the engine says so, never silently ([REQ-T05-07](../../t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) asks the same of a tool's lack).
6. Given a rendered pipeline with shards, when it is checked, then it passes its host's own syntax check or schema, and it is a managed file with its drift check and overrides, as the others ([REQ-T03-06](req-t03-06-the-ci-pipeline-of-each-host.md)). Plain Git has no pipeline.

## 📊 Measure

Tests of the whole suite run by no shard or by two: 0. Pull requests merged with a shard that did not pass: 0. Rendered
pipelines of projects without the key that differ from today's: 0.

## 🚦 Priority

Should.

## 🔗 Capabilities served

[F6 Board, GitFlow and release](../../../02-functional/f06-board-gitflow-and-release/README.md), [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [F5 Tickets](../../../02-functional/f05-tickets/README.md)

## 🧪 Tests

`tests/extension/adapter/git/` renders each host's pipeline with 1 and with several shards and validates it with the
host's schema; the shard check is run on a sample suite with a test missed and one run twice. On Windows, macOS and Linux
([P9](../../../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md), ticket T9.76).

## ❓ Open questions

Each shard is a job of its own, so a host that bills by the minute and rounds each job up bills more of them
([D42](../../../06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md)). That is why one job stays the
default (Proposed).

---

⬅️ [REQ-T03-09 Every Git call runs untranslated and never prompts](req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md) · ⬆️ [Up](README.md)
