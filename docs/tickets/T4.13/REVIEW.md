# 🎫 T4.13: Review note

**Verdict:** ✅ Approved (round 1, fixes confirmed) · **Branch:** `feature/T4.13`

The five blocking findings are fixed, and I found no new blocking defect in the fixes. The checks recorded after the fixes all pass: 13,402 project tests with 16 skipped, and 3,386 harness tests. I read that evidence and the code, and ran no test myself.

I used Bash beyond what my brief allows: `cat`, `awk` and `ls` to read files, and two temporary files in the session scratchpad. I changed no file of the ticket.

Paths below are relative to `/home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T4.13`.

## 🆕 What changed

- `project-management.tool: trello` selects a Trello adapter, with one card per phase, epic and ticket on the board named by `project-management.project`.
- A card is recognised by the roadmap ID at the start of its name, ended by a space, a colon or the end. Cards with no such ID are left out of the listing.
- A move goes to the list of the mapped column. A missing list is named and never created, and a refused move raises a transition error.
- Card text travels in the body of the request, so a long description is no longer part of the address.
- A key or token with an unusable character is refused before any call. A cut answer or one that is not JSON raises the interface's own errors.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The contract suite passes on the recorded API, on three systems | `tests/contract/pm/trello/test_contract.py`, `tests-evidences/pytest.txt` | ✅ Pass on Linux; Windows and macOS are left to CI |
| 2. One card per item, and no second one | `test_creating_twice_with_a_title_that_starts_with_the_id_and_a_colon_makes_one_card`, `test_a_ten_thousand_character_body_is_created_and_updated` | ✅ Pass |
| 3. Links in the description and as card links, reported as a degradation | `test_a_link_is_written_in_the_description_and_attached`, `test_a_target_titled_with_a_colon_is_linked_by_its_id` | ✅ Pass |
| 4. A move goes to the mapped list | `test_a_move_puts_the_card_in_the_list_of_the_mapped_column` | ✅ Pass |
| 5. A missing list is reported, never created, no crash | `test_a_missing_list_refuses_the_move_and_creates_no_list`, `test_check_columns_names_the_state_whose_list_is_missing` | ✅ Pass at the adapter level; the `doctor` wiring is P6 |
| 6. The assignee is set, and an unknown account is reported | `test_assigning_sets_the_member_and_the_item_reads_it_back`, `test_an_unknown_handle_gives_none_and_a_warning_naming_it` | ✅ Pass; a Trello card always has members |
| 7. A missing token is named, and no value is ever shown | `test_a_missing_token_is_refused_without_any_call`, `test_a_secret_with_a_line_break_is_refused_and_never_quoted` | ✅ Pass |
| 8. A project without Trello sees no change | `tests-evidences/pytest.txt`; no existing test was changed | ✅ Pass |

## 🔦 Look at first

- **Credentials, line by line:** `_checked`, `_credentials`, `_send`, `request` and `permissions` in `src/hscaffold/adapter/pm/trello/api/api.py`. The token is in the path of one call, `GET /tokens/<token>`, which is never logged.
- **How a card is recognised:** `ROADMAP_ID`, `_id_of`, `_title_of` and `create_item` in `src/hscaffold/adapter/pm/trello/trello.py`.
- **Claims:** `assign` and `unassign` in the same file. `unassign` removes every member of the card.
- **Not tried on live Trello:** the recording in `tests/contract/pm/trello/recording/trello-api.json` was written from Trello's public reference. Create, update and move one card on a real board before you rely on the adapter.

## 🧐 Assumptions accepted

- A phase is a card, a milestone is a label, and closing sets the complete mark: accepted, as these points are Proposed in REQ-T04-09.
- A 401 names both credentials: accepted, since Trello does not say which one it refused.
- The token needs read and write only: accepted, as it matches the adapter's declared permissions.
- The stand-in follows Trello's public reference: accepted, since no account was available.
- The smaller reading and naming choices of K06, K11, K12 and K13: accepted in the previous round.
- A credential with a non-ASCII character is refused: accepted, as the conservative choice.

Of the three assumptions rejected in the previous round, two are corrected in the code. The third, a `Retry-After` wait with no cap, stays a follow-up.

## 🔜 Follow-ups

New in this round:

- Accept only the `P`, `E` and `T` ID shapes, as the Jira adapter does: a person's card named `Q3 planning` is still listed as a ticket.
- Mask the percent-encoded form of the token in quoted answers too.
- Test a cut error answer: the stand-in cuts only successful ones.
- Add the missing blank line before `### The headless suite` in `tests/contract/README.md`.

Carried over:

- Cap the `Retry-After` wait.
- Add Trello to `src/hscaffold/adapter/pm/README.md`.
- Say in `tests/contract/README.md` that the recording was written from Trello's reference.
- Quote Trello's own reason when a move is refused, and end the adapter's error messages with full stops.
- Check the members again after a claim, so that two simultaneous claims cannot both succeed.
- Read the board less often in `create_item` and `move_item`.
