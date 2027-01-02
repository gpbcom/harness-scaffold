# 🧠 Harness lessons

Every problem the ticket harness has caused or let through, while planning or running the tickets of the
roadmap. The rules are in [`.claude/rules/tickets.md`](../../.claude/rules/tickets.md); this page keeps what
happened, so that each problem is closed once and never met twice
([TKT-22](../../.claude/rules/tickets.md#tkt-22)).

## How this page works

- **`lessons.py` writes this page, and nothing else does**: `python3 .claude/scripts/reports/lessons.py add`
  records a lesson the day it is met, `update` changes it, and `check` (run by CI) refuses a page in another
  shape, or a lesson the harness cites that is not here.
- One lesson per problem, with an ID (`L-<nn>`) that never changes and is never reused. The lessons the
  harness cites from the project it was copied from keep the IDs they had there, so the IDs have gaps.
- Each lesson has the same parts: **Status**, **Seen**, **What happened**, **Cause**, **Fix**, then
  **Test** and **Rule** once it is fixed.
- A lesson is closed (🟢) only with the three things the harness asks of every gap: the fix, a test that
  fails without it, and the rule that lists that test among its enforcers in
  [`.claude/rules/enforcement.json`](../../.claude/rules/enforcement.json) (TKT-22).

| Status | Means |
| --- | --- |
| 🔴 Open | Not fixed. The next run can meet it again |
| 🟡 Worked around | Handled by hand or by a habit of the session, with no test or rule behind it |
| 🟢 Closed | Fixed, tested and ruled |
| ⚪ By design | Expected behaviour, recorded so nobody "fixes" it |

## <a id="summary"></a>📑 Summary

| ID | Date | Problem | Status |
| --- | --- | --- | --- |
| [L-22](#l-22) | 2026-11-20 | A ticket's checks fail on the half-built work of the other tickets in the shared checkout | 🟢 Closed |
| [L-28](#l-28) | 2026-11-20 | A wrong import of the project's own code was taken for a missing tool, so no fixer was sent | 🟢 Closed |
| [L-30](#l-30) | 2026-11-20 | `gh pr edit` fails on the deprecated Projects (classic), so `finish` could not update the pull request | 🟢 Closed |
| [L-31](#l-31) | 2026-11-20 | The start rule is read by a model, which reported the ticket's test errors as a refusal | 🟢 Closed |
| [L-32](#l-32) | 2026-11-20 | A failing check was sent to the owner of the first file it was given, not of the file it failed on | 🟢 Closed |
| [L-34](#l-34) | 2026-11-23 | A fix round of one ticket changed another running ticket's files, and took them as its own | 🟢 Closed |
| [L-35](#l-35) | 2026-11-23 | The runner `cd`-ed into the JSON that `ticket_tree.py home` prints | 🟢 Closed |
| [L-36](#l-36) | 2026-11-23 | `finish` pushed the commit, then failed on `gh pr edit` and left the ticket open | 🟢 Closed |
| [L-37](#l-37) | 2026-11-23 | A task blocked only by files a later wave writes stopped the ticket | 🟢 Closed |
| [L-38](#l-38) | 2026-11-23 | Continuing a ticket hit the area lock of a ticket admitted with it | 🟢 Closed |
| [L-40](#l-40) | 2026-11-26 | The runner read a warning as a refusal: it guessed the exit code | 🟢 Closed |
| [L-41](#l-41) | 2026-11-26 | A review finding in the ticket's own TICKET.md went to code tasks, which could not change it | 🟢 Closed |
| [L-42](#l-42) | 2026-11-26 | Finishing one ticket made the next one's changes table stale, and its finish refused | 🟢 Closed |
| [L-43](#l-43) | 2026-11-26 | The ticket checks run pytest on one worker, CI on two: a test only CI refuses passed every check | 🟢 Closed |
| [L-44](#l-44) | 2026-11-29 | A task blocked by a file no task of the plan owns was retried unchanged, then the run stopped vaguely | 🟢 Closed |
| [L-45](#l-45) | 2026-12-01 | A convention test's offenders reached the fixers one file per verification round | 🟢 Closed |
| [L-46](#l-46) | 2026-11-28 | A worker acted on the user message relayed to every agent of its run | 🟢 Closed |
| [L-47](#l-47) | 2026-11-28 | The /tmp quota filled up and broke the ticket checks | 🟢 Closed |
| [L-48](#l-48) | 2026-11-28 | An agent told to remove its scratch files emptied the session's whole scratchpad | 🟡 Worked around |
| [L-49](#l-49) | 2026-11-29 | A specification merged to develop stayed invisible to the ticket tools on feature/tickets | 🟡 Worked around |
| [L-50](#l-50) | 2026-12-01 | An old Claude process kept driving the ticket runs after a VS Code reload | 🟡 Worked around |
| [L-51](#l-51) | 2026-12-02 | A named workflow ran the copy loaded at session start, not the merged one | 🟡 Worked around |
| [L-52](#l-52) | 2026-12-03 | The worker worktrees of the ticket workflows piled up while any ticket was open | 🟢 Closed |
| [L-53](#l-53) | 2026-12-03 | finish committed a rewritten executable file with mode 100644 | 🟢 Closed |
| [L-54](#l-54) | 2026-12-03 | A merge by automerge starts no CI on develop, so no Playwright or image publish follows it | 🔴 Open |
| [L-55](#l-55) | 2026-12-03 | A GitHub runner drew the backend graph otherwise than a laptop, so the graph check failed | 🟢 Closed |
| [L-56](#l-56) | 2026-12-03 | The harness cited lessons that no page of this repository held | 🟢 Closed |
| [L-57](#l-57) | 2026-12-03 | A ticket's finish drew graphs with an older drawer than develop's, so CI's full graph check failed | 🟡 Worked around |
| [L-58](#l-58) | 2026-12-03 | A redrawn code graph ran Playwright | ⚪ By design |
| [L-59](#l-59) | 2026-12-04 | The start rule ignored a prerequisite closed on GitHub | 🟢 Closed |
| [L-60](#l-60) | 2026-12-04 | Two convention rules refused every command class that logs | 🟢 Closed |
| [L-61](#l-61) | 2026-12-04 | Agents wrote dashed banners and passed loggers down | 🟢 Closed |
| [L-62](#l-62) | 2026-12-04 | Two test_enums.py files could not both be collected | 🟢 Closed |
| [L-63](#l-63) | 2026-12-04 | A model validator without @classmethod failed ruff | 🟢 Closed |
| [L-64](#l-64) | 2026-12-04 | A Validators banner spread into every model of T0.06 | 🟢 Closed |
| [L-65](#l-65) | 2026-12-04 | roadmap_gantt.py pilots lists pilots that are already merged | 🟢 Closed |
| [L-66](#l-66) | 2026-12-04 | A workflow run whose session process died stays live | 🟢 Closed |
| [L-67](#l-67) | 2026-12-04 | Local checks ran pytest outside GitHub Actions' environment | 🟢 Closed |
| [L-68](#l-68) | 2026-12-04 | The verifier blamed one failing test on every file a dumped text named | 🟢 Closed |
| [L-69](#l-69) | 2026-12-04 | A refused hand-off dropped the in-scope fix it carried | 🟢 Closed |
| [L-70](#l-70) | 2026-12-04 | No harness command fixed a finished ticket whose pull request went red | 🟢 Closed |
| [L-71](#l-71) | 2026-12-04 | A file no task owned stopped the run for a plan change | 🟢 Closed |
| [L-72](#l-72) | 2026-12-04 | A plan check_plan.py refuses is left as it is, and shown as planned | 🟢 Closed |
| [L-73](#l-73) | 2026-12-06 | Files of one entity spread over sibling folders passed every check | 🟢 Closed |
| [L-74](#l-74) | 2026-12-06 | The run gate read the harness files an adapter generates as stale paths of this repository | 🟢 Closed |
| [L-75](#l-75) | 2026-12-06 | The start rule cut every tests area to its first folder, so two adapters could never run at once | 🟢 Closed |
| [L-76](#l-76) | 2026-12-08 | The harness told the person to type its commands in a terminal instead of calling them from the chat | 🟢 Closed |
| [L-77](#l-77) | 2026-12-08 | Several sessions started agents with no shared limit, so together they could pass the provider's rate limit | 🟢 Closed |
| [L-78](#l-78) | 2026-12-08 | A fix round cannot fix a missing tool | 🔴 Open |
| [L-79](#l-79) | 2026-12-08 | checks.py emulates CI against tools CI installs but the laptop lacks | 🔴 Open |
| [L-80](#l-80) | 2026-12-08 | A coordinator edit outside the plan needs ticket_tree.py track | 🟡 Worked around |
| [L-81](#l-81) | 2026-12-08 | A run does not follow develop when develop moves under it | 🔴 Open |
| [L-82](#l-82) | 2026-12-08 | Plans of one sprint written at once cannot see each other's interfaces | 🔴 Open |
| [L-83](#l-83) | 2026-12-08 | tickets.py approve skips a plan in silence for 90 seconds after its ticket-plan run ends | 🟡 Worked around |
| [L-84](#l-84) | 2026-12-08 | A plan change of a running ticket has no approval command, and the plan check misses entity-folder names | 🟡 Worked around |
| [L-85](#l-85) | 2026-12-08 | A run stops on a block that adopt already resolved | 🔴 Open |
| [L-86](#l-86) | 2026-12-08 | The stale-path gate reads a product test's tmp_path fixture paths as repository paths | 🟡 Worked around |
| [L-87](#l-87) | 2026-12-08 | The TypeScript pack's generated projects do not install with pnpm 11 and later | 🟡 Worked around |
| [L-88](#l-88) | 2026-12-08 | adopt writes a blocked_by sentence into a task's files as if it were a path | 🔴 Open |
| [L-89](#l-89) | 2026-12-08 | A plan written before its prerequisite merged pins an interface the prerequisite delivered differently | 🔴 Open |
| [L-90](#l-90) | 2026-12-08 | A test-writer hands off tests that break the convention rules, and the implementers pay for it | 🔴 Open |
| [L-91](#l-91) | 2026-12-09 | The entity-folder scanner makes a wrong singular for "-es" plurals | 🔴 Open |
| [L-92](#l-92) | 2026-12-09 | A review fix that gives a task a README leaves out its graph folder | 🟢 Closed |
| [L-93](#l-93) | 2026-12-09 | A merged ticket's card stays In review on the board | 🟢 Closed |
| [L-94](#l-94) | 2026-12-14 | A run hands a convention scanner to a worker | 🔴 Open |
| [L-95](#l-95) | 2026-12-14 | The verdict sends a pytest failure to files named in captured DEBUG lines | 🔴 Open |
| [L-96](#l-96) | 2026-12-17 | A report shows agents running for 16 hours when they took minutes | 🟢 Closed |
| [L-97](#l-97) | 2026-12-17 | The saved times of a ticket leave out its commit and its publication | 🔴 Open |
| [L-98](#l-98) | 2026-12-17 | A failing test no task owns gets no fixer, and the run stops without naming it | 🟢 Closed |
| [L-99](#l-99) | 2026-12-17 | A problem a finished task reports in another file is lost | 🟢 Closed |
| [L-100](#l-100) | 2026-12-17 | A test that takes a real adapter as its example of one not built yet breaks when it is built | 🔴 Open |
| [L-101](#l-101) | 2026-12-17 | An agent that starts in a sub-folder of the main checkout is taken for a worker | 🟢 Closed |
| [L-102](#l-102) | 2026-12-18 | The run gate reads a default value of the product's configuration as a missing repository path | 🟢 Closed |
| [L-103](#l-103) | 2026-12-18 | A ticket in its own worktree home cannot get a fix-up | 🟢 Closed |
| [L-104](#l-104) | 2026-12-18 | A pull request merged by hand leaves the other open pull requests behind develop | 🟡 Worked around |
| [L-105](#l-105) | 2026-12-18 | A refreshed ticket branch whose pull request is open cannot be published | 🟢 Closed |
| [L-106](#l-106) | 2026-12-18 | A merged ticket's leftover worktree still counts as an open ticket and holds its files | 🟢 Closed |
| [L-107](#l-107) | 2026-12-18 | A wave task blocked by a second, different file stopped the run after its one retry | 🟢 Closed |
| [L-108](#l-108) | 2026-12-18 | An adopted file was not the ticket's own, so the checks and finish left it out | 🟢 Closed |
| [L-109](#l-109) | 2026-12-18 | The milestone of watch wrote a run stopped while the Live runs section listed it live | 🟢 Closed |
| [L-110](#l-110) | 2026-12-18 | A pull request that conflicted with develop showed every check passed in the progress report | 🟢 Closed |
| [L-111](#l-111) | 2026-12-18 | The onto develop check told a file's owner to merge develop's version, and three rounds kept the same conflict | 🟢 Closed |
| [L-112](#l-112) | 2026-12-18 | The gate's runner answered before its command had finished, twice, and the run stopped on no output | 🟢 Closed |
| [L-113](#l-113) | 2026-12-18 | A fixer was given a guard test by adopt and exempted its own code from it | 🟢 Closed |
| [L-114](#l-114) | 2026-12-18 | refresh refused a replayed commit's conflict forever, with no way to merge it by hand | 🟢 Closed |
| [L-115](#l-115) | 2026-12-18 | next started fewer tickets than could run together, and the report offered tickets whose runs it listed live | 🟢 Closed |
| [L-116](#l-116) | 2026-12-18 | The run gate refused the sample paths a test task of the product feeds its fixtures | 🟢 Closed |
| [L-117](#l-117) | 2026-12-18 | Harness fixes merged on develop never reached the gates run from the main checkout | 🟢 Closed |
| [L-118](#l-118) | 2026-12-18 | A blocker that came back with a new problem ended the wave, its owner never told | 🟢 Closed |
| [L-119](#l-119) | 2026-12-18 | An adoption that leaves the plan failing check_plan.py stops the run | 🟢 Closed |
| [L-120](#l-120) | 2026-12-18 | readmes.py graph --help redrew every graph instead of printing its usage | 🟢 Closed |
| [L-121](#l-121) | 2026-12-18 | A finish published a commit that no longer merged onto develop | 🟢 Closed |
| [L-122](#l-122) | 2026-12-18 | The run gate refused the kinds of file a test task writes in tmp_path, in folders that exist | 🟢 Closed |
| [L-123](#l-123) | 2026-12-18 | A finish run again committed the whole shared checkout and pushed it | 🟢 Closed |
| [L-124](#l-124) | 2026-12-18 | A blocker path in no file of the repository is refused as a guard test | 🟢 Closed |
| [L-125](#l-125) | 2026-12-19 | A background telemetry delivery also sent the event of the command that started it | 🟢 Closed |
| [L-126](#l-126) | 2026-12-19 | A ticket whose only conflicts with develop were READMEs stopped at its gate | 🟢 Closed |
| [L-127](#l-127) | 2026-12-19 | A folder quoted as one candidate of a tuple in a plan's code was read as a stale path | 🟢 Closed |
| [L-128](#l-128) | 2026-12-19 | A refresh pushed a commit on the develop it fetched before its rebuild, not the one merged during it | 🟢 Closed |
| [L-129](#l-129) | 2026-12-19 | Tickets that each add a section to conf/app.yaml waited for each other | 🟢 Closed |
| [L-130](#l-130) | 2026-12-19 | Every integration redrew the graph of the whole package, which took 20 minutes | 🟢 Closed |
| [L-131](#l-131) | 2026-12-19 | check_ticket.py refused every screen page of this repository | 🟢 Closed |
| [L-132](#l-132) | 2026-12-21 | The made-up targets of an @include parser's examples in a plan were read as stale paths | 🟢 Closed |
| [L-133](#l-133) | 2026-12-21 | A guard test already fixed in the same round stopped the run | 🟢 Closed |
| [L-134](#l-134) | 2026-12-21 | A blocked worker was retried before the owner of its blocking file, done in the same wave, was integrated | 🟢 Closed |
| [L-135](#l-135) | 2026-12-21 | A worker's false claim on a file no task owns gave it the file and stopped the run | 🟢 Closed |
| [L-136](#l-136) | 2026-12-21 | A pull request with every check green stayed open: automerge did not run after the binaries workflow | 🟢 Closed |
| [L-137](#l-137) | 2026-12-21 | A GitHub API error in the merge step left a pull request with every check green unmerged | 🟢 Closed |
| [L-138](#l-138) | 2026-12-21 | The progress report dropped its whole worktrees section when a worktree vanished mid-read | 🟢 Closed |
| [L-139](#l-139) | 2026-12-21 | A finish whose only conflicts with develop were READMEs stopped the run | 🟢 Closed |
| [L-140](#l-140) | 2026-12-21 | A test keyring became the default keyring of later tests | 🟢 Closed |
| [L-141](#l-141) | 2026-12-21 | A refresh in a ticket's own home waited for the finishes of other homes | 🟢 Closed |
| [L-142](#l-142) | 2026-12-21 | A refresh held finish.lock for 100 minutes drawing its graphs while other finishes waited | 🟢 Closed |
| [L-143](#l-143) | 2026-12-21 | The report counted a cancelled check nowhere, so a pull request automerge could not merge looked green | 🟢 Closed |
| [L-144](#l-144) | 2026-12-21 | README graphs drawn during every ticket | 🟢 Closed |
| [L-145](#l-145) | 2026-12-21 | A refresh content-merged the README graphs it then threw away, for minutes per ticket | 🟢 Closed |
| [L-146](#l-146) | 2026-12-21 | A refresh --merged copy that predates develop's lines dropped them from the rebuilt commit | 🟢 Closed |
| [L-147](#l-147) | 2026-12-21 | The report showed a ticket with another ticket's pull request | 🟢 Closed |
| [L-148](#l-148) | 2026-12-22 | The stop hook refused a worker for mypy errors only in another task's tests | 🟢 Closed |
| [L-149](#l-149) | 2026-12-22 | The plan check accepted a files entry that is not a normalised path | 🟢 Closed |
| [L-150](#l-150) | 2026-12-22 | The plan check accepted a files entry in a folder the folder-names rule refuses | 🟢 Closed |
| [L-151](#l-151) | 2026-12-22 | The files of a project's layout and a test's listed inputs in a plan were read as stale paths | 🟢 Closed |
| [L-152](#l-152) | 2026-12-22 | The stop hook refused workers for a convention failure only in another open ticket's file | 🟢 Closed |
| [L-153](#l-153) | 2026-12-22 | The plan view a scribe redrew in the main checkout failed the verifier again, drawn by another ticket's renderer | 🟢 Closed |
| [L-154](#l-154) | 2026-12-22 | Pull requests waited on macOS packaging legs that GitHub cancelled before they started | 🟢 Closed |
| [L-155](#l-155) | 2026-12-22 | A ticket committed with an icon before its ID was left out of the shared pull request's title and reported as may start | 🟢 Closed |
| [L-156](#l-156) | 2026-12-22 | The stop hook refused a worker for the plan check of done tickets' PLAN.md it only restyled | 🟢 Closed |
| [L-157](#l-157) | 2026-12-22 | The check cap ran out before the full suite on a loaded machine | 🟢 Closed |
| [L-158](#l-158) | 2026-12-22 | pytest's shared temporary folder deleted under a long check run | 🟢 Closed |
| [L-159](#l-159) | 2026-12-22 | A script develop added reached the ticket homes without its executable bit | 🟢 Closed |
| [L-160](#l-160) | 2026-12-22 | fixup run from the main checkout refused a ticket with its own home | 🟢 Closed |
| [L-161](#l-161) | 2026-12-23 | A run stopped by hand left its agents' API throttle slots held | 🟢 Closed |
| [L-162](#l-162) | 2026-12-23 | An unawaited coroutine used as a condition passed mypy | 🟢 Closed |
| [L-163](#l-163) | 2026-12-23 | The suite outgrew a third of the check cap, and every harness pull request failed | 🟢 Closed |
| [L-164](#l-164) | 2026-12-23 | A ticket started in a checkout that lacked its merged prerequisite | 🟢 Closed |
| [L-165](#l-165) | 2026-12-23 | A failed test the ticket did not change was routed to the folder tests | 🟢 Closed |
| [L-166](#l-166) | 2026-12-23 | A changed integrated task was skipped on re-run | 🟢 Closed |
| [L-167](#l-167) | 2026-12-23 | The start rule let a second run start on a live ticket | 🟢 Closed |
| [L-168](#l-168) | 2026-12-23 | The plan check refused a plan past 99 tasks | 🟢 Closed |
| [L-169](#l-169) | 2026-12-23 | The Python test job's 20-minute limit cut a passing run | 🟢 Closed |
| [L-170](#l-170) | 2026-12-24 | A blocked file was adopted under its worker worktree path | 🟢 Closed |
| [L-171](#l-171) | 2026-12-24 | A task given files in new folders was refused their package markers | 🟢 Closed |
| [L-172](#l-172) | 2026-12-24 | Finish handed git a ticket path inside a worker worktree | 🟢 Closed |
| [L-173](#l-173) | 2026-12-24 | The plan outline was cut into parts by task count, so its parts grew with the plan | 🟢 Closed |
| [L-174](#l-174) | 2026-12-24 | A document fixer ran the full checks.py after its one fixed command | 🟢 Closed |
| [L-175](#l-175) | 2026-12-24 | Fixers blocked by each other's files were retried one by one | 🟢 Closed |
| [L-176](#l-176) | 2026-12-24 | A verdict page held a command line far bigger than the page | 🟢 Closed |
| [L-177](#l-177) | 2026-12-24 | A garbled plan outline part stopped the run | 🟢 Closed |
| [L-178](#l-178) | 2026-12-24 | adopt gave a worker the approved plan | 🟢 Closed |
| [L-179](#l-179) | 2026-12-25 | refresh replaced the person's uncommitted generated file without a word | 🟢 Closed |
| [L-180](#l-180) | 2026-12-25 | A review fix could break a README and the run only learnt it 21 minutes later | 🟢 Closed |
| [L-181](#l-181) | 2026-12-25 | The group-run test failed once in a dozen runs, on two races | 🟢 Closed |
| [L-182](#l-182) | 2026-12-25 | A re-planned task with no recorded definition counted as integrated | 🟢 Closed |
| [L-183](#l-183) | 2026-12-25 | A wording fix of an approved plan ran integrated tasks again and reset the push approval | 🟢 Closed |
| [L-184](#l-184) | 2026-12-25 | A test-writer invented a public interface the approved plan did not state | 🟢 Closed |
| [L-185](#l-185) | 2026-12-25 | A blocker claim ran the whole test suite and was asked again | 🟢 Closed |
| [L-186](#l-186) | 2026-12-24 | adopt gave a worker a file develop had already fixed | 🟢 Closed |
| [L-187](#l-187) | 2026-12-25 | adopt gave a test-writer a source file | 🟢 Closed |
| [L-188](#l-188) | 2026-12-25 | checks.py did not lint packaging/ | 🟢 Closed |
| [L-189](#l-189) | 2026-12-25 | readmes.py graph --all ran past its caller's limit | 🟢 Closed |
| [L-190](#l-190) | 2026-12-25 | roadmap_gantt.py build wrote headings the icons check refuses | 🟢 Closed |
| [L-191](#l-191) | 2026-12-24 | A run stopped by hand still read as running | 🟢 Closed |
| [L-192](#l-192) | 2026-12-24 | Workers wrote into the coordinator's scratchpad | 🟢 Closed |
| [L-193](#l-193) | 2026-12-28 | Git's messages were matched in English under any locale | 🟢 Closed |
| [L-194](#l-194) | 2026-12-28 | A run resumed after a hand stop still read as stopped | 🟢 Closed |
| [L-195](#l-195) | 2026-12-28 | A blocker claim was checked without the change that made its test fail | 🟢 Closed |
| [L-196](#l-196) | 2026-12-28 | A root file in a ticket's area widened the lock to whole folders | 🟢 Closed |
| [L-197](#l-197) | 2026-12-28 | The watch stopped a healthy run inside a long tool call | 🟢 Closed |
| [L-198](#l-198) | 2026-12-29 | The README check wanted a drawn graph shown that no ticket may show | 🟢 Closed |
| [L-199](#l-199) | 2026-12-29 | The README check judged the root README by the folder shape | 🟢 Closed |
| [L-200](#l-200) | 2026-12-29 | A Markdown page's Python blocks passed the checks and failed CI's ruff format | 🟢 Closed |
| [L-201](#l-201) | 2026-12-29 | The suite outgrew a third of the checks' time cap, which could not rise | 🟢 Closed |
| [L-202](#l-202) | 2026-12-29 | An area that is a mergeable file locked tickets the file lock let run | 🟢 Closed |
| [L-203](#l-203) | 2026-12-29 | Tickets that each change their own rows of the parity table ran one after another | 🟢 Closed |
| [L-204](#l-204) | 2026-12-30 | Killed pytest runs filled /tmp with their folders | 🟢 Closed |
| [L-205](#l-205) | 2026-12-30 | The Python test job's 30-minute limit cut a passing run | 🟢 Closed |
| [L-206](#l-206) | 2026-12-30 | A worker's own pytest runs used up /tmp's inodes | 🟢 Closed |
| [L-207](#l-207) | 2026-12-30 | The suite outgrew a third of the checks' 4800 s time cap | 🟢 Closed |
| [L-208](#l-208) | 2026-12-30 | The suite outgrew a third of the checks' 5400 s time cap | 🟢 Closed |
| [L-209](#l-209) | 2026-12-31 | A verifier past an hour in its one call of checks.py was written stopped | 🟢 Closed |
| [L-210](#l-210) | 2026-12-31 | The push run ran the whole suite again because develop had moved | 🟢 Closed |
| [L-211](#l-211) | 2026-12-31 | Pull requests waited 29 minutes for one serial test job | 🟢 Closed |
| [L-212](#l-212) | 2026-12-31 | Nothing recorded where a verifier's time goes nor what the tickets wait for | 🟢 Closed |
| [L-213](#l-213) | 2026-12-31 | Runs stop on files a plan gave no task, and on briefs that wait for merged tickets | 🟢 Closed |
| [L-214](#l-214) | 2026-12-31 | Every verify round ran the whole suite, its time cap at its ceiling | 🟢 Closed |
| [L-215](#l-215) | 2026-12-31 | An outline part whose task lost its wave skipped every wave | 🟢 Closed |
| [L-216](#l-216) | 2027-01-01 | A root file CI's harness job watches selected no harness test in the verifier | 🟢 Closed |
| [L-217](#l-217) | 2027-01-01 | The git guard ignored a cd inside a subshell | 🟢 Closed |
| [L-218](#l-218) | 2027-01-01 | A fix task for an unowned failure was refused every file no task owns | 🟢 Closed |
| [L-219](#l-219) | 2027-01-01 | Two runs at their gate on one area both refused themselves | 🟢 Closed |
| [L-220](#l-220) | 2027-01-01 | A bare cat waited on the Bash tool's standard input until its timeout | 🟢 Closed |
| [L-221](#l-221) | 2027-01-01 | A guard test was re-run in the shared checkout, where another ticket's tests first failed it | 🟢 Closed |
| [L-222](#l-222) | 2027-01-01 | A worker started from another running ticket's unfinished files of the shared checkout | 🟢 Closed |
| [L-223](#l-223) | 2027-01-01 | A file given to one fixer of a round stopped the run for another fixer it blocked | 🟢 Closed |
| [L-224](#l-224) | 2027-01-02 | The report skips a worktree that git is still creating or removing | 🟢 Closed |
| [L-225](#l-225) | 2027-01-02 | checks.py never built the documentation site, so a ticket's broken site links failed only in CI | 🟢 Closed |
| [L-226](#l-226) | 2027-01-02 | The suite reached 2111 s, past a third of the 6000 s check cap, and stopped T9.81 at Verify | 🟢 Closed |
| [L-227](#l-227) | 2027-01-02 | One failed agent ended a whole run in the live-run check | 🟢 Closed |

## <a id="lessons"></a>📋 Lessons

### <a id="l-22"></a>L-22: A ticket's checks fail on the half-built work of the other tickets in the shared checkout

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: `/issue-run P0`, verification of T0.10 at 14:40, with
  T0.12, T0.13 and T0.14 running beside it.
- **What happened:** T0.10's 18 tasks were integrated, then its checks failed 7 times, and 5 fix rounds could not help.
  None of the failures was in T0.10's files: `services/simulator` (T0.13) and `services/fleet` (T0.12) held only their
  tests, written first, and no `pyproject.toml` yet. The uv workspace glob `services/*` then broke every `uv run`: ruff,
  ruff format, mypy and pytest; `pnpm -r` linted, type-checked and tested `packages/ts/ui`, whose tests (T0.14, wave 1)
  wait for code not written yet. The fixers were sent files of other tickets, rightly refused to touch them
  ([TKT-19](../../.claude/rules/tickets.md#tkt-19)), and the run stopped.
- **Cause:** every running ticket shares the main checkout ([TKT-16](../../.claude/rules/tickets.md#tkt-16)). The
  verifier's `checks.py` picks the checks from the ticket's own files, but the tools themselves (`uv`, `pnpm -r`) read
  the whole workspace, other tickets' uncommitted work included. Tests come first
  ([TKT-4](../../.claude/rules/tickets.md#tkt-4)), so another ticket is red by design for most of its run.
- **Fix:** [`checks.py`](../../.claude/scripts/tickets/checks.py) runs every check in a clean temporary worktree of the
  shared branch's commit, into which it copies only the ticket's own changes (and deletes the files the ticket deleted),
  then removes it; Cargo shares the main checkout's build folder. Run on T0.10's real work beside the three other
  tickets, the same 51 files passed all 15 checks that had failed 7 times in the shared checkout. The test
  `test_the_checks_run_on_a_clean_tree_of_the_ticket_s_own_work_only` of
  [`tests/harness/checks/test_checks.py`](../../tests/harness/checks/test_checks.py) fails without it.
- **Test:** `tests/harness/checks/test_checks.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6), [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-28"></a>L-28: A wrong import of the project's own code was taken for a missing tool, so no fixer was sent

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: `/issue-run P0`, checks of T0.12 at 15:23, once
  [L-22](#l-22) and [L-27](#l-27) were out of the way.
- **What happened:** pytest could not collect 7 test files: the `swarm-rest` tests import `tests.api.…`, which does not
  resolve from the repository root, and `tests/postgres/test_postgres_fixture.py` imports `POSTGRES_APP_ROLE` from a
  `conftest` that resolves to the one of `swarm-nats`. Those are mistakes in the ticket's code. The run stopped as an
  environment problem, which goes to no agent ([TKT-6](../../.claude/rules/tickets.md#tkt-6)), so nobody was asked to
  fix them, and every re-run would have stopped the same way.
- **Cause:** `checks.py` flagged any output holding `ModuleNotFoundError` or `No module named` as the environment's
  fault, whatever the module.
- **Fix:** [`checks.py`](../../.claude/scripts/tickets/checks.py) flags a missing module as the environment's only when
  it is not the project's own code (`tests`, `conftest`, a folder of the repository, a package of `services/*/src` or
  `packages/python/*/src`). The parametrised test
  `test_a_missing_module_of_the_project_is_the_code_s_fault_not_the_environment_s` of
  [`tests/harness/checks/test_checks.py`](../../tests/harness/checks/test_checks.py) fails without it.
- **Test:** `tests/harness/checks/test_checks.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-30"></a>L-30: `gh pr edit` fails on the deprecated Projects (classic), so `finish` could not update the pull request

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: `/issue-run P0`, the finish of T0.14 at 15:39, on pull
  request #388 that T0.10 had opened.
- **What happened:** the commit of T0.14 was made and pushed, but `ticket_tree.py finish` stopped: `gh pr edit` failed
  with the GraphQL error "Projects (classic) is being deprecated" on `repository.pullRequest.projectCards`. The pull
  request kept T0.10's title and had no `Closes` line for T0.14, so merging it would not have closed issue #89.
- **Cause:** the installed `gh` reads the classic project cards of a pull request before editing it, and GitHub now
  refuses that query. Creating a pull request does not hit it, so the first ticket of a branch passes and the second
  fails.
- **Fix:** worked around by hand: the title and body were written with `gh api -X PATCH repos/gpbcom/swarm/pulls/388 -f
  title=... -f body=...`, exactly as `finish` builds them. To do: `pull_request()` in
  [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) updates the pull request with the REST API and adds
  the label with `gh api .../issues/<n>/labels`, with a test using a stand-in `gh`. Closed: 2026-11-26, refactor phase
  1. Enforced by [`test_ticket_tree.py`](../../tests/harness/ticket_tree/test_ticket_tree.py): `finish` updates an open
  pull request through the REST API.
- **Test:** `tests/harness/ticket_tree/test_ticket_tree.py`
- **Rule:** [TKT-15](../../.claude/rules/tickets.md#tkt-15), [TKT-24](../../.claude/rules/tickets.md#tkt-24)

### <a id="l-31"></a>L-31: The start rule is read by a model, which reported the ticket's test errors as a refusal

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: `/issue-run P0`, relaunch of T0.13 at 15:41.
- **What happened:** the run stopped at its gate with "The start rule refuses this ticket for now (TKT-16)". The problem
  it listed was a pytest collection error of T0.13's own tests, which the start rule never looks at. `python3
  .claude/scripts/tickets/tickets.py check --ticket T0.13` printed nothing and exited 0: the rule passed. The run was
  launched again at once. Seen again: relaunch of T0.13 at 17:20, after `develop` was merged into `feature/tickets`. The
  agent even wrote that `tickets.py check` exited 0 and printed nothing, and still returned the ticket's own pytest
  failures as a refusal. T0.13 was started with `--force`, on the person's decision.
- **Cause:** the gate of [`ticket-run.js`](../../.claude/workflows/ticket-run.js) asks an agent of type `verifier` to
  "run exactly" `tickets.py check`. The verifier's own instructions are to run `checks.py`: it ran the ticket's checks
  and returned their failures in the start rule's schema. A deterministic decision went through a model, and through an
  agent made for another job.
- **Fix:** every step of [`ticket-run.js`](../../.claude/workflows/ticket-run.js) and
  [`ticket-plan.js`](../../.claude/workflows/ticket-plan.js) that runs one deterministic command (the plan check, the
  start rule, the done check, the `TICKET.md` and `PLAN.md` checks, the documents check) goes to a new `runner` agent
  ([`runner.md`](../../.claude/agents/runner.md), haiku, Bash only), which runs exactly that command and reports its
  exit code and output. The workflow's `runExactly` decides from the exit code; the `verifier` only runs `checks.py`.
  The tests `test_a_command_run_exactly_goes_to_the_runner_and_the_exit_code_decides` and
  `test_the_start_rule_is_run_by_the_runner_never_the_verifier` of
  [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py) fail without it.
- **Test:** `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16), [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-32"></a>L-32: A failing check was sent to the owner of the first file it was given, not of the file it failed on

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: `/issue-run P0`, the last check rounds of T0.12, at
  15:37.
- **What happened:** ruff found three `PLW1510` errors (`subprocess.run` without `check=`), in
  `services/missions/tests/api/cli/test_missions_console_scripts.py`, its migrate-command test and
  `packages/python/swarm-storage/tests/storage/postgres/migrations/test_alembic_migrator.py`. The failure named
  `packages/python/swarm-rest/src/swarm_rest/__init__.py`, the first file ruff was given, so it went to K18, which owns
  it, found nothing wrong there and changed nothing. The rounds ran out and the run stopped.
- **Cause:** `Checks.check` in [`checks.py`](../../.claude/scripts/tickets/checks.py) recorded the `file` it was called
  with (`files[0]`), whatever the tool's output said.
- **Fix:** `failing_files()` reads the ticket's files the output names (ignoring lines that list many of them, such as
  an echoed command), and the check records one failure per file named, each with its lines, so each goes to its owner.
  The test `test_a_failure_goes_to_the_file_the_tool_names_not_to_the_first_file_it_was_given` of
  [`tests/harness/checks/test_checks.py`](../../tests/harness/checks/test_checks.py) fails without it. Run on T0.12's
  real ruff output, it names the three files.
- **Test:** `tests/harness/checks/test_checks.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-34"></a>L-34: A fix round of one ticket changed another running ticket's files, and took them as its own

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: T0.12, run `wf_86814e91-ecb`, 2026-11-23 at 13:23, with
  T0.13 running beside it.
- **What happened:** the import-groups rule (#395) failed T0.12's checks on the root `tests/` folder. The fix brief said
  "Files you may change: tests", so the fix agent also regrouped the imports of five test files of T0.13
  (`tests/simulator/test_command_isolation.py`, `tests/deploy/images/test_simulator_image.py`, ...). The integrator
  added them to T0.12's own files. T0.12's clean check tree then held a simulator test without the simulator service or
  its helpers: pytest could not collect it, the failure was flagged `environment`, and the run stopped. Seen again: the
  same day, T0.13's failures (import groups in `services/simulator`) were reported against the folder `tests` pytest was
  given, so the fix went to a task allowed to change `tests/` only: it reported `blocked` twice and the run stopped.
  T0.12's review fixes were blocked three rounds running because the tests the reviewer asked for were outside each fix
  task's files, and a blocked fix is never integrated. Worked around: the main session regrouped the simulator imports
  on the person's decision, T0.12 got a new task K33 owning every file of the fix, and the import-only changes to
  T0.10's and T0.14's committed files went into a commit of their own. To do as well: a failure names the files it
  failed on (from the test ids or messages), never only the folder given to the tool, and a review finding whose fix
  needs files of several tasks becomes one fix task owning all of them.
- **Cause:** the fix brief names a folder (`tests`), not files, and `ticket_tree.py integrate` adds every file of a
  hand-off to the ticket's own files without checking that another open ticket already owns it. The collection error of
  a project module was also taken for a missing tool (TKT-6 says it is not).
- **Fix:** worked around by removing the five files from `.git/swarm/T0.12/state.json` (they stay T0.13's) and running
  T0.12 again. To do: `integrate` refuses a file another open ticket owns, the fix brief lists files and never another
  ticket's, and `checks.py` does not flag a collection error of a repository module as `environment`, each with its test
  under `tests/harness/`. Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_ticket_tree.py`](../../tests/harness/ticket_tree/test_ticket_tree.py) (`integrate` refuses another open
  ticket's file), [`test_checks_environment.py`](../../tests/harness/checks/failures/test_checks_environment.py),
  [`test_checks_failing_files.py`](../../tests/harness/checks/failures/test_checks_failing_files.py) and
  [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py) (no fix task from a folder, one fix
  task for several owners).
- **Test:** `tests/harness/ticket_tree/test_ticket_tree.py`, `tests/harness/checks/failures/test_checks_environment.py`,
  `tests/harness/checks/failures/test_checks_failing_files.py`, `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16), [TKT-6](../../.claude/rules/tickets.md#tkt-6),
  [TKT-5](../../.claude/rules/tickets.md#tkt-5), [TKT-12](../../.claude/rules/tickets.md#tkt-12),
  [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-35"></a>L-35: The runner `cd`-ed into the JSON that `ticket_tree.py home` prints

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: T0.12, run `wf_bf707eb0-e5b`, 2026-11-23 at 14:31.
- **What happened:** the plan check stopped the run with `cd: {"home": "/home/.../swarm"}: No such file or directory`.
  `check_plan.py T0.12` itself prints nothing and exits 0.
- **Cause:** `runExactly` in [`ticket-run.js`](../../.claude/workflows/ticket-run.js) puts the `WHERE` prefix ("run
  `ticket_tree.py home`, then work from there") in front of the one command the haiku runner must run. The runner ran
  two commands, and `home` prints JSON, not a bare path, so it `cd`-ed into the JSON text.
- **Fix:** running it again failed the same way (`wf_3c322a8f-137`): the `runner` agent, new with #394, does it every
  time. Worked around in this session's copy of the script only: the plan check runs with no prefix, as the start rule
  already does (`wf_e1adbb8b-cbf`). To do: `ticket-run.js` gives the runner `cd <path> && <command>` as its one command
  and never the `WHERE` prefix, with a test in `tests/harness/wiring/`. Closed: 2026-11-26, refactor phase 1. Enforced
  by [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py): the runner gets one command,
  with its folder as a `cd`.
- **Test:** `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-36"></a>L-36: `finish` pushed the commit, then failed on `gh pr edit` and left the ticket open

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: T0.12, run `wf_87d5bcc7-3a2`, 2026-11-23 at 15:19; most
  likely T0.14 on 2026-11-20 too, whose `.git/swarm/T0.14/` was still there three days after its commit.
- **What happened:** the commit `T0.12: Service skeletons with row-level security` was pushed, then `gh pr edit` failed
  with "GraphQL: Projects (classic) is being deprecated (repository.pullRequest.projectCards)". Pull request #388 kept
  the title "Tickets T0.10, T0.14" and no `Closes` line for T0.12, and `finish` stopped before removing the ticket's
  state, so `tickets.py list` still shows the ticket as open.
- **Cause:** `pull_request()` in [`ticket_tree.py`](../../.claude/scripts/tickets/ticket_tree.py) updates the pull
  request with `gh pr edit`, whose GraphQL query reads the deprecated classic project cards and fails on this
  repository. The ticket's state is removed only after that step.
- **Fix:** worked around by setting the title and the body with `gh api -X PATCH repos/gpbcom/swarm/pulls/388` once
  T0.13 was pushed too. To do: `pull_request()` updates through the REST API (`gh api -X PATCH`, labels through `gh api
  .../issues/<n>/labels`), and `finish` removes the ticket's state once the commit is pushed, whatever the pull request
  step does, with tests under `tests/harness/ticket_tree/` using a stand-in `gh` that fails `pr edit`. Closed:
  2026-11-26, refactor phase 1. Enforced by
  [`test_ticket_tree.py`](../../tests/harness/ticket_tree/test_ticket_tree.py): the REST API update, and the state
  removed once pushed even when the pull request step fails.
- **Test:** `tests/harness/ticket_tree/test_ticket_tree.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5), [TKT-15](../../.claude/rules/tickets.md#tkt-15)

### <a id="l-37"></a>L-37: A task blocked only by files a later wave writes stopped the ticket

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: T0.15, run `wf_160ff812-f00`, 2026-11-23 at 18:46.
- **What happened:** K09 (wave 2) finished its work and handed it off, but reported `blocked` twice: first by the schema
  bundle `swarm_models.schema.json`, which K14 regenerates in wave 3; then also by the `swarm-i18n` package, which K13
  scaffolds in wave 3. The workflow sends only earlier-wave files to their owners (TKT-19). It retried K09 once, and
  stopped the ticket with "K09 not done after one retry".
- **Cause:** a worker treats any failing check as a blocker, even when the failure comes from a file the plan has a
  later task write. The workflow then counts a task reported `blocked` as not done, whatever blocks it.
- **Fix:** worked around by running `ticket_tree.py integrate --ticket T0.15 --task K09` and running T0.15 again. In the
  session copy of `ticket-run.js`, `laterOnly` now counts a task as done when every file in its `blocked_by` is owned by
  tasks of later waves, and the retry brief says such a failure does not block. To do: the same in
  [`ticket-run.js`](../../.claude/workflows/ticket-run.js) and in the workers' instructions, with a test in
  `tests/harness/wiring/`. Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py): a task blocked only by later-wave
  files counts as done.
- **Test:** `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-38"></a>L-38: Continuing a ticket hit the area lock of a ticket admitted with it

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: T0.18, run `wf_1c999bba-f76`, 2026-11-23 at 19:01.
- **What happened:** T0.11 and T0.18 were started together at 18:40, when `tickets.py next P0` let both start. When
  T0.18 ran again to continue from wave 4 (TKT-11), `tickets.py check` refused it: T0.11, open and stopped at its
  checks, changes `services/gateway`. The person had to allow `--force` for T0.18, and for T0.11's next run.
- **Cause:** The start rule's area lock only looks at which tickets are open now. It does not see that the ticket being
  run is already open itself, admitted at the same time as the other one. `next` let both start because neither was open
  yet, while their plans both change `services/gateway` ([L-13](#l-13)).
- **Fix:** worked around with `--force`, on the person's decision, logged in each `PROGRESS.md`. To do: `tickets.py
  check` applies the area lock only to a ticket that is not open yet; an open ticket continuing its run passes it;
  `next` never starts together two tickets whose areas or plan files overlap. Each with its test in
  `tests/harness/tickets/`. Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_tickets_area_lock.py`](../../tests/harness/tickets/test_tickets_area_lock.py): an open ticket passes the area
  lock, and `next` never starts two overlapping tickets.
- **Test:** `tests/harness/tickets/test_tickets_area_lock.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16), [TKT-11](../../.claude/rules/tickets.md#tkt-11)

### <a id="l-40"></a>L-40: The runner read a warning as a refusal: it guessed the exit code

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: T0.18, run `wf_272b02d1-0b0`, 2026-11-26.
- **What happened:** the gate ran `tickets.py check --ticket T0.18 --force`. With `--force`, the script prints the
  area-lock problem as a warning and exits 0. The `runner` agent reported exit code 1, and the run stopped as if the
  start rule had refused the ticket.
- **Cause:** the Bash tool shows no exit code when a command succeeds. The haiku runner inferred one from the text,
  which reads like a refusal. [L-31](#l-31) moved the decision to the exit code, but the exit code itself still came
  from a model's reading.
- **Fix:** Worked around in the session copy of `ticket-run.js`: `runExactly` appends `; echo "SWARM_EXIT_CODE=$?"` to
  the command, and the number it prints decides, whatever the runner says. To do: the same in
  [`ticket-run.js`](../../.claude/workflows/ticket-run.js) and `ticket-plan.js`, with a test in `tests/harness/wiring/`.
  Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py): the exit code the command prints
  decides.
- **Test:** `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6), [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-41"></a>L-41: A review finding in the ticket's own TICKET.md went to code tasks, which could not change it

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: T0.15, run `wf_700b1ad6-598`, 2026-11-26 at 16:45.
- **What happened:** the reviewer's only blocking finding was the `➖ No screen` reason in
  `docs/tickets/T0.15/TICKET.md`, which had become false once K18 and K20 changed the shells and the frames. `ownersOf`
  sent it to K18 and K20, the tasks the finding names, and both reported `blocked`: neither owns `TICKET.md`.
- **Cause:** no task of a plan owns the ticket's own `TICKET.md` and `PLAN.md`, which the ticket-writer and the scribe
  write. A finding on them has no owner the fix round can reach.
- **Fix:** Worked around: the main session corrected both lines in the reviewer's words before the confirm round. To do:
  `fixRound` sends a finding on `docs/tickets/<ID>/TICKET.md` to the `ticket-writer`, and one on `PLAN.md` to the
  `scribe`, never to the code tasks it names, with a test in `tests/harness/wiring/`. Closed: 2026-11-26, refactor phase
  1. Enforced by [`test_ticket_workflows.py`](../../tests/harness/wiring/test_ticket_workflows.py): findings on
  `TICKET.md` and `PLAN.md` go to the ticket-writer and the scribe.
- **Test:** `tests/harness/wiring/test_ticket_workflows.py`
- **Rule:** [TKT-12](../../.claude/rules/tickets.md#tkt-12), [TKT-2](../../.claude/rules/tickets.md#tkt-2)

### <a id="l-42"></a>L-42: Finishing one ticket made the next one's changes table stale, and its finish refused

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: T0.11, T0.15 and T0.18, pushed together in #396,
  2026-11-26.
- **What happened:** after `finish --ticket T0.11` committed the shared files (`uv.lock` among them), `finish --ticket
  T0.15` refused: its `EXPLAIN.md` changes table was out of date. The same happened to T0.18 after T0.15's commit.
- **Cause:** the changes table is the ticket's diff against `HEAD`, so a commit of another ticket that takes a shared
  file changes it. `finish` checks the table but does not rewrite it.
- **Fix:** Worked around: `ticket_tree.py changes --ticket <ID> --write` before each `finish`. To do: `finish` rewrites
  the table when the only change comes from shared files another ticket committed, with a test in
  `tests/harness/ticket_tree/`. Better still: no two open tickets share a file ([L-13](#l-13), [L-29](#l-29),
  [L-38](#l-38)). Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_ticket_tree_finish_documents.py`](../../tests/harness/ticket_tree/test_ticket_tree_finish_documents.py):
  `finish` rewrites a stale changes table.
- **Test:** `tests/harness/ticket_tree/test_ticket_tree_finish_documents.py`
- **Rule:** [TKT-14](../../.claude/rules/tickets.md#tkt-14), [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-43"></a>L-43: The ticket checks run pytest on one worker, CI on two: a test only CI refuses passed every check

- **Status:** 🟢 Closed
- **Seen:** In the harness the source project's was copied from: #396 (T0.11, T0.15, T0.18), 2026-11-26, job `python /
  services (gateway)`.
- **What happened:** `test_caller.py` of T0.11 parametrised tests with `uuid4()` values computed at collection time.
  With `pytest -n 2`, as CI runs it, the two xdist workers collected different test ids and pytest refused the run.
  Every check of the ticket had passed, because `checks.py` runs `uv run pytest -q`, on one worker.
- **Cause:** `checks.py` does not run pytest the way CI does.
- **Fix:** Fixed in the test (`0f67ac9`, the person's go-ahead): fixed UUIDs. To do: `checks.py` runs pytest with `-n 2`
  as AGENT.md and CI do, with a test in `tests/harness/checks/`. Closed: 2026-11-26, refactor phase 1. Enforced by
  [`test_checks_python.py`](../../tests/harness/checks/runs/test_checks_python.py): pytest runs with `-n 2`.
- **Test:** `tests/harness/checks/runs/test_checks_python.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-44"></a>L-44: A task blocked by a file no task of the plan owns was retried unchanged, then the run stopped vaguely

- **Status:** 🟢 Closed
- **Seen:** T1.18: worker K07 blocked by `.github/workflows/agent.yml`.
- **What happened:** The task was retried unchanged and the run stopped with a vague "not done after one retry", naming
  neither the file nor the change it needed.
- **Cause:** A blocking file that no task of the plan owns, in no wave, has no owner to fix it, so the retry could not
  change anything.
- **Fix:** Such a task is no longer retried: the wave integrates what finished, then the run stops naming each file, the
  task it blocks, the worker's problem and the plan change the person must approve before the re-run (TKT-11).
  Earlier-wave blockers keep the fix round and the retry. Commit 63a2a1ec4.
- **Test:** `tests/harness/workflows/blockers/test_unowned_blockers.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-45"></a>L-45: A convention test's offenders reached the fixers one file per verification round

- **Status:** 🟢 Closed
- **Seen:** T1.40, its verification rounds.
- **What happened:** A convention test that lists several offending files sent the fixers one file per round, so the
  rounds ran out before the list did.
- **Cause:** pytest under `-q` cut the middle of the list, `FailingFiles` read a line naming several changed files as a
  list rather than a failure, and `ticket-run.js` routed a failure by its file field only.
- **Fix:** `checks.py` and the hand-back hook run pytest with `-o verbosity_assertions=2`. `FailingFiles` gives each
  named file its own failure, opening on its offence. `ticket-run.js` splits a failure into one item per path a task
  owns, and the verifier returns one failure per offending file. Commit c3d2711ad.
- **Test:** `tests/harness/checks/failures/test_checks_offender_lists.py`,
  `tests/harness/workflows/offenders/test_offender_routing.py`, `tests/harness/wiring/test_agent_definitions.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-46"></a>L-46: A worker acted on the user message relayed to every agent of its run

- **Status:** 🟢 Closed
- **Seen:** T0.11, worker K09 (the metering package), launched in the turn of an unrelated instruction of the person.
- **What happened:** The person's "Clean up your self next time. Add that in the harness rules." reached every agent of
  the run as its request. K09 wrote its own TKT-27 into the main checkout's `.claude/rules/` with a test, outside its
  files and its worktree. It clashed with the real TKT-27 and blocked `follow-develop` until removed.
- **Cause:** The Workflow tool gives each agent the user message of the turn that launched the run, framed as the
  request that wins over its task, and nothing told the workers it was the coordinator's.
- **Fix:** Every agent definition says that a relayed user request is addressed to the coordinator: the agent acts only
  on its brief and reports what the message seems to ask.
- **Test:** `tests/harness/wiring/test_agent_definitions.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-47"></a>L-47: The /tmp quota filled up and broke the ticket checks

- **Status:** 🟢 Closed
- **Seen:** T0.13's checks: git "unable to write file" and unrelated automerge test failures.
- **What happened:** `checks.py` built each clean tree under `/tmp/erp-checks-*`. `/tmp` is a 16 GB tmpfs with a
  per-user quota, which filled up while `df` still showed free space.
- **Cause:** The clean trees and Claude Code's own caches shared the one quota of `/tmp`, and leftovers of killed runs
  were never removed.
- **Fix:** The clean trees live beside the main checkout, never in `/tmp` or `.git`, and the next run of `checks.py`
  removes what a killed one left.
- **Test:** `tests/harness/checks/gaps/test_checks_folder.py`
- **Rule:** [TKT-27](../../.claude/rules/tickets.md#tkt-27)

### <a id="l-48"></a>L-48: An agent told to remove its scratch files emptied the session's whole scratchpad

- **Status:** 🟡 Worked around
- **Seen:** A helper agent of the coordinator, briefed "Remove any scratch file you make (TKT-27)".
- **What happened:** The agent deleted the coordinator's 2-minute report scripts while the monitor still ran them.
- **Cause:** The scratchpad is shared by the session and every agent it starts, and "your scratch files" was read
  loosely.
- **Fix:** Each agent brief names a scratch sub-folder of its own, the only one it may delete. This is a habit of the
  session: no test or rule holds it.

### <a id="l-49"></a>L-49: A specification merged to develop stayed invisible to the ticket tools on feature/tickets

- **Status:** 🟡 Worked around
- **Seen:** D577 merged to develop (PR #989) while T1.44's ticket was being written.
- **What happened:** `check_ticket.py T1.44` failed on "unknown D577": the ticket-writer works in the main checkout on
  `feature/tickets`, which did not hold D577 yet.
- **Cause:** `feature/tickets` only catches up with `develop` when a run's `ticket_tree.py finish` refreshes it, and the
  guard forbids merging it by hand while runs are live.
- **Fix:** Before writing or planning a ticket that cites a new specification, wait until `origin/develop` is an
  ancestor of the main checkout's HEAD. A habit of the session.

### <a id="l-50"></a>L-50: An old Claude process kept driving the ticket runs after a VS Code reload

- **Status:** 🟡 Worked around
- **Seen:** A VS Code window restart while ticket runs were live.
- **What happened:** The previous process of the same conversation kept running with no window: its workflows, verifiers
  and report loops went on, relaunched `checks.py` when the resumed session stopped it, and the load reached 100 to 150.
- **Cause:** Two copies of one session drove the same tickets in the same checkout, and nothing tells a resumed session
  that its old process lives.
- **Fix:** After a resume or a reload, list the agents first and ask a busy twin session to stop its workflows and
  monitors. A habit of the session.

### <a id="l-51"></a>L-51: A named workflow ran the copy loaded at session start, not the merged one

- **Status:** 🟡 Worked around
- **Seen:** T1.44's run after PR #1023 changed `ticket-run.js` and `plan.py outline` together.
- **What happened:** The run failed with `t.files.join is not a function`: the workflow still expected the old outline
  while `plan.py`, read from disk, printed the new one.
- **Cause:** A named workflow is resolved from what the session loaded at its start, while the scripts it calls are read
  from disk at run time, so a merged harness change splits them.
- **Fix:** Until the session restarts, launch runs by `scriptPath` after a change to `.claude/workflows/` lands. A habit
  of the session.

### <a id="l-52"></a>L-52: The worker worktrees of the ticket workflows piled up while any ticket was open

- **Status:** 🟢 Closed
- **Seen:** The main checkout's `.claude/worktrees/`: about 110 `wf_*` worktrees.
- **What happened:** Every worker worktree and its `worktree-wf_*` branch was kept, long after its run had stopped.
- **Cause:** The branch judge kept every worker branch while any ticket was open, instead of judging it by its own run.
- **Fix:** A worker branch is judged by its own run: once that run has stopped, it is pruned with a backup by
  `tickets.py sync`, which each session start runs in the background.
- **Test:** `tests/harness/tickets/sync/test_worker_branches.py`
- **Rule:** [TKT-25](../../.claude/rules/tickets.md#tkt-25)

### <a id="l-53"></a>L-53: finish committed a rewritten executable file with mode 100644

- **Status:** 🟢 Closed
- **Seen:** The pre-commit tidy work, when `DerivedFiles` rewrote files at finish.
- **What happened:** A file `finish` rewrote, such as a formatted executable script, lost its executable bit in the
  ticket's commit.
- **Cause:** `ticket_tree.py finish` writes its commit with `git commit-tree` and added each rewritten blob with a fixed
  mode.
- **Fix:** `finish` keeps the mode the index gives each file, and uses 100644 only for a new one.
- **Test:** `tests/harness/ticket_tree/finish_modes/test_finish_modes.py`
- **Rule:** [TKT-13](../../.claude/rules/tickets.md#tkt-13)

### <a id="l-54"></a>L-54: A merge by automerge starts no CI on develop, so no Playwright or image publish follows it

- **Status:** 🔴 Open
- **Seen:** The design of PR #1033: no CI run on `develop` after a bot merge since 2026-12-02.
- **What happened:** `automerge.yml` merges with `GITHUB_TOKEN`. The push to `develop` it makes starts no workflow: no
  post-merge Playwright run and no image published from `develop`.
- **Cause:** GitHub starts no workflow for an event made with `GITHUB_TOKEN`, to avoid loops. Only `workflow_run`
  triggers and pushes made with another token start one.
- **Fix:** None yet.

### <a id="l-55"></a>L-55: A GitHub runner drew the backend graph otherwise than a laptop, so the graph check failed

- **Status:** 🟢 Closed
- **Seen:** The `graphs` job of PR #1033, on the first redraw on a runner.
- **What happened:** `readmes.py verify` found `backend/.graphify/graph.svg` not the graph graphify draws, while the
  laptop drew it byte for byte. Its report matched.
- **Cause:** From 500 nodes, `spring_layout` minimises with SciPy's L-BFGS-B. NumPy and OpenBLAS pick their kernels from
  the CPU and OpenBLAS splits its sums over the machine's cores, and the layout turned the last bit of their rounding
  into another picture.
- **Fix:** The drawer pins NumPy and holds it to its baseline kernels, and OpenBLAS to its Nehalem kernel on one thread.
  The `graphs` job uploads a graph it draws otherwise.
- **Test:** `tests/harness/docs/drawer/test_graph_drawer_environment.py`
- **Rule:** [TKT-29](../../.claude/rules/tickets.md#tkt-29)

### <a id="l-56"></a>L-56: The harness cited lessons that no page of this repository held

- **Status:** 🟢 Closed
- **Seen:** The runner agent and `ticket-run.js`, `ticket-plan.js`, `enforcement.json`, three rule pages and several
  harness classes, while bringing a lessons page to the project the engine was extracted from.
- **What happened:** The harness explained sixteen of its checks by a lesson ID (`L-22` to `L-45`) of a
  `docs/tickets/LESSONS.md` that did not exist here. Fourteen were the lessons of the harness this one was copied from.
  Two, L-44 and L-45, were coined in commits of the source project and recorded nowhere, with IDs that name other
  lessons there.
- **Cause:** The lessons page was written by hand in the harness this one was copied from and not brought along, and
  nothing checked that a cited lesson exists.
- **Fix:** `lessons.py` writes `docs/tickets/LESSONS.md` and `lessons.py check` fails on a lesson the harness cites that
  the page does not hold. The lessons the harness cites were brought here with their IDs, and L-44 and L-45 rebuilt from
  their commits.
- **Test:** `tests/harness/lessons/test_lessons_checker.py`
- **Rule:** [TKT-22](../../.claude/rules/tickets.md#tkt-22)

### <a id="l-57"></a>L-57: A ticket's finish drew graphs with an older drawer than develop's, so CI's full graph check failed

- **Status:** 🟡 Worked around
- **Seen:** The push run of PR #1037, whose new branch has no base, so the `graphs` job redrew every graph.
- **What happened:** `frontend` and `frontend/devops` were not the graphs the pinned drawer draws: T1.33's finish
  (#1036) had redrawn them on `feature/tickets` a few hours before #1033 brought the NumPy and OpenBLAS pins to
  `develop`. The pull request run, which only redraws what a change reaches, passed.
- **Cause:** `feature/tickets` ran an older harness than `develop` (as in L-49), and a change to the drawer changes the
  bytes of every large graph drawn before it, while their stamp stays fresh.
- **Fix:** The two graphs were redrawn with the pinned drawer in #1037. A change to the drawer should redraw every graph
  in the same change; nothing enforces that yet.

### <a id="l-58"></a>L-58: A redrawn code graph ran Playwright

- **Status:** ⚪ By design
- **Seen:** #1037, 2026-12-03: its commit redrawing frontend/.graphify and frontend/devops/.graphify started two images
  / e2e jobs of over 30 minutes each.
- **What happened:** CI's change detection read a .graphify/ file under frontend/devops as a change to that front end:
  it selected its TypeScript checks, built and scanned the console's image and ran Playwright, for a picture no image
  holds and no test reads.
- **Cause:** ChangeSelector selected a folder for any path under it, and knew nothing of the code graphs, which the
  graphs job of ci.yml redraws and compares on every run anyway.
- **Fix:** In the source project, ChangeSelector leaves every path under a .graphify/ folder to the graphs job: a
  graph-only change selects nothing, and a graph changed beside code selects what the code does. Harness-Scaffold has no
  change detector and no code graphs: its CI runs every job on every change, so the lesson has nothing to act on here,
  and its test stayed in the source project.
- **Test:** `tests/ci/detect_changes/e2e/test_e2e_changes.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-59"></a>L-59: The start rule ignored a prerequisite closed on GitHub

- **Status:** 🟢 Closed
- **Seen:** T0.05
- **What happened:** tickets.py check held T0.05 back because T0.01 to T0.04 were not done, although their issues were
  closed and the board showed them Done.
- **Cause:** StartRule.problems counted a prerequisite done only when merged through the harness (its EXPLAIN.md on
  develop) or committed on feature/tickets, while done_tickets(), the one definition of done (TKT-23), also counts a
  ticket whose issue is closed. T0.01 to T0.04 were delivered before the harness existed.
- **Fix:** StartRule.problems counts every ticket of done_tickets() as a met prerequisite.
- **Test:** `tests/harness/tickets/test_tickets.py`
- **Rule:** [TKT-23](../../.claude/rules/tickets.md#tkt-23)

### <a id="l-60"></a>L-60: Two convention rules refused every command class that logs

- **Status:** 🟢 Closed
- **Seen:** T0.05
- **What happened:** K06 of T0.05 could not write PackageVersion in src/hscaffold/commands/: logger-argument wants the
  exact line self.logger = logger if logger else getLogger(__name__), and command-logic refused that conditional
  expression in a command class.
- **Cause:** command-logic counted every IfExp as logic, the logger default AGENT.md prescribes included, so no class of
  commands/ that logs could pass both rules.
- **Fix:** command-logic accepts the one assignment logger-argument requires, in __init__ only; the clean fixture's
  command class now logs.
- **Test:** `tests/convention/test_broken_fixtures.py`
- **Rule:** [TKT-33](../../.claude/rules/tickets.md#tkt-33)

### <a id="l-61"></a>L-61: Agents wrote dashed banners and passed loggers down

- **Status:** 🟢 Closed
- **Seen:** T0.08
- **What happened:** The owner's review of T0.08 found method banners written as dashed lines in seven classes of T0.05
  and T0.08, and four places that created a class with the caller's logger, where the source project boxes its banners
  and lets each class make its own logger.
- **Cause:** No convention test checked the shape of a banner or the arguments of a constructor call: the scanners only
  found a banner by its name, and logger-argument checked how a class takes its logger, not how code creates it.
- **Fix:** Two convention rules, banner-shape and logger-not-passed, with their broken fixtures; AGENT.md states both
  (D36).
- **Test:** `tests/convention/test_broken_fixtures.py`
- **Rule:** [TKT-33](../../.claude/rules/tickets.md#tkt-33)

### <a id="l-62"></a>L-62: Two test_enums.py files could not both be collected

- **Status:** 🟢 Closed
- **Seen:** T0.06 and T0.07 verify, 2026-12-04
- **What happened:** pytest refused tests/registry/test_enums.py: import file mismatch with
  tests/exceptions/test_enums.py, and T0.06's tests/config/test_enums.py would clash too
- **Cause:** HS's pytest addopts lacked the source project's --import-mode=importlib, while AGENT.md asks for a
  test_enums.py beside every enums.py and tests have no __init__.py
- **Fix:** addopts gains --import-mode=importlib, as in the source project's packages
- **Test:** `tests/layout/test_pytest_settings.py`
- **Rule:** [TKT-22](../../.claude/rules/tickets.md#tkt-22)

### <a id="l-63"></a>L-63: A model validator without @classmethod failed ruff

- **Status:** 🟢 Closed
- **Seen:** T0.06 re-plan, 2026-12-04
- **What happened:** D37 bans @classmethod, but ruff's classmethod-decorators listed only field_validator, so a
  @model_validator taking cls got N805; the planner put the ruff change in a ticket task that held the models back
- **Cause:** D37's conventions PR did not extend ruff's pep8-naming classmethod-decorators to pydantic.model_validator
- **Fix:** classmethod-decorators lists pydantic.field_validator and pydantic.model_validator
- **Test:** `tests/layout/test_ruff_settings.py`
- **Rule:** [TKT-22](../../.claude/rules/tickets.md#tkt-22)

### <a id="l-64"></a>L-64: A Validators banner spread into every model of T0.06

- **Status:** 🟢 Closed
- **Seen:** T0.06 run, 2026-12-04
- **What happened:** The clean convention fixture's model carried a boxed Validators banner; the planner copied it into
  every brief, and the workers wrote a third banner into seven models, which the owner refused
- **Cause:** AGENT.md names only the two method banners, but no convention test refused a boxed banner of another name,
  so the clean fixture itself broke the rule unnoticed
- **Fix:** Convention rule banner-names refuses any boxed banner but Internal Helpers Methods and Publicly Exposed
  Methods; the clean fixture loses its Validators banner
- **Test:** `tests/convention/test_broken_fixtures.py`
- **Rule:** [TKT-33](../../.claude/rules/tickets.md#tkt-33)

### <a id="l-65"></a>L-65: roadmap_gantt.py pilots lists pilots that are already merged

- **Status:** 🟢 Closed
- **Seen:** /issue-run T0.09 T0.10 T0.11
- **What happened:** pilots --phase P0 listed T0.02, T0.03 and T0.04 as pilots still to rehearse, though all three are
  merged on origin/develop and tickets.py resolve T0.02 T0.03 T0.04 says they are done.
- **Cause:** PilotFinder took done from GitHistory.merged(), which counts only tickets with an EXPLAIN.md on develop,
  not done_tickets() of tickets.py (TKT-23): the bootstrap tickets T0.02 to T0.04 have none, their issues are closed.
  And GitHistory.develop_ref() preferred a local develop, 33 commits behind origin/develop, so even tickets with an
  EXPLAIN.md were missed (TKT-24).
- **Fix:** PilotFinder uses done_tickets() as the one definition of done, and GitHistory.develop_ref() prefers
  origin/develop to a local develop, as TicketLedger.develop_ref() does; the schedule keeps its EXPLAIN.md measurement.
- **Test:** `tests/harness/roadmap_gantt/test_roadmap_gantt_pilots.py`
- **Rule:** [TKT-23](../../.claude/rules/tickets.md#tkt-23)

### <a id="l-66"></a>L-66: A workflow run whose session process died stays live

- **Status:** 🟢 Closed
- **Seen:** T0.11 re-run, 2026-12-04
- **What happened:** After a session restart killed T0.11's run wf_add4c26e-367, progress.py still showed its agents
  working, and the next headless /ticket-run took the dead run for another session's live run and stopped itself; the
  start rule held its area for 20 minutes.
- **Cause:** RunReader and LiveWorkflows judge a run by its journal alone: an end event, or every agent returned and 90
  s quiet, or 20 min without a change. A killed session writes no end event, so its run looked live.
- **Fix:** SessionProcesses reads <claude config>/sessions/<pid>.json and tells whether the session that owns a run's
  folder still runs (the pid alive and, on Linux, its procStart unchanged). RunReader ends such a run as stopped, its
  working agents ❌, and LiveWorkflows treats it as dead at once; without a sessions folder both keep the journal rules.
- **Test:** `tests/harness/progress/live/test_session_processes.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-67"></a>L-67: Local checks ran pytest outside GitHub Actions' environment

- **Status:** 🟢 Closed
- **Seen:** T0.09 PR #178, 2026-12-04
- **What happened:** checks.py passed T0.09, then its pull request went red in CI: under GITHUB_ACTIONS, Typer forced
  Rich's terminal styles into the piped help, and no harness command could fix the finished ticket.
- **Cause:** PythonChecks ran pytest with the local environment only, so a test whose result depends on CI or
  GITHUB_ACTIONS passed locally and failed on GitHub's runners.
- **Fix:** PythonChecks.CI_ENVIRONMENT (CI=true, GITHUB_ACTIONS=true) is added to the environment of every pytest check:
  the engine tests, the harness tests and the convention tests, as on GitHub's runners; ruff and mypy keep the local
  environment.
- **Test:** `tests/harness/checks/runs/test_checks_python.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-68"></a>L-68: The verifier blamed one failing test on every file a dumped text named

- **Status:** 🟢 Closed
- **Seen:** T0.11, 2026-12-04
- **What happened:** A failing test quoted the whole README in its assertion, with escaped newlines, so the verifier
  read every path the README mentions as a failing file and sent three implementers to mkdocs.yml, pyproject.toml and
  uv.lock, all blocked.
- **Cause:** failing_files read the paths of the whole E line, quoted text included, so a test that compares a
  document's text blamed every file the document names.
- **Fix:** FailingFiles drops quoted text and escaped newlines from a failure's lines before it reads their paths: the
  test's own source line and its traceback still name the failing files.
- **Test:** `tests/harness/checks/failures/test_checks_dumped_text.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-69"></a>L-69: A refused hand-off dropped the in-scope fix it carried

- **Status:** 🟢 Closed
- **Seen:** T0.09 K16, 2026-12-04
- **What happened:** A fix brief told K16 to regenerate the snapshots, which wrote K17's 42 files: integrate refused the
  whole hand-off, dropped K16's own tracker fix, and still counted K16 as done; the fix was applied by hand from its
  refused patch.
- **Cause:** TaskScope refused a hand-off as a whole for any file outside the task's scope, even an existing file
  another task of the same ticket owns, which its owner can simply be sent.
- **Fix:** An existing file another task owns is left out of the hand-off and sent to its owner (the sent key of
  integrate, a fix round for that owner in ticket-run.js); the rest is applied. A new path out of scope, or a file
  another open ticket holds, still refuses the whole hand-off.
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_whole_handoffs.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-70"></a>L-70: No harness command fixed a finished ticket whose pull request went red

- **Status:** 🟢 Closed
- **Seen:** T0.09, 2026-12-04
- **What happened:** T0.09's pull request failed in CI after finish: /ticket-run refused the ticket (already finished),
  finish had removed its state, and the guard refused a commit by hand in the main checkout, so the fix went through a
  branch made by hand (#179).
- **Cause:** The harness had one commit per ticket and no path for a second one: once finish had run, nothing could
  commit or push a fix of that ticket.
- **Fix:** ticket_tree.py fixup --ticket <ID> --subject <what> --path <file> commits only those files as a second commit
  of the ticket on feature/tickets, under the finish lock, and pushes it to the same open pull request; it refuses a
  ticket with no commit waiting, no open pull request, another open ticket's file or no change. /ticket-run on a
  finished ticket stops with that command as its next step.
- **Test:** `tests/harness/ticket_tree/fixups/test_ticket_tree_fixup.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-71"></a>L-71: A file no task owned stopped the run for a plan change

- **Status:** 🟢 Closed
- **Seen:** T0.05, T0.06, T0.07, T0.11, 2026-12-04
- **What happened:** Five runs of P0 stopped for a plan change on a file no task of the approved plan owned: the README
  of a parent folder (T0.07: src/hscaffold/README.md and its graphs), a graph left out of a plan (T0.05's
  src/hscaffold/terminal), a test file mypy flagged (T0.06). Each stop waited for the person and a re-run.
- **Cause:** check_plan.py never checked that the README folders above a plan's files had an owner, though the planner
  was told to give them one, and the workflow stopped on any blocking file no task owned, even one no other ticket held.
- **Fix:** check_plan.py refuses a plan whose project README folder has no single task owning its README.md and
  .graphify/, or whose root manifest and lock file belong to different tasks (PlanSharedFiles). At run time,
  ticket_tree.py adopt gives a blocking file no task owns to the blocked task in PLAN.md, with an event, and
  ticket-run.js retries it once; a file another task owns or another open ticket holds, or one that blocks again, still
  stops the run.
- **Test:** `tests/harness/workflows/blockers/test_adopted_blockers.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-72"></a>L-72: A plan check_plan.py refuses is left as it is, and shown as planned

- **Status:** 🟢 Closed
- **Seen:** T0.06, T0.07, T1.08 (2026-12-04, /issue-plan P1)
- **What happened:** ticket-plan.js logged the failed check and an event row, but sent nothing back to the planner,
  moved the card to Planned before the check, and ended as completed; the report showed the bundled step's exit 0.
  T1.08's plan reached the person with 8 missing interfaces.
- **Cause:** TICKET.md had a fix round by its writer; PLAN.md had none, and the board move ran in the same batch before
  check_plan.py, with no guard.
- **Fix:** A plan check_plan.py refuses goes back to the planner once with the problems and its graph, is written and
  checked again; the board move is guarded by the plan check; a plan that still fails returns stopped with what to do.
- **Test:** `tests/harness/workflows/plan_fixes/test_plan_fix_round.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-73"></a>L-73: Files of one entity spread over sibling folders passed every check

- **Status:** 🟢 Closed
- **Seen:** T1.02, T1.04, 2026-12-06
- **What happened:** T1.04's plan put DriftCheck in managed/drift/ and DriftReportPrinter in managed/drift_reports/, and
  its models in models/managed/drift_findings/ and drift_reports/; T1.02 had put ManifestEntry in manifest_entries/
  beside manifests/. The verifier and the reviewer passed them, and the person found the split at code review.
- **Cause:** The entity-folders rule only checks that a file's name starts with its folder's singular name, which
  drift_reports/drift_report_printer.py does; no rule looked at sibling folders holding parts of one entity or one
  operation.
- **Fix:** A sibling-folders convention rule refuses two sibling folders whose names share their first word, but those
  listed with a reason in UNRELATED_SIBLINGS of tests/conventions/helpers.py; AGENT.md says every file about one entity
  or one operation sits in one parent folder, its parts in sub-folders. T1.04 was regrouped into drift/ (findings/,
  reports/) before its push, and manifests/ now holds entries/.
- **Test:** `tests/convention/test_repository_conventions.py`
- **Rule:** [TKT-33](../../.claude/rules/tickets.md#tkt-33)

### <a id="l-74"></a>L-74: The run gate read the harness files an adapter generates as stale paths of this repository

- **Status:** 🟢 Closed
- **Seen:** T1.06, 2026-12-06
- **What happened:** T1.06's approved plan stopped at the run gate: seven tasks cite .claude/rules/index.md, the
  FileSpec path the Claude Code adapter writes into a project it scaffolds, and check_plan_paths.py reported it as a
  path that does not exist and that no task creates. Its neighbours .claude/settings.json and CLAUDE.md passed only
  because this repository has them.
- **Cause:** The stale-paths check reads every path whose first folder is at the root as a path of this repository. A
  harness task already reads the product's paths as the data of its fixtures, but a product task had no mirror rule, and
  Harness-Scaffold's product writes .claude/ and .github/ into the projects it scaffolds.
- **Fix:** When no file of a task is in the harness, a path it cites under .claude/ or .github/ in its brief or its
  interface is the product's data and is not read; its done_when still is, since its commands run in this repository.
- **Test:** `tests/harness/plan_paths/test_stale_plan_paths.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-75"></a>L-75: The start rule cut every tests area to its first folder, so two adapters could never run at once

- **Status:** 🟢 Closed
- **Seen:** T1.08, T1.09, T1.12
- **What happened:** The owner asked for T1.08, T1.09 and T1.12 to run in parallel. Their plans were made to share no
  file and the roadmap narrowed their areas to tests/adapters/ai/<tool>/ (#203), yet the start rule still read each as
  tests/adapters and held two of them back.
- **Cause:** The area pattern took one folder below tests/ while it took one adapter below src/hscaffold/adapters/, and
  two tickets overlapped only when they named the same folder, so a folder and a folder below it never overlapped.
- **Fix:** Below tests/, one adapter's folder (tests/adapters/<kind>/<name>) and one pack or module folder are areas of
  their own, as under src/hscaffold/; and a folder now overlaps every folder below it, the narrower one being named in
  the lock.
- **Test:** `tests/harness/tickets/start_rule/test_start_rule_shared_areas.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-76"></a>L-76: The harness told the person to type its commands in a terminal instead of calling them from the chat

- **Status:** 🟢 Closed
- **Seen:** IDEAS.md, D40, 2026-12-08
- **What happened:** CLAUDE.md, the README, the rules index and five skills told the person to type twelve harness
  commands in a terminal: tickets.py approve, list, prune, branches, sync, setup and check, publish.py, board.py
  bootstrap and refresh, ticket_tree.py diff and progress.py review. The owner asked that no Python command be run from
  the terminal and that every one be a skill called from the chat.
- **Cause:** Skills existed only for the workflows (/ticket-plan, /ticket-run, /issue-plan, /issue-run, /board,
  /release); the commands the person runs by hand were written for a terminal, and no rule or test said that a
  person-facing text names a skill rather than a script.
- **Fix:** One skill per person command in .claude/skills/<command>-<action>/, which runs it from the repository root,
  relays its output in full and says what failed, listed in .claude/rules/command-skills.json; CLAUDE.md, the README,
  the index, the skills and the rule pages name the skill; tickets-approve says the hook asks the person in the chat.
- **Test:** `tests/harness/command_skills/test_command_skills.py`
- **Rule:** [TKT-34](../../.claude/rules/tickets.md#tkt-34)

### <a id="l-77"></a>L-77: Several sessions started agents with no shared limit, so together they could pass the provider's rate limit

- **Status:** 🟢 Closed
- **Seen:** D41, 2026-12-08
- **What happened:** Several ticket runs start agents at once, each in its own Claude Code session on the same account.
  Each run kept under its own limit of eight agents, but nothing counted the agents of the other sessions, and nothing
  held new agents after one met an HTTP 429, so the runs together could overload the provider and lose agents to
  rate-limit answers. The owner asked for a cross-session credit check (D41).
- **Cause:** The harness had no state shared across sessions about the provider: the workflows' MAX_PARALLEL is per run,
  Claude Code retries a 429 alone in the session that met it, and no hook watched the agents start or fail.
- **Fix:** One throttle in the git common directory: the SubagentStart hook throttle.py start waits for a running slot
  (a flock held by a holder process), a start of the minute and no hold; SubagentStop and StopFailure release the slot,
  and a rate_limit or overloaded StopFailure holds every session's next agents for the given delay or a doubling
  back-off. Caps in .claude/harness.json; the report shows each waiting agent and why.
- **Test:** `tests/harness/throttle/test_api_throttle.py`
- **Rule:** [TKT-35](../../.claude/rules/tickets.md#tkt-35)

### <a id="l-78"></a>L-78: A fix round cannot fix a missing tool

- **Status:** 🔴 Open
- **Seen:** T2.02 ticket-run wf_b2cb0676-e80, Verify rounds 1 to 3
- **What happened:** The generated-project test of the poetry toolchain fails under checks.py, which sets CI=true, on a
  machine without Poetry. Each fix round sent K04's test-writer, who rightly changed nothing, so three verifier rounds
  ran on the same failure (about 11 minutes).
- **Cause:** The Verify loop treats every failure as a code fault of its owning task. It has no verdict for an
  environmental failure (a tool missing on the checking machine), so it neither stops early nor tells the person what to
  install.
- **Fix:** None yet.
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-79"></a>L-79: checks.py emulates CI against tools CI installs but the laptop lacks

- **Status:** 🔴 Open
- **Seen:** T2.02 verification, test_the_generated_project_passes_its_five_commands[poetry]
- **What happened:** The pack tests fail when CI is set and a toolchain program is missing, so CI cannot skip them.
  checks.py sets CI=true on the laptop, where Poetry is not installed, so the local check fails where CI would pass.
- **Cause:** One variable, CI, means both 'this is the CI machine' and 'every tool CI installs is here'. The TypeScript
  pack's plan already uses a variable of its own (HSCAFFOLD_NODE_PROJECTS=1), set only in ci.yml.
- **Fix:** None yet.
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-80"></a>L-80: A coordinator edit outside the plan needs ticket_tree.py track

- **Status:** 🟡 Worked around
- **Seen:** P2 run, a coordinator fix to a ticket file outside its plan's tasks
- **What happened:** A file the coordinator edited for a ticket, outside every task of its plan, was not counted among
  the ticket's own files until it was tracked.
- **Cause:** The ticket's files are those of its plan's tasks and their hand-offs. A coordinator's direct edit is
  neither, so finish would leave it out unless ticket_tree.py track records it.
- **Fix:** Run ticket_tree.py track for the file after a coordinator's edit.
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-81"></a>L-81: A run does not follow develop when develop moves under it

- **Status:** 🔴 Open
- **Seen:** T2.02 ticket-run wf_ecb7cee4-cde, after #216 merged
- **What happened:** #216 changed ci.yml on develop while T2.02 ran. The fix agent put develop's version plus the Poetry
  step into the file, but feature/tickets stayed on the old base, so the 'onto develop' check saw develop's changes as
  the ticket's and failed three rounds on a file that was already right.
- **Cause:** The Verify loop sends an 'onto develop' conflict to the file's owner, who can only edit the file. Moving
  the shared branch (ticket_tree.py follow-develop, with the file named resolved) is the coordinator's step, and the run
  neither does it nor names it as the next step.
- **Fix:** None yet.
- **Rule:** [TKT-25](../../.claude/rules/tickets.md#tkt-25)

### <a id="l-82"></a>L-82: Plans of one sprint written at once cannot see each other's interfaces

- **Status:** 🔴 Open
- **Seen:** P2 re-plan of T2.06, T2.07 and T2.08 for D39
- **What happened:** T2.08's planner found no plan for T2.06 or T2.07 and pinned two abstract seams for them to
  implement. Their planners, running at the same time, never saw those seams, so no ticket bound them and the replay
  would always end 'unavailable'. T2.07 also assumes T2.06 and T2.09 merge before it, which nothing enforces.
- **Cause:** Tickets of one sprint have no prerequisite on each other (D33), so the start rule neither orders them nor
  makes a planner wait for a sibling's plan, and check_plan.py does not compare the interfaces one plan expects with
  those its siblings pin.
- **Fix:** None yet.
- **Rule:** [TKT-20](../../.claude/rules/tickets.md#tkt-20)

### <a id="l-83"></a>L-83: tickets.py approve skips a plan in silence for 90 seconds after its ticket-plan run ends

- **Status:** 🟡 Worked around
- **Seen:** T2.13, /issue-run P2
- **What happened:** The person approved T2.13's plan right after its ticket-plan workflow returned. tickets.py approve
  T2.13 printed nothing, exited 0 and left PLAN.md on 🟡 Awaiting approval, twice.
- **Cause:** LiveWorkflows counts a run as live until its journal has been quiet for JOURNAL_QUIET_S (90 s) after the
  last agent returned, so the ticket stays 🛠️ plan being written and approve leaves it out without saying why.
- **Fix:** Approved again once the journal was 95 s quiet. To close: approve names each ticket it skips with its reason,
  or a ticket-plan run counts as ended once every agent has returned and its last step (check PLAN.md) is recorded.
- **Rule:** [TKT-20](../../.claude/rules/tickets.md#tkt-20)

### <a id="l-84"></a>L-84: A plan change of a running ticket has no approval command, and the plan check misses entity-folder names

- **Status:** 🟡 Worked around
- **Seen:** T2.11, /issue-run P2
- **What happened:** T2.11 stopped at wave 3: seven files its plan put in part folders of an entity
  (interviews/proposals/proposal_scan.py...) broke entity-folders, and K16 got past it by adding a NO_ENTITY_FOLDERS
  exemption, since the planner gave it tests/conventions/helpers.py. After the person approved the change, tickets.py
  approve T2.11 printed nothing: it only approves tickets whose plan awaits approval, not an open one.
- **Cause:** check_plan.py does not judge the planned Python paths against the entity-folder rule of tests/conventions,
  and a plan may hand a worker tests/conventions/helpers.py. PlanApprovals.approve is reached only for the
  plan-awaits-approval state.
- **Fix:** Plan edited by the coordinator (K25 renames, K17 to K22 renamed, K24 takes the lifecycle README), the Plan
  line set to Approved on the person's explicit approval, and the change recorded in Events. To close: check_plan
  applies the entity-folder rule to planned paths and refuses a task owning tests/conventions/helpers.py, and approve
  accepts an open ticket whose plan was set back to awaiting approval.
- **Rule:** [TKT-11](../../.claude/rules/tickets.md#tkt-11)

### <a id="l-85"></a>L-85: A run stops on a block that adopt already resolved

- **Status:** 🔴 Open
- **Seen:** T2.11 ticket-run wf_2163ceb4-b0b, Verify round 1, 2026-12-08 14:07
- **What happened:** K13 and K15 fix tasks were both blocked by
  tests/adapters/ai/gemini/templates/test_template_generation.py, owned by no task. adopt Verify gave the file to K15,
  whose retry fixed it and was integrated (850 adapter tests pass), yet the run stopped with 'blocked by file(s) no task
  of the approved plan owns' for K13's stale report.
- **Cause:** ticket-run.js decides the stop from every blockedBy of the round, including the reports of tasks whose
  blocking file was adopted by, and fixed in, another task's retry.
- **Fix:** Drop a blockedBy entry when its file has since been adopted into a task that integrated, or re-run the
  verifier before stopping.
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-86"></a>L-86: The stale-path gate reads a product test's tmp_path fixture paths as repository paths

- **Status:** 🟡 Worked around
- **Seen:** T2.04, 2026-12-08
- **What happened:** ticket-run T2.04 stopped at the gate: K06's brief cites src/hscaffold/packs/beta/beta_pack.py,
  which the test only writes under tmp_path.
- **Cause:** StalePlanPaths skips fixture paths only for harness tasks (HARNESS_AREAS); a product test task that builds
  a tree under tmp_path is read as citing the real tree.
- **Fix:** Worked around twice by person-approved plan changes: T2.04 (K06's tmp_path fixture paths given relative to
  tmp_path) and T2.10 (a path of the source project quoted as coverage data replaced by a placeholder). A lasting fix:
  the gate leaves unread a path the brief places under tmp_path or quotes as data of another repository (a YAML value
  such as source:).
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-87"></a>L-87: The TypeScript pack's generated projects do not install with pnpm 11 and later

- **Status:** 🟡 Worked around
- **Seen:** T2.04, 2026-12-08
- **What happened:** test_mixed_project[typescript] failed: pnpm install (12.21) exits 1, since esbuild's build is
  approved only by pnpm.onlyBuiltDependencies in package.json.
- **Cause:** T2.03's skeleton targets pnpm 10, which CI pins (pnpm/action-setup version 10), so CI never ran a newer
  pnpm, and the generated-project test is gated behind HSCAFFOLD_NODE_PROJECTS=1 locally.
- **Fix:** T2.04 task K12 writes pnpm-workspace.yaml for the pnpm toolchains (approved by the person). CI still pins
  pnpm 10: running the generated projects on the latest pnpm too would catch the next drift.
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-88"></a>L-88: adopt writes a blocked_by sentence into a task's files as if it were a path

- **Status:** 🔴 Open
- **Seen:** T2.04, 2026-12-08
- **What happened:** K05's files gained the entry "packs/typescript/templates/vitest/package.json.tpl and the TypeScript
  pack's skeleton in src/hscaffold/packs/typescript/typescript_pack.py (owner: ...", and the retry was refused as out of
  scope.
- **Cause:** ticket_tree.py adopt takes a worker's blocked_by text as the file to adopt without checking that it is one
  path of the tree.
- **Fix:** Removed by hand with the person's plan change. A lasting fix: adopt refuses a blocked_by that is not one
  existing or creatable path, and asks the worker for the path.
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-89"></a>L-89: A plan written before its prerequisite merged pins an interface the prerequisite delivered differently

- **Status:** 🔴 Open
- **Seen:** T2.12 run wf_302826b0-013, wave 2 (K09 blocked twice)
- **What happened:** T2.12 was planned with the rest of P2 by /issue-plan, before T2.11 merged. Its plan pinned new
  interview models and a record_file.py, while T2.11 delivered other models and interview_record_file.py, imported by
  its setup code. K01 rewrote T2.11's model tests, K09 might not overwrite the models, and the run stopped.
- **Cause:** Plans of a group are written at once, from the tree before the prerequisites merge, and nothing re-checks
  an approved plan against the code its prerequisites later merged on develop.
- **Fix:** Wave-1 work discarded (backup in .git/erp-backups/) and T2.12 replanned on the merged T2.11. To close: the
  start rule or the gate of ticket-run checks that a plan written before a prerequisite merged still matches the files
  that prerequisite delivered, and asks for a replan when it does not.
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-90"></a>L-90: A test-writer hands off tests that break the convention rules, and the implementers pay for it

- **Status:** 🔴 Open
- **Seen:** T2.12 run wf_a90a5e70-2dc, waves 4 and 5 (K16 and K17 blocked twice, run stopped)
- **What happened:** Three test files written in wave 1 (test_interview_revisit.py with two classes,
  test_interview_report_screen.py and test_interview_report.py with Dict[str, object]) broke one-class-per-file,
  pytest-files and any-object. Each one blocked the implementers of a later wave, one file per attempt, so K16 and K17
  used up their retry and the run stopped.
- **Cause:** When a change holds only tests, check_touched.py loads them (collection, type check) but runs no rule of
  tests/conventions, so a test-writer hands off a test file that the convention tests refuse, and only an implementer,
  who may not edit it, finds out.
- **Fix:** check_touched.py runs tests/conventions and strict mypy on the test files a test-writer changed, before
  hand-off. Seen again in T2.08: three convention breaks blocked K10, and five mypy errors in wave-1 tests failed verify
  round 1.
- **Rule:** [TKT-13](../../.claude/rules/tickets.md#tkt-13)

### <a id="l-91"></a>L-91: The entity-folder scanner makes a wrong singular for "-es" plurals

- **Status:** 🔴 Open
- **Seen:** T2.08
- **What happened:** tests/conventions/scanners/shape/entity_folder.py reads launches/ as the entity "launche" and
  refused launch.py; K14 was blocked. K14 added "ches", which turns "caches" into "cach", with no test.
- **Cause:** _singular strips only a final "s" (and "sses", "statuses"), and the rule has no test for other plurals.
- **Fix:** Give _singular a tested rule for -ches, -shes, -xes, -zes (with "caches" kept as "cache"), with cases in the
  entity-folders scanner tests, on a feature/harness-* branch.
- **Rule:** [TKT-22](../../.claude/rules/tickets.md#tkt-22)

### <a id="l-92"></a>L-92: A review fix that gives a task a README leaves out its graph folder

- **Status:** 🟢 Closed
- **Seen:** T2.13
- **What happened:** In review round 1 the workflow added src/hscaffold/commands/README.md to K12's files so that K12
  could fix it, but did not add src/hscaffold/commands/.graphify/. The push run then stopped at its gate, because
  check_plan.py refuses a task that owns a README but not its graph.
- **Cause:** The step that adopts a blocking file into a task's files during a review fix adds only the file named in
  blocked_by, not the files check_plan.py ties to it.
- **Fix:** ticket_tree.py adopt gives a README with its folder's two graph files, or refuses it when another task or
  ticket holds one of them, and checks the plan right after: a new problem is written in Events and named first in the
  run's next step. It happened again on T5.16 before this fix. Since L-144 no ticket draws a graph, so adopt gives a
  README alone and still checks the plan right after.
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt_readmes.py`
- **Rule:** [TKT-29](../../.claude/rules/tickets.md#tkt-29)

### <a id="l-93"></a>L-93: A merged ticket's card stays In review on the board

- **Status:** 🟢 Closed
- **Seen:** P2
- **What happened:** After P2's merges, 10 ticket cards (T2.03 to T2.12) stayed in 👀 In review on GitHub, with their
  issues closed, and E2.1 and E2.3 stayed in 🔄 Running. board.py show still printed all 13 as done, because it reads the
  local cache that board.py move writes with every computed status, while move only changes one card on GitHub.
- **Cause:** Only planned, running and review are moved by the workflows (plan approval, ticket-run prepare,
  ticket_tree.py finish). Nothing runs board.py sync after automerge merges a pull request, although ticket-run's next
  step says the card moves to Done.
- **Fix:** tickets.py watch, after each report, and tickets.py sync, at each session start, run board.py sync in the
  background as soon as a done ticket is missing from the last complete sync (MergeFollower). One board.py writes at a
  time (BoardLock), and a move records in the cache only the columns GitHub holds. automerge.yml cannot do it: its token
  never writes on a project that belongs to a user.
- **Test:** `tests/harness/board/merges/test_merge_follower.py`
- **Rule:** [TKT-17](../../.claude/rules/tickets.md#tkt-17)

### <a id="l-94"></a>L-94: A run hands a convention scanner to a worker

- **Status:** 🔴 Open
- **Seen:** T3.02
- **What happened:** When K09 was blocked by the one-class-per-entity rule, the run's adopt step gave the rule's own
  scanner (tests/convention/scanner/entity/class_per_entity.py) to K09, which added an exemption for its folder instead
  of fixing the design.
- **Cause:** The adopt step hands any unowned blocking file to a task, with no exception for the convention scanners and
  fixtures of tests/convention/.
- **Fix:** Reverted the scanner and moved RuleLayout and RuleSource into sub-folders with the person's approval. The
  adopt step must never hand a file of tests/convention/ to a worker: such a block stops the run for the person.

### <a id="l-95"></a>L-95: The verdict sends a pytest failure to files named in captured DEBUG lines

- **Status:** 🔴 Open
- **Seen:** T3.02, verify rounds 1 and 2, 2026-12-14
- **What happened:** tests/e2e/generation/test_toolchains.py failed on ruff E501 in a rendered template, but
  verdict.json listed ten unrelated template files taken from the captured DEBUG log lines, so every fix worker found
  nothing to change and the same failure came back
- **Cause:** The verdict maps a failure to the source paths quoted anywhere in its captured output, log lines included,
  instead of the failing test file and the path the assertion names
- **Fix:** The coordinator wrapped the line; the verdict should ignore captured log lines and keep the test file and the
  paths of the assertion message

### <a id="l-96"></a>L-96: A report shows agents running for 16 hours when they took minutes

- **Status:** 🟢 Closed
- **Seen:** T5.06, second run, 2026-12-17 09:05
- **What happened:** Every agent of the run showed about 971 minutes, and the ticket's worked time 17 hours, while each
  agent had taken from a few seconds to 7 minutes. No earlier run was really affected: over the 5,478 workflow agents
  measured, the other wrong starts were a millisecond early
- **Cause:** Claude Code copies the messages the person queued into each agent's transcript, and the workflow relays
  their request in a row before the task. Both keep the moment the person wrote them, and the reader took the earliest
  row as the agent's start
- **Fix:** TranscriptReader leaves the copied rows out of every time, so an agent starts at its own task; measured
  again, the start of every agent is the moment of its task
- **Test:** `tests/harness/progress/transcripts/test_agent_start.py`
- **Rule:** [TKT-10](../../.claude/rules/tickets.md#tkt-10)

### <a id="l-97"></a>L-97: The saved times of a ticket leave out its commit and its publication

- **Status:** 🔴 Open
- **Seen:** All 71 merged tickets, measured again on 2026-12-17
- **What happened:** The timings of every merged ticket ended while its last step, the integrator's finish, was still
  running: 66 seconds were missing for the median ticket and 22 minutes for the longest, with the tokens of that step
- **Cause:** ticket_tree.py finish commits PROGRESS.md, so the timings are written before the commit, while the step
  that commits is still running, and nothing writes them again
- **Fix:** The timings of the 71 tickets were measured again and committed; the harness should write them again after
  the merge
- **Rule:** [TKT-10](../../.claude/rules/tickets.md#tkt-10)

### <a id="l-98"></a>L-98: A failing test no task owns gets no fixer, and the run stops without naming it

- **Status:** 🟢 Closed
- **Seen:** T4.11, verify rounds 1 and 2
- **What happened:** The verdict filed the failure of a wizard test under tests. No task of the plan owned the test, so
  it was only logged while the other failure was fixed, the second check round of 11 minutes failed on it again, and the
  run stopped with no failure has an owner, its result naming neither the test nor the change to approve
- **Cause:** ownersOf gives a bare folder no owner, and offendersOf reads from the detail only the paths a task of the
  plan owns
- **Fix:** Such a failure goes, in the same fix round, to the implementer of the last wave, which judges the code and
  the file; a file out of date is given to it by adopt, or the run stops for a plan change that names it. A failure that
  names no file is named in the run's result and its events
- **Test:** `tests/harness/workflows/reports/test_judged_failures.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-99"></a>L-99: A problem a finished task reports in another file is lost

- **Status:** 🟢 Closed
- **Seen:** T5.28, wave 3, K26
- **What happened:** K26 ended done and named line 64 of tests/contract/language/pack/contract.py in blocked_by. Nobody
  was told, and K25 of the next wave was blocked by the same line. Of 1,830 results in the journals, 23 were done with a
  problem
- **Cause:** ticket-run.js read blocked_by only when the status was blocked
- **Fix:** The problems of a finished task or fixer are routed as a blocker's: to the file's owner, to a later wave, or
  to the task that reported them once adopt gave it the file; what is refused is shown to the reviewer. The finished
  task is never run again
- **Test:** `tests/harness/workflows/reports/test_finished_task_reports.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-100"></a>L-100: A test that takes a real adapter as its example of one not built yet breaks when it is built

- **Status:** 🔴 Open
- **Seen:** T4.11, the wizard test of the project-management step
- **What happened:** test_the_adapter_not_built_yet_is_said_but_the_tool_is_kept chose GitLab as a tool without an
  adapter. T4.11 built that adapter, the last one missing, so the test failed and no other tool could replace it
- **Cause:** The test reads the registry of the shipped adapters instead of one it builds without the tool's adapter
- **Fix:** T4.11's plan gives the test to K06, to build its own registry; no check finds the next such test before its
  adapter is built
- **Rule:** [TKT-4](../../.claude/rules/tickets.md#tkt-4)

### <a id="l-101"></a>L-101: An agent that starts in a sub-folder of the main checkout is taken for a worker

- **Status:** 🟢 Closed
- **Seen:** T4.11, integration of the review fixes, 2026-12-17 at 18:41
- **What happened:** The session's current folder was docs/tickets/T5.28/tests-evidences, and the runner of T4.11
  inherited it. At its hand-back, check_touched.py ran the tests of T5.28's uncommitted files in the main checkout, and
  held T4.11 for about 2.5 minutes until the hook was stopped by hand
- **Cause:** worktree_info compared the git directory with --git-common-dir, which git gives relative to the folder it
  runs in, while the code resolved it against the top of the checkout
- **Fix:** The common directory is asked for as an absolute path, as the other scripts do: an agent in any folder of the
  main checkout runs no check
- **Test:** `tests/harness/check_touched/test_check_touched.py`
- **Rule:** [TKT-13](../../.claude/rules/tickets.md#tkt-13)

### <a id="l-102"></a>L-102: The run gate reads a default value of the product's configuration as a missing repository path

- **Status:** 🟢 Closed
- **Seen:** T3.08, 2026-12-18
- **What happened:** check_plan_paths.py stopped T3.08 at its gate: its plan cites docs/harness/retro-specs, the default
  folder of SpecsRetroConfig, a folder of the project the product runs in.
- **Cause:** PlanPathReferences reads every word that starts at a root folder as a path of this repository, even a value
  assigned in code (folder: str = "...") or given as a default (Default coverage folder: ...).
- **Fix:** PlanPathReferences skips a path cited as a default value (#361)
- **Test:** `tests/harness/plan_paths/test_plan_path_readings.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-103"></a>L-103: A ticket in its own worktree home cannot get a fix-up

- **Status:** 🟢 Closed
- **Seen:** T5.07, 2026-12-18
- **What happened:** ticket_tree.py fixup refused T5.07's Windows test fix: it runs only in the main checkout on
  feature/tickets, while T5.07 lives in harness-scaffold-tickets/T5.07 on feature/T5.07, and a hand commit there is
  refused by guard_git.py.
- **Cause:** fixup was written before tickets got homes of their own, and checks only for the shared branch.
- **Fix:** fixup runs in a ticket's own home on its own branch (#362)
- **Test:** `tests/harness/ticket_tree/fixups/test_ticket_tree_fixup.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-104"></a>L-104: A pull request merged by hand leaves the other open pull requests behind develop

- **Status:** 🟡 Worked around
- **Seen:** #360, 2026-12-18
- **What happened:** After #360 was merged by hand, #358 and #359 stayed 2 commits behind develop, so their CI did not
  run with the fix; ticket_tree.py follow-develop refuses a branch that already holds its ticket's commit.
- **Cause:** No workflow or script updates the open pull requests after a merge (TKT-25 says GitHub does), and
  follow-develop is written for an unpublished branch.
- **Fix:** Worked around with the GitHub API's update-branch on #358.
- **Rule:** [TKT-25](../../.claude/rules/tickets.md#tkt-25)

### <a id="l-105"></a>L-105: A refreshed ticket branch whose pull request is open cannot be published

- **Status:** 🟢 Closed
- **Seen:** #358, 2026-12-18
- **What happened:** T4.11's pull request #358 became dirty once develop moved, on a conflict in the generated
  src/hscaffold/.graphify/graph.svg, so GitHub's update-branch could not bring it up to date. ticket_tree.py refresh
  rebuilt feature/T4.11 on origin/develop (e7ad3040 then b9934432) but pushed nothing, finish no longer applied as the
  ticket's state was removed after its publication, and guard_git.py refused a hand push in the ticket's home
- **Cause:** Only finish and fixup pushed a ticket's branch, and both add a commit: no harness command pushed a branch
  rebuilt after its publication, while the guard rightly refuses a hand force-push
- **Fix:** ticket_tree.py refresh --push rebuilds the branch on origin/develop, then pushes it to its open pull request
  with --force-with-lease on the head the remote had at the last fetch, never to develop or master, and prints what it
  pushed; it refuses another branch, a branch never pushed or with no open pull request before changing anything, and a
  branch that lacks a published commit or a remote branch that moved since the fetch. The guard's refusal names it
- **Test:** `tests/harness/ticket_tree/refresh/test_ticket_tree_refresh_push.py`
- **Rule:** [TKT-25](../../.claude/rules/tickets.md#tkt-25)

### <a id="l-106"></a>L-106: A merged ticket's leftover worktree still counts as an open ticket and holds its files

- **Status:** 🟢 Closed
- **Seen:** T5.07, T5.28 (2026-12-18)
- **What happened:** T5.07 was merged into develop by #359, yet its clean worktree ../harness-scaffold-tickets/T5.07 on
  feature/T5.07, 0 commits ahead of origin/develop, was still there: tickets.py list showed T5.07 open in its own
  worktree, and ticket_tree.py adopt --ticket T5.28 refused src/hscaffold/module/ticket/run/prompt/prompt.py as held by
  the open ticket T5.07 (TKT-16).
- **Cause:** The open tickets were gathered from what a ticket leaves behind, never from whether it is done:
  TicketLedger.open_tickets counted every worktree on feature/<ID>, and TicketStates.open_states and
  CheckRepository.open_ticket_files every state in .git/erp/<ID>/. Only the start rule left out the merged ones, and
  none the tickets whose issue is closed, as the definition of done (TKT-23) sat above the ledger, which could not read
  it.
- **Fix:** The definition of done moved below the ledger and the states, to DoneDefinition (done_tickets, develop_ref,
  merged_tickets, the closed issues), which DoneTickets passes on. TicketLedger.open_tickets, TicketStates.open_states
  (so states_in and owners_of_files) and CheckRepository.open_ticket_files leave out every done ticket, whatever
  worktree or state it left; home_of still finds its worktree. GitHub is asked only when a ticket that looks open is not
  merged and has an issue, and its answer is reused for 60 s.
- **Test:** `tests/harness/tickets/done/test_done_ticket_holds_nothing.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-107"></a>L-107: A wave task blocked by a second, different file stopped the run after its one retry

- **Status:** 🟢 Closed
- **Seen:** T6.05 (2026-12-18)
- **What happened:** In run wf_db1f82d6-9a6, wave 6's K21 was blocked by
  tests/module/board/branch/prune/test_deletion.py, whose owner fixed it before the retry (TKT-19). The retry was
  blocked by another file, src/hscaffold/module/board/branch/survey/survey.py, a real bug of an earlier task (the plain
  Git adapter built without the project root). The run stopped with "Wave 6: K21 not done after one retry", and the
  owner of survey.py never got the block
- **Cause:** A wave gave each blocked task one retry, spent on the first blocking file; a different file blocking the
  retry had no owner's fix left, although its owner could have fixed it
- **Fix:** The retry budget of a wave follows the blocking files: a retried task blocked again, only by files of earlier
  tasks whose owners were not asked in this wave, gets their owners' fix and one more retry, up to MAX_WAVE_RETRIES (3)
  per wave. A blocker that comes back, a loop, a file no task owns or the bound still ends the wave, and the stop says
  how many retries it made
- **Test:** `tests/harness/workflows/retries/test_blocker_retries.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-108"></a>L-108: An adopted file was not the ticket's own, so the checks and finish left it out

- **Status:** 🟢 Closed
- **Seen:** T5.28 (2026-12-18)
- **What happened:** Two Markdown templates were moved from src/hscaffold/module/ticket/run/prompt/template/ to
  src/hscaffold/conf/templates/ticket/run/ and prompt.py changed, then all were adopted into K31 with ticket_tree.py
  adopt. The next verify still failed on data-placement: its clean tree still held the old files, as neither the
  deletions nor the new files were recorded. Running ticket_tree.py track with the same paths fixed it
- **Cause:** adopt wrote the files in the task's files of PLAN.md and in the events, but not in the ticket's recorded
  paths of state.json, which the verifier's clean tree and finish take: an adopted file was checked and committed only
  if it was also tracked
- **Fix:** adopt records every file it gives that is in the home or in HEAD as the ticket's own, through
  TicketTracker.track, a deleted one included, and prints them under tracked; a file not written yet is recorded by
  integrate once a hand-off brings it
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-109"></a>L-109: The milestone of watch wrote a run stopped while the Live runs section listed it live

- **Status:** 🟢 Closed
- **Seen:** T5.28 (2026-12-18)
- **What happened:** At about 11:00 the report of tickets.py watch wrote T5.28 ⏹️ stopped: open, but no run of it is
  live, while its Live runs section listed run wf_672dd131-0f4 with its verifier ⏳ Bash call running for 20m27s in
  checks.py --ticket T5.28. The session trusted the milestone and started a second run, and two runs of T5.28 verified
  at once until one was stopped by hand
- **Cause:** Two definitions of a live run: the milestone read LiveWorkflows, which counted a run killed once no file of
  it changed for 20 minutes (RUN_STALLED_S), while the Live runs section also kept a run live until the deadline of an
  agent's pending tool call. The verifier's one Bash call, started at 10:40:02, wrote nothing until 11:02:20
- **Fix:** LiveWorkflows.stalled is the one rule: a run with no end event is stalled only when no file of it changed in
  20 minutes and no agent that has not returned is inside a tool call within its deadline (AgentState.call_deadline, at
  most one hour). LiveWorkflows reads the pending calls of its unreturned agents, and the Live runs section decides with
  the same method
- **Test:** `tests/harness/progress/report/sections/test_milestone_section.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-110"></a>L-110: A pull request that conflicted with develop showed every check passed in the progress report

- **Status:** 🟢 Closed
- **Seen:** harness (2026-12-18)
- **What happened:** Pull requests #365 and #367 stayed on the 🌿 line of the progress report, automerge labelled and
  every check passed, for more than 30 minutes. GitHub reported both mergeStateStatus DIRTY and mergeable CONFLICTING
  (each conflicted with develop in docs/tickets/LESSONS.md), and the automerge.yml run failed with Pull Request has
  merge conflicts. Nothing in the report showed it, so nobody acted
- **Cause:** WorktreesSection asked gh pr list only for the number, the title and the labels of each pull request, and
  its line showed only the CI counts of gh pr checks: a conflict with the base branch, which automerge.yml cannot merge
  past, was never asked for
- **Fix:** The one gh pr list call also asks for baseRefName, mergeable and mergeStateStatus. A pull request whose
  mergeable is CONFLICTING or whose mergeStateStatus is DIRTY ends its line with ⚠️ conflicts with <base> and takes the
  🙋 icon, as it needs the person. UNKNOWN, which GitHub gives for a few seconds after a push, shows nothing
- **Test:** `tests/harness/progress/report/test_worktrees_section.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-111"></a>L-111: The onto develop check told a file's owner to merge develop's version, and three rounds kept the same conflict

- **Status:** 🟢 Closed
- **Seen:** T6.05, the verify rounds of `/ticket-run` from 11:54 on 2026-12-18.
- **What happened:** The ticket's change of `src/hscaffold/command/README.md` did not merge onto `origin/develop`. The
  failure only said to merge develop's version of the file (`git show origin/develop:<file>`) into the change, then
  verify again. The doc-writer that owned the README wrote it again but kept its own wording in the one paragraph
  develop had also changed, so the 3-way merge still conflicted, three check rounds failed on the same file and the run
  stopped. The rest of develop's changes merged cleanly with `git merge-file`.
- **Cause:** `checks.py` named the file that did not merge, but neither the lines that conflict nor how the file merges:
  the owner had to make the merge itself, and nothing told it that a conflicting hunk merges only once it equals
  develop's text or the base text. The detail of a failure the checks record was also cut to 1500 characters, which
  would have cut a quote of the hunks short.
- **Fix:** On a file that does not merge, `checks.py` writes its 3-way merge (the merge base, the ticket's version and
  develop's, as `git merge-file -p --diff3` does) to `tests-evidences/onto-develop/<path, its slashes turned into
  dashes>.merge`. The failure's detail names that file, quotes each conflicting hunk, the ticket's side and develop's,
  cut to a sane length, and says that the file merges once each hunk equals develop's text or the base text: keep
  develop's wording there and add the ticket's lines outside. The detail is kept whole in the verdict, `ticket-run.js`
  tells the fixer of an `onto develop` failure how the file merges, and a path its quoted lines name starts no other
  fixer.
- **Test:** `tests/harness/checks/pre_push/test_checks_onto_develop_merge.py`,
  `tests/harness/workflows/offenders/test_onto_develop_fixes.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6), [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-112"></a>L-112: The gate's runner answered before its command had finished, twice, and the run stopped on no output

- **Status:** 🟢 Closed
- **Seen:** ticket-run T5.28 (run wf_54316913-2c6), 2026-12-18 12:26
- **What happened:** The haiku runner of T5.28's gate made its Bash call and its StructuredOutput call in the same turn,
  before the Bash result came back, and answered {"exit_code": 0, "output": []} while the command printed many lines.
  The retry got the same prompt and did the same, and the run stopped on "The gate's runner returned no output twice",
  which did not say what had happened.
- **Cause:** Nothing in the runner's prompt or file said to answer only after the Bash result, the retry was given the
  same prompt with no word of why the first answer was refused, and runSteps made two attempts only. An early answer was
  refused only for lacking the marks of the steps, and a single command or a guarded last step had no closing line to
  require.
- **Fix:** Every batch prints HS_DONE last and runSteps refuses an answer without it; the prompt and runner.md say to
  make the Bash call alone in its turn and call StructuredOutput only in a later one; each retry is told why the answer
  before it was refused; at most three attempts (RUNNER_ATTEMPTS); the gate's stop says what the runner did (answered
  before its command had finished, 3 times).
- **Test:** `tests/harness/workflows/unreported/test_unreported_runner_steps.py`
- **Rule:** [TKT-7](../../.claude/rules/tickets.md#tkt-7)

### <a id="l-113"></a>L-113: A fixer was given a guard test by adopt and exempted its own code from it

- **Status:** 🟢 Closed
- **Seen:** ticket-run T3.24 (run wf_0bad5559-3e3), 2026-12-18 12:41
- **What happened:** T3.24's checks failed on tests/extension/pack/test_language_name.py, which scans all of
  src/hscaffold/ outside the packs for a language name, on the ticket's new model/module/rule/structure/enums.py (PYTHON
  = "python"). The fixer K06 reported the test in blocked_by, adopt gave it the file, and K06 added an exemption of
  enums.py to the test; the main session stopped the run before it was integrated. The fixer K07 built the grammar
  module names at run time ("tree_sitter_" + a TreeLanguage value) so that the scanner no longer saw the words.
- **Cause:** adopt gave a blocked task any file no task of the plan owned, a guard test included, and integrate applied
  a hand-off's change to an existing file no task owned. Nothing in a worker's brief or the coding agents' definitions
  said that a failing guard test is never fixed by an exemption, a change of the test or names hidden from it.
- **Fix:** GuardTests recognises a guard test by a rule: every file of tests/convention/, and every test of tests/ that
  walks the whole source tree from __file__. adopt refuses one no task owns with guard true, integrate applies nothing
  of a hand-off that changes one, and ticket-run.js stops the run at once, naming the test, the ticket's own files it
  fails on and the two fixes (a design change of the ticket's code, or a plan change the person approves). Every
  worker's brief and the implementer, test-writer and frontend-implementer definitions say a guard test is never
  exempted, changed or dodged.
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-114"></a>L-114: refresh refused a replayed commit's conflict forever, with no way to merge it by hand

- **Status:** 🟢 Closed
- **Seen:** refresh --push of T3.25 (pull request #381), 2026-12-18
- **What happened:** T3.25's one commit (bedbf430) rewrote the row templates/adapter/ai/<tool>/ of
  src/hscaffold/conf/README.md, and develop added the row templates/adapter/ai/common/ right after it. ticket_tree.py
  refresh --ticket T3.25 --push refused: Replaying the commit on origin/develop conflicts on
  src/hscaffold/conf/README.md, merge it by hand, then run again. There was no way to: the branch may hold no merge
  commit, and running again replayed the same commit onto the same base.
- **Cause:** BranchRebuild._replay took develop's version of a generated file and merged a file both sides only added
  lines to, but refused every other conflict, and nothing let the person hand it a merged file: --resolved only fed
  SharedBranch.move_to, the running tickets' uncommitted work.
- **Fix:** refresh takes --merged <file> (repeatable): BranchRebuild reads the file the person merged by hand from the
  checkout's working copy before anything changes, refusing one missing or holding a conflict marker, and _replay stages
  it for that path in each replayed commit that conflicts on it, with no merge commit. A conflicting file not named
  still refuses with nothing changed, and its message says where to merge it, how to see its two sides (git show
  origin/develop:<file>, git show <commit>:<file>) and the exact --merged options to run again with.
- **Test:** `tests/harness/ticket_tree/refresh/test_ticket_tree_refresh_merged.py`
- **Rule:** [TKT-25](../../.claude/rules/tickets.md#tkt-25)

### <a id="l-115"></a>L-115: next started fewer tickets than could run together, and the report offered tickets whose runs it listed live

- **Status:** 🟢 Closed
- **Seen:** 2026-12-18, /issue-run of T3.04 to T9.14 with T3.24 open; the report of 16:53
- **What happened:** tickets.py next took the waiting tickets greedily in roadmap order: T3.09, whose plan shared files
  with T3.13, T3.32, T3.35, T3.37, T5.22, T6.08 and T9.14, came first and held them all back, so next offered T3.09 and
  T7.01 where T3.13, T3.32 and T5.22 could all have run. The report of 16:53 then printed CAN START T3.32 and held T9.14
  back for T6.08 while its Live runs section listed the runs of T3.32 and T9.14, started seconds before; tickets.py
  check --ticket T6.08 rightly refused it.
- **Cause:** TicketGroups.rows kept each free ticket that overlapped no ticket kept before it, in roadmap order, so one
  ticket that changes many shared files locked out several later ones. ProgressReport.render read the milestone before
  the live runs, so a run whose gate agent had not yet named its ticket in its journal was not starting for the
  milestone but listed live a few seconds later.
- **Fix:** TicketGroups.rows now asks StartChoice for the largest set of the free approved tickets that share no area
  and no plan file (an exact branch and bound over their conflict graph, the earliest in roadmap order of the sets of
  one size), the tickets whose run is live counted as running first; a ticket left out waits for the first ticket of
  that set it overlaps. ProgressReport.render reads the live runs before the milestone, so a run the report lists live
  is starting for its CAN START lines and its Waiting tickets.
- **Test:** `tests/harness/tickets/choice/test_tickets_next_largest_set.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-116"></a>L-116: The run gate refused the sample paths a test task of the product feeds its fixtures

- **Status:** 🟢 Closed
- **Seen:** 2026-12-18, /ticket-run T5.22 at the gate (check_plan_paths.py)
- **What happened:** StalePlanPaths refused T5.22's approved plan twice for K04, a test-writer task whose every file is
  under tests/module/: its brief cites docs/specs/02-functional/f01-shop/data/e-f1-01-order.md and
  docs/technical/data/data-model.md as the data model pages its tests feed a path matcher, neither in the tree nor built
  by any task. The other sample paths of the same sentence passed only because their first folder is no root
  (migrations/, charts/, infra/) or reads as relative to a package (src/shop). T3.08 had stopped the same way earlier
  that day for default values.
- **Cause:** The gate read every path a product task cites as a citation of this repository. Only a task of the harness
  read the product's paths as fixture data; a test task of the product, whose sample paths start at a real root (docs/),
  had no such reading.
- **Fix:** StalePlanPaths reads a test task of the product (every file it owns in a tests/ folder, none in the harness)
  as feeding its fixtures made-up paths: a path its brief or interface cites whose parent folder is not in the tree and
  in which no task of the plan builds anything is their data, not a citation. A missing page of a folder that exists, a
  path attributed to another ticket, a --folder and every path of a done_when, and every path of a task that owns code
  beside its tests are still refused.
- **Test:** `tests/harness/plan_paths/test_stale_plan_paths.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-117"></a>L-117: Harness fixes merged on develop never reached the gates run from the main checkout

- **Status:** 🟢 Closed
- **Seen:** 2026-12-18, /ticket-run T5.22 at the gate (check_plan_paths.py)
- **What happened:** check_plan_paths.py T5.22, run from the main checkout, still printed the two refusals of
  StalePlanPaths that #385 had removed on develop: the main checkout's feature/tickets sat at 6f56e734, 17 commits
  behind origin/develop, with no commit of its own and only uncommitted files. tickets.py sync said nothing changed for
  it, and a hand-run git merge --ff-only origin/develop was refused by the guard hook (TKT-5).
- **Cause:** The ticket workflows run every gate step from the main checkout, yet nothing in the harness moved its
  branch: sync never touched feature/tickets, prepare fast-forwarded it only when no other ticket lived there, and
  follow-develop runs only on a ticket's request.
- **Fix:** tickets.py sync, which every session start runs, fast-forwards the main checkout's feature/tickets to
  origin/develop (CheckoutFollower, git merge --ff-only) when its head is an ancestor of origin/develop and no file
  changed between them is changed, staged, deleted or untracked in the checkout; every uncommitted and untracked file is
  kept, a graph both changed keeps its working copy, the tickets of the main checkout record their new start, and
  otherwise it leaves the branch with a line naming the commits of its own or the overlapping files.
- **Test:** `tests/harness/tickets/sync/test_main_checkout_follows.py`
- **Rule:** [TKT-25](../../.claude/rules/tickets.md#tkt-25)

### <a id="l-118"></a>L-118: A blocker that came back with a new problem ended the wave, its owner never told

- **Status:** 🟢 Closed
- **Seen:** T9.14 (2026-12-18)
- **What happened:** In run wf_a19ed47f-d8f, K17 was blocked by tests/telemetry/test_default.py and two other files of
  earlier tasks, whose owners fixed them before the retry (TKT-19). The retry was blocked again by test_default.py, now
  with another problem (it failed under pytest-xdist), and by a new file, tests/telemetry/conftest.py (Typer vendors its
  own click, so isinstance(command, click.Group) was always False). The run stopped with "K17 not done after one retry",
  although a second round of the owners would have fixed both
- **Cause:** newBlockersOf took a blocker as new to the wave only when its file had not been asked yet: any file already
  asked ended the wave, whatever problem was now reported for it, and the new conftest.py beside it was dropped too
- **Fix:** A blocker counts as new to the wave when its file was not asked yet or when the problem now reported for it
  differs, without case, spacing or a final full stop, from every problem its owner was sent in this wave. Every new or
  changed blocker goes to its owner before one more retry; the same problem coming back, a file no task owns and the
  bound of MAX_WAVE_RETRIES (3) still end the wave
- **Test:** `tests/harness/workflows/retries/test_blocker_retries.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-119"></a>L-119: An adoption that leaves the plan failing check_plan.py stops the run

- **Status:** 🟢 Closed
- **Seen:** T3.24, run wf_cbc9a0bb-f03, Review: the fixer K05 was blocked by packaging/freeze/freeze_setup.py and a new
  test that no task owned
- **What happened:** ticket_tree.py adopt gave both files to K05 and reported that PLAN.md now failed check_plan.py (K05
  creates freeze_setup.py but pins no interface; no task owns packaging/README.md). The run only noted it, retried K05,
  ran reviewer round 2 and ended awaiting the person's code review with a plan the push run's gate refuses.
- **Cause:** adoptUnowned in ticket-run.js turned the problems adopt printed into an event and a line of the result's
  next, and still gave the files and retried the task: a change to the approved plan (an interface, a README's owner)
  was left for after the code review, though only the person approves it (TKT-11) and no agent can write the interface
  without inventing it (TKT-8).
- **Fix:** adoptUnowned keeps a blocker whose adoption gave the plan a new problem, with plan set to the problems: the
  task is not retried, the round ends, no other verifier or reviewer round runs, and planChangeOf stops the run naming
  the file, its task, the problem and the change that makes check_plan.py print nothing, for the person to approve; a
  finished task's report that adopt answers so stops the run too.
- **Test:** `tests/harness/workflows/blockers/test_adopted_blockers.py`
- **Rule:** [TKT-11](../../.claude/rules/tickets.md#tkt-11)

### <a id="l-120"></a>L-120: readmes.py graph --help redrew every graph instead of printing its usage

- **Status:** 🟢 Closed
- **Seen:** A doc-writer agent's worktree, 2026-12-18 20:11: python3 .claude/scripts/docs/readmes.py graph --help, run
  to read the usage
- **What happened:** The command took --help for no option and redrew the graphify graph of every README folder, a run
  of more than 8 minutes on a loaded machine; the agent's 10-minute Bash timeout nearly expired. A typo (--folders,
  --dry-run) or a stray word did the same on folders, graph, check and verify.
- **Cause:** ReadmesCommand.handle read only its action and the values after --folder (and --changed, --keep for
  verify), and ignored every other argument, so an unknown one fell back to every folder.
- **Fix:** HarnessCommand._refusal judges the arguments a command reads by hand before any work: --help or -h anywhere
  prints the usage on stdout and exits 0, an unknown option, an option without its value or a stray word prints the
  usage and a line naming it on stderr and exits 2. ReadmesCommand declares what each action accepts (--folder for all,
  --changed and --keep for verify) and calls it first; every accepted form works as before.
- **Test:** `tests/harness/docs/test_readmes_arguments.py`
- **Rule:** [TKT-33](../../.claude/rules/tickets.md#tkt-33)

### <a id="l-121"></a>L-121: A finish published a commit that no longer merged onto develop

- **Status:** 🟢 Closed
- **Seen:** T5.22, 2026-12-18 20:12: ticket_tree.py finish committed b05a78ef on 7b6676b5 and opened #390, four commits
  behind origin/develop
- **What happened:** finish checked origin/develop at 19:51 and rebuilt the branch on it, then rebuilt the locks and
  drew the graphs for 21 minutes while #388 and #389 merged. Its commit sat on the old develop and #390 conflicted on
  three graphs (src/hscaffold, model, module), mergeStateStatus DIRTY: CI never started, automerge cannot update a
  conflicting branch, and tickets.py sync only said to let the pull request merge
- **Cause:** finish judged origin/develop once, before its slowest steps, and published whatever it had committed. Its
  fallback push used a bare --force-with-lease after a fetch, which overwrites any commit pushed since, and sync did not
  tell a conflicting feature/tickets apart from one waiting for its merge
- **Fix:** Just before the push, finish fetches develop again and, when it moved, rebuilds the branch on it
  (develop_moved), at most three times: a conflicting lock, graph or importers map takes develop's version and is drawn
  again from the merged code, any other conflict stops the finish naming the files with nothing published. A branch
  whose published commits the rebuild rewrote is pushed with a lease on the head the remote had before the finish
  fetched (TicketPublisher.republish), so running finish again repairs a published branch that conflicts with develop
  and never overwrites a commit pushed since. tickets.py sync names the conflicting files and the finish command that
  repairs the branch
- **Test:** `tests/harness/ticket_tree/finish_onto_develop/test_finish_onto_develop.py`,
  `tests/harness/ticket_tree/finish_onto_develop/test_finish_republish.py`,
  `tests/harness/tickets/sync/test_main_checkout_follows.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5), [TKT-25](../../.claude/rules/tickets.md#tkt-25)

### <a id="l-122"></a>L-122: The run gate refused the kinds of file a test task writes in tmp_path, in folders that exist

- **Status:** 🟢 Closed
- **Seen:** 2026-12-18, /ticket-run T3.35 at the gate (check_plan_paths.py)
- **What happened:** StalePlanPaths refused T3.35's approved plan for K05, a test-writer task whose every file is under
  tests/module/ and whose brief says 'Write the files in tmp_path': it lists src/a.py, README.md, docs/guide.md,
  docs/tickets/LESSONS.md, .github/workflows/ci.yml and docs/specs/mockup.html as the parametrised inputs of a
  kind-of-file test. docs/guide.md and docs/specs/mockup.html were refused as missing.
- **Cause:** L-116 read a test task's cited path as fixture data only when its parent folder is not in the tree. Here
  docs/ and docs/specs/ exist, so the paths read as missing pages of existing folders, the very case L-116 kept refused.
- **Fix:** StalePlanPaths reads a test task of the product (every file it owns in a tests/ folder, none in the harness)
  whose brief or interface names tmp_path as writing its fixtures there: every path it cites in those fields is their
  data, whatever its parent folder, but the target of a Markdown link (`[UC-F4-10](docs/specs/...)`), which
  PlanPathReferences now marks as linked and which still cites a page. A test task that writes nothing in tmp_path keeps
  L-116's reading, and a linked page, every done_when path and every path of a task that owns code are still refused.
- **Test:** `tests/harness/plan_paths/test_stale_plan_paths.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-123"></a>L-123: A finish run again committed the whole shared checkout and pushed it

- **Status:** 🟢 Closed
- **Seen:** T5.22, 2026-12-18 21:41: ticket_tree.py finish, run again in the main checkout to repair #390, committed
  672eca93 on top of the rebuilt 2d598956 and pushed both
- **What happened:** The first finish (20:12) committed T5.22's own 68 files and removed its state. Run again once
  develop had moved, finish rebuilt the branch, then made a second commit, 'Tasks: none recorded.', of 74 files that
  were not T5.22's: the person's uncommitted .claude/github.json and .gitignore, the documents of ten other tickets,
  another ticket's unmerged code under src/hscaffold/extension/adapter/ai/open/ and its tests, and five graphs. It
  pushed both commits to the public repository with a lease.
- **Cause:** TicketStates.load_state returns an empty state for a ticket that has none, and ticket_paths reads a state
  with no paths as one written before TKT-16, the whole checkout ['.']. TicketFinisher._finish_locked took those paths
  as the ticket's own files: the diff of the shared checkout over '.' was not empty, so _commit_paths staged 'git add -A
  -- .' on its temporary index and committed every uncommitted file of every ticket and of the person. Nothing judged
  what the push carried, and test_finish_republish ran the same repair in a checkout that held no other work.
- **Fix:** finish reads a ticket's own files only from its state (TicketStates.has_state): a ticket with no state
  commits nothing and only publishes the commit its branch holds, and a state that records no own files (['.']) is
  refused on the shared branch. Before any push, PushScope refuses, and nothing is pushed, when a commit of the ticket
  (or naming no ticket) that origin/develop and the published head lack changes a file outside its own files, its
  docs/tickets/<ID>/ folder, the locks, graphs and importers map finish draws again, and the files of its commits
  already published. A ticket in its own home still owns its whole worktree.
- **Test:** `tests/harness/ticket_tree/finish_onto_develop/test_finish_own_files.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5), [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-124"></a>L-124: A blocker path in no file of the repository is refused as a guard test

- **Status:** 🟢 Closed
- **Seen:** T3.28, run wf_a546de89-872, 2026-12-18 23:03: K14 was blocked by
  tests/extension/pack/generic/test_unchanged.py of K07 and named
  tests/convention/fixtures/builtin-generics/src/demo/pkg/generic.py.txt, a path the Python pack's skeleton writes into
  a user's project, as its blocker
- **What happened:** ticket_tree.py adopt refused that path with guard true, because it starts with tests/convention/,
  and the run stopped with guard test(s) fail on the ticket's own files, never handed to a fixer, instead of sending the
  failing test to K07
- **Cause:** GuardTests took every path under tests/convention/ for a guard, a path that names no file of the repository
  included, and the workflow never read the failing test the blocked task's problem named
- **Fix:** GuardTests never takes a path in no file or folder of the repository (home or HEAD) for a guard;
  ticket_tree.py adopt --present-only lists such a path under absent and gives it to no task; ticket-run.js runs adopt
  so for a blocker whose problem names a test another task owns, and routeBlocker sends that test to its owner before
  the retry
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py`,
  `tests/harness/workflows/blockers/test_adopted_blockers.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-125"></a>L-125: A background telemetry delivery also sent the event of the command that started it

- **Status:** 🟢 Closed
- **Seen:** develop, 2026-12-19: two ticket runs' full pytest -n 2 failed intermittently on
  tests/telemetry/test_silence.py (assert 2 == 1) and tests/telemetry/test_content.py (an extra doctor ok event)
- **What happened:** Under load the delivery thread read the queue after the command had added its own event at its end,
  so that event was posted in the same run and the tests that count what one run sends failed at random
- **Cause:** The delivery was decided in Telemetry._begin but TelemetryDelivery.run read whatever the queue held when
  the thread got to it, so what was sent depended on the timing of the thread
- **Fix:** Telemetry._begin snapshots the number of queued events with the pending delivery, and TelemetryDelivery takes
  it as event_count and sends and drops only that many of the oldest events: snapshot what to deliver when the delivery
  is decided
- **Test:** `tests/module/telemetry/telemetry/test_guard.py`, `tests/module/telemetry/delivery/test_delivery.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-126"></a>L-126: A ticket whose only conflicts with develop were READMEs stopped at its gate

- **Status:** 🟢 Closed
- **Seen:** T3.35 and T3.26, 2026-12-19: after T3.13's merge, ticket-run stopped with The main checkout could not take
  the ticket on feature/tickets (TKT-16), prepare having refused follow-develop on src/hscaffold/command/README.md, and
  for T3.26 also src/hscaffold/model/module/rule/README.md and src/hscaffold/module/rule/README.md
- **What happened:** prepare could not move the tickets' own worktrees to origin/develop: the three-way merge and
  MergeableFiles left the sentence of the graph's most connected nodes and lines both added beside one both changed (a
  Structure entry, a table row, a list line) in conflict, so the person merged each README by hand, ran follow-develop
  --resolved and started each ticket again
- **Cause:** move_to refused on any conflict, whatever the file, and the workflow had no step to merge a README, where
  each ticket and develop add their own lines and a merge needs only both sides kept
- **Fix:** prepare and follow-develop take --mark-readmes: when the only files left in conflict are READMEs both sides
  kept, nothing moves, each gets its three-way merge with conflict markers (ticket, base, develop) and the command exits
  3 listing them under readmes; ticket-run.js prepares so at its gate and, on exit 3, has the integrator keep both sides
  of each, then runs follow-develop --resolved, prepare and the board move again; any other conflict still stops the run
- **Test:** `tests/harness/ticket_tree/readme/test_follow_develop_readmes.py`,
  `tests/harness/workflows/readme/test_readme_conflicts_with_develop.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-127"></a>L-127: A folder quoted as one candidate of a tuple in a plan's code was read as a stale path

- **Status:** 🟢 Closed
- **Seen:** T7.01, 2026-12-19: check_plan_paths.py at the gate of the approved plan
- **What happened:** The gate refused K10 and K27 for docs/specifications in their brief and interface, a value of
  SPECIFICATION_FOLDERS = ("docs/specs", "docs/specifications", "specs", "specifications"), the folders the engine looks
  for in a project it scans, and the run could not start
- **Cause:** PlanPathReferences read every word with a slash as a path of this repository; a quoted string was left out
  only when assigned alone (= "..."), so a path quoted among other candidates of a collection in code was read as cited
- **Fix:** PlanPathReferences marks a path listed when it is one of several quoted strings of a bracketed collection in
  code, and StalePlanPaths does not read a listed path in the brief or interface of a product task; a path quoted alone,
  cited outside quotes, quoted in a done_when or by a harness task is still read
- **Test:** `tests/harness/plan_paths/test_stale_plan_paths.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-128"></a>L-128: A refresh pushed a commit on the develop it fetched before its rebuild, not the one merged during it

- **Status:** 🟢 Closed
- **Seen:** T3.26, 2026-12-19 12:38 UTC: ticket_tree.py refresh --ticket T3.26 --push pushed 659a47cb on 33445427 to
  #402, whose develop was a44e365d since 12:26
- **What happened:** The refresh waited for the finish lock behind T3.35's and T4.07's finishes, took it at 12:23,
  fetched develop (33445427) and rebuilt the commit, drawing graphs for 15 minutes. #403 merged at 12:26. The refresh
  pushed its commit on the old develop, so #402 still conflicted and the refresh had to run again
- **Cause:** refresh judged origin/develop once, when it took the lock (BranchRebuild.behind fetches it), and pushed
  whatever it had rebuilt; unlike finish (L-121), it never fetched again after its slow rebuild. A failed fetch of
  develop was also silent
- **Fix:** BranchRebuild.land, shared with finish, fetches develop after each rebuild and rebuilds again when it moved,
  at most three times, before refresh pushes; a fetch of develop that fails logs a warning and keeps the origin/develop
  already fetched
- **Test:** `tests/harness/ticket_tree/branch_rebuild/test_branch_rebuild.py`
- **Rule:** [TKT-25](../../.claude/rules/tickets.md#tkt-25), [TKT-24](../../.claude/rules/tickets.md#tkt-24)

### <a id="l-129"></a>L-129: Tickets that each add a section to conf/app.yaml waited for each other

- **Status:** 🟢 Closed
- **Seen:** T5.11, T5.30 and T3.36, on 2026-12-19
- **What happened:** Every catalogue of the engine is a section of src/hscaffold/conf/app.yaml (D38), so most tickets
  add one. The start rule held app.yaml as an ordinary file: T5.11, T5.30 and T3.36 each waited for T3.33 although each
  only added a section of its own.
- **Cause:** MergeableFiles listed pyproject.toml, mkdocs.yml and README.md as lists each ticket adds lines to, but not
  app.yaml, and its line-by-line merge would have dropped the lines two new sections share, such as enabled: true.
- **Fix:** MergeableFiles.SECTIONS makes src/hscaffold/conf/app.yaml mergeable: each side's added lines are kept whole,
  develop's first, and the merge must read as YAML with each top-level key once, or it stays a conflict for a person.
- **Test:** `tests/harness/layout/test_mergeable_files.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-130"></a>L-130: Every integration redrew the graph of the whole package, which took 20 minutes

- **Status:** 🟢 Closed
- **Seen:** T3.30, T3.33, T3.37, T4.17, T5.11 and T8.03
- **What happened:** Five integrations ran at once, each redrawing the graph of src/hscaffold (18,433 nodes, a 26 MB
  SVG) for about 20 minutes at one full CPU, and T5.11's and T3.30's neared their 30-minute limit. The next wave of any
  running ticket made the graph stale again.
- **Cause:** ticket_tree.py integrate refreshed every stale graph above the changed files once a wave was in, and
  prepare's follow-develop did the same for an own home, holding the gates of T7.01 and T9.01, although checks.py and
  finish redraw them in their clean trees.
- **Fix:** DerivedFiles.refresh takes graphs=False, which integrate and follow-develop (and so prepare) pass: it formats
  the files and writes importers.yaml again, and leaves the graphs to checks.py and finish.
- **Test:** `tests/harness/ticket_tree/derived/test_ticket_tree_derived.py`
- **Rule:** [TKT-29](../../.claude/rules/tickets.md#tkt-29)

### <a id="l-131"></a>L-131: check_ticket.py refused every screen page of this repository

- **Status:** 🟢 Closed
- **Seen:** T7.02
- **What happened:** The plan of T7.02 stopped on its TICKET.md: its link to S-F2-02,
  docs/specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md, was refused as no screen page, although
  the page exists.
- **Cause:** TicketScreens.SCREEN_PAGE, copied from the source project, wanted the page's name to repeat its capability
  folder's number with its leading zero (s-f02-02), while this repository names its screen pages s-f2-02.
- **Fix:** The pattern takes the capability's number with or without its leading zeros, so s-f2-02 and s-f02-02 are both
  screen pages of f02.
- **Test:** `tests/harness/check_ticket/test_check_ticket_front_end.py`
- **Rule:** [TKT-21](../../.claude/rules/tickets.md#tkt-21)

### <a id="l-132"></a>L-132: The made-up targets of an @include parser's examples in a plan were read as stale paths

- **Status:** 🟢 Closed
- **Seen:** T7.02, 2026-12-21: check_plan_paths.py at the gate of the approved plan
- **What happened:** The gate refused K10 for docs/rules.md and docs/style.md in its brief and interface, the targets
  its examples give for the include lines See @docs/rules.md. and @./docs/style.md of the parser of AI tool instruction
  files it specifies, and the run could not start
- **Cause:** PlanPathReferences read every word with a slash as a path of this repository: the target an example of an
  @include gives, written bare in the same text, was read as cited, although it is data of the parser, not a file of the
  repository
- **Fix:** PlanPathReferences marks a path included when the text writes it right after an @ (@docs/x.md, @./docs/x.md),
  and the same path written bare in the same text; StalePlanPaths does not read an included path in the brief or
  interface of a product task. A path never written after an @, any path of a done_when and every path of a harness task
  are still read (test_t7_02_k10_a_product_task_reads_its_include_targets_as_data)
- **Test:** `tests/harness/plan_paths/test_stale_plan_paths.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-133"></a>L-133: A guard test already fixed in the same round stopped the run

- **Status:** 🟢 Closed
- **Seen:** T7.04, 2026-12-21: wave 2 of run wf_fe11be5d-989
- **What happened:** K08 and K09 reported the same one-class-per-entity failure on
  tests/extension/adapter/git/protection. K09 named the folder, which is K03's, and the fix of K03 renamed the classes
  and was integrated. K08 named tests/convention/test_repository_conventions.py, which adopt refused as a guard test,
  and the run stopped for a plan change, although uv run pytest tests/convention passed in the ticket's home after the
  stop: running /ticket-run T7.04 again went on
- **Cause:** The wave stopped on every blocker adopt kept with guard true, as reported before the round's fixes were
  integrated, and never ran the guard test again to see whether it still failed
- **Fix:** Before a wave stops on a guard test, ticket-run.js (passingGuards) runs it again in the ticket's home, one
  fixed runner step each, once the round's fixes are integrated: one that passes drops its blocker with an event and the
  task it held is retried once; one that still fails stops the run as before, and is never changed, exempted or given to
  a fixer (test_a_guard_test_that_passes_after_the_round_s_fixes_no_longer_stops_the_wave fails on the workflow of
  origin/develop)
- **Test:** `tests/harness/workflows/blockers/test_adopted_blockers.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-134"></a>L-134: A blocked worker was retried before the owner of its blocking file, done in the same wave, was integrated

- **Status:** 🟢 Closed
- **Seen:** T6.06, 2026-12-21: wave 1 of run wf_9b04141c-047
- **What happened:** K04's conftest.py imports SampleRelease from tests/module/board/release/sample_release.py, which
  K02 writes in the same wave, as K04's brief requires. K04's worktree lacked the file, the stop hook counted the
  missing tests module as a real error, and K04 reported blocked by it. K02 was done, but the wave retried K04 before
  integrating K02, so the retry's worktree still lacked the file and K04 was blocked again; the wave then integrated
  K01, K02, K03, K05 and K06 and the run stopped with Wave 1: K04 not done after one retry
- **Cause:** A worker's worktree starts from the ticket's home (ticket_tree.py start), and the wave integrated its
  finished hand-offs only after its retries. A blocking file of a task of the same wave was routed as kept for an owner
  that had not run, so nothing was sent or integrated before the retry, and the one retry was spent before the blocker
  could be resolved
- **Fix:** Before a wave retries a blocked task, ticket-run.js (readyOwnersOf) integrates each finished task of the same
  wave that owns a file the task names, so that the retry's worktree, started from the ticket's home, holds the file;
  such an owner is integrated once and left out of the wave's final integrate, and a retry blocked by another such file
  gets its owner integrated and one more retry within MAX_WAVE_RETRIES
  (test_the_owner_of_the_blocking_file_is_integrated_before_the_retry fails on the workflow of origin/develop)
- **Test:** `tests/harness/workflows/retries/test_same_wave_owners.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-135"></a>L-135: A worker's false claim on a file no task owns gave it the file and stopped the run

- **Status:** 🟢 Closed
- **Seen:** T6.06, 2026-12-21: wave 2 of run wf_e41789fb-715
- **What happened:** K07 reported blocked by src/hscaffold/model/module/qa/release/verdict/verdict.py: Not my file. It
  declares the enum ReleaseVerdict outside enums.py and without @unique, so tests/convention enum-placement and
  enum-unique fail. The file was unchanged from origin/develop (merged by T8.01), ReleaseVerdict there is a Pydantic
  model, not an enum, and uv run pytest tests/convention -n 2 -k 'enum_placement or enum_unique' passed in the ticket's
  home. Yet ticket_tree.py adopt gave the file to K07 in PLAN.md, the plan then failed check_plan.py (no task owned the
  README of the qa folder now touched, TKT-29), and the run stopped with K07 is not retried before the plan is changed
  (TKT-11), asking a plan change for a file the ticket never needed to change
- **Cause:** adoptUnowned took a worker's blocked_by as fact: a file no task owned was given to the task that named it,
  whatever the file and the check it named said. Nothing compared the file with the ticket's base or ran the check the
  problem named before the adoption, as passingGuards (L-133) does for a guard test before a stop
- **Fix:** Before adoptUnowned gives a file no task owns on a worker's word, ticket-run.js (disprovedClaims) runs, in
  the ticket's home and in one fixed runner step, the new ticket_tree.py unchanged (the file is in HEAD, has no change
  in the home, is the same on origin/develop, is none of the ticket's own files and in no pending hand-off) and the
  check the problem names (uv run pytest on each tests/ path it names, or the blocker itself when it is a test). A file
  unchanged whose check passes is not given and stops nothing: a 🔎 event says so, and the task is retried once, told the
  failure is in its own files; a finished task's such report sends nothing. A changed file, a failing check, a problem
  naming no check or a refused hand-off's path is given as before, and so is the file a task names again after that
  retry (test_an_unchanged_file_whose_check_passes_is_not_given_and_the_task_is_retried and three other tests of
  test_unchanged_blockers.py fail on the workflow of origin/develop)
- **Test:** `tests/harness/workflows/claims/test_unchanged_blockers.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-136"></a>L-136: A pull request with every check green stayed open: automerge did not run after the binaries workflow

- **Status:** 🟢 Closed
- **Seen:** PR #424 (T8.02), 2026-12-21
- **What happened:** The macOS job of the workflow Package binaries was cancelled after 15 minutes, run again and
  passed. Every check of the head commit was then green and the pull request was labelled automerge, yet it stayed open
  until a new run of gitflow set off automerge
- **Cause:** automerge.yml ran only on workflow_run of CI and gitflow. When Package binaries, which also checks a pull
  request, finished last or was run again, nothing started automerge, and its earlier runs had waited on the binaries'
  checks still going
- **Fix:** automerge.yml also runs on workflow_run of Package binaries, so it runs again when any workflow that checks a
  pull request finishes; a run that ends failed or cancelled still merges nothing
  (test_automerge_runs_again_when_any_workflow_that_checks_a_pull_request_finishes fails on the automerge.yml of
  origin/develop)
- **Test:** `tests/ci/workflows/test_gitflow_workflows.py`
- **Rule:** [TKT-15](../../.claude/rules/tickets.md#tkt-15)

### <a id="l-137"></a>L-137: A GitHub API error in the merge step left a pull request with every check green unmerged

- **Status:** 🟢 Closed
- **Seen:** PR #425 (T3.33), 2026-12-21: automerge run 50776796667
- **What happened:** The merge step printed Checks of #425: skipped success, then GraphQL: Something went wrong while
  executing your query, and ended with exit code 1. The pull request stayed open until the run was started again
- **Cause:** The merge step made each gh call once: the title read and the merge itself (both GraphQL, the log does not
  say which one failed, but the step ended before Merged was printed), so one transient error of GitHub's API ended the
  run with nothing left to start another
- **Fix:** Once every check passed, automerge.yml makes the title read and the merge (into develop and into master)
  through retried, three attempts at most, RETRY_WAIT_S apart (10 s); a merge whose answer was lost but which GitHub
  made (state MERGED) is not made again, and a red check still merges nothing
  (test_a_merge_that_fails_for_a_moment_is_made_again and three more fail on the automerge.yml of origin/develop)
- **Test:** `tests/ci/release/test_automerge.py`
- **Rule:** [TKT-15](../../.claude/rules/tickets.md#tkt-15)

### <a id="l-138"></a>L-138: The progress report dropped its whole worktrees section when a worktree vanished mid-read

- **Status:** 🟢 Closed
- **Seen:** tickets.py watch at 11:38: the 🌿 section was one line, ⚠️ worktrees: could not be read
  (SEReportSourceFailed: git -C .../T3.34-rebuild-3p01ef7p exited 128: fatal: cannot change to ...).
- **What happened:** A finish removed its temporary rebuild worktree between git worktree list and the git -C that read
  it, so every worktree and every pull request line of the report was lost.
- **Cause:** WorktreesSection read each listed worktree with git -C and let any failure end the whole section, a removed
  folder included.
- **Fix:** WorktreesSection._present_tree_lines skips a listed worktree whose folder is gone before or while git -C
  reads it, with one DEBUG line, so the other worktrees and the pull requests still print. A worktree still on disk that
  git cannot read keeps the section's warning line.
- **Test:** `tests/harness/progress/report/test_worktrees_section.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-139"></a>L-139: A finish whose only conflicts with develop were READMEs stopped the run

- **Status:** 🟢 Closed
- **Seen:** T8.03, 2026-12-21: /ticket-run T8.03, its push approved, reached Finish and ticket_tree.py finish refused,
  develop and the running tickets having both changed src/hscaffold/model/module/qa/README.md and
  src/hscaffold/module/qa/README.md
- **What happened:** finish rebuilds the shared branch on origin/develop when develop moved, and its move of the main
  checkout refused on the two READMEs: nothing was committed or pushed, the workflow ended without its pull request and
  the person had to merge the READMEs by hand and run finish again
- **Cause:** L-126 gave prepare and follow-develop --mark-readmes, and the gate of ticket-run.js its README merge, but
  BranchRebuild.rebuild, which finish runs before its commit, called SharedBranch.move_to without it, and the
  integrator's finish brief had no step for READMEs
- **Fix:** finish takes --mark-readmes and --resolved, which BranchRebuild.rebuild passes to SharedBranch.move_to: when
  the only files of the running tickets' work left in conflict with origin/develop are READMEs, nothing is committed or
  pushed, each gets its three-way merge with conflict markers and finish exits 3 listing them under readmes, as prepare
  does at the gate (L-126); ticket-run.js has the Finish integrator run finish --mark-readmes, keep both sides of each
  with the brief the gate shares (README_MERGE), then run finish again with them --resolved; any other conflict still
  stops the run
- **Test:** `tests/harness/ticket_tree/readme/test_finish_readmes.py`,
  `tests/harness/workflows/readme/test_finish_readme_conflicts.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-140"></a>L-140: A test keyring became the default keyring of later tests

- **Status:** 🟢 Closed
- **Seen:** T7.04, 2026-12-21: the full suite of verify round 1 failed
  test_a_github_host_with_no_token_gives_a_gap_that_names_the_token with 'The keyring was called.', which passed alone
  and in every subset; the fixers K10, K13 and K14 named tests/core/credential/leak/test_token_leaks.py, which no task
  of T7.04 owns, and the run stopped (TKT-19)
- **What happened:** Once a test left keyring.core._keyring_backend unset, the next keyring call detected a backend
  among every KeyringBackend subclass imported so far, and on a machine with no keyring of its own that was
  RefusingKeyring or StandInKeyring of tests/core/credential/keyring/
- **Cause:** Both test keyrings declared priority 1, above the library's fail keyring (0) and null keyring (-1), so
  keyring's detection preferred them to the outcome a test expects when no keyring is installed
- **Fix:** StandInKeyring and RefusingKeyring declare priority -2, below every keyring of the library: a test installs
  them with keyring.set_keyring and the detection never picks them
- **Test:** `tests/core/credential/keyring/test_priority.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-141"></a>L-141: A refresh in a ticket's own home waited for the finishes of other homes

- **Status:** 🟢 Closed
- **Seen:** T3.10, 2026-12-21: ticket_tree.py refresh --ticket T3.10 --push, run in its own home
  ../harness-scaffold-tickets/T3.10 on feature/T3.10 to rebuild its pull request #421 on origin/develop, waited more
  than 40 minutes behind the finishes of T8.03, T7.06 and T7.03, each in a home of its own
- **What happened:** The pull request #421 stayed in conflict with develop for the whole wait, though the refresh shared
  no working tree and no branch with the finishes it waited for
- **Cause:** BranchRebuild.refresh, TicketFinisher.finish and TicketFinisher.fixup all took one lock for the whole
  repository, <git common dir>/erp/finish.lock, whatever home they ran in, while only the main checkout and
  feature/tickets are shared by several tickets
- **Fix:** HomeLock gives each home its lock: a refresh, finish or fixup in the main checkout holds finish.lock, as
  prepare and the sync expect, and one in a ticket's own home holds finish-<worktree>.lock, the name git gives its
  worktree, so two runs in one home still go one at a time and a run never waits for another home; the local merge into
  develop with no remote, the only step of an own home that changes a shared branch, holds finish.lock around itself
  alone
- **Test:** `tests/harness/ticket_tree/refresh/test_ticket_tree_home_lock.py`,
  `tests/harness/ticket_tree/lock/test_home_lock.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-142"></a>L-142: A refresh held finish.lock for 100 minutes drawing its graphs while other finishes waited

- **Status:** 🟢 Closed
- **Seen:** T3.10, 2026-12-21: ticket_tree.py refresh --ticket T3.10 --merged ... --push, started at 13:16 before #434
  merged, held <git common dir>/erp/finish.lock from its start, while the finish of T7.04, run in a home built before
  #434, waited on the same lock
- **What happened:** The refresh redrew the README graphs of every replayed commit with uvx graphify, one folder after
  another, about a minute each, for more than 100 minutes, all under finish.lock; T7.04's finish waited behind it the
  whole time
- **Cause:** BranchRebuild.refresh and TicketFinisher.finish drew every graph inside the lock of their home
  (LockRebuilder.rebuilt_locks through DerivedFiles.refresh and GraphDrawer.draw), in the rebuild on origin/develop, in
  the ticket's commit and in the landing; in the main checkout, and in every home whose harness predates #434, that lock
  is finish.lock, shared by every ticket
- **Fix:** A run in the main checkout draws its graphs before it takes finish.lock (BranchRebuild.predraw,
  TicketFinisher._predraw): the branch is replayed on origin/develop in a temporary worktree of its own when it is
  behind, the ticket's own changes are laid on it and its commit's locks and graphs are rebuilt in a clean tree, again
  when develop moved meanwhile, all thrown away but the graphs, which GraphDrawer keeps by folder and digest of their
  sources (drawn, shared through DerivedFiles.graphs and one LockRebuilder); under the lock the same rebuild writes each
  graph from there, the same bytes, and draws only one whose sources changed since. A run in a ticket's own home holds
  its own lock and draws under it. A home whose harness predates #434 keeps its old code until it is rebuilt on develop.
  Superseded by L-144: no ticket run draws a graph at all, under finish.lock or outside it, and the graphs are drawn
  once when the phase ends
- **Test:** `tests/harness/ticket_tree/graph/test_no_graph_in_a_ticket.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-143"></a>L-143: The report counted a cancelled check nowhere, so a pull request automerge could not merge looked green

- **Status:** 🟢 Closed
- **Seen:** #437, 2026-12-21: GitHub had no macOS runner and cancelled the macOS job; the report's line of the pull
  request read ✅8 ❌0 ⏳0 ⏭️1
- **What happened:** The line looked green while automerge.yml could not merge #437, and after gh run rerun --failed the
  old cancelled run and its rerun of the same check would both have counted
- **Cause:** GroupReport.CHECKS_JQ counted each conclusion under its own name over every check run of the commit, and
  pull_request_line showed only success, failure, pending and skipped: cancelled, timed_out, action_required,
  startup_failure, stale and neutral were counted nowhere, and every earlier run of a rerun check was counted beside its
  latest one
- **Fix:** CHECKS_JQ keeps only the latest run of each check name (the highest id) and counts its conclusion in one of
  four states: success ✅, neutral and skipped ⏭️, none yet ⏳, and every other conclusion ❌, as none of them lets
  automerge.yml merge; GroupReport.checks_text writes the line from that count, in the same format
- **Test:** `tests/harness/tickets/group/test_group_report.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-144"></a>L-144: README graphs drawn during every ticket

- **Status:** 🟢 Closed
- **Seen:** 2026-12-21, the main checkout and the parallel tickets of P3 to P7
- **What happened:** Ticket runs redrew the graphify graph of every README folder above their changes (refresh, finish,
  checks.py, the pre-commit step), so every ticket home held stray .graphify/graph.svg edits, the README paragraphs
  naming the graph's most connected nodes conflicted between parallel tickets, and a refresh held finish.lock for more
  than 100 minutes drawing graphs (L-142).
- **Cause:** TKT-29 tied a fresh graph to every change of a folder's code, so each ticket owned, drew and committed the
  graphs its code made stale.
- **Fix:** No ticket run draws, commits or requires a README graph: integrate, finish, refresh, fixup, checks.py and the
  pre-commit step draw none (DerivedFiles.refresh, StagedTidier), finish and the changes table leave every .graphify/
  file out (ReadmeSources.GRAPH_PATHSPEC), every graph is a derived file no plan holds, and readmes.py check no longer
  asks for a fresh graph. The graphs are drawn once when a phase ends, by readmes.py graph --all (MilestoneGraphs), run
  by step 7 of the issue-run skill and published on a feature/harness-graphs-P<n> branch with automerge; the start rule
  does not wait for them
- **Test:** `tests/harness/ticket_tree/graph/test_no_graph_in_a_ticket.py`,
  `tests/harness/docs/milestone/test_milestone_graphs.py`
- **Rule:** [TKT-29](../../.claude/rules/tickets.md#tkt-29)

### <a id="l-145"></a>L-145: A refresh content-merged the README graphs it then threw away, for minutes per ticket

- **Status:** 🟢 Closed
- **Seen:** 2026-12-21: ticket_tree.py refresh of T3.10 and T7.04 (and the finish's rebuild onto develop) ran git
  cherry-pick --no-commit at 100 % CPU for more than 5 minutes per ticket, 25 minutes and more that day
- **What happened:** When the replayed commit and origin/develop both changed a .graphify/graph.svg (about 700,000 lines
  each), git ran a line-by-line three-way merge of every such graph, though the harness then discards it and keeps
  develop's copy (D57, L-144). With an attributes file marking .graphify/ merge=binary -diff, the same two refreshes
  finished in seconds with the same result
- **Cause:** Nothing told git that a README graph is a generated file: git treated each SVG as text, so every
  cherry-pick, merge, rebase or merge-tree that met two versions of it merged them line by line, and every diff of it
  compared its lines
- **Fix:** A tracked .gitattributes at the repository root marks every .graphify/ file merge=binary -diff: every git
  command, the harness's cherry-picks, merges, rebases and merge-trees and the person's own, conflicts on a graph both
  sides changed at once, without merging its lines, and the harness keeps develop's copy as before (BranchRebuild takes
  the new base's version of a derived file); a hand-off's binary patch still applies a graph exactly
- **Test:** `tests/harness/ticket_tree/graph/test_graph_binary_merge.py`
- **Rule:** [TKT-29](../../.claude/rules/tickets.md#tkt-29)

### <a id="l-146"></a>L-146: A refresh --merged copy that predates develop's lines dropped them from the rebuilt commit

- **Status:** 🟢 Closed
- **Seen:** 2026-12-21, PR #421 (T3.10)
- **What happened:** ticket_tree.py refresh --ticket T3.10 --push --merged <file> rebuilt the ticket's commit on
  origin/develop and pushed it with no warning, while it dropped T8.04's qa doctor section from
  src/hscaffold/command/README.md, T8.03's templates/qa/ rows from src/hscaffold/conf/README.md and T3.33's wording
  catalogue from src/hscaffold/model/module/spec/README.md. The same kind of stale copy had crept into the ticket's
  original finish.
- **Cause:** refresh --merged (L-114) and a README named --resolved (finish, follow-develop and prepare, L-126, L-139)
  take the working copy in the ticket's home as the merged file, checking only that it exists and holds no conflict
  marker. A copy written before develop gained other tickets' lines in that file silently deleted them.
- **Fix:** AddedLines (bootstrap_harness/tickets/tree/git/added_lines.py) reads the lines develop added to each file
  named --merged since the branch's base (git diff -U0 of the merge-base and origin/develop), and BranchRebuild.rebuild
  refuses, before anything changes, a copy that drops one, naming the file and the first lost lines for the person to
  merge them in; SharedBranch._kept does the same for a file named --resolved (finish, follow-develop, prepare), from
  the checkout's commit to the one it moves to. A line develop changed that the copy also changed is the person's merge
  and is kept
- **Test:** `tests/harness/ticket_tree/refresh/test_ticket_tree_refresh_merged.py`,
  `tests/harness/ticket_tree/readme/test_finish_readmes.py`
- **Rule:** [TKT-25](../../.claude/rules/tickets.md#tkt-25), [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-147"></a>L-147: The report showed a ticket with another ticket's pull request

- **Status:** 🟢 Closed
- **Seen:** 2026-12-21 18:19, T6.06 in its own worktree after its finish
- **What happened:** The report showed T6.06 as in review with #443 and its checks, the pull request of T7.03 on
  feature/tickets, not #448 of feature/T6.06.
- **Cause:** pull_request_line chose feature/tickets for any ticket no longer open in the main checkout, without
  checking whose pull request it held.
- **Fix:** The report lists the open pull requests once and takes feature/<ID>, else feature/tickets only when its title
  starts with <ID>:.
- **Test:** `tests/harness/tickets/group/test_group_report.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-148"></a>L-148: The stop hook refused a worker for mypy errors only in another task's tests

- **Status:** 🟢 Closed
- **Seen:** 2026-12-22, T6.08, run wf_e7c61c85-c18, implementer K12
- **What happened:** The SubagentStop hook refused K12 twice (max_blocks 2) on the mypy engine rule, its own files
  passing, for errors such as attr-defined and arg-type only in tests/module/lifecycle/doctor/team/test_people.py, a
  test written first by another task, which K12 may not touch (TKT-19).
- **Cause:** Only the pytest rule had a classifier that left the failures of the other tasks' tests to them: the mypy
  rule of layer-checks.json had no classify, so any mypy error blocked.
- **Fix:** The mypy rule classifies its failures (classify mypy): FailureClassifier._classify_mypy lets the worker
  through, with a note, when every file of mypy's error: lines is a test of the ticket's other tasks, and any other
  error still blocks.
- **Test:** `tests/harness/check_touched/runs/test_check_touched_mypy.py`
- **Rule:** [TKT-13](../../.claude/rules/tickets.md#tkt-13)

### <a id="l-149"></a>L-149: The plan check accepted a files entry that is not a normalised path

- **Status:** 🟢 Closed
- **Seen:** T8.05, /ticket-run gate, 2026-12-22
- **What happened:** The planner of T8.05 gave K10 the files entry
  src/hscaffold/model/module/qa/../../../module/qa/verdict/quarantine/quarantine.py. check_plan.py passed it, the person
  approved the plan, and the run gate (StalePlanPaths) then refused it, since the brief cites the clean path and no
  task's files create it.
- **Cause:** PlanGraph checked only that files is a non-empty list of strings: a '..' or '.' segment, a leading '/' or
  './', a '//' or a backslash went through, and two spellings of one file escape the one owner per wave (TKT-4) and the
  start rule's file locks.
- **Fix:** PlanGraph refuses, at approval, a files entry that is not a normalised path from the repository root, naming
  the task, the path and its normal form; the planner's brief and the ticket-plan prompt ask for normalised paths.
- **Test:** `tests/harness/check_plan/paths/test_check_plan_normal_paths.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-150"></a>L-150: The plan check accepted a files entry in a folder the folder-names rule refuses

- **Status:** 🟢 Closed
- **Seen:** /ticket-run T9.04, 2026-12-22
- **What happened:** T9.04's approved plan gave the test task K03 tests/packaging/windows/test_workflow.py. The
  folder-names convention rule (FolderNameScanner) refuses windows as not singular, so the test-writer was blocked twice
  and the run stopped after 18 minutes.
- **Cause:** check_plan.py checked each files entry's spelling but not the folder names the convention tests enforce, so
  a name they refuse reached the person's approval and the run.
- **Fix:** check_plan.py refuses a files entry that puts a Python file in a folder below src/hscaffold/ or tests/ whose
  name holds several words or is not singular, naming the task, the entry, the folder and why (PlanFolderNames). The
  judgement moved from FolderNameScanner to FolderWord (tests/convention/scanner/name/word.py), which the scanner and
  the plan check both use, so the rule is defined once. The planner's brief and the ticket-plan prompt ask for singular
  folder names.
- **Test:** `tests/harness/check_plan/paths/test_check_plan_folder_names.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-151"></a>L-151: The files of a project's layout and a test's listed inputs in a plan were read as stale paths

- **Status:** 🟢 Closed
- **Seen:** T7.11 and T5.12, 2026-12-22: check_plan_paths.py at the gate of the approved plans
- **What happened:** The gate refused T7.11's K07 and K08 for docs/prd.md, docs/project-brief.md and
  docs/architecture.md, the files of a BMAD project that the reader BmadReader (FOLDER = "docs") of their interface
  reads, and T5.12's K08 for docs/.graphify-notes.md, one of the inputs its test of a path predicate lists as no code
  graph, and neither run could start
- **Cause:** PlanPathReferences read every word with a slash as a path of this repository, and the data readings of
  StalePlanPaths covered neither a path under a folder the product's code reads in a project nor an input of a test
  listed beside bare names in a folder that exists
- **Fix:** PlanPathReferences marks a path layout when the same paragraph assigned its first folder, as one quoted name,
  to a constant of code before it (FOLDER = "docs"), and enumerated when it is a whole item of an inline list of at
  least three backticked values one of which is a bare name; StalePlanPaths does not read a layout path in the brief or
  interface of a product task (unless under conf, src, tests or e2e, or attributed to a ticket), nor an enumerated one
  of a test task of the product. A page in another paragraph or before the assignment, a list of paths only, any
  done_when path and every path of a harness task or of a task owning code are still read
  (test_t7_11_k08_a_product_task_reads_the_files_of_a_layout_its_code_reads_as_data,
  test_t5_12_k08_a_test_task_reads_an_inline_list_of_its_inputs_as_data)
- **Test:** `tests/harness/plan_paths/test_stale_plan_paths.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-152"></a>L-152: The stop hook refused workers for a convention failure only in another open ticket's file

- **Status:** 🟢 Closed
- **Seen:** 2026-12-22, T5.31, workers K09 and K10
- **What happened:** The SubagentStop hook refused K09 and K10, their own files passing, because pytest tests/convention
  failed on tests/module/qa/verdict/rerun/test_rerun.py, a file of T8.05, another open ticket, integrated uncommitted in
  the shared main checkout and copied into their worktrees. They rightly left it alone and reported it in blocked_by,
  and the run of T5.31 stopped for a plan change (a blocking file no task of the plan owns), although its plan was fine
  and T8.05's own run fixes its file.
- **Cause:** The pytest classifier judged a failure by the failing test file only: a failed convention test is
  tests/convention itself, never a file of another task, so it always blocked, whichever files its breaches named. L-148
  had left mypy errors in other tasks' tests to them, but nothing knew the files a convention failure names, nor the
  other open tickets' files.
- **Fix:** FailureClassifier._classify_pytest reads the files and folders the failed convention tests name (the
  assertion lines of their sections) and lets the worker through, with a note naming each one and its holder, when every
  one belongs to another task of the ticket (WorkerChanges.other_task_files) or to another open ticket
  (BuiltinChecks.open_ticket_owners, the files of TKT-16), passed as FailureOwners. A file of the worker, a folder
  holding one, a file nobody holds or a failure naming no file still blocks. Proof: without the fix the two pass cases
  of test_check_touched_conventions.py fail (the hook exits 2), with it all seven cases pass. The ticket-run workflow
  still stops for a plan change when a worker reports such a file in blocked_by: waiting for the other ticket's run to
  fix it is a follow-up.
- **Test:** `tests/harness/check_touched/others/test_check_touched_conventions.py`
- **Rule:** [TKT-13](../../.claude/rules/tickets.md#tkt-13)

### <a id="l-153"></a>L-153: The plan view a scribe redrew in the main checkout failed the verifier again, drawn by another ticket's renderer

- **Status:** 🟢 Closed
- **Seen:** 2026-12-22, the ticket-run verify rounds of T8.05, T9.05 and T5.09
- **What happened:** The verifier's plan view check failed on 'the readable view is out of date'. The workflow sent the
  DOC-PLAN.md scribe (fix), which ran plan.py render --ticket <ID> in the main checkout, as the failure's hint and its
  brief say. The next verify round failed again on the same line, and the runs stopped after their last round.
- **Cause:** checks.py runs plan.py check in its clean tree, origin/develop (or the shared branch's commit) with the
  ticket's own changes, so with develop's renderer. The main checkout's renderer carried T5.31's uncommitted change to
  .claude/scripts/bootstrap_harness/plans/rendering/, so the scribe drew the view with another renderer than the
  check's. Nothing gave the fixer a way to draw the view where the check judges it.
- **Fix:** checks.py --ticket <ID> --render-plan (PlanView, checks/trees/plan_view.py) draws the view with plan.py
  render in the tree the plan view check runs in, develop or the shared branch's commit with the ticket's own changes,
  writes back only the ticket's PLAN.md, refused when its json block would change, and removes the tree (TKT-27). A
  failed plan view names that command (TicketVerifier.PLAN_VIEW_FIX), the DOC-PLAN.md scribe's fix prompt (PLAN_VIEW_FIX
  of ticket-run.js) and scribe.md tell it to run it, never plan.py render in the main checkout, and a reused verdict now
  checks the documents in that same tree, not the main checkout. Proof: without the fix the three tests of
  test_checks_render_plan.py and the plan view test of test_plan_view_fixes.py fail; with it all pass, and with only the
  reuse change undone the reused round fails on plan view.
- **Test:** `tests/harness/checks/view/test_checks_render_plan.py`,
  `tests/harness/workflows/plan_fixes/test_plan_view_fixes.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-154"></a>L-154: Pull requests waited on macOS packaging legs that GitHub cancelled before they started

- **Status:** 🟢 Closed
- **Seen:** 2026-12-22, the Package binaries and Package Homebrew runs of pull requests to develop, as the person
  reported
- **What happened:** The legs Binary · macos-latest and Homebrew · macos-latest were often cancelled with no step run
  (The job was not acquired by Runner of type hosted even after multiple attempts). The workflow then ended cancelled,
  so automerge.yml never merged the pull request, even when its change did not touch packaging/.
- **Cause:** Both packaging workflows ran their whole matrix, macOS included, on every pull request that touched src/,
  tests/packaging/, pyproject.toml or uv.lock, while GitHub's hosted macOS runners are scarce. Nothing kept the macOS
  leg for the changes that need it.
- **Fix:** Each packaging workflow has a scope job (Binary · scope, Homebrew · scope) that writes the systems of its
  matrix: a pull request drops macos-latest unless it changes packaging/ or one of the two workflows, comes from a
  release or a hotfix, goes to master or is labelled full-matrix. A push to develop or master and a run by hand keep it.
  A leg left out is no check, so automerge.yml, which waits for every check of the head commit, never waits for it.
- **Test:** `tests/ci/workflows/test_package_workflows.py`
- **Rule:** [TKT-15](../../.claude/rules/tickets.md#tkt-15)

### <a id="l-155"></a>L-155: A ticket committed with an icon before its ID was left out of the shared pull request's title and reported as may start

- **Status:** 🟢 Closed
- **Seen:** 2026-12-22 19:19, the shared pull request #463 and tickets.py watch, after T9.05's finish
- **What happened:** feature/tickets held 27d67d8a0 T8.05: Deterministic verdicts, f057b4b99 T5.09: Review and the
  person's push approval and 3d671e5fc 🎫 T9.05: Install scripts, and #463's head was 3d671e5fc. Yet #463 kept the title
  Tickets T8.05, T5.09 and no Closes line for T9.05, and tickets.py watch reported T9.05 ✅ approved · ▶️ may start and
  printed CAN START T9.05, inviting a second run of a ticket already committed and pushed.
- **Cause:** TicketFinisher._ticket_title took the commit's subject from TICKET.md's first heading as it is, and T5.31's
  uncommitted restyle of the ticket template, in the main checkout, had given that heading an icon (# 🎫 T9.05: Install
  scripts). Every reader of the shared branch's commits matched TicketPublisher.TICKET_SUBJECT, ^(T\d+\.\d{2})[: ], from
  the first character: tickets_on_branch, which writes the pull request's title and body, and
  TicketLedger.finished_tickets, which makes a ticket in review for resolve, next, watch and check. The commit with the
  icon named no ticket for any of them. The report's pull request line also matched the shared pull request only by a
  title starting with <ID>:, never Tickets <ID>, <ID>.
- **Fix:** TicketFinisher._ticket_title leaves the icon before the ticket ID of TICKET.md's heading out of the commit's
  subject, which is <ID>: <title> again. TicketPublisher.TICKET_SUBJECT, the one pattern of a ticket's commit
  (tickets_on_branch, TicketLedger.finished_tickets, BranchJudge, CheckoutFollower, HistoryReader,
  PrerequisiteInterfaces), takes the ticket after any icon, ^\W*(T\d+\.\d{2})[: ], and tickets_on_branch gives the
  subject from the ID on, so finish titles and fills the open shared pull request with every ticket committed (Tickets
  T8.05, T5.09, T9.05 for #463) through the REST PATCH it already made. _unpublished_commit uses the same pattern, and
  GroupReport.own_pull_request shows the shared pull request for every ticket its Tickets <ID>, <ID> title names. Proof:
  without the fix the three tests of test_shared_title.py on the icon and four of test_committed_review.py fail (watch's
  state, next, check, the pull request line); with it all pass.
- **Test:** `tests/harness/ticket_tree/shared_title/test_shared_title.py`,
  `tests/harness/tickets/review/test_committed_review.py`
- **Rule:** [TKT-23](../../.claude/rules/tickets.md#tkt-23)

### <a id="l-156"></a>L-156: The stop hook refused a worker for the plan check of done tickets' PLAN.md it only restyled

- **Status:** 🟢 Closed
- **Seen:** T5.31's K19 restyled the icons of every docs/tickets/*/ page, the PLAN.md of tickets merged long ago (T0.05
  to T5.05) among them, and the stop hook sent it back twice: the ticket run stopped.
- **What happened:** check_touched.py ran check_plan.py on every PLAN.md the worker touched. The old plans' files lists
  hold paths from before the folder-names rule (tests/commands, src/hscaffold/models,
  src/hscaffold/orchestrator/graphs), so the plan check failed on json lines K19 never touched.
- **Cause:** The hook judged a done ticket's plan, which is history and never runs again, as if it were about to run.
- **Fix:** A rule of layer-checks.json with "unless_done" is left out for a ticket that done_tickets() counts done
  (DoneHistory, on DoneDefinition): the plan check runs only on the plans of tickets not done, and still runs, with a
  note, when done cannot be read.
- **Test:** `tests/harness/check_touched/others/test_check_touched_done_plans.py`
- **Rule:** [TKT-13](../../.claude/rules/tickets.md#tkt-13)

### <a id="l-157"></a>L-157: The check cap ran out before the full suite on a loaded machine

- **Status:** 🟢 Closed
- **Seen:** T3.11, 2026-12-22
- **What happened:** Verify stopped with pytest tests: timed out after 900 s, though no test hung
- **Cause:** CheckCommands.TIMEOUT_S was 900 s while the suite of 30 000 tests took up to 787 s on a quiet machine, and
  ten tickets ran at a load of 17
- **Fix:** TIMEOUT_S is 2700 s: at least three times the longest recorded suite run, and half the verifier's Bash call
  at most
- **Test:** `tests/harness/checks/load/test_timeout_room.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-158"></a>L-158: pytest's shared temporary folder deleted under a long check run

- **Status:** 🟢 Closed
- **Seen:** T3.11, T6.09 (Verify, 2026-12-22)
- **What happened:** The full pytest of a ticket's checks failed with 6520 errors: could not create numbered dir with
  prefix log-state in /tmp/pytest-of-guillaume/pytest-5532/popen-gw1 after 20 tries.
- **Cause:** Outside a clean tree the checks gave pytest no --basetemp, so it used /tmp/pytest-of-<user>, which every
  pytest of the machine shares and prunes to its three newest folders: the other tickets' checks and hooks started over
  a hundred sessions during the 13-minute run and deleted its folder.
- **Fix:** pytest_command gives every pytest of the checks a folder of its own run, erp-checks-<pid>-<tree>-pytest in
  the checks folder beside the main checkout; PythonChecks removes it when the checks end, and sweep_stale_trees removes
  the one a killed run left.
- **Test:** `tests/harness/checks/gaps/test_checks_pytest_temp.py`
- **Rule:** [TKT-27](../../.claude/rules/tickets.md#tkt-27)

### <a id="l-159"></a>L-159: A script develop added reached the ticket homes without its executable bit

- **Status:** 🟢 Closed
- **Seen:** T6.09 #471, T3.11
- **What happened:** T6.09's finish committed 100755 -> 100644 for packaging/install/install.sh, a file the ticket never
  changed; T3.11's home held the same file at 664.
- **Cause:** SharedBranch.move_to wrote develop's new and changed files with write_bytes, which creates a file with the
  ordinary mode and never applies a mode-only change; finish then staged the mode change with git add -A on the ticket's
  paths.
- **Fix:** move_to sets each written file's executable bit from the target's index entry (_set_modes); finish puts
  HEAD's mode back on a mode-only change of a file the ticket does not name itself (_keep_modes).
- **Test:** `tests/harness/ticket_tree/follow_modes/test_follow_modes.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-160"></a>L-160: fixup run from the main checkout refused a ticket with its own home

- **Status:** 🟢 Closed
- **Seen:** T6.09 #471
- **What happened:** ticket_tree.py fixup --ticket T6.09 run in the main checkout refused: T6.09 has no commit on
  feature/tickets that develop lacks.
- **Cause:** fixup worked only in the checkout it ran in, and a ticket in its own home publishes from feature/<ID>,
  which the main checkout's feature/tickets does not hold.
- **Fix:** fixup run from the main checkout of a ticket with a home of its own makes the fix in that home and pushes it
  to feature/<ID>.
- **Test:** `tests/harness/ticket_tree/fixups/test_ticket_tree_fixup.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-161"></a>L-161: A run stopped by hand left its agents' API throttle slots held

- **Status:** 🟢 Closed
- **Seen:** the paused ticket workflows of 2026-12-23
- **What happened:** Four agents of workflow runs paused by hand held 4 of the 10 API throttle slots after their run
  stopped, until each was released by hand by piping its agent id into throttle.py stop.
- **Cause:** Stopping a Workflow task kills its agents with no SubagentStop hook, so their throttle.py hold processes
  kept the slots until max_hold_s or the end of the session, and progress.py stop only wrote the hand stop in the
  journal.
- **Fix:** progress.py stop gives back, through ApiThrottle.release, the slot of every agent that the run's journal
  shows started and never finished (RunJournal.unfinished_agents), on every call, so a second call finds no holder and
  releases nothing.
- **Test:** `tests/harness/progress/test_progress_stop.py`
- **Rule:** [TKT-35](../../.claude/rules/tickets.md#tkt-35)

### <a id="l-162"></a>L-162: An unawaited coroutine used as a condition passed mypy

- **Status:** 🟢 Closed
- **Seen:** T6.11 (PR #475) made PushApprovalGate.check an async def; T5.10's finish.py still called it as if not
  PushApprovalGate(...).check(identifier, complete=True): and mypy passed.
- **What happened:** The coroutine was never awaited and a coroutine object is always truthy, so the push approval gate
  was silently skipped; only two Python 3.11 tests caught it (DID NOT RAISE SETicketPushAwaiting), and PR #476 added the
  await.
- **Cause:** The repository's mypy settings left the optional error codes truthy-bool and unused-awaitable off, so an
  always-true object in a condition and a dropped awaitable were no type error.
- **Fix:** pyproject.toml [tool.mypy] sets enable_error_code = ["truthy-bool", "unused-awaitable"], so the type check of
  src and tests that CI and checks.py run fails a coroutine used as a condition without its await and a dropped
  awaitable.
- **Test:** `tests/harness/checks/runs/test_mypy_error_codes.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-163"></a>L-163: The suite outgrew a third of the check cap, and every harness pull request failed

- **Status:** 🟢 Closed
- **Seen:** CI of #480, after T5.29 merged
- **What happened:** T5.29 recorded a pytest run of 937.09 s in its evidence, so test_timeout_room failed on develop: 3
  times 937 s is past the 2700 s cap, and the Bootstrap harness job of every pull request failed.
- **Cause:** The cap was set from the longest run seen then (787 s), with no room for the suite to grow under load.
- **Fix:** TIMEOUT_S is 3600 s, the most the verifier's 7200 s Bash call allows for two capped commands; the next growth
  past 1200 s needs the suite split, not a larger cap.
- **Test:** `tests/harness/checks/load/test_timeout_room.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-164"></a>L-164: A ticket started in a checkout that lacked its merged prerequisite

- **Status:** 🟢 Closed
- **Seen:** /ticket-run T3.12 in the main checkout on feature/tickets, 2026-12-23 09:51
- **What happened:** T3.11 was merged into develop by #473 (be77065fa), so tickets.py check --ticket T3.12 printed
  nothing and the gate passed. But feature/tickets sat at cf4e4bfd0 (#472), 11 commits behind origin/develop with no
  commit of its own, so the workers' worktrees were made without T3.11 and test-writer K07 stopped, blocked_by
  src/hscaffold/module/spec/screenshot/screenshot.py.
- **Cause:** done_tickets() counts a prerequisite done once it is merged on origin/develop, and the start rule never
  asked whether the checkout the ticket would start in holds it. prepare fast-forwards feature/tickets only when no
  other ticket is recorded there, and nothing made a start wait for ticket_tree.py refresh, or call it.
- **Fix:** The start rule (MissingPrerequisites) judges the checkout the ticket would start in, its own home or the main
  checkout on feature/tickets, as prepare leaves it: for each prerequisite merged on origin/develop, the commit that
  added its EXPLAIN.md must be an ancestor of that HEAD, or check prints the prerequisite, the checkout and
  ticket_tree.py refresh --ticket <ID> and exits 1. It moves no branch; a prerequisite done only by its closed issue is
  not looked for.
- **Test:** `tests/harness/tickets/start_rule/test_start_rule_stale_base.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-165"></a>L-165: A failed test the ticket did not change was routed to the folder tests

- **Status:** 🟢 Closed
- **Seen:** T7.08: a failing test of tests/module/spec/inventory/test_inventory.py, not changed by the ticket, was
  reported on the file tests
- **What happened:** The verify failure named the folder tests as its file, so no task owned it, no fix ran and the run
  stopped after its fix rounds
- **Cause:** Failures were routed only to changed files the output names; with none, to the folder the check gave
  pytest, though pytest names the failing test file
- **Fix:** A pytest failure that names no changed file goes to each test file of its FAILED and ERROR lines, else of its
  file:line locations (FailingFiles.failing_tests)
- **Test:** `tests/harness/checks/failures/test_checks_failing_tests.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-166"></a>L-166: A changed integrated task was skipped on re-run

- **Status:** 🟢 Closed
- **Seen:** T7.08: a test file had to be added to the integrated task K11, and a new task K18 was written by hand
- **What happened:** A change the person approved to the plan of an integrated task was never done: the next run skipped
  the task
- **Cause:** ticket_tree.py status listed every task ever integrated, with no record of what the task was asked to do
- **Fix:** integrate records each task's files, brief, done_when and interface; a task changed since is not listed as
  integrated and runs again
- **Test:** `tests/harness/ticket_tree/changed_task/test_ticket_tree_changed_task.py`
- **Rule:** [TKT-11](../../.claude/rules/tickets.md#tkt-11)

### <a id="l-167"></a>L-167: The start rule let a second run start on a live ticket

- **Status:** 🟢 Closed
- **Seen:** T5.23, T8.07, T5.25, T5.15 and T7.08 after a session restart, 2026-12-23
- **What happened:** tickets.py check printed nothing and exited 0 for five tickets whose ticket-run workflows still
  wrote their journals. The progress report once showed T7.08 as stopped just after a new run of it started.
- **Cause:** The start rule let every open ticket pass, as a ticket continuing its run, without asking whether a run of
  it was live. A run whose journal held only its launched line named no ticket, since the ticket was read from agent
  labels only.
- **Fix:** check refuses a ticket with a live run by LiveWorkflows, the report's definition; the workflow gate passes
  --gate to let its own run through; a run with no agent yet takes the ticket of the run with the same arguments.
- **Test:** `tests/harness/tickets/live_run/test_check_live_run.py`,
  `tests/harness/tickets/live_run/test_just_started_run.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-168"></a>L-168: The plan check refused a plan past 99 tasks

- **Status:** 🟢 Closed
- **Seen:** T7.05, plan change, 2026-12-23
- **What happened:** T7.05's approved plan held K01 to K99 and the person approved 16 more tasks, K100 to K115.
  check_plan.py refused the plan: task id must match K<nn>: 'K100', once for each new task.
- **Cause:** Every place that reads a task ID assumed two digits: the ID pattern of PlanGraph and of the planner's
  schema (PlannerAnswer, ticket-plan.js), the deferral of PlanInterfaces, the worker commit subject of WorkerChanges,
  the task of an agent's label in RunReader, and the brief and failure routing of ticket-run.js. The waves, a cycle's
  tasks and the tasks changed since their integration were sorted as text, which puts K100 before K11.
- **Fix:** A task ID is K and two or more digits wherever it is read: PlanGraph, PlannerAnswer and ticket-plan.js
  (^K\d{2,}$), PlanInterfaces' deferral, WorkerChanges' commit subject, RunReader's label and ticket-run.js; TaskOrder
  sorts the IDs by length then text, so K99 comes before K100, in AnswerWaves, PlanGraph's cycle and TaskDefinitions.
  K1, K, k01 and T01 are still refused.
- **Test:** `tests/harness/check_plan/test_check_plan.py`, `tests/harness/check_plan/order/test_task_order.py`
- **Rule:** [TKT-3](../../.claude/rules/tickets.md#tkt-3)

### <a id="l-169"></a>L-169: The Python test job's 20-minute limit cut a passing run

- **Status:** 🟢 Closed
- **Seen:** #500 (T9.07, T7.09, T5.20)
- **What happened:** The ubuntu-latest Python 3.11 job of ci.yml was cancelled at its 20-minute limit while its tests
  were still passing: recent runs took 15 to 19 minutes, so a slow runner held the merge until a re-run.
- **Cause:** The checks job's timeout-minutes was set when the suite was smaller and nothing checked that it stays above
  the slowest runs.
- **Fix:** ci.yml gives the checks job 30 minutes, and a test of tests/ci/workflows/test_ci_workflow.py keeps it at 30
  at least.
- **Test:** `tests/ci/workflows/test_ci_workflow.py`
- **Rule:** [TKT-15](../../.claude/rules/tickets.md#tkt-15)

### <a id="l-170"></a>L-170: A blocked file was adopted under its worker worktree path

- **Status:** 🟢 Closed
- **Seen:** T9.15, run wf_6c3cddeb-d77, 2026-12-24
- **What happened:** A doc-writer worker of T9.15 named mkdocs.yml in blocked_by by its absolute path in its own
  worktree, <home>/.claude/worktrees/wf_6c3cddeb-d77-54/mkdocs.yml. adoptUnowned ran ticket_tree.py adopt, which gave
  K20 the path .claude/worktrees/wf_6c3cddeb-d77-54/mkdocs.yml in PLAN.md, its Files list and its json block: K20 owned
  a path that is no file of the repository, while the mkdocs.yml it changed was owned by nobody, so ownership, the start
  rule's locks and finish all saw the wrong path.
- **Cause:** normalise of ticket-run.js cuts an absolute path at its first root folder, and .claude/ is one, so a root
  file in a worker worktree kept the .claude/worktrees/<name>/ prefix; TaskScope.adopt and TicketIntegrator.adopt took
  every path as written, only without ./, and never checked that it named a path of the repository.
- **Fix:** RepositoryPath reads a path as the repository names it: an absolute path in a worker worktree, whatever
  checkout holds it, is what follows its last .claude/worktrees/<name>/ (T7.05: the workers of a ticket whose home is a
  ticket worktree sit under the main checkout), then an absolute path under the home becomes relative to it, a relative
  .claude/worktrees/<name>/ prefix is removed, and a path outside the repository or a worktree's root has none.
  TaskScope.adopt and TicketIntegrator.adopt read each path through it before they judge it or write it into PLAN.md,
  and refuse a path outside the repository with its reason; normalise of ticket-run.js strips the worker worktree prefix
  (WORKER_TREE, under any checkout), then the home, before a blocker is routed. Proof: the three adopt tests and the
  three routing tests of #511 fail on origin/develop and pass with the fix; the adopt test of a worker worktree under
  another checkout failed on #511's first commit and passes with the second; its routing twin passed already, the greedy
  WORKER_TREE regex having read that case right, and is kept as a guard; tests/harness and tests/convention pass.
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py`,
  `tests/harness/workflows/routing/test_routing_cases.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-171"></a>L-171: A task given files in new folders was refused their package markers

- **Status:** 🟢 Closed
- **Seen:** T7.05, run wf_cdc65427-b9e, task K84
- **What happened:** K84 was blocked by comment/comment.py and comment/exception/comment_resource_exceptions.py, which
  no task owned, both in new folders of src/hscaffold/model/extension/adapter/pm/github/. ticket_tree.py adopt gave it
  those two files and K84 ran again, handing off seven files, but integrate applied nothing: comment/__init__.py and
  comment/exception/__init__.py were refused as new paths outside the folders of K84. The workflow adopted the two
  markers too and ran K84 a third time from scratch, a whole sonnet run wasted.
- **Cause:** TaskScope.judge adds a new path to a task only when the deepest folder above it that exists on the worker's
  base tree is a folder of the task. For a file in a new folder that deepest folder is the existing parent above the new
  chain, never a folder of the task, so the __init__.py that Python needs in each new folder was refused, while adopt
  had given only the files the worker named.
- **Fix:** TaskScope.judge gives a new __init__.py whose folder is absent from the worker's base tree to the task with a
  file in that folder, or, when no other task of the plan has one there, in a folder below it that the same new chain
  creates; a marker of a new folder another task has a file in is refused with that task as its owner, and every other
  new path is judged as before. Proof: test_the_package_markers_of_the_new_folders_of_a_task_s_files_are_added_to_it and
  test_the_package_marker_of_a_new_folder_another_task_has_a_file_in_stays_that_task_s of
  test_ticket_tree_fixer_files.py fail on origin/develop and pass with the fix; a new file that is no marker in such a
  folder, and markers of an existing folder or of a new folder outside the task's, are still refused;
  tests/harness/ticket_tree, tests/harness/workflows/blockers and tests/convention pass.
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_fixer_files.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-172"></a>L-172: Finish handed git a ticket path inside a worker worktree

- **Status:** 🟢 Closed
- **Seen:** T9.15, 2026-12-24
- **What happened:** ticket_tree.py finish --ticket T9.15 --mark-readmes exited 1: git add refused the ignored path
  .claude/worktrees/wf_6c3cddeb-d77-54/mkdocs.yml, which the ticket's state.json listed beside mkdocs.yml.
- **Cause:** The path was recorded as a worker saw it, before adopt read paths through RepositoryPath (L-170), and track
  still stored a relative worker worktree path as given; finish passed every recorded path to git as it was.
- **Fix:** TicketTracker._normalised reads a path through RepositoryPath before storing it, so track and adopt record
  mkdocs.yml, never .claude/worktrees/<name>/mkdocs.yml; TicketStates.ticket_paths reads every recorded path the same
  way and lists it once, so finish and every other reader of a state written before the fix get repository paths, a path
  still under .claude/worktrees/ left out with a WARNING.
- **Test:** `tests/harness/ticket_tree/track/test_ticket_tree_worktree_paths.py`,
  `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-173"></a>L-173: The plan outline was cut into parts by task count, so its parts grew with the plan

- **Status:** 🟢 Closed
- **Seen:** T7.05, /ticket-run, 2026-12-24
- **What happened:** ticket-run read the plan outline in three parts (plan.py outline --part I/3, outline_parts of
  .claude/harness.json). T7.05's 117 tasks gave parts of 22.5 KB, 25.9 KB and 29.0 KB: the haiku runners of parts 2 and
  3 answered '[the JSON outline ... as shown in the Bash result]' in place of copying them, and the run stopped on 'The
  plan outline or the integrated tasks could not be read'. Eight parts by count still left one of 14.3 KB, as tasks
  differ in size.
- **Cause:** plan.py outline cut its parts by task count, a fixed number of them set in the settings, so the size of a
  part grew with the number and the size of the tasks, past what a haiku runner relays word for word.
- **Fix:** plan.py outline cuts its parts by size: greedy in plan order, a new part once the next task would take it
  past PlanCommand.PART_SIZE_CHARS_MAX (8,000 characters), a task larger than that alone in its part; --parts prints
  only their number, a part past it prints [] and fewer parts than the outline has exit 1. The run gate of ticket-run.js
  reads that number (step parts) and the run reads that many parts, each in its own runner call; outline_parts is gone
  from .claude/harness.json and the workflow. T7.05's real plan now gives ten parts of at most 7,994 characters. Proof:
  the 18 tests of test_plan_outline_parts.py, test_outline_parts.py, test_workflow_settings.py, test_agent_tiers.py and
  test_run_gate_and_integration.py that fail on origin/develop pass with the fix; tests/harness and tests/convention
  pass.
- **Test:** `tests/harness/plan/test_plan_outline_parts.py`
- **Rule:** [TKT-7](../../.claude/rules/tickets.md#tkt-7)

### <a id="l-174"></a>L-174: A document fixer ran the full checks.py after its one fixed command

- **Status:** 🟢 Closed
- **Seen:** T7.05, run wf_a9023da3-2cb, Verify: the DOC-PLAN.md scribe (fix) of a ticket refs failure
- **What happened:** The scribe ran ticket_refs.py sync --ticket T7.05, which fixed the 📚 Specifications section in
  seconds, then on its own the whole checks.py --ticket T7.05, which tests the whole ticket: it spent 10 minutes 12 s on
  it, until its Bash timeout moved it to the background, and killed it itself. The verifier was to run the same checks
  again after the round.
- **Cause:** The prompt of a direct document fixer (runFixers in ticket-run.js) gave only the failures as JSON and named
  no command for a ticket refs failure, and told no fixer not to verify with the full checks; nothing stopped a document
  agent from running checks.py. scribe.md named only checks.py --render-plan, which does run no check.
- **Fix:** guard_git.py now asks ChecksGuard (bootstrap_harness/hooks/checks_guard/) to refuse to a scribe, doc-writer,
  explainer or ticket-writer any run of checks.py without --render-plan or --page, and the prompt of a ticket document's
  fixer (runFixers in ticket-run.js) names the fixed command of a ticket refs failure (ticket_refs.py sync --ticket
  <ID>, then its check) and tells it to run only that and the document's check, since the verifier runs every check
  again; scribe.md and doc-writer.md say the same.
- **Test:** `tests/harness/checks/guard/test_checks_guard.py`
- **Rule:** [TKT-7](../../.claude/rules/tickets.md#tkt-7)

### <a id="l-175"></a>L-175: Fixers blocked by each other's files were retried one by one

- **Status:** 🟢 Closed
- **Seen:** T7.05, 2026-12-24
- **What happened:** In the Verify phase of run wf_a9023da3-2cb, K102 asked in its blocked_by that the raise of
  inference.py must pass (cause, action, changed), while the approved interface of K08, K11 and K02 pinned
  SEInferenceFolderChangedError(changed, cause, action). K02 and K08 followed the request, K11 kept the plan's order,
  and the fixers of K08 (inference_errors.py) and K11 (inference.py) were each blocked by the other's file. The progress
  report showed them as deadlocked, but the workflow gave each its own pass, and the cycle stayed until the run stopped.
- **Cause:** fixRound sent each blocked fixer's files to their owners and retried each fixer on its own; a blocked
  hand-off is never integrated, so neither half of the shared interface ever reached the other. groupFixes merged fix
  groups that share a file, never fixers whose blocked_by files the others own, and nothing told a fixer that a request
  contradicting the plan's pinned interface is a plan change.
- **Fix:** ticket-run.js reads a deadlock as deadlocked() of agent_state.py does (blockGraph, reaches, deadlocked,
  cyclesOf, held to the same cases in tests/harness/progress/live/deadlock-cases.json). In a fix round, fixers blocked
  by each other's files are merged into one fixer (mergeDeadlocks, deadlockFixer): it owns the union of their files,
  under a FIX- ID ticket_tree.py reads as their plan tasks, gets their items and every blocked_by entry of the cycle,
  and is their retry; their other blocking files still go to their owners first. Owners blocked by each other, or by a
  fixer waiting for its retry, are merged once too; each merged fixer runs and is integrated before the other retries
  and is never routed again. Every fixer sent another task's request is told that the interface of its approved brief
  wins and that changing it is a plan change the person approves (TKT-3).
- **Test:** `tests/harness/workflows/deadlock/test_deadlocked_fixers.py`,
  `tests/harness/progress/live/test_agent_state.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-176"></a>L-176: A verdict page held a command line far bigger than the page

- **Status:** 🟢 Closed
- **Seen:** T7.05, Verify rounds 1 to 3 (2026-12-24)
- **What happened:** The page that held ruff check carried its whole command, every one of 1054 files, 68.5 KB for a
  page of 20000 characters: the runner saw only a preview, could not read its exit code, and each verdict page 1 failed,
  so the workflow fell back to the verifier's report three rounds in a row.
- **Cause:** VerdictFile.page never cuts a check, and a check's command line was counted in it whole.
- **Fix:** A page shows a command of at most COMMAND_CHARS_MAX (1000) characters, saying how many more the verdict file
  holds; failures are never cut and the file keeps the whole command.
- **Test:** `tests/harness/checks/verdicts/test_verdict_file.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-177"></a>L-177: A garbled plan outline part stopped the run

- **Status:** 🟢 Closed
- **Seen:** T7.05 push runs wf_71e94218-624 and wf_a411a37f-27e
- **What happened:** The run stopped at its gate on 'The plan outline or the integrated tasks could not be read' twice,
  while plan.py outline --part printed a clean JSON list each time: the haiku runner of part 11/11 dropped the leading [
  of its one-task list, then the runner of part 6/11 added a quote after the closing ].
- **Cause:** runSteps refused a runner's answer only when it came too early, was cut short or left out marks; an answer
  whose output no longer read as JSON counted, so one garbled part out of eleven stopped the whole run.
- **Fix:** A step can declare json: 'list'; runSteps refuses an answer whose such step exited 0 with output that does
  not read as a JSON list, and asks the runner again, at most RUNNER_ATTEMPTS times. The outline parts declare it, in
  ticket-run.js and ticket-plan.js alike.
- **Test:** `tests/harness/workflows/gate_output/test_garbled_outline_parts.py`
- **Rule:** [TKT-7](../../.claude/rules/tickets.md#tkt-7)

### <a id="l-178"></a>L-178: adopt gave a worker the approved plan

- **Status:** 🟢 Closed
- **Seen:** T7.07, run wf_cd6f1e7d-8ef (2026-12-24)
- **What happened:** K05, a test-writer fixing a test, named docs/tickets/T7.07/PLAN.md as its blocking file. No task
  owned it, so the blocker claims step exited 1 and adopt gave PLAN.md to K05, whose retry edited the json block of the
  approved plan: it changed an interface and added files to another task, a change only the person approves.
- **Cause:** TaskScope.adopt refused only a file another task or open ticket held, a guard test or a path outside the
  repository, and judge never judged the ticket's own folder, so a ticket's documents could be given to a task and
  changed by its hand-off.
- **Fix:** TaskScope refuses a document of the ticket (TICKET.md, PLAN.md, PROGRESS.md, REVIEW.md, EXPLAIN.md,
  IMPLEMENTATION.md) that the task does not list itself, in adopt and in judge, with its reason; adopt prints it with
  document true, and ticket-run.js stops the run naming the file and the problem the worker reported, for the change the
  person approves.
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py`
- **Rule:** [TKT-11](../../.claude/rules/tickets.md#tkt-11)

### <a id="l-179"></a>L-179: refresh replaced the person's uncommitted generated file without a word

- **Status:** 🟢 Closed
- **Seen:** T5.26, 2026-12-25: refreshing feature/tickets onto develop dcd0646ca
- **What happened:** The person had drawn a README graph (.graphify/graph.svg) again by hand, uncommitted.
  ticket_tree.py refresh moved the shared branch to origin/develop, which had changed that graph too, and wrote
  develop's copy over the person's: their change was lost and nothing said so.
- **Cause:** SharedBranch.move_to takes the target's version of every lock, derived or generated file, so that no ticket
  ever conflicts on one. It never asked whether the uncommitted change was a running ticket's, which such a file never
  is, or the person's.
- **Fix:** SharedBranch.move_to asks TicketStates.unowned which uncommitted files no running ticket owns: those are the
  person's. A lock, derived or generated file of theirs that the target changed too keeps its working copy
  (person_kept_over_develop), any other is merged as before, a conflicting one is refused and named as theirs, and every
  one kept is listed (person_kept, and on stderr by ticket_tree.py).
- **Test:** `tests/harness/ticket_tree/person/test_ticket_tree_person_files.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-180"></a>L-180: A review fix could break a README and the run only learnt it 21 minutes later

- **Status:** 🟢 Closed
- **Seen:** T5.26 and earlier runs, 2026-12-25: a doc-writer or fixer task of the Review step
- **What happened:** A fixer run after a blocking review finding changed a README. The README check only ran again in
  the next full verification, 21 minutes later, and a false statement it wrote was never caught, since round 2 only
  confirms the fixes.
- **Cause:** ticket-run.js's Review step integrated a fix that changed a README without running readmes.py check on its
  folder, and the reviewer was not told to re-read the README lines a fix changed.
- **Fix:** ticket-run.js's Review step runs checkFixedReadmes after each fix round: it lists the README.md files the
  fixes changed since the tree the reviewer saw, runs readmes.py check on their README folders before the verifier, and
  sends a failure back to each README's owner once. reviewer.md tells a confirm round to re-read every README line a fix
  changed.
- **Test:** `tests/harness/workflows/readme/test_review_fix_readmes.py`
- **Rule:** [TKT-12](../../.claude/rules/tickets.md#tkt-12)

### <a id="l-181"></a>L-181: The group-run test failed once in a dozen runs, on two races

- **Status:** 🟢 Closed
- **Seen:** T5.26, verification round 1 (2026-12-25)
- **What happened:** tests/module/ticket/group/run/test_run.py failed once in about a dozen runs during T5.26's
  verification, and passed 6/6 when run again, so a flaky test held the ticket's checks.
- **Cause:** Two races. The stand-in worker of the tests counts each key's runs in one count-<key>.txt that all the
  tickets of a group share, read then rewritten from several processes: a reviewer that read the file while another
  rewrote it found it empty and crashed. And WorktreeFolder.create ran git worktree add once, while another run's git
  worktree prune on the same repository can remove the folder the add has just made, about once in 1,200 to 2,500 runs;
  GitProcess quoted the first line of Git's error output, its progress line, so the fatal line that said why was hidden.
- **Fix:** The stand-in worker updates its count of a key under a lock file opened with O_EXCL, writing a temporary file
  then os.replace, so concurrent reviewers each count once. WorktreeFolder runs git worktree add and git worktree list
  through _call_again, which tries again up to GIT_ATTEMPTS (4) times, after GIT_BACKOFF_MS (200 ms) times the attempt,
  when Git's failure is one of GIT_TRANSIENT_ERRORS, clearing what a failed add left without pruning, logging each retry
  at WARNING and raising SEGitError after the last one; GitProcess._first_line quotes Git's fatal: or error: line rather
  than its progress line. 4,000 concurrent create and remove cycles in eight processes then failed none, against 2
  failures in 1,500 before.
- **Test:** `tests/engine/orchestrator/worktree/test_worktree.py`, `tests/core/git/process/test_process.py`,
  `tests/module/ticket/run/test_stand_in_worker.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-182"></a>L-182: A re-planned task with no recorded definition counted as integrated

- **Status:** 🟢 Closed
- **Seen:** T5.26, 2026-12-25
- **What happened:** The re-planned plan of T5.26 reused the IDs K01 to K03, integrated under the plan before OpenCode
  with no recorded definition: ticket_tree.py status counted them as integrated and current, and the re-run skipped them
  although their files and briefs had changed. The coordinator stopped the run and moved their hand-offs aside by hand.
- **Cause:** TaskDefinitions.changed compared only the tasks whose definition was recorded, and TKT-11 said a task
  integrated with no recorded definition counts as integrated.
- **Fix:** TaskDefinitions.changed takes the integrated tasks: one the plan holds with no recorded definition is listed
  under changed by ticket_tree.py status, and ticket-run.js names it and runs it again (TKT-11). The new tests of
  test_ticket_tree_changed_task.py, test_changed_tasks.py and test_stale_plan_paths.py fail without the fix.
- **Test:** `tests/harness/ticket_tree/changed_task/test_ticket_tree_changed_task.py`
- **Rule:** [TKT-11](../../.claude/rules/tickets.md#tkt-11)

### <a id="l-183"></a>L-183: A wording fix of an approved plan ran integrated tasks again and reset the push approval

- **Status:** 🟢 Closed
- **Seen:** T6.13, 2026-12-24
- **What happened:** The person approved the push of T6.13 and a wording fix of its plan. The re-run listed four
  integrated tasks as changed, ran them again with no file changed, and stopped for the code review again, so the
  person's push approval had to be written a second time.
- **Cause:** TaskDefinitions fingerprinted the whole brief: any rewording counted as a change of the task's work, and a
  push approval counts only when every task is integrated.
- **Fix:** Only material fields are fingerprinted: agent, files, interface, depends_on, done_when and the code the brief
  names between backticks. A title or a brief reworded around the same code lists no task as changed, so a push approved
  after every task is integrated stays approved (TKT-11, TKT-18). The reworded-brief tests fail without the fix.
- **Test:** `tests/harness/ticket_tree/changed_task/test_ticket_tree_changed_task.py`
- **Rule:** [TKT-11](../../.claude/rules/tickets.md#tkt-11)

### <a id="l-184"></a>L-184: A test-writer invented a public interface the approved plan did not state

- **Status:** 🟢 Closed
- **Seen:** T9.13, 2026-12-24
- **What happened:** A test-writer's tests imported a dataclass interface that the approved plan of T9.13 did not state.
  The implementers had to follow it, and the run was stopped for a plan change with five Pydantic models.
- **Cause:** The test-writer's instructions asked it to import only what its brief pins, but nothing checked it: the
  stop hook took any import of code not written yet as expected.
- **Fix:** The stop hook's builtin interface check (PinnedImports) sends a ticket's worker back when its tests import a
  name of src/ that neither its tree nor the interface or brief of a task of PLAN.md holds; test-writer.md says the
  tests use only the pinned interface, and reviewer.md makes an invented name, signature or method a blocking finding.
  Method calls are left to the reviewer: telling them from a helper's without running the code would refuse sound tests.
  The new tests fail without the fix.
- **Test:** `tests/harness/check_touched/others/test_check_touched_pinned_imports.py`
- **Rule:** [TKT-4](../../.claude/rules/tickets.md#tkt-4)

### <a id="l-185"></a>L-185: A blocker claim ran the whole test suite and was asked again

- **Status:** 🟢 Closed
- **Seen:** T5.26, run wf_a18738bf-e0f (2026-12-25)
- **What happened:** A worker blamed tests/module/ticket/run/stand_in_worker.py with a problem that named tests/.
  claimRunsOf kept the bare folder, so the blocker claims step ran uv run pytest "tests" -q -n 2, the whole suite. Its
  54.6 KB of output was too large for the runner, which answered exit_code -1 without the closing marks; runSteps asked
  the same command again, many minutes each, and the run was stopped by hand.
- **Cause:** claimRunsOf kept any path under tests/ that names no file, a bare tests/ and a whole top-level suite
  included, and the blocker claims step had the three attempts of every runner step although its answer only spares a
  stop.
- **Fix:** claimRunsOf keeps only a test file (its ::node dropped), a folder below a top-level suite
  (tests/<suite>/<folder>) or the convention suite, never tests/ or another whole suite. runSteps takes opts.attempts,
  and the blocker claims step is asked once: a runner that gives no exit code leaves the claim not disproved, the file
  goes to adopt as before, and the same command is never run again in the run.
- **Test:** `tests/harness/workflows/claims/test_claim_targets.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-186"></a>L-186: adopt gave a worker a file develop had already fixed

- **Status:** 🟢 Closed
- **Seen:** T6.13, run wf_e7c07ebd-64e (2026-12-24)
- **What happened:** K06 named src/hscaffold/module/board/activity/approval/approval.py as its blocking file. The file
  had been merged on develop by #526, but the shared branch feature/tickets still had the old one, and adopt gave it to
  K06, whose work then rewrote another ticket's merged file. The run stopped at Verify and the person had to restore the
  plan and refresh the shared branch by hand.
- **Cause:** TaskScope.adopt never compared the file with origin/develop: a file the shared branch only lacks develop's
  change to looked like a file no task owns.
- **Fix:** TaskScope.changed_on_develop lists the paths origin/develop changed after the merge base of HEAD and
  origin/develop; adopt refuses them with behind true (never absent with --present-only), and ticket-run.js stops the
  run asking for python3 .claude/scripts/tickets/ticket_tree.py refresh --ticket <ID>, with no plan change, instead of
  giving the file.
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-187"></a>L-187: adopt gave a test-writer a source file

- **Status:** 🟢 Closed
- **Seen:** T5.26, run wf_a18738bf-e0f (2026-12-25)
- **What happened:** The test-writer K02 named src/hscaffold/engine/orchestrator/run/agent/agent.py as its blocking
  file, and adopt gave it to K02. A test-writer writes tests only: the plan then failed check_plan.py and the person
  moved agent.py to the implementer K09 by a plan change.
- **Cause:** TaskScope.adopt gave a file no task owns to the first task of the hand-off, whatever its agent and whatever
  the file.
- **Fix:** TaskScope.adopt never gives a file that is no test (WeakeningFinder.is_test_file) to a test-writer: a fix
  task of a test-writer and a coding task gives it to the coding task, else it is refused with tests_only true and a
  reason naming the coding tasks whose folder holds it, and ticket-run.js stops the run for that plan change, naming the
  file and the reason.
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py`
- **Rule:** [TKT-4](../../.claude/rules/tickets.md#tkt-4)

### <a id="l-188"></a>L-188: checks.py did not lint packaging/

- **Status:** 🟢 Closed
- **Seen:** the harness review after T9.13, which filled packaging/marketplaces/ (2026-12-25)
- **What happened:** A ticket that changed packaging/ passed checks.py, the done check of TKT-6, with no ruff check,
  ruff format --check, mypy nor engine pytest on its packaging files, while CI's engine job runs ruff check . and ruff
  format --check . on every file and mypy src tests, which follows tests/packaging/'s imports into packaging/, so CI
  could fail after the push.
- **Cause:** PythonChecks judged only the Python files under src/, tests/, .claude/ and .github/ (PROJECT_PREFIXES), and
  ran CI's engine job only for src/ and tests/: packaging/, which T0.10 and the P9 tickets filled, was never added.
- **Fix:** PythonChecks judges packaging/ as CI's engine job does (ENGINE_PREFIXES: src/, packaging/, tests/): ruff
  check and ruff format --check on its changed Python files, mypy src tests and the engine's pytest.
- **Test:** `tests/harness/checks/runs/test_checks_python.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-189"></a>L-189: readmes.py graph --all ran past its caller's limit

- **Status:** 🟢 Closed
- **Seen:** P6 graphs, feature/harness-graphs-P6 (2026-12-24)
- **What happened:** readmes.py graph --all, run when P6 ended under a 50-minute timeout, was killed before
  src/hscaffold's graph was drawn; drawn one by one, every other folder took 38 minutes, then src/hscaffold's 36,599
  nodes 77 more, and the graphs had to be drawn again by hand, folder lists apart.
- **Cause:** MilestoneGraphs drew the stale graphs one at a time in the folders' order, the largest last, and graphify's
  layout takes a time that grows with the square of the nodes, so the run took the sum of every drawing; no graphify run
  had a limit of its own, so its caller gave the command a fixed one.
- **Fix:** MilestoneGraphs draws the stale graphs on a pool of workers (half the processors, 4 at most), the largest
  first, so the run ends about when its largest graph is drawn, and keeps the lines in the folders' order; GraphDrawer
  stops each graphify run past a time that grows with its graph (update by its files, export svg by the square of its
  nodes), killing its process group, and the folder is named while the others are drawn; the issue-run and readme skills
  run it in the background with no timeout of the caller's own.
- **Test:** `tests/harness/docs/milestone/test_milestone_graph_time.py`
- **Rule:** [TKT-29](../../.claude/rules/tickets.md#tkt-29)

### <a id="l-190"></a>L-190: roadmap_gantt.py build wrote headings the icons check refuses

- **Status:** 🟢 Closed
- **Seen:** P6 and T5.26 (2026-12-25)
- **What happened:** python3 .claude/scripts/reports/roadmap_gantt.py build --write wrote '📆 Timeline' and '🤝 External
  acceptance' (and '⛓️ Parallel plan' for a new page), which icons.py check refuses, so the committed parallel-plan.md
  was left stale against the ticket graph rather than fail the check.
- **Cause:** PlanMarkdown and PlanPage wrote their headings' icons by hand instead of taking them from the one list of
  icons (IconList), so they drifted from it when the pages were restyled (T5.31).
- **Fix:** PlanMarkdown.heading takes each heading's icon from the icon list (IconList.for_heading), the page's title
  included, and the committed parallel-plan.md and parallel-plan.html are built again from the current ticket graph.
- **Test:** `tests/harness/roadmap_gantt/test_roadmap_gantt_plan.py`
- **Rule:** [TKT-17](../../.claude/rules/tickets.md#tkt-17)

### <a id="l-191"></a>L-191: A run stopped by hand still read as running

- **Status:** 🟢 Closed
- **Seen:** T9.13, run wf_d56107f8-580 (2026-12-24), and T5.26, runs wf_e4f018ff-3d6 and wf_a18738bf-e0f (2026-12-25)
- **What happened:** The coordinator stopped the runs with TaskStop and recorded each stop with progress.py stop
  --reason, yet the watch went on reading them as running: the Milestone's count line still said 🔄 running 1 beside the
  ticket's own ⏹️ stopped line, the run heading said only ended: stopped-by-hand without the reason the person gave, and
  the step the stop cut (Waves, Verify) showed ✅ done.
- **Cause:** MilestoneSection counted the open ticket by its ledger state, running, though its line used the live runs;
  RunReader kept only whether the journal held a hand stop, never its reason, and _phase_states marked every phase it
  had seen ✅ once the run had ended, whatever the agents of that phase had returned.
- **Fix:** RunReader keeps the reason of the hand stop (LiveRun.stop_reason) and marks a phase whose agents the stop cut
  ⏹️, not ✅; RunsSection writes the heading ended: stopped by hand: <reason>; MilestoneSection counts an open ticket
  with no live run ⏹️ stopped on the 📊 line, never 🔄 running (test_milestone_section.py).
- **Test:** `tests/harness/progress/report/sections/test_runs_section_states.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-192"></a>L-192: Workers wrote into the coordinator's scratchpad

- **Status:** 🟢 Closed
- **Seen:** T5.19, a test-writer of run wf_0fe74e6d-884 (2026-12-24), and other workers of that day
- **What happened:** A test-writer wrote scratchpad/probe/test_probe.py into the coordinator's session scratchpad,
  /tmp/claude-<uid>/s/<session>/scratchpad/, and the coordinator's own files there (its log of the live runs, its relay
  scripts) were wiped: the coordinator had to rebuild its log by hand.
- **Cause:** Claude Code gives a subagent the session's scratchpad as its temporary folder, the worker agents'
  instructions named no folder they may write in, and no PreToolUse guard judged where a worker writes:
  guard_ownership.py judges team workers only, and guard_git.py only git.
- **Fix:** ScratchGuard, run by guard_ownership.py on file writes and by guard_git.py on Bash, refuses a test-writer,
  implementer, frontend-implementer or doc-writer (agent_type) that writes, moves or removes anything in a Claude Code
  session's folder (/tmp/claude-<uid>/...) outside its own worktree; the main session keeps its scratchpad. The four
  worker agents are told to write only in their worktree, throwaway files in its .scratch/ folder, which .gitignore
  leaves out of the hand-off.
- **Test:** `tests/harness/scratch_guard/test_scratch_guard.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-193"></a>L-193: Git's messages were matched in English under any locale

- **Status:** 🟢 Closed
- **Seen:** Coordinator review of L-181's fix (2026-12-28)
- **What happened:** WorktreeFolder tries git worktree add and list again when Git's error output holds one of
  GIT_TRANSIENT_ERRORS, lower-case English texts, and GitProcess quotes Git's fatal: or error: line, but GitCommand
  started Git with the machine's locale, so on a machine whose locale translates Git's messages (LANG=fr_FR.UTF-8 with
  Git's translations) neither would recognise them.
- **Cause:** GitCommand._environment passed the process's locale variables through: only GIT_TERMINAL_PROMPT was fixed,
  so LANG, LC_ALL, LC_MESSAGES and LANGUAGE chose the language of Git's messages and of the system errors it quotes.
- **Fix:** GitCommand gives every Git call FIXED_ENVIRONMENT, GIT_TERMINAL_PROMPT=0, LC_ALL=C and LANGUAGE=C, over the
  process's variables and the given ones, so Git's messages and the system errors it quotes are untranslated whatever
  the locale. LC_ALL wins over every other locale variable and C exists on every system; Git reads file names as bytes,
  so a name with non-ASCII characters keeps its UTF-8 bytes.
- **Test:** `tests/core/git/command/test_command.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-194"></a>L-194: A run resumed after a hand stop still read as stopped

- **Status:** 🟢 Closed
- **Seen:** T5.31, run wf_878a85fc-760 (2026-12-23), stopped by hand with Paused by the person then resumed under the
  same run id
- **What happened:** The person stopped the run and recorded it with progress.py stop, then resumed it: the Workflow
  kept its run id and journal and appended the verifier's new started and result lines after the stopped-by-hand line,
  yet the report read the run ⏹️ ended: stopped by hand for good, its resumed verifier ⏹️ stopped by hand and listed
  twice, and a stop of the resumed run would have printed already recorded and written nothing.
- **Cause:** RunReader._read_journal took the first stopped-by-hand event as the run's end and never cleared it,
  whatever the journal held after it, and appended a key to the agents' order each time it started;
  RunJournal.stopped_by_hand answered True for any stop line, so record_stop refused every later stop.
- **Fix:** A hand stop counts only until the run resumes: a started or launched event after it (RunJournal.RESUME_TYPES)
  clears the stop in RunReader, so the run is live again and its agents 🔄, and a stop after the resume gives its own
  reason; an agent started again under the same key is one row; RunJournal.stopped_by_hand reads only the last stop not
  followed by a resume, so the next stop is recorded.
- **Test:** `tests/harness/progress/live/test_run_reader.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-195"></a>L-195: A blocker claim was checked without the change that made its test fail

- **Status:** 🟢 Closed
- **Seen:** T5.27, K16 of run wf_a895626e-276 (2026-12-28)
- **What happened:** K16 (doc-writer) added docs/technical/parity.md to the mkdocs navigation, as its brief asked, and
  was blocked by tests/layout/documentation/test_site.py, whose fixed TECHNICAL_PAGES list lacked the page. The blocker
  claim step found the test unchanged from the ticket's base and its test passing in the ticket's home, so the claim was
  taken for disproved: K16 was retried with the same brief, blocked again, and the run stopped with "K16 not done after
  one retry".
- **Cause:** disprovedClaims ran the named test only in the ticket's home, which holds no pending hand-off: a test that
  passes without the blocked task's change and fails with it, the very case of a test that must follow the change, could
  never confirm a claim.
- **Fix:** Once the named check passes in the home, disprovedClaims runs it again in the blocked task's own worktree,
  which holds its change (test -d <worktree>, then uv run --directory <worktree> pytest <test> -q -n 2, in the same
  runner step, asked once). A check that fails there confirms the claim with a 🔎 event and the file goes to adopt, which
  gives it to the task or refuses it and stops the run for the plan change naming it, never a retry with the same brief;
  one that passes there too, or a task whose worktree is gone or unnamed, disproves it as before.
- **Test:** `tests/harness/workflows/claims/test_checked_with_the_change.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-196"></a>L-196: A root file in a ticket's area widened the lock to whole folders

- **Status:** 🟢 Closed
- **Seen:** T9.10 and T9.11, planned while T9.08 ran (2026-12-28)
- **What happened:** The start rule read T9.10's area (mkdocs.yml, docs/index.md, .github/workflows/docs-site.yml,
  .github/workflows/release.yml) as the folders .github and docs, so T9.10 waited for T9.08 (docs/manual/) though they
  share no file; T9.11's area (README.md, assets/) gave assets only, so README.md was not locked at all, and T9.12's
  (CHANGELOG.md, docs/releases/) widened the same way.
- **Cause:** AreaResolver.precise_areas kept a list of paths as written only when every path was a folder of the layout;
  a file at the repository root is none, areas() gave it every area, so the whole list fell back to the layout folders
  and the root file was dropped.
- **Fix:** A file at the repository root named in an area (a name without / that has an extension, or a file on disk)
  counts as a precise path and locks that file only; a word, prose or a root folder outside the layout still falls back
  to areas(), and a folder still overlaps the paths below it. TKT-16 says so.
- **Test:** `tests/harness/tickets/start_rule/test_start_rule_precise_areas.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-197"></a>L-197: The watch stopped a healthy run inside a long tool call

- **Status:** 🟢 Closed
- **Seen:** T9.12, run of ticket-run (2026-12-28)
- **What happened:** progress.py watch --every 120 --run <run id> stopped with exit 1 and '⚠️ No progress for 20 min:
  the workflow may be stalled or waiting for an approval.' while T9.12's run was healthy: its verifier was inside one
  Bash call, the full pytest suite of 23 minutes, and the report printed just before showed '🔄 verifier round 1 ... ⏳
  Bash call running for 21m18s, timeout 60m00s'. The person got no more 2-minute reports.
- **Cause:** ProgressCommand._follow counted a journal.jsonl unchanged for STALL_S (20 minutes) as a stall whatever the
  agents did, though one long tool call writes nothing to the journal until it ends, and the report it had just rendered
  already knew the agent was working within its call's timeout.
- **Fix:** A quiet journal is a stall only when no agent of the run is working: ProgressReport.render returns, in
  ProgressSnapshot.working, the agents of the followed run in the 🔄 working state (AgentState: a pending call within its
  timeout, or a row in the last 20 minutes), and while one works the watch goes on every --every seconds and prints one
  '⏳ No change to the journal for <n> min, but the run is still working (<agents>): the watch goes on.' line after the
  report. With no agent working, a journal quiet for 20 minutes still stops the watch with its ⚠️ line and exit 1. The
  command takes its clock and its sleep as constructor arguments, so a test drives the 20 minutes. TKT-9 says so.
- **Test:** `tests/harness/progress/watch/test_progress_watch.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-198"></a>L-198: The README check wanted a drawn graph shown that no ticket may show

- **Status:** 🟢 Closed
- **Seen:** T9.36, run wf_935300b2-af5, 2026-12-29
- **What happened:** K16 could not pass readmes.py check on packaging/marketplaces: a graph drawn when an earlier phase
  ended is tracked, the README says '> No code graph: drawn when its phase ends', and the check wanted the image, while
  TKT-29 forbids a ticket to touch the Code graph paragraph. The run stopped in Wave 5.
- **Cause:** ReadmeShape.problems wanted the image whenever a graph with nodes is drawn, and took the no-graph line only
  when none is.
- **Fix:** A README that says '> No code graph:' passes even when a graph is drawn; readmes.py graph --all writes the
  paragraph again when the phase ends.
- **Test:** `tests/harness/docs/test_readmes.py`
- **Rule:** [TKT-29](../../.claude/rules/tickets.md#tkt-29)

### <a id="l-199"></a>L-199: The README check judged the root README by the folder shape

- **Status:** 🟢 Closed
- **Seen:** T9.35, 2026-12-29
- **What happened:** A plan's done condition ran readmes.py check --folder . for the root README. The check asked for
  the folder sections (Business logic, Code graph, Structure), which the root README's own layout test forbids, so the
  doc writer could satisfy neither and the run stopped in wave 7.
- **Cause:** ReadmeChecker.check judged every folder it was given by the folder shape, the root included, although
  readme_folders leaves the root out and tests/layout/documentation/readme/ checks its root shape.
- **Fix:** check leaves the root (. or an empty name) to its own layout test, so check --folder . prints nothing.
- **Test:** `tests/harness/docs/test_readmes.py`
- **Rule:** [TKT-29](../../.claude/rules/tickets.md#tkt-29)

### <a id="l-200"></a>L-200: A Markdown page's Python blocks passed the checks and failed CI's ruff format

- **Status:** 🟢 Closed
- **Seen:** T9.31, #630
- **What happened:** T9.31's checks passed, and its pull request failed CI's ruff format --check . on a signature past
  120 characters in a Python block of docs/technical/interfaces/git-host.md.
- **Cause:** checks.py ran ruff format --check on the changed .py files only, and integrate formatted only those, while
  ruff 0.17 formats the Python blocks of Markdown pages and CI checks every file.
- **Fix:** checks.py runs ruff format --check --force-exclude on the changed .md pages too, and the formatter formats
  them at integrate and in the pre-commit step; the finish's clean tree is still made for Python files only.
- **Test:** `tests/harness/checks/runs/test_checks_python.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-201"></a>L-201: The suite outgrew a third of the checks' time cap, which could not rise

- **Status:** 🟢 Closed
- **Seen:** T9.35
- **What happened:** tests/harness/checks/load/test_timeout_room.py failed for every ticket whose checks run the harness
  tests: the engine suite took up to 1256 s (T9.67, T9.35 1249 s, T9.18 1189 s), and three times that is past the 3600 s
  cap of CheckCommands.
- **Cause:** The cap of one command was also the only bound on a whole run of checks.py, so it was held to half of the
  verifier's one Bash call of 7200 s, and the 3x load margin over the longest recorded suite run could no longer fit
  under it.
- **Fix:** A run of checks.py has one deadline, DEADLINE_S of 6600 s from the start of the run, its wait for a
  heavy-work slot included: each command is capped at TIMEOUT_S, now 4800 s, or at the time left before the deadline,
  whichever is shorter; a command past it is not started and reports 124; the slot wait ends at the deadline with a
  verdict flagged environment; and the cleanup commands run past it, capped at CLEANUP_TIMEOUT_S.
- **Test:** `tests/harness/checks/load/test_run_deadline.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-202"></a>L-202: An area that is a mergeable file locked tickets the file lock let run

- **Status:** 🟢 Closed
- **Seen:** T9.16, T9.17, T9.39, T9.40 and T9.51 (2026-12-29)
- **What happened:** T9.16, T9.17, T9.39 and T9.51 each list src/hscaffold/conf/app.yaml as an area, so they waited on
  each other and on T9.35 with 'area lock on src/hscaffold/conf/app.yaml'; T9.40 waited on T9.35 the same way for
  pyproject.toml, though both files are mergeable and each ticket would have had its own worktree.
- **Cause:** Only the file lock (StartRule.locking_files) skipped mergeable files (MergeableFiles); the area lock
  compared the areas of the ticket graph as written, a mergeable file named as an area included.
- **Fix:** StartRule.locking_areas, used by problems and overlap, so by check, next, resolve and watch, leaves a
  mergeable file out of the area lock; a folder area and * still lock, and the file lock judges the files as before.
  TKT-16 says so.
- **Test:** `tests/harness/tickets/start_rule/test_start_rule_shared_areas.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-203"></a>L-203: Tickets that each change their own rows of the parity table ran one after another

- **Status:** 🟢 Closed
- **Seen:** T9.53, T9.54, T9.55, T9.57, T9.59, T9.60 and T9.63, approved together.
- **What happened:** Each ticket turns its own rows of docs/technical/parity.md to carried and removes its own items of
  the list of what the engine lacks. The file lock ran the seven of them as a chain.
- **Cause:** parity.md was not a mergeable file, and the two merge kinds there were leave a conflict on any changed
  line.
- **Fix:** MergeableFiles merges the pages of ROWS row by row, keyed by the first two cells of a table row and by the
  code name of a list item.
- **Test:** `tests/harness/layout/test_mergeable_files.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-204"></a>L-204: Killed pytest runs filled /tmp with their folders

- **Status:** 🟢 Closed
- **Seen:** A ticket worker's whole-suite pytest in its worktree (2026-12-30)
- **What happened:** /tmp, a tmpfs of 1,048,576 inodes, ran out of them, 108 left: 798,000 were in
  /tmp/pytest-of-<user>, 648,000 of them in pytest-7381, the folder of one whole-suite run a worker had started in its
  worktree and a timeout had killed, its two xdist workers' 35,245 log-state folders included.
- **Cause:** pytest never removes the numbered folder of a run whose .lock is still there, for three days, and a killed
  run leaves its lock. checks.py and check_touched.py give pytest a --basetemp only inside a clean tree: the pytest a
  worker types itself, and the hook's in a worker's worktree, write to /tmp/pytest-of-<user>, and nothing swept them.
- **Fix:** StalePytestRuns removes every pytest-<n> and garbage-* folder of /tmp/pytest-of-<user> whose .lock names a
  process that is gone and that was left unwritten for 2 minutes, or that has no process id and was left unwritten for
  15 minutes, and never a folder whose lock names a running process. It runs with the sweep of stale trees at the start
  of each checks.py run and at each SubagentStop (check_touched.py), and never fails a run. The tests point
  PYTEST_DEBUG_TEMPROOT at each test's own folder. TKT-27 says so.
- **Test:** `tests/harness/checks/gaps/test_pytest_temp_sweep.py`
- **Rule:** [TKT-27](../../.claude/rules/tickets.md#tkt-27)

### <a id="l-205"></a>L-205: The Python test job's 30-minute limit cut a passing run

- **Status:** 🟢 Closed
- **Seen:** #650, run 52670956581, 2026-12-30
- **What happened:** The ubuntu-latest Python 3.11 checks job of ci.yml was cancelled at its 30-minute limit about 3
  seconds after pytest ended with every test passed (50669 passed, 55 skipped, 57 xfailed in 28 min 16 s), so the pull
  request showed a failed check. The job took 19 minutes on 2026-12-28 and 20 to 27 minutes on the runs since.
- **Cause:** The suite grows with every P9 ticket, and the limit of L-169 (30 minutes) left no room above the slowest
  passing runs.
- **Fix:** ci.yml gives the checks job 45 minutes, still with pytest -n 2, and
  test_the_test_job_leaves_room_above_its_slowest_runs of tests/ci/workflows/test_ci_workflow.py keeps it at 45 at
  least.
- **Test:** `tests/ci/workflows/test_ci_workflow.py`
- **Rule:** [TKT-15](../../.claude/rules/tickets.md#tkt-15)

### <a id="l-206"></a>L-206: A worker's own pytest runs used up /tmp's inodes

- **Status:** 🟢 Closed
- **Seen:** T9.39, its fixer K16, and every command of the main session (2026-12-30, 05:08 to 05:13)
- **What happened:** /tmp, a tmpfs of 1,048,576 inodes, went from 8,165 free inodes to 0 in five minutes. Claude Code
  keeps its own temporary files in /tmp, so no command of the main session could start, and the fixer K16 of T9.39
  failed because the volume holding /tmp ran out. /tmp/pytest-of-<user>/pytest-7956, the base temporary folder of one
  live pytest run started at 04:59 (xdist folders popen-gw0, gw1, gw3), held 407,750 files, with several other pytest
  runs at work beside it. pytest's own retention, which keeps its three newest pytest-<n> folders, removed it at about
  05:13, and /tmp went back to about 797,000 free inodes.
- **Cause:** A worker's own pytest in its worktree (uv run pytest tests/module/lifecycle tests/module/adoption -n 2 -q,
  in .claude/worktrees/wf_<run>-<n>) writes its base temporary folder to /tmp/pytest-of-<user>. Only checks.py
  (python_packages.py, its --basetemp beside the clean tree) and the hooks ({basetemp} of layer-checks.json) keep
  pytest's files out of /tmp, and the sweep of L-204 removes only the folders of killed runs, never a live run that
  grows. The engine points TEMP, TMP and TMPDIR of every command of a run at a folder beside its worktree
  (ScratchFolder); the bootstrap harness had no such thing, and the progress report showed /tmp's free space but not its
  free inodes.
- **Fix:** The PreToolUse hook on Bash, guard_git.py, starts every command run in a worker worktree
  (<main>/.claude/worktrees/<name>, or a folder inside it) with export TMPDIR=<folder> TMP=<folder> TEMP=<folder>
  through hookSpecificOutput.updatedInput, with no permission decision (TempRedirect); the folder is worker-<name>-tmp
  in the checks folder beside the main checkout (CleanTrees.worker_temp), so pytest's pytest-of-<user> and every other
  tool's scratch files leave /tmp. The main session's commands are left as they are and a refusal wins. The folder goes
  with its worktree: ticket_tree.py integrate removes both, and the sweep of stale trees at each checks.py run and each
  stop of a worker removes the folder of every gone worktree (WorkerTemps,
  tests/harness/worker_temp/test_worker_temps.py). The 🖥️ Machine section of the progress report shows /tmp's free
  inodes and free space, with a ⚠️ once fewer than 20% are free (MachineSection.INODES_FREE_MIN_PERCENT,
  tests/harness/progress/report/sections/test_machine_section.py, TKT-9).
- **Test:** `tests/harness/worker_temp/test_temp_redirect.py`
- **Rule:** [TKT-27](../../.claude/rules/tickets.md#tkt-27)

### <a id="l-207"></a>L-207: The suite outgrew a third of the checks' 4800 s time cap

- **Status:** 🟢 Closed
- **Seen:** T9.39's push run (wf_1d86e1a7-e29) stopped at Verify on test_timeout_room.py
- **What happened:** With six tickets running, T9.39's full suite took 1610.94 s, past a third of
  CheckCommands.TIMEOUT_S (4800 s), so the guard of the cap failed on its evidence and stopped the run, though no test
  hung.
- **Cause:** The cap keeps a load margin of three times the longest recorded suite run, and the suite and the number of
  tickets running at once both grew since L-201.
- **Fix:** TIMEOUT_S rises to 5400 s, still under the 6600 s deadline of a run. The guard keeps runs seen in a verify
  whose evidence has not merged yet in SEEN_RUNS_S, so it fails on develop at the old cap.
- **Test:** `tests/harness/checks/load/test_timeout_room.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-208"></a>L-208: The suite outgrew a third of the checks' 5400 s time cap

- **Status:** 🟢 Closed
- **Seen:** T9.40's run (wf_1bc8c1cf-76d) stopped at Verify on test_timeout_room.py
- **What happened:** With four tickets running, T9.40's full suite took 1822.93 s, past a third of
  CheckCommands.TIMEOUT_S (5400 s), so the guard of the cap failed on its evidence and stopped the run, though no test
  hung.
- **Cause:** The cap keeps a load margin of three times the longest recorded suite run, and the suite grew again since
  L-207.
- **Fix:** TIMEOUT_S rises to 6000 s, still under the 6600 s deadline of a run. The guard keeps the run in SEEN_RUNS_S
  until T9.40's evidence merges.
- **Test:** `tests/harness/checks/load/test_timeout_room.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-209"></a>L-209: A verifier past an hour in its one call of checks.py was written stopped

- **Status:** 🟢 Closed
- **Seen:** 2026-12-31, T9.20: at 04:28 the watch wrote T9.20 '⏹️ stopped: open, but no run of it is live' while its
  verifier round 1 was 62 minutes into its one Bash call of checks.py and pytest still ran
- **What happened:** The milestone, the Live runs section and the start rule count a run live while an agent is inside a
  tool call within its deadline, and AgentState.call_deadline capped every deadline at one hour. The verifier runs
  checks.py in one Bash call with a 2-hour timeout, the Bash tool's longest (BASH_MAX_TIMEOUT_MS), so any round past 60
  minutes made its run look killed: the report wrote it stopped, and the start rule could have let a second run start on
  its ticket.
- **Cause:** CALL_TIMEOUT_MAX_S was fixed at one hour by T3.16, before the checks' time caps grew past it (L-201, L-208)
  and the verifier's call moved to 2 hours.
- **Fix:** CALL_TIMEOUT_MAX_S is the Bash tool's longest timeout, two hours, and a test ties it to BASH_MAX_TIMEOUT_MS
  of .claude/settings.json.
- **Test:** `tests/harness/progress/live/test_agent_state.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-210"></a>L-210: The push run ran the whole suite again because develop had moved

- **Status:** 🟢 Closed
- **Seen:** P3 to P9 harness-efficiency reports: Verify after the push approval in every phase, 3 of 40 recent tickets
  reused a verdict
- **What happened:** The run after the person's push approval ran the whole suite again, about 30 minutes, on code that
  had already passed.
- **Cause:** The reuse key held the commit of origin/develop and a digest of the other open tickets' files, which nearly
  always moved between the last verify and the push run.
- **Fix:** checks.py --push, given by ticket-run.js to the push run's verifier, reuses the last verdict that passed
  while the ticket's own files and the checks' code are unchanged, and runs only the merge onto develop, the documents
  and tests/convention; CI runs the whole suite on the merge before automerge merges it.
- **Test:** `tests/harness/checks/pre_push/test_checks_push_run.py`
- **Rule:** [TKT-18](../../.claude/rules/tickets.md#tkt-18)

### <a id="l-211"></a>L-211: Pull requests waited 29 minutes for one serial test job

- **Status:** 🟢 Closed
- **Seen:** The 40 ticket pull requests automerged since 2026-12-28, 2026-12-31
- **What happened:** They took 29 minutes from open to merge at the median; the engine's test step of ci.yml took 25 to
  28 minutes of it, and the tickets and open pull requests a merge frees waited with them.
- **Cause:** The checks job of ci.yml ran the whole engine suite in one job per system, and the suite grows with every
  ticket (L-205 raised its limit to 45 minutes, which shortened nothing).
- **Fix:** ci.yml runs the engine's tests in three shards side by side on each system and Python, balanced on the times
  of a run (about 9 minutes each instead of 26), each leg a check of its own name; test_ci_shards.py fails when a test
  of tests/, harness/ and ci/ apart, is in no shard or in two, or two shards share a name.
- **Test:** `tests/ci/workflows/test_ci_shards.py`
- **Rule:** [TKT-15](../../.claude/rules/tickets.md#tkt-15)

### <a id="l-212"></a>L-212: Nothing recorded where a verifier's time goes nor what the tickets wait for

- **Status:** 🟢 Closed
- **Seen:** docs/tickets/HARNESS-EFFICIENCY-P5.md to -P9.md (LV-P5-09, LV-P9-13)
- **What happened:** Speed levers could not be sized: verdict.json held each check's status only, a hand-back hook that
  gave up on a heavy-work slot only said so on stderr, the throttle removed each waiting file when the agent started,
  and why the start rule held an approved ticket was printed and lost.
- **Cause:** Each queue printed its wait and kept nothing that the efficiency collector reads.
- **Fix:** verdict.json and tests-evidences/check-times.json hold each check's times and slot waits, a hook's give-up
  and each distinct start refusal are events of the ticket, the throttle keeps waits.jsonl, and efficiency.py collect
  reports them in its Queues section, which check requires from P10.
- **Test:** `tests/harness/efficiency/measures/test_efficiency_queues.py`
- **Rule:** [TKT-30](../../.claude/rules/tickets.md#tkt-30)

### <a id="l-213"></a>L-213: Runs stop on files a plan gave no task, and on briefs that wait for merged tickets

- **Status:** 🟢 Closed
- **Seen:** The 40 most recent ticket runs (HARNESS-EFFICIENCY-P0, P2, P5, P6, P9: LV-P0-02, LV-P2-01, LV-P5-04,
  LV-P6-05, LV-P6-06, LV-P9-06, LV-P9-07)
- **What happened:** 45 stops, 21 of them 'not done after one retry' and 17 on a file no task owned, most often a caller
  of a name the ticket changed; a doc-writer refused twice over a brief saying a merged ticket held a file.
- **Cause:** No plan step listed the importers of the names a ticket changes, a file adopt gave was retried once only
  and could leave the plan failing check_plan.py, and nothing re-read a brief's waits after the other ticket merged.
- **Fix:** Planner facts list importers; check_plan.py refuses an unowned importer in the areas (changes) and a brief
  waiting for a done ticket, also before each wave; a file inside the areas is given once more and brings its README.
- **Test:** `tests/harness/check_plan/importer/test_check_plan_importers.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-214"></a>L-214: Every verify round ran the whole suite, its time cap at its ceiling

- **Status:** 🟢 Closed
- **Seen:** 2026-12-31, every ticket of P9: Verify rounds 2 and 3 and the verify after review fixes each ran the whole
  suite, 19 to 31 minutes, about four and a half times per ticket
- **What happened:** checks.py ran the whole suite at every verify round, though a fix round or a review fix changes a
  few files. The time cap of one command, 6000 s of a 6600 s deadline inside the verifier's one 7200 s Bash call, could
  not rise again, and test_timeout_room.py fails once the longest run passes about 2000 s, while the longest recent run
  took 1830 s.
- **Cause:** The checks had no way to judge only what changed since a full run: L-163 said that the next growth needed
  the suite split, not a larger cap (L-201, L-207, L-208), and the lever stayed open from
  docs/tickets/HARNESS-EFFICIENCY-P3.md to -P9.md (LV-P3-01 to LV-P9-01).
- **Fix:** checks.py --select runs only what the files changed since the last full run of the build run reach: ruff on
  them and on the files failed since, mypy on them and their importers, pytest on the mirrored tests, the tests of their
  static importers (ast), tests/convention and tests/layout, and the harness tests that import or name them. A fallback
  root (pyproject.toml, uv.lock, a conftest.py, src/hscaffold/core/ and conf/, the checks' own code), no full run, or
  files that cannot be listed run the whole suite. ticket-run.js runs the first Verify round full and the later rounds
  and the verify after review fixes selected, and makes one more full run before the code review when a selected round
  touched a module imported by more than one package. The verdict names its selection, and a selected verdict is never
  reused as a full one. No time cap moved.
- **Test:** `tests/harness/checks/selection/test_checks_select.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-215"></a>L-215: An outline part whose task lost its wave skipped every wave

- **Status:** 🟢 Closed
- **Seen:** T9.28 run wf_d0668034-cc6
- **What happened:** The haiku runner of outline part 1/2 relayed a valid JSON list but dropped the "wave" of task K14,
  which plan.py outline had printed. The number of waves became NaN, the wave loop never ran, not even a Wave 1/7 log
  line, and the run went to Verify and Review with no task integrated: the reviewer sent all 29 tasks to one fixer.
- **Cause:** L-177 refused an outline part only when it did not read as a JSON list; a list whose tasks lost a field
  counted, and nothing after the join checked that each task had an integer wave, so Math.max over a missing wave gave
  NaN and the waves were skipped.
- **Fix:** The outline parts declare json: 'tasks': runSteps refuses a part unless each task has a string id, title and
  agent, an integer wave of at least 1, a depends_on list and its files (taskFlawOf), and asks the runner again, at most
  RUNNER_ATTEMPTS times, the retry told which task lost which field. After the join, a task still without such a field,
  or no whole number of waves, stops the run at its gate naming the task and the field. ticket-plan.js keeps the same
  runner helpers. The drop was repeatable: run wf_8c75feb7-3ee lost K14's wave again in the same part, K14 being the one
  task whose keys came in another order (wave after depends_on); plan.py outline now prints every task's keys in one
  order, id, title, agent, wave, depends_on, files, then the others.
- **Test:** `tests/harness/workflows/gate_output/test_outline_task_fields.py`, `tests/harness/plan/test_plan_outline.py`
- **Rule:** [TKT-7](../../.claude/rules/tickets.md#tkt-7)

### <a id="l-216"></a>L-216: A root file CI's harness job watches selected no harness test in the verifier

- **Status:** 🟢 Closed
- **Seen:** PR #700
- **What happened:** A ticket changed AGENT.md and tests/convention/. The verifier's checks.py selected no test of the
  harness job, so its gate passed; CI's scope step turned its harness job on for AGENT.md, and
  tests/harness/rules/test_rules_index.py failed there on the byte budget of TKT-22.
- **Cause:** SuiteSelector judged as harness only .claude/, .github/, tests/harness/ and tests/ci/, and PythonChecks ran
  the harness job only for a changed Python file under them, while ci.yml's scope step also watches .githooks/,
  .vscode/, .gitignore, tests/convention/, docs/harness/, AGENT.md, CLAUDE.md, README.md, pyproject.toml, uv.lock and
  every path of enforcement.json.
- **Fix:** SuiteSelector.HARNESS_WATCHED mirrors the harness trigger of ci.yml's scope step, with every path of
  enforcement.json; SuiteSelector.watched lists the changed files it covers, each of which selects the harness tests
  that name it or the whole harness job when none does, and PythonChecks runs the harness job, with the convention
  tests, for any such file, Python or not. A test reads ci.yml and fails when the list drifts from it. The worker hook
  (check_selectors.py, TKT-13) stays narrow: it runs no harness test for harness code either.
- **Test:** `tests/harness/checks/selection/test_suite_selector.py`,
  `tests/harness/checks/runs/test_checks_harness_python.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-217"></a>L-217: The git guard ignored a cd inside a subshell

- **Status:** 🟢 Closed
- **Seen:** On 2027-01-01 a commit on a feature/harness-* branch in its own worktree, written (cd <worktree> && git
  commit -m ...), was refused by guard_git.py, while the same commit written git -C <worktree> commit was allowed.
- **What happened:** The guard judged the commit on the session's folder, the main checkout on feature/tickets, where a
  hand commit is refused (TKT-5), though the commit ran in the worktree.
- **Cause:** GitFolderResolver.folder_of followed a cd only when it was a simple command of the session's shell:
  BashCommandReader read (cd as a word, not as a subshell opening, so a cd inside ( ... ) was never followed, and
  nothing told a subshell's commands from those after it.
- **Fix:** BashCommandReader.scoped_segments reads each simple command with the subshells ( ... ) it runs in
  (ShellSegment.scope), and GitFolderResolver keeps one folder and one set of variables per subshell, copied from its
  parent when it opens: a cd holds for the rest of its own subshell only. A command whose parentheses cannot be read
  with certainty (quoted or escaped alone, unbalanced, a case pattern) is read as before, with no subshell cd followed.
- **Test:** `tests/harness/gitflow/test_guard_follows_cd.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-218"></a>L-218: A fix task for an unowned failure was refused every file no task owns

- **Status:** 🟢 Closed
- **Seen:** T9.47, run wf_b6cb93d7-85a (2027-01-01)
- **What happened:** In Verify, tests/layout/documentation/manual/help/test_coverage.py failed and no task owned it, so
  the round made the fix task FIX-tests/layout/documentation/manual/help/test_coverage.py. Its worker was blocked by
  docs/manual/f03-harness-lifecycle.md, which no task owned either; ticket_tree.py adopt refused it as no task of the
  plan of T9.47, and the run ended without a review.
- **Cause:** TaskScope.adopt found the plan tasks of a fix task only in an ID of task IDs (FIX-K01+K02): a fix task
  named after a failing file had none, and every path was refused before any of adopt's checks.
- **Fix:** TaskScope.adopt reads a fix task named after a failing file (FIX-<file>, as ownersOf of ticket-run.js makes
  it) as a task owning that file, a test-writer when it is a test (as agentFor makes it), and judges each path under the
  same checks as any task's: another task's or open ticket's file, a guard test, a document of the ticket, a path
  outside the repository, a file develop changed and, for a test-writer, a file that is no test are still refused. A
  file given goes to the fix task itself and is tracked as the ticket's own (TicketIntegrator._give), so the checks'
  clean tree and finish take it, with PLAN.md left as approved, as the fix task's failing file is; run again it gives
  nothing twice. A fix task of task IDs the plan does not know, or one merged with another, still gets nothing.
- **Test:** `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-219"></a>L-219: Two runs at their gate on one area both refused themselves

- **Status:** 🟢 Closed
- **Seen:** T9.50 and T9.71, ticket-run gates (2027-01-01)
- **What happened:** T9.50 and T9.71, approved, share the area src/hscaffold/model/core/config/orchestrator. Their start
  checks each passed on their own and both ticket-run workflows started in the same minute. At its gate, each run
  refused itself with <other> starts now and changes the same area: wait for it (area lock), so both stopped and neither
  ran: a livelock.
- **Cause:** StartRule.starting_overlaps held a ticket for every other ticket of starting_tickets that overlaps it, and
  starting holds the ticket's own run when its gate checks it: two runs at their gate on one area each waited for the
  other.
- **Fix:** StartRule.starting_overlaps breaks the tie: when the ticket checked starts now itself (its run at its gate)
  and the other one starts now too, only the one later in roadmap order, by phase then number (TicketLedger.key, so
  T9.50 before T9.71 and T9.99 before T10.01), waits (StartRule._goes_first); the earlier one starts. A ticket not
  starting itself still waits for every overlapping ticket that starts now.
- **Test:** `tests/harness/tickets/start_rule/test_tickets_next_agrees_with_check.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-220"></a>L-220: A bare cat waited on the Bash tool's standard input until its timeout

- **Status:** 🟢 Closed
- **Seen:** T9.50, two implementers of run wf_184f0625-0ad (2027-01-01 04:17)
- **What happened:** Two implementers each began a Bash command with a bare cat before the heredoc they meant, cat >
  .scratch_k10.py 2>/dev/null; and cat > /dev/null &&: that cat read the tool's standard input, which never closes, and
  each worker waited 10 minutes, until the Bash tool's timeout.
- **Cause:** The Bash tool's standard input is a socket that is never closed, so a cat given no file, no < input and no
  pipe never ends, and no PreToolUse guard judged a command that reads it.
- **Fix:** StdinGuard, run by guard_git.py on every Bash call of every caller, refuses a simple command whose program is
  cat with no file operand (or -), no <, << or <<< input and no pipe feeding it, with a message that says to write the
  file with a heredoc or the Write tool; heredoc bodies and quoted text are no commands, and ShellSegment now tells a
  command a pipe feeds (piped_in).
- **Test:** `tests/harness/stdin_guard/test_stdin_guard.py`
- **Rule:** [TKT-5](../../.claude/rules/tickets.md#tkt-5)

### <a id="l-221"></a>L-221: A guard test was re-run in the shared checkout, where another ticket's tests first failed it

- **Status:** 🟢 Closed
- **Seen:** T9.68, implementer K10 of run wf_053b6c9f-288, wave 3 (2027-01-01)
- **What happened:** K10 ran the convention tests in its worker worktree, which holds the shared checkout's uncommitted
  files, and named in blocked_by T9.71's new tests/convention/scanner/field/test_model_dict.py, written first for a
  scanner not written yet, and tests/convention/test_broken_fixtures.py, which failed on T9.71's new fixture folder
  model-dict-field. ticket_tree.py adopt refused both as guard tests, passingGuards re-ran each with uv run pytest in
  the shared main checkout, where they still failed, and the run stopped in wave 3 on a guard test that fails on the
  code of K10, plan change or design change needed. On T9.68's own changes, what CI checks, neither failed.
- **Cause:** passingGuards judged a guard in HOME, the main checkout every running ticket shares (TKT-16), not on the
  ticket's own tree that TKT-6 and CI judge; and TaskScope.adopt judged a guard test before it asked whether another
  open ticket held the path, so T9.71's test was refused as T9.68's own guard. L-152 fixed the same confusion in the
  SubagentStop hook, not in this workflow path.
- **Fix:** checks.py --ticket <ID> --guard <path>... (GuardChecks) runs each guard again in the clean tree the checks
  build, HEAD with only the ticket's own changes onto origin/develop, in a heavy-work slot, and prints one JSON line;
  passingGuards runs it in one runner step, drops a guard that passes there and retries its task once, told that the
  file fails only on another open ticket's uncommitted work and must not be reported again or changed. adopt now judges
  another ticket's hold before any guard and refuses such a path with held true and its holder, and the workflow drops
  that blocker the same way instead of stopping for a plan change.
- **Test:** `tests/harness/checks/guards/test_checks_guards.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-222"></a>L-222: A worker started from another running ticket's unfinished files of the shared checkout

- **Status:** 🟢 Closed
- **Seen:** T9.68, implementer K19 of run wf_4864db68-595, wave 6 (2027-01-01)
- **What happened:** K19's worker worktree held every uncommitted file of the main checkout, T9.71's half-converted
  models included. tests/layout/documentation/manual/run/test_run.py failed there on T9.71's
  src/hscaffold/engine/orchestrator/pack/check/check.py (catalog.tiers.values() on the new ProviderTiers model), K19
  named that file in blocked_by, and the run stopped in wave 6. On a clean export of HEAD the test passes.
- **Cause:** ticket_tree.py start (WorkerTree.start_worker) copied the whole uncommitted work of the ticket's home into
  each worker, with no regard for which open ticket owns each file, so a worker of one ticket tested another ticket's
  unfinished work that CI never sees with its own (TKT-16).
- **Fix:** start_worker leaves out of the worker's patch every changed file that another open ticket owns and its own
  ticket does not (git diff with :(exclude,literal) pathspecs and --no-renames), keeps the person's files and its own,
  and returns the names in left_out. A ticket alone in its home, or a legacy state that owns '.', still copies all the
  work.
- **Test:** `tests/harness/ticket_tree/own_work/test_ticket_tree_worker_own_work.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)

### <a id="l-223"></a>L-223: A file given to one fixer of a round stopped the run for another fixer it blocked

- **Status:** 🟢 Closed
- **Seen:** T9.71, Verify fix round of run wf_e74c33b0-59a, 16:33 (2027-01-01)
- **What happened:** Fixers K66 and K56 (a test-writer) were both blocked by tests/e2e/parity/team/test_worker.py, which
  no task of the plan owned. adopt gave it to K66 and K66 was retried (LV-P0-02), but the run then stopped with
  'tests/e2e/parity/team/test_worker.py blocks K56 and no task of the plan owns it, plan change needed', although K66
  owned it by then.
- **Cause:** adoptUnowned runs one ticket_tree.py adopt per blocked task, one after the other in one runner step. The
  first gave the file to K66 in PLAN.md, the second refused it to K56 as owned by K66, and the workflow kept every
  refused file that carried no special flag as a file no task owns, so holdUnowned stopped the run for a plan change
  (TKT-19).
- **Fix:** adoptUnowned reads the files every adopt step of the call gave; a file refused to one task as owned by the
  task given it in the same call is passed on (passedOn), never kept nor given, with a 📨 event. fixRound leaves it out
  of givenNow, so blockersOf routes the blocked fixer's problem to the new owner (routeBlocker, now that its files hold
  it) and retries the fixer; reportedItems routes a finished task's report the same way. A file refused for any other
  owner, or given once that blocks again, still stops the run. Proof:
  test_a_file_given_to_one_fixer_goes_to_it_for_another_fixer_it_blocks_in_the_same_round.
- **Test:** `tests/harness/workflows/adoption/test_same_round_adoptions.py`
- **Rule:** [TKT-19](../../.claude/rules/tickets.md#tkt-19)

### <a id="l-224"></a>L-224: The report skips a worktree that git is still creating or removing

- **Status:** 🟢 Closed
- **Seen:** 2027-01-02 02:18, report-0218 of the T9.7x watch, while checks.py ran beside a spec branch
- **What happened:** The progress report lost its whole worktree section: git -C on scratch-382810, a scratch tree
  checks.py was creating or removing, exited 128 with not a git repository, because its folder was there without its
  .git file.
- **Cause:** The section skipped a worktree only when its folder was gone (L-138); a folder still there without its .git
  entry counted as a broken worktree and failed the section.
- **Fix:** A worktree whose folder or .git entry is missing is skipped with one DEBUG line, before and after git reads
  it; one with both still there that git cannot read still fails the section.
- **Test:** `tests/harness/progress/report/test_worktrees_section.py`
- **Rule:** [TKT-9](../../.claude/rules/tickets.md#tkt-9)

### <a id="l-225"></a>L-225: checks.py never built the documentation site, so a ticket's broken site links failed only in CI

- **Status:** 🟢 Closed
- **Seen:** T9.73, pull request #743, CI's Documentation site workflow (2027-01-02)
- **What happened:** T9.73 passed checks.py and its review, then its pull request failed docs-site.yml: link.py found 2
  broken links, the relative links ../specs/...md that T9.73 had put in docs/technical/parity.md, since the site does
  not publish docs/specs.
- **Cause:** The verifier's checks mirrored CI's Python jobs only: no kind of checks.py ran docs-site.yml's two
  commands, mkdocs build --strict and packaging/site/link.py, so a change the site is built from was never built before
  its push.
- **Fix:** A new kind of the code checks, SiteChecks (checks/kinds/documentation/site_checks.py), runs docs-site.yml's
  two commands when the files changed, or those changed since the last full run in a selected round, match its
  pull_request paths (WATCHED, tested equal to the workflow's): uv run --locked mkdocs build --strict in a site folder
  of the checks' temporary folder (PythonPackages.temp_folder), removed when the checks end, then packaging/site/link.py
  on it. A failure is saved as evidence and goes to the changed files its output names, else to the first watched file;
  uv's Failed to spawn, a missing mkdocs, is flagged environment. Proof: test_a_broken_link_fails_on_the_changed_page
  and test_the_verifier_runs_the_site_checks.
- **Test:** `tests/harness/checks/site/test_checks_site.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-226"></a>L-226: The suite reached 2111 s, past a third of the 6000 s check cap, and stopped T9.81 at Verify

- **Status:** 🟢 Closed
- **Seen:** T9.81
- **What happened:** T9.81 stopped at Verify: the guard of the check cap failed on T9.76's merged evidence, a suite of
  2111.38 s with four tickets running, past a third of CheckCommands.TIMEOUT_S (6000 s). The failure was in a harness
  file no task of T9.81 owned.
- **Cause:** The engine suite grew to 63 752 tests. The cap keeps three times the longest recorded run for the load of
  several tickets, and 6000 s no longer did.
- **Fix:** TIMEOUT_S is now 6600 s, equal to DEADLINE_S, the most the verifier's one 7200 s Bash call allows. The next
  growth past 2200 s needs the suite split, not a larger cap (L-163, L-214).
- **Test:** `tests/harness/checks/load/test_timeout_room.py`
- **Rule:** [TKT-6](../../.claude/rules/tickets.md#tkt-6)

### <a id="l-227"></a>L-227: One failed agent ended a whole run in the live-run check

- **Status:** 🟢 Closed
- **Seen:** T9.86, 2027-01-02: a verdict page agent failed and was retried; the report showed T9.86 as stopped while its
  fix agents worked
- **What happened:** LiveWorkflows read the journal's failed event of one agent as an end event, so watch and check
  counted the live run as over
- **Cause:** JOURNAL_TYPES listed only launched, started and result; a failed event, which the workflow writes for one
  agent it then retries or reports, fell in the end events
- **Fix:** failed joins the events of a run that goes on, and counts its agent as returned, so a run that ends on it is
  dead once its journal stays quiet for 90 seconds
- **Test:** `tests/harness/tickets/live_run/test_check_live_run.py`
- **Rule:** [TKT-16](../../.claude/rules/tickets.md#tkt-16)
