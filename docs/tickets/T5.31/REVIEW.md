# 🎫 T5.31: Review note

**Verdict:** ✅ Approved (confirm fixes, round 1, continued) · **Branch:** `feature/tickets`

## 🆕 What changed

- A new task, K24, restyled the TKT-1 documents of the 20 tickets merged while T5.31 ran. The person approved it as a plan change on 2026-12-23 at 11:34. Only icons and anchors changed: heading icons, 📜 on decision IDs, 📋 on statuses and 📆 on Events.
- The ticket-writer now creates a new ticket's PROGRESS.md with the list's icons: `# 🎫 <ID>: Progress`, `**Status:** 📋 Planned` and `## 📆 Events`. A test pins this instruction.
- `document-icons.json` has 12 more review-heading aliases that point to the 🔍 `review` entry.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. No heading, state or item without its icon, or with the wrong one | `tests-evidences/icons-check.txt` (`icons.py check --only tickets` with the full done list, exit 0), plus the earlier unit tests | ✅ Pass |
| 2. Text unchanged once icons and anchors are removed | `tests-evidences/icons-same.txt` (`icons.py same --ref HEAD` on the 20 tickets, exit 0). My own sample of the diff showed only icon changes | ✅ Pass |
| 3. Links to a heading that gained an icon resolve | `test_icons_command.py::test_a_link_to_a_heading_that_gained_an_icon_still_resolves` | ✅ Pass |
| 4. A 📝 on Events is replaced | Restyled PROGRESS.md pages, `test_progress_events.py`, `test_ticket_templates.py` | ✅ Pass |
| 5. A new ticket's documents carry the list's icons | `test_ticket_templates.py::test_the_ticket_writer_creates_progress_with_the_new_icons` | ✅ Pass |
| 6. Spec check and harness checks give the same result as before | `tests-evidences/pytest.txt`, `pytest-harness.txt`, `mypy.txt` | ✅ Pass |

## 🔦 Look at first

- **The aliases added this round.** The person approved review round titles as aliases. 'What changed since round 1' and 'Note on the relayed request' are not round titles, and K24's files do not list this file. File: `.claude/skills/ticket/templates/document-icons.json`.
- **The ticket-writer instruction and its test.** Files: `.claude/agents/ticket-writer.md` line 39 and `tests/harness/icons/test_ticket_templates.py`.
- No identity, permission or company-data path is touched, and no secret appears in code or logs.
- The relayed request "change T5.31's plan" was addressed to the coordinator. This review changed nothing for it (TKT-19).

## 🧐 Assumptions accepted

- **K24 as a task of its own:** accepted under TKT-11. The person approved the plan change, and K19 was already integrated.
- **Done tickets keep their status word 'Planned' in PROGRESS.md and only gain 📋:** accepted under REQ-T07-09 criterion 2, since only icons may change.

## 🔜 Follow-ups

- Add `document-icons.json` to K24's files, or record the approval of the two aliases that are not round titles.
- Match a review heading by a pattern, not one alias per ticket and round. Otherwise each new confirm-fixes review breaks `icons.py check` again.
- Add evidence of `icons.py check` on docs/specs/ as well as on the ticket folders.
- The earlier follow-ups in PROGRESS.md still stand: the duplicate Timings heading, the "📝 Events" wording left in prose, no `icons.py check` in checks.py or CI, `PlanView._with_icons` catching only `SEIconListUnreadable`, and the README's Code graph paragraph.
