# 🧭 P0: The coordinator's work

Measured from the transcripts by `python3 .claude/scripts/reports/progress.py coordinator --phase P0 --write` (TKT-10, TKT-30): the main session and the agents it started outside the ticket workflows (the Agent tool), by the branch they worked on. `efficiency.py collect` reads it; never edit it by hand.

<!-- coordinator -->
| Measure | Value |
| --- | --- |
| 🕒 From | 2026-12-04 00:40:32 |
| 🕒 To | 2026-12-04 17:35:32 |
| 💬 Main sessions | 28 |
| 🤖 Helper agents (outside the workflows) | 1 |
| ⏱️ Active time (rows at most 5 minutes apart) | 4h15m33s |
| 🪙 Tokens (input, output, cache write, cache read) | 48.13M |

| Work | Active time | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- |
| 🧰 Harness and fix branches (feature/harness-*, bugfix/*, hotfix/*) | 3m46s | 0k | 10k | 20k | 2.12M | 2.15M |
| 🎫 Tickets' branch (feature/tickets) | 4h05m30s | 1k | 390k | 2.36M | 42.72M | 45.48M |
| ⚪ Other branches (develop, specifications, none) | 6m16s | 0k | 8k | 64k | 431k | 503k |

| Branch | Kind | Active time | Tokens |
| --- | --- | --- | --- |
| `feature/tickets` | tickets | 4h05m30s | 45.48M |
| `feature/harness-pilots-done` | harness | 3m46s | 2.15M |
| `worktree-wf_23034adc-f6e-13` | other | 2m02s | 189k |
| `develop` | other | 0m07s | 140k |
| `worktree-wf_228d421f-54b-16` | other | 2m02s | 89k |
| `worktree-wf_228d421f-54b-13` | other | 2m02s | 84k |
| `(none)` | other | 0m00s | 0k |
<!-- /coordinator -->
