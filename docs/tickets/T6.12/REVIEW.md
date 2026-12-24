# 🎫 T6.12: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T6.12`

## 🆕 What changed

- `hscaffold board --team` and `--person <id>` (`ShowCommand`) go through the new `TeamActivityView`. Without them it hands over to `BoardView.entry`, so `hscaffold board` behaves as before.
- `BoardView` gains a public `screen()` that builds the board without printing it. The team screen uses it, so both screens agree on every ticket's column. A side effect: `--json` on a roadmap with no phase page now prints JSON (K11).
- Live claims are grouped by active person, in `team.people` order. Each ticket shows its claim age and, from half of the idle time, how long is left before the idle release. A claim held by nobody on the team shows as `unknown (<id>)`.
- Waiting approvals are read from each ticket's `PLAN.md`: a plan not yet approved, or a push awaiting code review. Each shows its author and who may approve it from `team.approvers`. The unclaimed tickets come from a read-only start rule with the team condition dropped.
- The screen comes in rich, plain (words for states, no escape codes) and narrow forms (cells on a second line), plus kebab-case JSON. It writes no tracked file.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. People in team order with tickets, state, age, worktree or PR | `tests/module/board/activity/activity/test_team.py::test_each_person_is_listed_in_the_order_of_the_team_with_their_roles`, `test_a_running_ticket_shows_its_state_age_and_worktree`, `test_a_ticket_in_review_shows_its_pull_request_and_checks` | ✅ Pass |
| 2. Unclaimed ticket on `Unclaimed, may start` with its claim command | `test_team.py::test_the_unclaimed_ticket_the_rule_allows_is_given_with_the_command_that_claims_it`, `tests/module/board/activity/start/test_start.py` | ✅ Pass |
| 3. Waiting plan or push with kind, ticket, author, approvers | `test_team.py::test_a_waiting_plan_and_push_show_their_author_and_who_may_approve`, `tests/module/board/activity/approval/test_approval.py` | ✅ Pass |
| 4. Idle claim says idle and the time left | `test_team.py::test_an_idle_claim_says_idle_and_how_long_is_left`, `tests/module/board/activity/screen/test_screen.py::test_the_idle_time_left_shows_from_half_of_the_idle_days` | ✅ Pass |
| 5. Unknown account shown as `unknown (<account>)` | `test_team.py::test_a_claim_of_an_account_that_is_no_person_is_shown_as_unknown` | ✅ Pass |
| 6. Plain / NO_COLOR: no colour, no box, states as words | `tests/core/terminal/output/view/activity/activity/test_plain.py`, `tests/command/board/show/test_team.py::test_no_color_prints_the_team_screen_with_no_escape_byte` | ✅ Pass |
| 7. Under 80 columns, cells on a second line | `tests/core/terminal/output/view/activity/activity/test_narrow.py` | ✅ Pass |
| 8. `--person` or `--json` | `tests/module/board/activity/activity/test_option.py`, `tests/command/board/show/test_team.py::test_the_person_option_shows_only_that_person`, `test_the_json_option_prints_the_people_as_json` | ✅ Pass |
| 9. Host unreachable: cache with age and warning, PR `?`, exit 0 | `tests/module/board/activity/activity/test_degraded.py::test_an_unreachable_host_leaves_the_pull_requests_unknown_and_succeeds` | ✅ Pass |
| 10. No cache and no tool: `The board cannot be read`, non-zero | `test_degraded.py::test_no_cache_and_no_tool_read_says_the_board_cannot_be_read`, `tests/command/board/show/test_team.py::test_no_cache_and_no_tool_ends_with_the_unreadable_board` | ✅ Pass |
| 11. No team section: the board plus the no-people line | `test_degraded.py::test_no_team_section_prints_the_board_and_says_no_people_are_named` | ✅ Pass |
| 12. No tracked file changed, nothing claimed, moved or approved | `tests/command/board/show/test_team.py::test_a_team_run_changes_no_tracked_file`; `TeamProject.run` checks `git status --porcelain` and the claims file bytes after every flow test | ✅ Pass |
| 13. Same plain snapshot on every system | `tests/core/terminal/output/view/activity/activity/test_snapshot.py` (byte snapshot, `\n` line ends; run on Linux only) | ✅ Pass |

