# Parity checklist

The parity checklist is the list of everything the bootstrap harness does, row by row, with the engine feature that
replaces each part and the test that proves the engine does the same. The bootstrap harness is SimpleERP's ticket
harness copied into this repository, in `.claude/` ([D34](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)).
It is removed once phase P5 is done, and the engine must have taken over everything it does before that. The checklist
is the guard of that removal ([REQ-T06-19](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)),
and the behaviour that must not change is the one of [D47](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

## What the checklist is

The checklist has one row per item of the bootstrap, and the items come from three sources:

- **`rule`**: each ticket rule `TKT-1` to `TKT-36` of `.claude/rules/tickets.md`;
- **`command`**: each command the person runs, listed in `.claude/rules/command-skills.json`;
- **`script`**: each script, hook, workflow and CI script of the bootstrap harness.

The items are listed by `BootstrapInventory`, in `tests/e2e/parity/inventory/inventory.py`, which reads the bootstrap
as it is on disk. The page is `docs/technical/parity.md`, and it is the only place where the rows are written.

## How the check reads it

`tests/e2e/parity/check/check.py` reads this page with `ParityChecklist`, in `tests/e2e/parity/checklist/checklist.py`,
and compares its rows with the inventory and with the tests:

```bash
uv run pytest tests/e2e/parity -n 2
```

The check lists every row that names a test of the parity suite, and every test named by a row must exist and be a
test function of its class. `tests/e2e/parity/check/test_repository.py` runs the check on this repository.

## How the removal is held

The removal of the bootstrap harness is held while the checklist has any of these:

- a row in the state `failing`, whose test is marked `xfail` (strict): while the engine lacks the feature the suite stays green, and once the engine does it pytest reports an unexpected pass, which strict mode makes a failure, so the suite goes red and the row must move to `carried` with its mark removed;
- a **missing** item, which the bootstrap holds but no row names;
- a **stale** row, which names an item the bootstrap no longer holds;
- an **untested** row, whose test does not exist;
- an **undecided** row, in the state `dropped`, with no decision recorded.

The check names each held row, so that the removal is never held by an unnamed row. No row is `dropped` today: no owner
has recorded a decision for one, so every item is either `carried` or `failing`.

When a row names more than one test, its state is `failing` when any of those tests is marked `xfail`, and the row names
that test. A row is therefore never reported as carried while one of its tests still fails.

## The checklist

The table lists the items in the order of the inventory. The state `carried` means the engine proves the item with a
passing test, and `failing` means the engine does not yet do it, as the failing rows below say.

| Source | Item | Engine feature | Test file | Test | State | Why | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rule | `TKT-1` | `hscaffold.module.ticket.opening.opening.TicketOpening` | `tests/e2e/parity/plan/test_opening.py` | `TestOpeningParity.test_a_ticket_gets_one_folder_named_by_its_roadmap_id` | carried |  |  |
| rule | `TKT-2` | `hscaffold.module.ticket.opening.opening.TicketOpening` | `tests/e2e/parity/plan/test_opening.py` | `TestOpeningParity.test_the_page_states_its_sections_in_order_and_links_the_specification` | carried |  |  |
| rule | `TKT-3` | `hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate` | `tests/e2e/parity/plan/test_approval.py` | `TestPlanApprovalParity.test_a_plan_is_built_only_once_the_person_writes_the_approved_line` | carried |  |  |
| rule | `TKT-4` | `hscaffold.module.ticket.run.wave.wave.TicketWave` | `tests/e2e/parity/run/test_wave.py` | `TestWaveParity.test_independent_tasks_run_at_once_and_a_dependent_one_waits_for_them` | carried |  |  |
| rule | `TKT-5` | `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder` | `tests/e2e/parity/run/test_worktree.py` | `TestWorktreeParity.test_a_worker_starts_from_the_uncommitted_work_and_hands_off_only_its_own_changes` | carried |  |  |
| rule | `TKT-6` | `hscaffold.module.ticket.done.check.check.DoneCheck` | `tests/e2e/parity/review/test_done.py` | `TestDoneParity.test_a_passed_verdict_is_reused_while_the_code_is_unchanged` | carried |  |  |
| rule | `TKT-7` | a reasoning level for each agent kind | `tests/e2e/parity/progress/test_timing.py` | `TestTimingParity.test_each_agent_kind_has_its_reasoning_level` | failing |  |  |
| rule | `TKT-8` | `hscaffold.module.ticket.progress.progress.TicketProgressFile` | `tests/e2e/parity/plan/test_approval.py` | `TestPlanApprovalParity.test_the_assumptions_of_the_agents_are_listed_for_the_person` | carried |  |  |
| rule | `TKT-9` | a progress source that reads the journal of a run | `tests/e2e/parity/progress/test_report.py` | `TestProgressParity.test_the_journal_of_a_run_can_be_reported` | carried |  |  |
| rule | `TKT-10` | the overall time of a ticket and between its runs | `tests/e2e/parity/progress/test_timing.py` | `TestTimingParity.test_the_overall_time_of_a_ticket_is_written` | failing |  |  |
| rule | `TKT-11` | `hscaffold.engine.orchestrator.run.journal.resume.resume.JournalResumePlanner` | `tests/e2e/parity/run/test_wave.py` | `TestWaveParity.test_a_reworded_title_does_not_run_an_integrated_task_again` | carried |  |  |
| rule | `TKT-12` | `hscaffold.module.ticket.review.review.TicketReview` | `tests/e2e/parity/review/test_review.py` | `TestReviewParity.test_a_confirm_review_reads_only_what_the_fixes_changed` | carried |  |  |
| rule | `TKT-13` | `hscaffold.module.rule.hook.format.format.FormatEditedHook` | `tests/e2e/parity/hook/test_hook.py` | `TestHookParity.test_an_edited_file_alone_is_formatted` | carried |  |  |
| rule | `TKT-14` | `hscaffold.module.ticket.explanation.explanation.TicketExplanation` | `tests/e2e/parity/review/test_review.py` | `TestReviewParity.test_a_complete_run_writes_how_the_ticket_works_and_why` | carried |  |  |
| rule | `TKT-15` | `hscaffold.module.rule.hook.guard.git.git.GuardGitHook` | `tests/e2e/parity/git/test_flow.py` | `TestGitFlowParity.test_an_agent_cannot_push_to_a_long_lived_branch` | carried |  |  |
| rule | `TKT-16` | `hscaffold.module.ticket.start.rule.area.area.StartArea` | `tests/e2e/parity/start/test_rule.py` | `TestStartRuleParity.test_two_tickets_of_one_area_do_not_run_in_the_same_checkout` | carried |  |  |
| rule | `TKT-17` | `hscaffold.module.board.move.move.BoardMove` | `tests/e2e/parity/git/test_board.py` | `TestBoardParity.test_a_ticket_card_moves_with_its_epic_and_phase` | carried |  |  |
| rule | `TKT-18` | `hscaffold.module.ticket.finish.finish.TicketFinish` | `tests/e2e/parity/review/test_push.py` | `TestPushParity.test_the_approved_code_is_checked_again_before_it_is_committed` | carried |  |  |
| rule | `TKT-19` | sending another task's file to its owner from a hand-off | `tests/e2e/parity/run/test_fix.py` | `TestFixParity.test_the_rest_of_a_hand_off_is_applied_without_running_its_task_again` | carried |  |  |
| rule | `TKT-20` | `hscaffold.module.ticket.group.group.TicketGroup` | `tests/e2e/parity/start/test_group.py` | `TestGroupParity.test_an_issue_number_names_its_ticket` | carried |  |  |
| rule | `TKT-21` | `hscaffold.module.ticket.opening.check.check.TicketCheck` | `tests/e2e/parity/team/test_screen.py` | `TestScreenParity.test_a_front_end_ticket_with_no_screen_and_no_reason_is_a_problem` | carried |  |  |
| rule | `TKT-22` | `hscaffold.module.rule.check.check.RuleCheck` | `tests/e2e/parity/hook/test_enforcer.py` | `TestEnforcerParity.test_a_rule_without_an_enforcer_that_runs_is_a_gap` | carried |  |  |
| rule | `TKT-23` | `hscaffold.module.ticket.start.rule.rule.StartRule` | `tests/e2e/parity/start/test_rule.py` | `TestStartRuleParity.test_a_done_ticket_is_done_whatever_it_left_behind` | carried |  |  |
| rule | `TKT-24` | `hscaffold.module.ticket.start.rule.done.done.DoneTickets` | `tests/e2e/parity/hook/test_convention.py` | `TestConventionParity.test_done_tickets_are_read_in_a_shallow_clone_with_no_local_development_branch` | carried |  |  |
| rule | `TKT-25` | `hscaffold.module.board.branch.listing.listing.BranchListing` | `tests/e2e/parity/git/test_branch.py` | `TestBranchParity.test_every_branch_gets_one_verdict_against_the_development_branch` | carried |  |  |
| rule | `TKT-26` | `hscaffold.module.board.release.release.ReleaseFlow` | `tests/e2e/parity/git/test_release.py` | `TestReleaseParity.test_the_suites_give_the_changelog_the_notes_and_the_test_report` | carried |  |  |
| rule | `TKT-27` | `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder` | `tests/e2e/parity/run/test_worktree.py` | `TestWorktreeParity.test_a_run_that_stops_keeps_only_the_work_not_integrated_until_it_is` | carried |  |  |
| rule | `TKT-28` | `hscaffold.module.setup.generation.pipeline.automerge.automerge.AutomergeJobRender` | `tests/e2e/parity/git/test_publish.py` | `TestPublishParity.test_the_labelled_pull_request_is_merged_by_the_pipeline` | carried |  |  |
| rule | `TKT-29` | a check of the shape of each folder's README | `tests/e2e/parity/doc/test_readme.py` | `TestReadmeParity.test_a_readme_without_the_shape_of_the_root_one_is_reported` | failing |  |  |
| rule | `TKT-30` | `hscaffold.module.ticket.start.rule.phase.phase.StartPhaseGate` | `tests/e2e/parity/progress/test_efficiency.py` | `TestEfficiencyParity.test_a_done_phase_without_its_report_holds_the_next_phase` | carried |  |  |
| rule | `TKT-31` | `hscaffold.module.rule.hook.guard.role.role.GuardRoleHook` | `tests/e2e/parity/team/test_role.py` | `TestRoleParity.test_no_role_removes_the_maintainer_approval_label` | carried |  |  |
| rule | `TKT-32` | a branch of each worker of its own | `tests/e2e/parity/team/test_worker.py` | `TestWorkerParity.test_each_worker_works_on_its_own_team_branch` | failing |  |  |
| rule | `TKT-33` | `hscaffold.extension.pack.python.python.PythonPack` | `tests/e2e/parity/hook/test_convention.py` | `TestConventionParity.test_the_code_rules_written_into_a_project_refuse_the_file_that_breaks_one` | carried |  |  |
| rule | `TKT-34` | `hscaffold.engine.skill.check.CommandSkillCheck` | `tests/e2e/parity/hook/test_skill.py` | `TestSkillParity.test_every_command_the_person_runs_is_a_skill_that_runs_it` | carried |  |  |
| rule | `TKT-35` | a cap on the agents started in a minute | `tests/e2e/parity/progress/test_throttle.py` | `TestThrottleParity.test_the_starts_of_a_minute_are_capped` | carried | The starts of a minute are capped by `orchestrator.throttle.max-starts-per-minute` ([REQ-T06-28](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-28-running-agents-and-starts-per-minute-are-capped-across-every-session-of-the-machine.md)), not by the credit budget. | [D63](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md) |
| rule | `TKT-36` | `hscaffold.module.board.claim.claim.TicketClaim` | `tests/e2e/parity/start/test_assignee.py` | `TestAssigneeParity.test_a_ticket_is_claimed_for_the_verified_account_before_it_is_planned` | carried |  |  |
| command | `tickets-approve` | `hscaffold.module.ticket.group.approval.approval.TicketGroupApproval` | `tests/e2e/parity/plan/test_approval.py` | `TestPlanApprovalParity.test_one_question_approves_the_awaiting_plans_of_a_group` | carried |  |  |
| command | `tickets-claim` | `hscaffold.module.board.claim.claim.TicketClaim` | `tests/e2e/parity/start/test_assignee.py` | `TestAssigneeParity.test_nothing_is_planned_without_a_verified_and_confirmed_assignee` | carried |  |  |
| command | `tickets-list` | a list of the open tickets | `tests/e2e/parity/start/test_group.py` | `TestGroupParity.test_the_open_tickets_and_their_files_are_listed` | failing |  |  |
| command | `tickets-check` | `hscaffold.command.ticket.ticket.TicketCommand` | `tests/e2e/parity/start/test_rule.py` | `TestStartRuleParity.test_the_person_can_force_a_run_from_the_command_line` | carried |  |  |
| command | `tickets-branches` | `hscaffold.module.board.branch.listing.listing.BranchListing` | `tests/e2e/parity/git/test_branch.py` | `TestBranchParity.test_every_branch_gets_one_verdict_against_the_development_branch` | carried |  |  |
| command | `tickets-prune` | `hscaffold.module.board.branch.prune.prune.BranchPrune` | `tests/e2e/parity/git/test_branch.py` | `TestBranchParity.test_the_finished_branches_are_deleted_after_a_backup_that_restores_them` | carried |  |  |
| command | `tickets-sync` | a fast-forward of the checked-out branch to the development branch | `tests/e2e/parity/git/test_branch.py` | `TestBranchParity.test_the_checkout_with_no_commit_of_its_own_follows_the_development_branch` | carried |  |  |
| command | `tickets-setup` | `hscaffold.module.rule.hook.git.flow.flow.GitHookFlow` | `tests/e2e/parity/start/test_group.py` | `TestGroupParity.test_the_git_hooks_of_a_clone_are_turned_on` | carried |  |  |
| command | `ticket-tree-diff` | `hscaffold.module.ticket.push.diff.diff.TicketDiff` | `tests/e2e/parity/run/test_worktree.py` | `TestWorktreeParity.test_the_person_can_ask_for_the_changes_of_one_ticket` | carried |  |  |
| command | `progress-review` | a command that times the person's code review | `tests/e2e/parity/progress/test_report.py` | `TestProgressParity.test_the_code_review_of_the_person_can_be_timed` | carried |  |  |
| command | `progress-stop` | a command that records a run stopped by hand | `tests/e2e/parity/progress/test_report.py` | `TestProgressParity.test_a_run_stopped_by_hand_can_be_recorded` | carried |  |  |
| command | `board-bootstrap` | `hscaffold.module.board.board.creation.creation.BoardCreation` | `tests/e2e/parity/git/test_board.py` | `TestBoardParity.test_the_board_holds_every_phase_epic_and_ticket_once` | carried |  |  |
| command | `board-refresh` | a board refresh that updates the items whose roadmap pages changed | `tests/e2e/parity/git/test_board.py` | `TestBoardParity.test_a_title_changed_in_the_roadmap_reaches_the_board` | carried |  |  |
| command | `publish-branch` | `hscaffold.module.board.publication.publication.BranchPublication` | `tests/e2e/parity/git/test_publish.py` | `TestPublishParity.test_the_title_and_the_body_file_make_the_pull_request_and_a_second_run_opens_no_other` | carried |  |  |
| script | `.claude/hooks/check_touched.py` | `hscaffold.module.rule.hook.check.check.CheckTouchedHook` | `tests/e2e/parity/hook/test_hook.py` | `TestHookParity.test_a_worker_is_sent_back_at_most_twice_and_the_main_checkout_is_left_alone` | carried |  |  |
| script | `.claude/hooks/format_edited.py` | `hscaffold.module.rule.hook.format.format.FormatEditedHook` | `tests/e2e/parity/hook/test_hook.py` | `TestHookParity.test_an_edited_file_alone_is_formatted` | carried |  |  |
| script | `.claude/hooks/guard_git.py` | `hscaffold.module.rule.hook.guard.git.git.GuardGitHook` | `tests/e2e/parity/git/test_flow.py` | `TestGitFlowParity.test_an_agent_cannot_push_to_a_long_lived_branch` | carried |  |  |
| script | `.claude/hooks/guard_ownership.py` | `hscaffold.module.rule.hook.guard.ownership.ownership.GuardOwnershipHook` | `tests/e2e/parity/hook/test_hook.py` | `TestHookParity.test_a_write_to_the_file_of_another_task_of_the_wave_is_refused` | carried |  |  |
| script | `.claude/hooks/guard_role.py` | `hscaffold.module.rule.hook.guard.role.role.GuardRoleHook` | `tests/e2e/parity/team/test_role.py` | `TestRoleParity.test_no_role_removes_the_maintainer_approval_label` | carried |  |  |
| script | `.claude/hooks/session/sync_branches.py` | a synchronisation command that the sync-branches hook starts | `tests/e2e/parity/git/test_branch.py` | `TestBranchParity.test_a_session_start_synchronises_the_branches` | carried |  |  |
| script | `.claude/hooks/throttle.py` | a credit check in front of the agents it starts | `tests/e2e/parity/progress/test_throttle.py` | `TestThrottleParity.test_an_agent_is_not_started_while_the_provider_is_held` | carried |  |  |
| script | `.claude/scripts/contracts/work_contract.py` | a starting commit in an approved plan | `tests/e2e/parity/team/test_worker.py` | `TestWorkerParity.test_an_approved_contract_records_its_starting_commit` | failing |  |  |
| script | `.claude/scripts/docs/icons.py` | `hscaffold.module.rule.icon.icon.PageIconCheck` | `tests/e2e/parity/doc/test_icon.py` | `TestIconParity.test_a_heading_without_its_icon_is_reported` | carried |  |  |
| script | `.claude/scripts/docs/readmes.py` | a check of the shape of each folder's README | `tests/e2e/parity/doc/test_readme.py` | `TestReadmeParity.test_a_readme_without_the_shape_of_the_root_one_is_reported` | failing |  |  |
| script | `.claude/scripts/github/board.py` | `hscaffold.module.board.sync.sync.BoardSync` | `tests/e2e/parity/git/test_board.py` | `TestBoardParity.test_a_sync_puts_every_card_in_the_column_the_repository_gives` | carried |  |  |
| script | `.claude/scripts/github/gitflow.py` | `hscaffold.module.rule.hook.git.flow.flow.GitHookFlow` | `tests/e2e/parity/git/test_flow.py` | `TestGitFlowParity.test_a_commit_on_the_development_branch_is_refused` | carried |  |  |
| script | `.claude/scripts/github/publish.py` | `hscaffold.module.board.publication.publication.BranchPublication` | `tests/e2e/parity/git/test_publish.py` | `TestPublishParity.test_a_protected_shared_or_unknown_branch_is_refused_before_any_push` | carried |  |  |
| script | `.claude/scripts/github/tidy_staged.py` | `hscaffold.module.rule.hook.git.commit.commit.GitCommitHook` | `tests/e2e/parity/git/test_flow.py` | `TestGitFlowParity.test_the_staged_python_files_are_formatted_at_commit` | carried |  |  |
| script | `.claude/scripts/layout/rewrite_ticket_documents.py` | a layout rewrite of ticket documents | `tests/e2e/parity/hook/test_convention.py` | `TestConventionParity.test_the_engine_has_a_command_that_rewrites_the_documents_of_moved_paths` | failing |  |  |
| script | `.claude/scripts/repair/repair.py` | a request for a new plan for a finding no task owns | `tests/e2e/parity/team/test_repair.py` | `TestRepairParity.test_a_finding_no_task_owns_stops_the_repair` | failing |  |  |
| script | `.claude/scripts/reports/efficiency.py` | `hscaffold.module.rule.efficiency.fact.fact.PhaseFactsReader` | `tests/e2e/parity/progress/test_efficiency.py` | `TestEfficiencyParity.test_the_facts_of_a_phase_are_read_from_its_tickets` | carried |  |  |
| script | `.claude/scripts/reports/lessons.py` | `hscaffold rule lesson` and the lessons check of `hscaffold rule check` | `tests/e2e/parity/hook/test_enforcer.py` | `TestEnforcerParity.test_the_engine_has_a_command_that_records_the_lessons` | carried |  |  |
| script | `.claude/scripts/reports/progress.py` | a progress source that reads the journal of a run | `tests/e2e/parity/progress/test_report.py` | `TestProgressParity.test_the_journal_of_a_run_can_be_reported` | carried |  |  |
| script | `.claude/scripts/reports/roadmap_gantt.py` | `hscaffold.module.ticket.schedule.gantt.gantt.RoadmapGantt` | `tests/e2e/parity/progress/test_efficiency.py` | `TestEfficiencyParity.test_the_estimates_of_the_next_phase_are_calibrated` | carried |  |  |
| script | `.claude/scripts/reports/statusline.py` | `hscaffold.module.rule.status.line.StatusLine` | `tests/e2e/parity/progress/test_report.py` | `TestProgressParity.test_the_status_line_shows_the_branch_the_running_tickets_and_the_board` | carried |  |  |
| script | `.claude/scripts/team/worker_checks.py` | a record of each check a worker runs | `tests/e2e/parity/team/test_worker.py` | `TestWorkerParity.test_a_hand_off_holds_the_checks_and_commits_of_the_worker` | failing |  |  |
| script | `.claude/scripts/team/worker_handoff.py` | the holding back of a blocked hand-off | `tests/e2e/parity/team/test_worker.py` | `TestWorkerParity.test_nothing_of_a_blocked_hand_off_is_integrated` | failing |  |  |
| script | `.claude/scripts/team/worker_worktrees.py` | a branch of each worker of its own | `tests/e2e/parity/team/test_worker.py` | `TestWorkerParity.test_each_worker_works_on_its_own_team_branch` | failing |  |  |
| script | `.claude/scripts/tickets/checks.py` | `hscaffold.module.ticket.done.check.check.DoneCheck` | `tests/e2e/parity/review/test_done.py` | `TestDoneParity.test_a_passed_verdict_is_reused_while_the_code_is_unchanged` | carried |  |  |
| script | `.claude/scripts/tickets/plan.py` | `hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement` | `tests/e2e/parity/plan/test_graph.py` | `TestPlanGraphParity.test_the_plan_page_holds_the_graph_and_its_rendered_view` | carried |  |  |
| script | `.claude/scripts/tickets/planning/planner_facts.py` | `hscaffold.module.ticket.plan.fact.fact.PlannerFacts` | `tests/e2e/parity/plan/test_approval.py` | `TestPlanApprovalParity.test_the_planner_starts_with_its_facts_already_written` | carried |  |  |
| script | `.claude/scripts/tickets/ticket_refs.py` | a sync of a ticket's specification links | `tests/e2e/parity/plan/test_opening.py` | `TestOpeningParity.test_the_plan_and_the_progress_refer_to_the_specifications_of_the_ticket` | failing |  |  |
| script | `.claude/scripts/tickets/ticket_tree.py` | `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder` | `tests/e2e/parity/run/test_worktree.py` | `TestWorktreeParity.test_a_worker_starts_from_the_uncommitted_work_and_hands_off_only_its_own_changes` | carried |  |  |
| script | `.claude/scripts/tickets/tickets.py` | the done, next and watch commands of a ticket | `tests/e2e/parity/start/test_group.py` | `TestGroupParity.test_the_command_line_answers_for_a_ticket` | failing |  |  |
| script | `.claude/scripts/verification/verification.py` | `hscaffold.module.ticket.verdict.verdict.VerdictFile` | `tests/e2e/parity/review/test_done.py` | `TestDoneParity.test_a_passed_verdict_is_void_once_the_code_it_judged_changes` | carried |  |  |
| script | `.claude/skills/ticket/scripts/check_plan.py` | `hscaffold.module.ticket.plan.arrangement.arrangement.PlanArrangement` | `tests/e2e/parity/plan/test_graph.py` | `TestPlanGraphParity.test_a_tests_task_that_pins_no_interface_is_refused` | carried |  |  |
| script | `.claude/skills/ticket/scripts/check_plan_paths.py` | `hscaffold.module.ticket.run.gate.gate.TicketRunGate` | `tests/e2e/parity/plan/test_graph.py` | `TestPlanGraphParity.test_a_path_cited_without_a_link_that_is_not_there_is_named` | carried |  |  |
| script | `.claude/skills/ticket/scripts/check_ticket.py` | `hscaffold.module.ticket.opening.check.check.TicketCheck` | `tests/e2e/parity/plan/test_opening.py` | `TestOpeningParity.test_the_ticket_check_refuses_sections_out_of_order` | carried |  |  |
| script | `.claude/skills/ticket/scripts/spec_ids.py` | `hscaffold.module.spec.check.structure.reference.id.SpecIdCheck` | `tests/e2e/parity/plan/test_opening.py` | `TestOpeningParity.test_each_specification_id_resolves_to_its_page` | carried |  |  |
| script | `.claude/workflows/ticket-plan.js` | `hscaffold.module.ticket.plan.document.document.TicketPlanFile` | `tests/e2e/parity/plan/test_approval.py` | `TestPlanApprovalParity.test_a_ticket_is_opened_planned_and_left_for_the_person` | carried |  |  |
| script | `.claude/workflows/ticket-run.js` | `hscaffold.module.ticket.plan.document.document.TicketPlanFile` | `tests/e2e/parity/run/test_wave.py` | `TestWaveParity.test_an_approved_plan_runs_to_the_person_s_code_review_with_nothing_committed` | carried |  |  |
| script | `.github/scripts/releases/close_done.py` | `hscaffold.module.board.sync.sync.BoardSync` | `tests/e2e/parity/git/test_release.py` | `TestReleaseParity.test_the_merged_work_closes_its_tickets_epics_phase_and_milestone_once` | carried |  |  |

## Built beyond the checklist

The engine also does the following, which the bootstrap harness did not do as a row of the checklist.

- A plan owns every file its tasks need, beside `TKT-4` and `TKT-19`: T9.75,
  [REQ-T06-35](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-35-a-plan-owns-every-file-its-tasks-need.md).
  - The planner's facts list, for each public name a ticket may change, the files that import it. A language pack
    lists them through its `ImporterScanner` ([language pack interface](interfaces/language-pack.md)); the Python pack
    provides one, and a pack without one lists none, so the plan check refuses nothing for its files.
  - The plan check refuses a plan whose task changes a name and leaves an importer inside the ticket's areas with no
    owner, and names the name and the file. An unowned importer outside the areas is a warning shown with the plan, and
    the plan is not refused.
  - A proved blocking file inside the areas is given to the blocked task, which is retried, with no question to the
    person; the approval of the plan stands and `PROGRESS.md` names the file and the task. A proved blocking file
    outside the areas stops the run and is named for the person.
  - A brief that waits for a ticket already done is flagged by the plan check, with the task and the ticket, as a
    warning shown with the plan and never a refusal.

## Speed-ups already built

The push run reuses the passing verdict of the ticket's own tree
([REQ-T06-32](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-32-the-push-run-reuses-the-passing-verdict-of-the-ticket-s-own-tree.md),
built by T9.72, beside `TKT-6` and `TKT-18`). After the push approval, the engine reuses the passing verdict while the
ticket's own files and the code of its checks are unchanged, even when the base branch has moved, provided the project's
CI runs the whole suite on the merge. It still checks the merge, the documents and the convention suite, and otherwise
runs every check again ([D67](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md),
[D47](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
The reuse is decided by [`DoneCheck`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/module/ticket/done/check/check.py) and the push run is built by
[`pipeline.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/module/ticket/push/pipeline/pipeline.py).

The queues of a run are measured, built by T9.73
([REQ-T06-33](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-33-the-queues-of-a-run-are-measured.md),
beside `TKT-10` and `TKT-35`, under [D67](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)).
Each check's times and slot wait are recorded in the verdict file, a hand-back check's give-up is an event of the run,
each agent's throttle wait is in the run's journal, each distinct start-rule refusal is in `PROGRESS.md`, and the time
from approval to the first build run is in a phase's facts.

## Speed-ups still to build

Five speed-ups of the ticket flow, decided by the owner
([D67](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/technical/d67-faster-tickets-with-the-same-gates.md)), are built in the engine by the tickets
below. Each keeps every quality gate. They have no row in the table above, which lists only what the bootstrap harness
holds and names a test for each row.

- Only what a fix changed is verified between full runs: T9.74,
  [REQ-T06-34](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-34-between-full-runs-only-what-a-fix-changed-is-verified.md),
  beside `TKT-6`.
- The test job of a generated pipeline is split into shards: T9.76,
  [REQ-T03-10](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-10-the-test-job-of-a-generated-pipeline-split-into-shards.md),
  beside `TKT-15`.

## The rows that fail today

Each row below is in the state `failing`: its test is marked `xfail`, and the engine lacks what the test asks for.

- `TKT-7`: The engine lacks a reasoning level for each agent kind.
- `TKT-10`: The engine lacks the overall time of a ticket and between its runs.
- `TKT-29`: The engine lacks a check of the shape of each folder's README.
- `TKT-32`: The engine lacks a branch of each worker of its own.
- `tickets-list`: The engine lacks a list of the open tickets.
- `.claude/scripts/contracts/work_contract.py`: The engine lacks a starting commit in an approved plan.
- `.claude/scripts/docs/readmes.py`: The engine lacks a check of the shape of each folder's README.
- `.claude/scripts/layout/rewrite_ticket_documents.py`: The engine lacks a layout rewrite of ticket documents.
- `.claude/scripts/repair/repair.py`: The engine lacks a request for a new plan for a finding no task owns.
- `.claude/scripts/team/worker_checks.py`: The engine lacks a record of each check a worker runs.
- `.claude/scripts/team/worker_handoff.py`: The engine lacks the holding back of a blocked hand-off.
- `.claude/scripts/team/worker_worktrees.py`: The engine lacks a branch of each worker of its own.
- `.claude/scripts/tickets/ticket_refs.py`: The engine lacks a sync of a ticket's specification links.
- `.claude/scripts/tickets/tickets.py`: The engine lacks the done, next and watch commands of a ticket.
