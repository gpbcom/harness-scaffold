## Review: T6.03 (confirm fixes, round 1)

**Verdict:** Approve. All three blocking findings from the previous round are fixed, and the fix diff adds no new blocking defect.

### What changed
- The advice now judges tickets with a start rule that has no team condition, so `hscaffold board` without `--sync` never reads the project-management tool and never comments on a card.
- One board run now reads the merged and finished tickets, the Git common folder and the machine figures once. Three new classes do this: `BoardDoneTickets`, `BoardRunRecord` and `BoardLimitGate`. The state reader and the advice share the same instances.
- The terminal README now describes the order the code prints in (header, notices, phases, advice) and the details actually shown on narrow terminals.

### Previous blocking findings
| Finding | Evidence | Result |
| --- | --- | --- |
| Advice could call `list_items` and `comment` on the tool | `test_with_a_team_the_advice_neither_reads_nor_writes_on_the_board_tool` in `tests/module/board/view/advice/test_advice.py` | Fixed |
| About 1,000 git processes in sequence on a 500-ticket roadmap (NFR-PERF-06) | `test_the_number_of_git_processes_does_not_grow_with_the_number_of_tickets` in `tests/module/board/view/view/test_show.py`: the count is the same for 2 and 500 tickets | Fixed |
| Terminal README described the wrong print order and wrong details | `src/hscaffold/core/terminal/README.md` against `BoardScreenView.display` | Fixed |

The full suite recorded in `docs/tickets/T6.03/tests-evidences/pytest.txt`: 37709 passed, 58 skipped.

### What to look at first
- `src/hscaffold/module/board/view/advice/advice.py`: the default rule is built from `config.model_copy(update={"team": None})`. A rule injected by the caller (`self.rule` from `BoardView`) is used as given, so a caller that passes a rule with a team gets the team behaviour back.
- `src/hscaffold/module/board/view/state/record/record.py`: the journal root is taken as `pending.parent.parent.parent` from the first ticket's folder. That matches the layout `HandoffFile.folder` returns: common folder, engine folder, ticket, then pending.
- `src/hscaffold/module/board/view/state/done/done.py`: the cached sets are returned as copies, so a caller cannot change what the next caller sees.

### Assumptions accepted
- The advice judges without the team condition. This is the conservative reading of UC-F6-03 and NFR-PERF-06.
- One board run is a single snapshot: a change made to the repository during the run is not seen.

### Follow-ups
- Add mirrored unit tests for `BoardDoneTickets`, `BoardRunRecord` and `BoardLimitGate`.
- Describe the read-only advice and the once-per-run reads in `src/hscaffold/module/board/README.md`.