All checks pass on the ticket's changes merged onto `origin/develop` f6654f571: `tests-evidences/pytest.txt` (38941 passed), `mypy.txt`, `ruff-check.txt`, `ruff-format.txt` and `structure-with-open-tickets.txt`.

## 🔦 Look at first

- **What the screen reads and never writes (BR-F6-02).** `UnclaimedTickets` builds its `StartRule` from `config.model_copy(update={"team": None})`, so the team condition can never publish a record or comment on a card. Check that this is the only path to the rule: `src/hscaffold/module/board/activity/start/start.py`.
- **The new `BoardView.screen()` / `show()` split.** Board output is unchanged except for `--json` on a roadmap with no phase page (K11): `src/hscaffold/module/board/view/view.py`.
- **The failure rule.** `source is FILES` gives `The board cannot be read`. A project with `tool: none` therefore can never show `--team`. This is the approved plan's reading of S-F9-01: `src/hscaffold/module/board/activity/activity.py`.
- **The idle rule.** The time left is shown from half of `TicketClaim.IDLE_DAYS`, and never in review or with a pull request: `src/hscaffold/module/board/activity/screen/screen.py`.
- **Identity.** `WaitingApprovals` never reads who runs the command. Who may approve comes only from `team.approvers` and the active people (BR-F9-02): `src/hscaffold/module/board/activity/approval/approval.py`. There is no company data, secret or permission path in this ticket.

## 🧐 Assumptions accepted

- **The `activity/` folders instead of `work/in/progress/`:** accepted. The plan was approved, the folders follow the ticket graph's area, and `activity` is one singular word.
- **Idle time from `TicketClaim.IDLE_DAYS`, as no `team.claim-idle-days` key exists:** accepted. It is recorded in the plan.
- **"No cache and no tool" includes `tool: none`:** accepted, as the plan's reading of S-F9-01.
- **`hscaffold claim take <ID>` instead of the mock-up's `ticket claim`:** accepted. The printed command works.
- **`--person` implies `--team`, and an id that is no active person exits 2:** accepted.
- **`--json` with no team section prints only the board:** accepted. The output stays valid JSON.
- **K11, the board's `--json` on a roadmap with no phase page:** accepted. It follows S-F6-01.
- **K06 and K15, lines not wrapped at 40 columns:** accepted for this ticket and kept as a follow-up. AC7 is met, and REQ-T09-05 is Proposed and a "should" outside F1.
- **The model choices (`validate_required`, the `validate_*_unique` names), the duplicate-claim tie-break, the silent missing plan, and `idle_days=0` meaning never idle:** accepted. They match the existing board models.
- **The test-side assumptions of K02 to K08:** accepted. Each is a test choice within its brief.

## 🔜 Follow-ups

- Wrap the screen's lines at 40 columns, and add a test that fails on a line wider than the width (REQ-T09-05 AC3): `core/terminal/output/view/activity/activity.py`.
- Share the start-rule acceptance check with `BoardAdvice`, and reuse the done and record readers so the Ready tickets are not judged twice. Add a check of the NFR-PERF-06 budget on the `--team` path.
- Read the claims file once, not in both `BoardView._claims` and `TeamActivityView._claim_register`.
- Confirm with the owner that an unclaimed Ready ticket whose areas overlap another person's running ticket is held (BR-F9-04).
- `src/hscaffold/model/module/board/README.md` is also changed by T7.05, which is still open: whichever ticket merges second must rebase it by hand.
- TICKET.md still names the `work/in/progress/` paths.
- Add the ticket id to the WARNING for an unreadable plan file.
- In the module README's Mermaid diagram, give the no-team edge its own `BoardView.show` node.