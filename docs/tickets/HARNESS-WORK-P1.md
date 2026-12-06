# 🧭 P1: The coordinator's work

Measured from the transcripts by `python3 .claude/scripts/reports/progress.py coordinator --phase P1 --write` (TKT-10, TKT-30): the main session and the agents it started outside the ticket workflows (the Agent tool), by the branch they worked on. `efficiency.py collect` reads it; never edit it by hand.

<!-- coordinator -->
| Measure | Value |
| --- | --- |
| 🕒 From | 2026-12-04 20:18:22 |
| 🕒 To | 2026-12-06 16:54:06 |
| 💬 Main sessions | 39 |
| 🤖 Helper agents (outside the workflows) | 0 |
| ⏱️ Active time (rows at most 5 minutes apart) | 7h17m27s |
| 🪙 Tokens (input, output, cache write, cache read) | 80.31M |

| Work | Active time | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- |
| 🧰 Harness and fix branches (feature/harness-*, bugfix/*, hotfix/*) | 0m00s | 0k | 0k | 0k | 0k | 0k |
| 🎫 Tickets' branch (feature/tickets) | 5h34m55s | 1k | 486k | 2.76M | 54.16M | 57.41M |
| ⚪ Other branches (develop, specifications, none) | 1h42m32s | 0k | 181k | 749k | 21.97M | 22.90M |

| Branch | Kind | Active time | Tokens |
| --- | --- | --- | --- |
| `feature/tickets` | tickets | 5h34m55s | 57.41M |
| `develop` | other | 1h24m35s | 20.80M |
| `worktree-wf_0b44d5a5-e8c-23` | other | 2m10s | 576k |
| `worktree-wf_6f111eef-6f4-12` | other | 2m02s | 345k |
| `worktree-wf_19d959bf-eaa-17` | other | 2m02s | 268k |
| `worktree-wf_0b44d5a5-e8c-22` | other | 1m23s | 222k |
| `worktree-wf_6f111eef-6f4-28` | other | 0m04s | 172k |
| `worktree-wf_0b44d5a5-e8c-26` | other | 2m03s | 122k |
| `worktree-wf_6f111eef-6f4-15` | other | 1m57s | 107k |
| `worktree-wf_0b44d5a5-e8c-15` | other | 2m03s | 101k |
| `worktree-wf_0b44d5a5-e8c-12` | other | 2m02s | 97k |
| `worktree-wf_19d959bf-eaa-13` | other | 2m03s | 85k |
| `(none)` | other | 0m00s | 0k |
| `worktree-wf_1c270f0a-bae-11` | other | 0m00s | 0k |
| `worktree-wf_19d959bf-eaa-11` | other | 0m00s | 0k |
| `worktree-wf_37586c50-b40-13` | other | 0m00s | 0k |
<!-- /coordinator -->
