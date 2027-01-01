# 🎫 T9.52: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Nothing is written or pushed without the person's approval, and an agent never confirms for them ([BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), [REQ-T08-07](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-07-an-agent-never-confirms-a-write-for-the-person.md)).
- No level weakens a control, and a locked key stays locked ([BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)).
- The shared configuration changes only through a pull request ([BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)).
- Figures and proposals hold ticket IDs and measures only, with no ticket content and no credential ([BR-F9-06](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md), acceptance criterion 10 of [TICKET.md](TICKET.md)).
- No file written outside the given root and no secret in a log ([Security](../../specs/05-non-functional/security.md#measure)).
- AGENT.md: a command holds no logic, five Python files per folder at most, frozen Pydantic models, ERROR log in the function that raises, no emoji outside `core/terminal` (guard tests) ([`AGENT.md`](../../../AGENT.md)).
- T9.37 held the root command, its README, the skill catalogue and the templates while the ticket ran.
- The command goes through the Git host adapter ([I-T03-01](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md#operations)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Branch creation | Temporary worktree from `origin/<base>` | Local development branch | May start from a stale remote ref |
| [📜 D2](#d2) | Cleanup after a failure | Require a new branch, delete it in `finally` | Delete in each `except` | One extra Git call |
| [📜 D3](#d3) | Symbolic links on the target | Refuse to write | Follow links | A deliberately linked folder is refused |
| [📜 D4](#d4) | Which control overrides pass | Only `parse` reading `EXTEND` | Test the header text | Three-way is refused too |
| [📜 D5](#d5) | What counts as a control | Hooks and settings files | A list from the specifications (none exists) | Other controls are not recognised |
| [📜 D6](#d6) | Personal files that map to the project | Agent briefs only | Also packs (A6) | Other personal files are refused |
| [📜 D7](#d7) | Order of locked-key check and mapping | Locked key first | Map first | The check runs twice |
| [📜 D8](#d8) | Company pull request host | Project config with the company repository | Project config unchanged | Same host and site assumed, untested |
| [📜 D9](#d9) | Where the adapter runs | `chdir` to the target checkout | Pass the folder to each adapter | Process-wide change |
| [📜 D10](#d10) | Where the current target content comes from | `origin/<base>` through Git | Working tree file | Needs a fetched ref |
| [📜 D11](#d11) | Figures definitions | Narrowest reading of the step records | Count rework and findings | Both read "not known" |
| [📜 D12](#d12) | Reading the call journal | Once per ticket | Read once | Cost grows with tickets |
| [📜 D13](#d13) | Finding run journals | List folders, skip only unreadable | Glob or catch all | Other errors propagate |
| [📜 D14](#d14) | Command placement and registration | Own folder, `override` sub-group, unregistered | Flat command on root | Not reachable yet |
| [📜 D15](#d15) | Exit codes | 1 for refusals, 0 for declined | 1 for declined | Taken from the flowchart |
| [📜 D16](#d16) | Branch name, commit subject, engine issue address | Fixed pattern, package metadata | A new configuration key | Names are proposals |
| [📜 D17](#d17) | Path rule of the model | One regular expression | Checks in each validator | Harder to read |
| [📜 D18](#d18) | The override text in the model | Kept as given, never quoted | Strip it | Departs from the strip rule |
| [📜 D19](#d19) | Nested model and level checks | Mapping or instance, `match` on level | Leave types to Pydantic | A few more lines |
| [📜 D20](#d20) | Locating a file | Resolve the parents, not the file | Resolve all, or lexical | Link judged where it sits |
| [📜 D21](#d21) | Expanding the personal folder | Private helper | Call the variant resolver | A few repeated lines |
| [📜 D22](#d22) | Logging of refusals | Log at each raise site | Log in a helper | Repeated lines |
| [📜 D23](#d23) | Printing the preview | Line by line, unwrapped | Wrap the text | Terminal wraps long lines |
| [📜 D24](#d24) | The title icon | From the theme, none in plain mode | Emoji inside `TITLE` | Differs from the pinned value |
| [📜 D25](#d25) | Model tests | Both levels, one valid payload, three round trips | Fewer cases | More test cases |
| [📜 D26](#d26) | Source and check tests | Real files, shipped scan pattern, `HOME` | Inject a test pattern | Depends on the shipped `curl` pattern |
| [📜 D27](#d27) | Figure tests | Real recorders and call journal | Hand-written `state.json` | Ties to another test helper |
| [📜 D28](#d28) | Stand-in Git hosts | Subclass an existing adapter | Implement every operation | Depends on a protected hook |
| [📜 D29](#d29) | Publication tests | Dirty feature branch, injected failures | Clean checkout, broken URL | An `SEGitError` inside publish is not exercised |
| [📜 D30](#d30) | End-to-end tests | Signed, pinned company; real records | Hand-written lock and state | Needs `ssh-keygen` |
| [📜 D31](#d31) | Command tests | Real Git, snapshots, environment | Recording stand-ins | A few subprocess calls |
| [📜 D32](#d32) | README shape | One section per README | A separate README | A longer page |

## <a id="d1"></a>📜 D1: How the branch is built

**Chosen:** `git worktree add --no-track -b <branch>` from `refs/remotes/origin/<base>` in a temporary folder · **Where:** [`src/hscaffold/module/lifecycle/override/publish/publish.py:208`](../../../src/hscaffold/module/lifecycle/override/publish/publish.py#L208) · **Source:** K10, plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Worktree from `origin/<base>` | The person's working tree never changes; no unpushed local commit goes into the proposal | The remote-tracking ref may be stale |
| Start from the local development branch | Always present locally | Carries unpushed commits into the pull request |
| Track the base branch | Familiar tracking set-up | The proposal branch would track the base branch |

**Trade-off:** a possibly stale base in exchange for a clean proposal.

**Revisit when:** the command is allowed to fetch before it proposes.

## <a id="d2"></a>📜 D2: Cleaning up after a failed publication

**Chosen:** refuse an existing branch, then delete the branch on any unsuccessful exit, in a `finally` with a success flag · **Where:** [`src/hscaffold/module/lifecycle/override/publish/publish.py:263-274`](../../../src/hscaffold/module/lifecycle/override/publish/publish.py#L263-L274) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Check first, delete in `finally` | Covers cancellation and unexpected errors; a person's existing branch is never deleted (acceptance criterion 7) | One extra Git call |
| Delete in each `except` clause | No flag | Misses other exits |
| Delete whatever branch has that name | No prior check | Could delete a person's branch |

**Trade-off:** one Git call for safety.

**Revisit when:** never expected.

## <a id="d3"></a>📜 D3: Symbolic links on the target path

**Chosen:** refuse to write when the resolved path differs from the plain path in the worktree · **Where:** [`src/hscaffold/module/lifecycle/override/publish/publish.py:86-93`](../../../src/hscaffold/module/lifecycle/override/publish/publish.py#L86-L93) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse any difference | A link can never send the write outside the worktree or to another file | A repository that links its overrides folder on purpose is refused |
| Follow links | Accepts every layout | Can write outside the worktree, which the [Security](../../specs/05-non-functional/security.md#measure) measure forbids |
| Refuse only links that leave the worktree | Accepts internal links | A link can still redirect to another file |

**Trade-off:** strictness over unusual layouts.

**Revisit when:** a team reports a deliberately linked overrides folder.

## <a id="d4"></a>📜 D4: Which override of a control is accepted

**Chosen:** only one that `OverrideFolder.parse` reads as `OverrideMode.EXTEND` · **Where:** [`src/hscaffold/module/lifecycle/override/check/check.py:87-95`](../../../src/hscaffold/module/lifecycle/override/check/check.py#L87-L95) · **Source:** K08, fix of K08 and K02 after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Parse as generation does | Check and generation cannot drift apart (byte order mark, line ends, header form) | Builds an `Override` model only to read its mode |
| First line equals the bare header or `OverrideFolder.header(target)` (first version) | Accepted both forms the tests used | A bare header passed although generation reads it as a replacement |
| `text.startswith(HEADER_TEXT)`, the plan's wording | Literal reading of the plan | Same hole; the assumption about the bare header is **rejected** |
| Compare the first line with `OverrideFolder.header(target)` | No model built | A second reader of the header |

A refused parse raises `SEProposeControlError` and keeps `SEOverrideInvalid` as its cause, rather than letting it propagate or adding a new error: callers handle one family, but the reason is only in the cause. A three-way override is refused on a control as well, the accepted conservative reading of BR-F3-11. **Do not loosen it.** The plan wording still says "does not start with `OverrideFolder.HEADER_TEXT`" and needs the person's approval to change.

**Trade-off:** a three-way override of a control cannot be proposed.

**Revisit when:** the owner decides a three-way merge of a control is safe.

## <a id="d5"></a>📜 D5: What counts as a control

**Chosen:** `hooks.json`, `settings.json` and files below a `hook/` or `hooks/` folder · **Where:** [`src/hscaffold/module/lifecycle/override/check/check.py:36-37`](../../../src/hscaffold/module/lifecycle/override/check/check.py#L36-L37) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Hooks and settings files | Covers the tool files where hooks live | The specifications list no controls file by file |
| Refuse every non-extend override | Safest | Would refuse ordinary replacements such as an agent brief |

**Trade-off:** a control held elsewhere is not recognised.

**Revisit when:** the specifications list the controls.

## <a id="d6"></a>📜 D6: Which personal files map to the project

**Chosen:** `agents/<kind>.md` only, to the neutral override path of the agent · **Where:** [`src/hscaffold/module/lifecycle/override/source/source.py:119-135`](../../../src/hscaffold/module/lifecycle/override/source/source.py#L119-L135) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Agent briefs only | The only mapping the specifications give (REQ-T05-15, marked Proposed); anything else is refused with path and level (E2) | A personal workflow pack below `packs/` cannot be proposed (UC-F3-10 A6) |
| Guess a mapping for other files | Would cover A6 | An invented fact (TKT-8) |

**Trade-off:** A6 is not covered; no acceptance criterion names it.

**Revisit when:** the specifications define the mapping of other personal files.

## <a id="d7"></a>📜 D7: Order of the locked-key check and the path mapping

**Chosen:** `check_locked` before `target_path`, and again inside `check` · **Where:** [`src/hscaffold/module/lifecycle/override/propose/propose.py:354-356`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L354-L356) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Locked key first | A project override proposed to the project has no mapping, so mapping first would report a path error before the locked-key refusal | The check runs twice |
| Map first | One check | The locked refusal would be unreachable for that file |

The reason for the order is not stated by a worker; the effect above is read from [`src/hscaffold/module/lifecycle/override/source/source.py:220-232`](../../../src/hscaffold/module/lifecycle/override/source/source.py#L220-L232). Open point: the path is matched against dotted locked keys, so it rarely matches (see the follow-ups in [EXPLAIN.md](EXPLAIN.md)).

**Trade-off:** a redundant call.

**Revisit when:** the locked key to path mapping is decided.

## <a id="d8"></a>📜 D8: Which repository the company pull request targets

**Chosen:** the project's configuration with `git.repository` replaced by the company URL's path · **Where:** [`src/hscaffold/module/lifecycle/override/propose/propose.py:249-254`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L249-L254) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Replace the repository | The pull request reaches the company repository | Assumes the same host kind and site; no test covers it |
| Use the project's configuration unchanged | No rewriting | Asks for the pull request on the project repository |
| Read a `git` section from the company repository | Right host in every case | No such section is specified |

**Trade-off:** a company on another host fails only once the push has run.

**Revisit when:** a company lives on another host.

## <a id="d9"></a>📜 D9: Making the adapter work in the target checkout

**Chosen:** `chdir` into the checkout while the adapter is built and publishes · **Where:** [`src/hscaffold/module/lifecycle/override/propose/propose.py:321-324`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L321-L324) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `chdir` | No per-adapter code; also covers GitLab, which pushes from `Path.cwd()` | Process-wide |
| Pass a folder to each adapter class | No global state | Changes each adapter |
| Keep the folder and rely on injected hosts | No change | The default adapter would push from the wrong folder |

**Trade-off:** acceptable for one command, not for concurrent proposals.

**Revisit when:** proposals run concurrently in one process.

## <a id="d10"></a>📜 D10: Where the current content of the target comes from

**Chosen:** `git cat-file` on `refs/remotes/origin/<base>` · **Where:** [`src/hscaffold/module/lifecycle/override/propose/propose.py:270-282`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L270-L282) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Read from `origin` | The preview matches what the pull request changes; follows no link | Needs the ref fetched, else refused with `git fetch origin` |
| Read the working tree file | No Git call | Uncommitted or unpushed content would skew the difference |

**Trade-off:** a fetch may be needed first.

**Revisit when:** the command fetches itself.

## <a id="d11"></a>📜 D11: What the figures measure

**Chosen:** the period runs from the earliest start to the latest end of the shaped steps; the others are tickets with a step started in it; time is the sum of step durations; tokens and cost come from `PhaseFactsReader`; rework and findings stay "not known" · **Where:** [`src/hscaffold/module/lifecycle/override/figure/figure.py:163-173`](../../../src/hscaffold/module/lifecycle/override/figure/figure.py#L163-L173) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Narrowest reading | Uses only what the step records hold ([REQ-T06-27](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md)) | Acceptance criterion 1 names rework rounds and findings, which read "not known" |
| Derive rework and findings | Fuller comparison | The records hold neither; deriving them would invent a measure |

**Trade-off:** two figures are always unknown.

**Revisit when:** the step records hold rework rounds and review findings.

## <a id="d12"></a>📜 D12: Reading the call journal

**Chosen:** `PhaseFactsReader.ticket(ticket_id, False)` once per ticket · **Where:** [`src/hscaffold/module/lifecycle/override/figure/figure.py:134`](../../../src/hscaffold/module/lifecycle/override/figure/figure.py#L134) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Once per ticket | Follows the pinned interface; simpler | Reads the whole journal once per ticket |
| Read the records once and pass them | Cost does not grow with tickets | Departs from the interface as written |

**Trade-off:** speed for fidelity to the interface; no measurement was made.

**Revisit when:** the journal or the number of tickets grows enough to be felt.

## <a id="d13"></a>📜 D13: Finding the run journals

**Chosen:** list the folders below `git_dir/hscaffold`, read each with `JournalRecorder.journal()`, skip only `SEJournalUnreadable` · **Where:** [`src/hscaffold/module/lifecycle/override/figure/figure.py:71-81`](../../../src/hscaffold/module/lifecycle/override/figure/figure.py#L71-L81) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Recorder per folder | Keeps the check that the journal holds its folder's ticket; other errors are not hidden | One object per ticket |
| Glob `*/state.json` and parse | Direct | Loses the recorder's check |
| Catch every `SEException` | Never fails | Hides real errors |

**Trade-off:** an unexpected error stops the proposal.

**Revisit when:** the journal layout changes.

## <a id="d14"></a>📜 D14: Where the command lives and how it is registered

**Chosen:** `command/lifecycle/override/`, a Typer sub-group `override` holding `propose`, not yet registered on the root application · **Where:** [`src/hscaffold/command/lifecycle/override/override.py:61-70`](../../../src/hscaffold/command/lifecycle/override/override.py#L61-L70) · **Source:** K12, plan assumptions

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-group in its own folder | Follows `CompanyCommand`; `command/lifecycle/` already held five files | The roadmap row names another path |
| `command/lifecycle/override.py`, as the roadmap row says | Matches the row | Breaks the five-file limit |
| One flat command through the base register | Short | Cannot give the two words `override propose` |
| Register it now and add the skill | Usable at once | Those files were held by T9.37 |

**Trade-off:** the command is not reachable and has no skill ([D40](../../specs/06-decisions/product/d40-every-harness-command-is-a-skill.md)).

**Revisit when:** now: T9.37 is merged, so a plan change or follow-up ticket can add both.

## <a id="d15"></a>📜 D15: Exit codes

**Chosen:** 1 for a refusal, a missing `extends`, a publish failure or an unattended run; 0 for a declined confirmation, a dry run and `--to engine` · **Where:** [`src/hscaffold/module/lifecycle/override/propose/propose.py:308-320`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L308-L320) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Declined is 0 | Taken from the flowchart of UC-F3-10; acceptance criteria 5 and 8 hold | The specifications give no code for E1, E2 and E4 |
| Declined is 1 | Marks that nothing happened | Contradicts the flowchart |

**Trade-off:** 1 for refusals is the conservative reading.

**Revisit when:** the specifications give exit codes.

## <a id="d16"></a>📜 D16: Branch name, subject and issue address

**Chosen:** `feature/override-<stem>-<8 hex>`, subject and title `Propose the override <target>`, and the `Issues` Project-URL of the installed distribution plus `/new` · **Where:** [`src/hscaffold/module/lifecycle/override/propose/propose.py:411`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L411) and [`src/hscaffold/module/lifecycle/override/propose/propose.py:426`](../../../src/hscaffold/module/lifecycle/override/propose/propose.py#L426) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Package metadata | The address is written nowhere new | Fails if the distribution is not installed |
| A constant or configuration key for the address | Works without metadata | A second copy of the address |

**Trade-off:** the specifications give none of these names; the person approved them with the plan.

**Revisit when:** the specifications fix them.

## <a id="d17"></a>📜 D17: The relative path rule of the model

**Chosen:** one `PATH_PATTERN` used by `source` and `target` · **Where:** [`src/hscaffold/model/module/lifecycle/override/proposal/proposal.py:54`](../../../src/hscaffold/model/module/lifecycle/override/proposal/proposal.py#L54) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ One regular expression | The rule is written once, with no helper called from a validator | Lookaheads are harder to read |
| `PurePosixPath` and prefix checks in each validator | Readable | Written twice |
| A shared internal helper | Written once | A validator calling a helper |

**Trade-off:** readability.

**Revisit when:** the path rule grows.

## <a id="d18"></a>📜 D18: The override text in the model

**Chosen:** kept as given and left out of the error message · **Where:** [`src/hscaffold/model/module/lifecycle/override/proposal/proposal.py:146-164`](../../../src/hscaffold/model/module/lifecycle/override/proposal/proposal.py#L146-L164) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep and do not quote | The hash stays true to the content; content never reaches a message | Departs from AGENT.md's strip rule |
| Strip and quote like the other fields | Follows the rule | Breaks the hash and leaks the content |

**Trade-off:** a deliberate departure from the strip rule.

**Revisit when:** never expected.

## <a id="d19"></a>📜 D19: Nested models and the level rule

**Chosen:** nested validators accept only a mapping or an instance and raise the field's exception; the level rule uses `match` · **Where:** [`src/hscaffold/model/module/lifecycle/override/proposal/proposal.py:247-266`](../../../src/hscaffold/model/module/lifecycle/override/proposal/proposal.py#L247-L266) and [`src/hscaffold/model/module/lifecycle/override/proposal/proposal.py:298-304`](../../../src/hscaffold/model/module/lifecycle/override/proposal/proposal.py#L298-L304) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Explicit check and `match` | A wrong outer type gives the field's exception; `match` on enums is the rule of AGENT.md | A bad value inside the mapping still raises the nested model's exception |
| Leave the type to Pydantic, `if/else` on the level | Shorter | A generic error; does not follow the enum rule |

**Trade-off:** a few more lines.

**Revisit when:** a new level is added.

## <a id="d20"></a>📜 D20: Placing a file below an overrides folder

**Chosen:** resolve the folders above the file, not the file · **Where:** [`src/hscaffold/module/lifecycle/override/source/source.py:100`](../../../src/hscaffold/module/lifecycle/override/source/source.py#L100) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Resolve parents only | A symbolic link is judged where it sits, so `read` can refuse it; a parent linking outside is still refused | Subtle |
| `path.resolve()` on the whole path | Simple | A link is judged by its destination |
| Lexical comparison | No file system access | Parent links can escape the folder |

**Trade-off:** subtlety for correct refusals.

**Revisit when:** never expected.

## <a id="d21"></a>📜 D21: Expanding the personal overrides folder

**Chosen:** a private helper of `OverrideSource` · **Where:** [`src/hscaffold/module/lifecycle/override/source/source.py:66-83`](../../../src/hscaffold/module/lifecycle/override/source/source.py#L66-L83) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Private helper | The source does not build the resolver with its eligibility and guard | A few lines repeat the resolver's expansion, against D36's "written once" |
| `PersonalVariantResolver.folder()` | One expansion | Pulls in unrelated parts |

**Trade-off:** a little duplication.

**Revisit when:** the expansion changes, or a third copy appears.

## <a id="d22"></a>📜 D22: Where refusals are logged

**Chosen:** an `ERROR` log at each raise site; `target_path` has one refusal site after its `match`; `_failed` only builds the error · **Where:** [`src/hscaffold/module/lifecycle/override/publish/publish.py:62-74`](../../../src/hscaffold/module/lifecycle/override/publish/publish.py#L62-L74) and [`src/hscaffold/module/lifecycle/override/source/source.py:227-232`](../../../src/hscaffold/module/lifecycle/override/source/source.py#L227-L232) · **Source:** K08, K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Log where raised | Satisfies the `raise-log` scanner without changing it; matches `FinishPublish` | Repeated log lines |
| A helper that logs and builds | Less repetition | Fails the `raise-log` convention |

**Trade-off:** repetition.

**Revisit when:** the scanner accepts a logging helper.

## <a id="d23"></a>📜 D23: Printing the preview

**Chosen:** `TerminalConsole.write` line by line, unwrapped · **Where:** [`src/hscaffold/module/lifecycle/override/view/view.py:183-184`](../../../src/hscaffold/module/lifecycle/override/view/view.py#L183-L184) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Unwrapped | The difference keeps its exact lines and spacing | The terminal wraps long lines |
| `console.text` | Tidy wrapping | Alters the difference |

**Trade-off:** looks for fidelity.

**Revisit when:** the screen [S-F3-01](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md) asks for wrapping.

## <a id="d24"></a>📜 D24: The icon of the preview title

**Chosen:** `TITLE` holds text only; the icon comes from `Theme.command_icon('override')`, and is left out in plain mode. **This deviates from the interface pinned in the plan**, which put the icon inside `TITLE` · **Where:** [`src/hscaffold/module/lifecycle/override/view/view.py:87-100`](../../../src/hscaffold/module/lifecycle/override/view/view.py#L87-L100) · **Source:** K10, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Icon from the theme | The theme stays the only owner of icons; matches how headers behave in plain output | `TITLE` differs from the pinned value; the plain preview differs by one character from the screen page |
| Emoji inside `TITLE` | Follows the plan | Fails both guard tests |
| Build `TITLE` from a new `Theme()` | Keeps the value | Not the console's theme |
| `TerminalConsole.header` | Built-in | Changes the one-line layout of S-F3-01 |
| Always write the icon | One form | Ignores plain mode |

**Trade-off:** a documented deviation.

**Revisit when:** the plan is amended, with the person's approval.

## <a id="d25"></a>📜 D25: Model test cases

**Chosen:** level mismatch for both `PROJECT` and `COMPANY`; bad values applied to one valid payload; round trip over all three levels, dictionary and JSON · **Where:** [`tests/model/module/lifecycle/override/proposal/test_proposal.py:37`](../../../tests/model/module/lifecycle/override/proposal/test_proposal.py#L37), [`tests/model/module/lifecycle/override/proposal/test_proposal.py:173`](../../../tests/model/module/lifecycle/override/proposal/test_proposal.py#L173) and [`tests/model/module/lifecycle/override/proposal/test_proposal.py:208-217`](../../../tests/model/module/lifecycle/override/proposal/test_proposal.py#L208-L217) · **Source:** K01

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Catches a validator that checks only `PROJECT`; covers nested figures and `None` fields | More cases; relies on field validators running before the level check, which `mode="before"` guarantees |
| Fewer cases, a payload per field, or a `conftest.py` fixture | Shorter | Misses cases; the `conftest.py` was not in the task's files |

**Trade-off:** test length.

**Revisit when:** the level rule changes.

## <a id="d26"></a>📜 D26: Source and check tests

**Chosen:** real settings files and a real project in `tmp_path`; `HOME` set in the one tilde test; the shipped safety catalogue with a `curl` line holding a unique marker · **Where:** [`tests/module/lifecycle/override/source/test_source.py:55`](../../../tests/module/lifecycle/override/source/test_source.py#L55) and [`tests/module/lifecycle/override/check/test_check.py:75`](../../../tests/module/lifecycle/override/check/test_check.py#L75) · **Source:** K02

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Checks what the person gets; never reads the real home | Depends on the shipped `curl` pattern; does not pin which home is expanded against; small local helpers |
| Inject a `SafetyScan`, import another feature's helpers, or test against `PersonalSettingsFile.home` only | Isolated | Couples tests or checks less |

**Trade-off:** a dependency on the packaged catalogue.

**Revisit when:** the `curl` pattern is removed.

## <a id="d27"></a>📜 D27: Figure tests

**Chosen:** one `JournalRecorder` per transition with a fixed clock from a typed `a_clock` factory; real call journal records through `CallJournal`; the exact `model_dump` for criterion 10 · **Where:** [`tests/module/lifecycle/override/figure/helpers.py:42-47`](../../../tests/module/lifecycle/override/figure/helpers.py#L42-L47), [`tests/module/lifecycle/override/figure/test_figure.py:129`](../../../tests/module/lifecycle/override/figure/test_figure.py#L129) and [`tests/module/lifecycle/override/figure/test_figure.py:159`](../../../tests/module/lifecycle/override/figure/test_figure.py#L159) · **Source:** K03

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | The real recorder validates the file; mypy needs no suppression; a new field on the figures fails the test | Several recorders per ticket; reuses a helper of the efficiency tests |
| A clock that pops times, a hand-written `state.json`, lambdas with `type: ignore`, or only checking absent strings | Shorter | Unclear timing, or weaker checks |

**Trade-off:** coupling to another test helper.

**Revisit when:** the record format changes.

## <a id="d28"></a>📜 D28: Stand-in Git hosts

**Chosen:** the publish tests subclass `PlainGitAdapter`; the end-to-end tests subclass the contract suite's `FakeGitHost`; both override only the push and the pull request · **Where:** [`tests/module/lifecycle/override/publish/stand_in_host.py:18`](../../../tests/module/lifecycle/override/publish/stand_in_host.py#L18) and [`tests/module/lifecycle/override/propose/fake/host.py:18`](../../../tests/module/lifecycle/override/propose/fake/host.py#L18) · **Source:** K04, K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass existing adapters | Real push and real long-lived branch check with little code | Depends on the protected `_push_branch` hook and on `tests/contract` |
| Implement every operation of `GitHostAdapter`, or subclass the GitHub adapter with a recorded server | Independent | Much more code |
| An in-memory push | Fast | Nothing on a remote to assert on |

**Trade-off:** coupling to adapter internals.

**Revisit when:** the adapter's push hook changes.

## <a id="d29"></a>📜 D29: Publication tests

**Chosen:** the checkout is on an unpushed feature branch with an uncommitted file; failures are injected as `SEGitHostRefusedError` or a `Degradation`, for push and pull request · **Where:** [`tests/module/lifecycle/override/publish/test_publish.py:44`](../../../tests/module/lifecycle/override/publish/test_publish.py#L44) and [`tests/module/lifecycle/override/publish/test_publish.py:157`](../../../tests/module/lifecycle/override/publish/test_publish.py#L157) · **Source:** K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Catches a branch cut from `HEAD` and any change to the working tree; deterministic | Longer fixture; an `SEGitError` from Git itself inside publish is not exercised |
| A clean checkout on develop, or a broken remote URL | Shorter | Hides errors, or less deterministic |

**Trade-off:** one failure path is untested.

**Revisit when:** a Git failure inside publish is reported.

## <a id="d30"></a>📜 D30: End-to-end acceptance tests

**Chosen:** the company is published signed, cloned bare and pinned through the real pack store; step records are written by `JournalRecorder`; `OverrideProposer` is driven with real objects, injecting only the console probe, the settings home and the hosts factory · **Where:** [`tests/module/lifecycle/override/propose/helpers.py:59`](../../../tests/module/lifecycle/override/propose/helpers.py#L59), [`tests/module/lifecycle/override/propose/helpers.py:115`](../../../tests/module/lifecycle/override/propose/helpers.py#L115) and [`tests/module/lifecycle/override/propose/helpers.py:163`](../../../tests/module/lifecycle/override/propose/helpers.py#L163) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | Real pin, hash, signature and record format; exact figures | Needs `ssh-keygen`; depends on the recorder's interface |
| A hand-written lock and `state.json`, a non-bare push target, or stubbed figures | Fewer tools | Proves less |
| Drive the Typer command | Covers the wiring | Left to the command tests |

**Trade-off:** a tool dependency.

**Revisit when:** CI lacks `ssh-keygen`.

## <a id="d31"></a>📜 D31: Command tests

**Chosen:** a real Git repository with a bare origin; "pushes nothing" compares refs and porcelain status; "writes nothing" snapshots project and home with the uninstall tests' `snapshot()`; `HOME`, `USERPROFILE` and `APPDATA` point at `tmp_path`, with a personal agent brief for the project dry run · **Where:** [`tests/command/lifecycle/override/test_override.py:66`](../../../tests/command/lifecycle/override/test_override.py#L66), [`tests/command/lifecycle/override/test_override.py:116`](../../../tests/command/lifecycle/override/test_override.py#L116) and [`tests/command/lifecycle/override/test_override.py:128`](../../../tests/command/lifecycle/override/test_override.py#L128) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ Chosen | No mock, no network; real personal settings are never read | A few subprocess calls per run |
| Propose a project override to the project, or inject a settings file | Simpler set-up | The interface refuses the former, and the command injects nothing |
| A project without Git or a recording adapter | Faster | Cannot show that no branch was made |

**Trade-off:** slower tests.

**Revisit when:** the command tests become a measurable cost.

## <a id="d32"></a>📜 D32: How the READMEs describe it

**Chosen:** one "The override proposal" section per README, with class table, exit codes and Mermaid flowchart; the `SEPropose` errors in a paragraph pointing to their file; model exceptions in one table; rework and findings stated as never known; the path refusal placed under `OverrideSource` · **Where:** [`src/hscaffold/module/lifecycle/README.md:574`](../../../src/hscaffold/module/lifecycle/README.md#L574) and [`src/hscaffold/model/module/lifecycle/README.md:467`](../../../src/hscaffold/model/module/lifecycle/README.md#L467) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ One section each | Keeps one README per folder (TKT-29); matches the existing exception tables | A longer page |
| A separate README, or only the tree and class table | Shorter page | Breaks the README shape or explains nothing |
| Add `SEPropose` rows to the `SELifecycleError` table | One table | Wrong: they are not `SELifecycleError` |
| Remove rework and findings, or call them planned | Shorter | Hides what the output prints, or invents a feature |

**Trade-off:** length. Open point from the review: the README places the path check before the figures, while the code runs it after them.

**Revisit when:** the README order follow-up is fixed.

## 🧐 Assumptions behind the choices

- A control override in three-way mode is refused like a replace one, the conservative reading of BR-F3-11, since a three-way merge can drop lines of the control: supports [D4](#d4).
