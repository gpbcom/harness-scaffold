# 🎫 T9.61: Git calls, the branch sync and the board refresh

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md)
- [📌 REQ-T13-01](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md)
- [📝 UC-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md)
- [📌 REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
- [📜 D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md)
- [📏 BR-F5-16: A ticket starts only in a checkout that holds its merged prerequisites](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md)
- [📝 UC-F6-05: Give each branch its verdict and prune](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)
- [📏 BR-F6-05: One board item per phase, epic and ticket](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)
- [Parity checklist](../../technical/parity.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.61 makes every Git call of src/hscaffold/ go through GitCommand. A new convention rule, git-command, enforces it, and the three modules that still start git by themselves are converted (RepositoryInit, MachineCheck, RuleBacklogFile). A refused credential now gets an action that names the credential to set. On --rebase-live, the branch sync fast-forwards the checked-out shared work branch when it holds no commit of its own (new BranchForward, wired into BranchPrune). The sync-branches hook gets a default command, `hscaffold board prune --rebase-live`. `hscaffold board refresh` updates the board items whose roadmap pages changed (BoardCreation plus BoardRegister.replaced) and creates the new ones. The plan has 20 tasks. Wave 1 is 8 test-writers (the scanner, the core Git tests, the conversion tests, the fast-forward tests, the hook tests, the refresh tests and the two parity test files). Then come 8 implementers, one per layer and package, and 4 doc-writers: module/board and model/module/board, module/setup and module/rule, tests/convention, and docs/technical/parity.md. **One conflict needs a decision before approval.** Criterion 12 turns three parity rows to `carried`, and docs/technical/parity.md is held by the open ticket T9.54. The plan still gives it to K20, because the strict xfail marks must be removed for the fixed behaviour to pass, and the parity check then needs the rows changed in the same ticket. The start rule will hold T9.61 until T9.54 is done, or the person splits K20 out. The relayed user message ("Yes") answered the coordinator's question about claiming tickets: it asks nothing of this planner, and nothing was changed for it (TKT-19).

## 🧐 Assumptions

- The roadmap says "its rows of the parity checklist" without naming them. They are taken to be `board-refresh`, `tickets-sync` and `.claude/hooks/session/sync_branches.py`, the failing rows that match what the row delivers.
- [📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md) and [📏 BR-F5-16](../../specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md) are proposed, waiting for the owner's confirmation of their "(Proposed)" items. They are taken as written.
- The area of the ticket graph does not list the `sync-branches` hook (`src/hscaffold/module/rule/hook/`, which is in the area of T9.62), the board's command, the parity tests or `docs/technical/parity.md`. The changes to them that the criteria need are taken as part of the ticket.
- A module that starts `git` outside the folders of the area is converted too, since the first criterion of [📌 REQ-T03-09](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md) covers all of `src/hscaffold/`.
- No page says what the sync does with a behind work branch that holds uncommitted changes. The most conservative option is taken: the sync never discards or overwrites them, and leaves the branch as it is when a fast-forward would.
- No page says what a refresh does with the item of a page removed from the roadmap. The most conservative option is taken: it is neither deleted nor closed by the refresh.
- Relayed user message: the 'Yes' shown as the user request answered the coordinator's question about claiming eight tickets. It asks nothing of this planner, and the plan changes nothing for it (TKT-19).
- **File conflict:** docs/technical/parity.md is held by the open ticket T9.54 (planner facts). Criterion 12 needs three of its rows turned to `carried`. Once the features work, the strict xfail marks would XPASS, so the parity tests and the page must change in the same ticket. K20 therefore owns the page, and the start rule holds T9.61 until T9.54 is done. The person may instead approve a plan without K20 and move criterion 12 to a later ticket.
- The rule's ID is `git-command`. Its scanner is tests/convention/scanner/git/call.py, because scanner/lifecycle/ already holds five files. It flags a process-start call in a src/ file that holds the constant "git", and a list or tuple starting with "git", outside src/hscaffold/core/git/. MachineCheck runs a which-resolved path, which a static scan cannot see, so it is converted without the scanner catching it. REQ-T03-09's Tests section asks for a scan of modules that start a process named git; the scanner reads that statically.
- The row for the new rule in AGENT.md's first section is written by the test-writer K01, since tests/convention/test_agent_md.py requires it. No other part of AGENT.md changes.
- The credential to set (REQ-T03-09, criterion 5) is named as the Git host's credential, set with `hscaffold credentials set`, or a Git credential helper. It applies when Git's failure line says it could not read a username or password, that terminal prompts are disabled, or that authentication failed. No page lists those markers. They are Git's own English texts, which the C locale guarantees.
- The shared work branch is the branch checked out in the main checkout, when it is neither the main nor the development branch. That follows the parity row: 'a fast-forward of the checked-out branch to the development branch'. The fast-forward runs only with --rebase-live, the sync's mode, and never in a dry run.
- Uncommitted work during the sync, which TICKET.md settles conservatively: the fast-forward uses `merge --ff-only` with merge.autoStash=false. Git refuses to overwrite uncommitted work, and the refusal is reported as a skipped branch, never a failure.
- The sync-branches hook's default command is `hscaffold board prune --rebase-live`, the engine's console script looked up on the PATH where the hook runs. No page names the program. NO_COMMAND_MESSAGE is kept for an explicitly empty command, with a text that no longer says the verdicts do not exist yet.
- `hscaffold board refresh` is registered by CreateCommand beside `create`, because src/hscaffold/command/board/ already holds five Python files. Both call BoardCreation.create(), which UC-F6-01 calls 'the same command run again'.
- A changed item is one whose title, parent or blocked-by list differs from its record, since these make up its title and body. A new prerequisite of an existing ticket gets its blocked-by link. The engine passes no labels and never calls assign, unassign or remove_label, so what a person added stays. An item whose page left the roadmap is neither closed nor deleted, as TICKET.md says.
- The containers (src/hscaffold, src/hscaffold/command, src/hscaffold/core, src/hscaffold/model, src/hscaffold/module, tests, tests/e2e) have READMEs above other READMEs and no project of their own, so their READMEs are left to the run. src/hscaffold/core/git and src/hscaffold/command/board have no README.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K19](#k19) | 7 of 7 |
| 3 | [K15](#k15), [K18](#k18) | 2 of 2 |
| 4 | [K16](#k16), [K20](#k20) | 2 of 2 |
| 5 | [K17](#k17) | 1 of 1 |
| 6 | [K21](#k21) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Convention rule git-command: a test that fails on a module starting git outside core/git/ | 🧪 test-writer | none | [K10](#k10), [K11](#k11), [K19](#k19) |
| 1 | [K02](#k02) Tests of the core Git call: translated locale, UTF-8 names, no stdin, credential naming, caller untouched | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests that the setup and the rule backlog run Git through GitCommand | 🧪 test-writer | none | [K10](#k10), [K11](#k11) |
| 1 | [K04](#k04) Tests of the fast-forward of the shared work branch during the sync | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests of the sync-branches hook's default synchronisation command | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of the board refresh: changed items updated, new items linked, nothing twice, dry run silent | 🧪 test-writer | none | [K14](#k14), [K15](#k15), [K16](#k16) |
| 1 | [K07](#k07) Parity tests of the branch sync: remove the xfail marks of tickets-sync and sync_branches.py | 🧪 test-writer | none | [K12](#k12), [K13](#k13), [K20](#k20) |
| 1 | [K08](#k08) Parity test of the board refresh: remove the xfail mark of board-refresh | 🧪 test-writer | none | [K15](#k15), [K20](#k20) |
| 2 | [K09](#k09) GitProcess names the credential to set when Git would have prompted | 🐍 implementer | [K02](#k02) | none |
| 2 | [K10](#k10) Setup: git init and the Git check run through GitCommand | 🐍 implementer | [K01](#k01), [K03](#k03) | [K18](#k18) |
| 2 | [K11](#k11) Rule backlog: the file listing runs through GitProcess | 🐍 implementer | [K01](#k01), [K03](#k03) | [K18](#k18) |
| 2 | [K12](#k12) BranchForward and its use in the prune: the shared work branch follows the development branch | 🐍 implementer | [K04](#k04), [K07](#k07) | [K20](#k20), [K17](#k17) |
| 2 | [K13](#k13) The sync-branches hook starts hscaffold board prune --rebase-live by default | 🐍 implementer | [K05](#k05), [K07](#k07) | [K18](#k18), [K20](#k20) |
| 2 | [K14](#k14) BoardRegister.replaced: a register with one record replaced in place | 🐍 implementer | [K06](#k06) | [K15](#k15), [K17](#k17) |
| 2 | [K19](#k19) README of tests/convention: the git-command rule | 📝 doc-writer | [K01](#k01) | none |
| 3 | [K15](#k15) BoardCreation refreshes the items whose roadmap pages changed | 🐍 implementer | [K06](#k06), [K08](#k08), [K14](#k14) | [K16](#k16), [K20](#k20), [K17](#k17) |
| 3 | [K18](#k18) READMEs of module/setup and module/rule: Git through GitCommand, the sync hook's command | 📝 doc-writer | [K10](#k10), [K11](#k11), [K13](#k13) | none |
| 4 | [K16](#k16) hscaffold board refresh: the command beside board create | 🐍 implementer | [K06](#k06), [K15](#k15) | [K17](#k17), [K21](#k21) |
| 4 | [K20](#k20) Parity checklist: board-refresh, tickets-sync and sync_branches.py turn carried | 📝 doc-writer | [K07](#k07), [K08](#k08), [K12](#k12), [K13](#k13), [K15](#k15) | none |
| 5 | [K17](#k17) READMEs of module/board and model/module/board: the fast-forward and the refresh | 📝 doc-writer | [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16) | none |
| 6 | [K21](#k21) Manual: hscaffold board refresh in the board chapter | 📝 doc-writer | [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Convention rule git-command: a test that fails on a module starting git outside core/git/"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the core Git call: translated locale, UTF-8 names, no stdin, credential naming, caller untouched"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests that the setup and the rule backlog run Git through GitCommand"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the fast-forward of the shared work branch during the sync"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the sync-branches hook's default synchronisation command"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the board refresh: changed items updated, new items linked, nothing twice, dry run silent"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Parity tests of the branch sync: remove the xfail marks of tickets-sync and sync_branches.py"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Parity test of the board refresh: remove the xfail mark of board-refresh"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>GitProcess names the credential to set when Git would have prompted"]:::implementer
    K10["K10 · 🐍 implementer<br/>Setup: git init and the Git check run through GitCommand"]:::implementer
    K11["K11 · 🐍 implementer<br/>Rule backlog: the file listing runs through GitProcess"]:::implementer
    K12["K12 · 🐍 implementer<br/>BranchForward and its use in the prune: the shared work branch follows the development branch"]:::implementer
    K13["K13 · 🐍 implementer<br/>The sync-branches hook starts hscaffold board prune --rebase-live by default"]:::implementer
    K14["K14 · 🐍 implementer<br/>BoardRegister.replaced: a register with one record replaced in place"]:::implementer
    K19["K19 · 📝 doc-writer<br/>README of tests/convention: the git-command rule"]:::doc_writer
  end
  subgraph W3["Wave 3"]
    direction TB
    K15["K15 · 🐍 implementer<br/>BoardCreation refreshes the items whose roadmap pages changed"]:::implementer
    K18["K18 · 📝 doc-writer<br/>READMEs of module/setup and module/rule: Git through GitCommand, the sync hook's command"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K16["K16 · 🐍 implementer<br/>hscaffold board refresh: the command beside board create"]:::implementer
    K20["K20 · 📝 doc-writer<br/>Parity checklist: board-refresh, tickets-sync and sync_branches.py turn carried"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>READMEs of module/board and model/module/board: the fast-forward and the refresh"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K21["K21 · 📝 doc-writer<br/>Manual: hscaffold board refresh in the board chapter"]:::doc_writer
  end
  K02 --> K09
  K01 --> K10
  K03 --> K10
  K01 --> K11
  K03 --> K11
  K04 --> K12
  K07 --> K12
  K05 --> K13
  K07 --> K13
  K06 --> K14
  K01 --> K19
  K06 --> K15
  K08 --> K15
  K14 --> K15
  K10 --> K18
  K11 --> K18
  K13 --> K18
  K06 --> K16
  K15 --> K16
  K07 --> K20
  K08 --> K20
  K12 --> K20
  K13 --> K20
  K15 --> K20
  K12 --> K17
  K14 --> K17
  K15 --> K17
  K16 --> K17
  K16 --> K21
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Convention rule git-command: a test that fails on a module starting git outside core/git/

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/convention/scanner/git/call.py`
- `tests/convention/fixtures/git-command/src/hscaffold/pkg/clone.py.txt`
- `tests/convention/catalog/rule_catalog.py`
- `AGENT.md`
- `tests/convention/fixtures/clean/src/hscaffold/module/ticket/check/check.py.txt`

**Done when:** `uv run pytest tests/convention/test_broken_fixtures.py tests/convention/test_agent_md.py tests/convention/test_new_package.py -n 2` passes. `uv run pytest tests/convention/test_repository_conventions.py -n 2` fails only on git-command, naming src/hscaffold/module/setup/generation/repository/init.py and src/hscaffold/module/rule/pack/backlog/backlog.py.

**Brief:**

Write the convention rule that the first criterion of REQ-T03-09 asks for: 'a test fails on a module that starts git in any other way' than the one Git command class of core. Its Tests section reads: 'a convention test lists every module of src/hscaffold/ that starts a process named git and fails on one outside core/git/'. Specification: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09), and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).

Do:
1. Create tests/convention/scanner/git/call.py with GitCallScanner, built like tests/convention/scanner/lifecycle/process.py (ProcessScanner), whose STARTERS and OS_PREFIXES it copies. The folder scanner/lifecycle/ already holds five files, hence the new folder scanner/git/.
2. Create the broken fixture tests/convention/fixtures/git-command/src/hscaffold/pkg/clone.py.txt: one AsyncRunnable class, built like fixtures/process-runnable/src/hscaffold/pkg/probe.py.txt, whose run() starts asyncio.create_subprocess_exec("git", "clone", ...). It breaks git-command exactly once and no other rule: docstrings, logging before each raise, banners, imports and annotations as in probe.py.txt.
3. Register ConventionRule("git-command", GitCallScanner, "starts git outside GitCommand") in tests/convention/catalog/rule_catalog.py, beside process-runnable.
4. Add one row to the table of the first section of AGENT.md (above the '---' line), right after the process-runnable row: | `git-command` | Git calls (REQ-T03-09): `git` starts only through `GitCommand` of `core/git/` | `scanner/git/call.py` | `fixtures/git-command/` |. This is the only change to AGENT.md. tests/convention/test_agent_md.py checks it.
5. Run the scanner on the repository. The expected breaches are src/hscaffold/module/setup/generation/repository/init.py (its create_subprocess_exec) and src/hscaffold/module/rule/pack/backlog/backlog.py (GIT_LISTING). K10 and K11 fix them, so test_repository_conventions stays red on git-command until then. Report any other breach in your result. Refine the scanner only for a false positive (a node that starts no Git), never with an exemption list. AGENT.md, 'The convention tests', applies: fixtures/clean/ and a new empty package pass every rule.
The clean fixture tests/convention/fixtures/clean/src/hscaffold/module/ticket/check/check.py.txt starts Git itself (line 46, asyncio.create_subprocess_exec("git", "status", cwd=self.folder)), so the new rule rightly fails on it: change that call to asyncio.create_subprocess_exec("ruff", "check", cwd=self.folder) and its docstrings and logs to match, so that fixtures/clean/ breaks no rule again. Change nothing else in it.

Interface (the tests and the code meet on it): Module tests/convention/scanner/git/call.py (test code, no counterpart implementer):

class GitCallScanner(RuleScanner)   # from tests.convention.base.rule import RuleScanner
    """A Git call of ``src/`` starts only through ``GitCommand`` of ``core/git/`` (REQ-T03-09)."""
    ALLOWED: ClassVar[str] = "src/hscaffold/core/git/"
    PROGRAM: ClassVar[str] = "git"
    STARTERS: ClassVar[Dict[str, FrozenSet[str]]] = {"subprocess": {run, Popen, call, check_call, check_output, getoutput, getstatusoutput}, "asyncio": {create_subprocess_exec, create_subprocess_shell}, "os": {system, popen, startfile, posix_spawn, posix_spawnp}}   (as frozensets, the same as ProcessScanner)
    OS_PREFIXES: ClassVar[FrozenSet[str]] = frozenset({"spawn", "exec"})
    def breaches(self) -> List[str]

Rules of breaches():
- It reads self.source_files() only (src/), never tests/. It skips a file whose self.relative(path) starts with ALLOWED.
- (a) In a file that holds the string constant "git" outside a docstring, every process-start call (a STARTERS name, imported or as module.attribute, or an os exec*/spawn* call) is one breach.
- (b) Every list or tuple literal whose first element is the string constant "git" is one breach.
- Each breach is the string f"{self.where(path, node.lineno)} starts git outside GitCommand". The list is sorted.

Catalogue entry, in tests/convention/catalog/rule_catalog.py: ConventionRule("git-command", GitCallScanner, "starts git outside GitCommand").
Fixture: tests/convention/fixtures/git-command/src/hscaffold/pkg/clone.py.txt (one breach, of rule (a)).

### <a id="k02"></a>K02: Tests of the core Git call: translated locale, UTF-8 names, no stdin, credential naming, caller untouched

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/core/git/command/test_locale.py`
- `tests/core/git/process/test_credential.py`
- `tests/core/git/process/credential_server.py`

**Done when:** `uv run pytest tests/core/git/command/test_locale.py -n 2` passes on the current code. `uv run pytest tests/core/git/process/test_credential.py -n 2` fails only because GitProcess.CREDENTIAL_ACTION and CREDENTIAL_MARKERS are missing.

**Brief:**

Write the tests of criteria 2 to 6 of REQ-T03-09 against the core Git classes: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md (REQ-T08-03), docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63) and docs/specs/05-non-functional/platforms.md (NFR-PLAT-01). Use real Git, and the sample_repository fixture of tests/core/git/conftest.py. AGENT.md, 'Tests', applies: one Test class per file, sentence names, no unittest.mock, asyncio.run for coroutines.

1. tests/core/git/command/test_locale.py, class TestGitCommandLocale:
   - With LANG, LC_ALL and LC_MESSAGES set to fr_FR.UTF-8 and LANGUAGE=fr in os.environ (monkeypatch), and LC_ALL=fr_FR.UTF-8 also given as the caller's environment, a failing call (`rev-parse --verify no-such-ref-xyz`) gives SEGitError with the same cause as under the C locale.
   - GitCommand(...)._environment() holds LC_ALL=C, LANGUAGE=C and GIT_TERMINAL_PROMPT=0 over the process's and the caller's values, the caller's GIT_TERMINAL_PROMPT=1 included.
   - os.environ and the caller's dictionary are unchanged after a call (criterion 6).
   - `hash-object --stdin` through GitProcess().call returns the hash of the empty blob, e69de29bb2d1d6434b8b29ae775ad8c2e48c5391, so Git has no standard input.
   - A file named with non-ASCII characters (`café-ü.txt`), once added, is listed by `ls-files -z` through call_bytes with its UTF-8 bytes unchanged.
2. tests/core/git/process/credential_server.py, class CredentialServer: a stand-in HTTP server on 127.0.0.1, in a thread, that answers every request with 401 and `WWW-Authenticate: Basic realm="hscaffold-test"`.
3. tests/core/git/process/test_credential.py, class TestGitProcessCredential:
   - With GIT_CONFIG_GLOBAL=os.devnull and GIT_CONFIG_NOSYSTEM=1 set, and GIT_ASKPASS and SSH_ASKPASS removed (monkeypatch), `ls-remote <server url>` raises SEGitError within 10 seconds.
   - Its cause quotes Git's fatal line (it holds 'terminal prompts disabled' or 'could not read Username').
   - Its action equals GitProcess.CREDENTIAL_ACTION.
   - Another failure (an unknown reference) keeps the action GitProcess.ACTION.
   - Skip the test when the git executable is missing.
The credential tests fail until K09.

Interface (the tests and the code meet on it): Module src/hscaffold/core/git/process/process.py
class GitProcess (no base)
    GIT_TIMEOUT_S: ClassVar[int] = 120
    ACTION: ClassVar[str] = GitCommand.ACTION
    ERROR_PREFIXES: ClassVar[Tuple[str, ...]] = ("fatal:", "error:")
    CREDENTIAL_MARKERS: ClassVar[Tuple[str, ...]] = ("terminal prompts disabled", "could not read Username", "could not read Password", "Authentication failed")   # new
    CREDENTIAL_ACTION: ClassVar[str] = "Set the credential of the Git host with hscaffold credentials set, or give Git a credential helper, then run it again."   # new
    def __init__(self, executable: str = "git", logger: Optional[Logger] = None) -> None
    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str
    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes
    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]
    call and call_bytes raise SEGitError (from hscaffold.core.git.exception), whose attributes are cause and action:
    - cause == f"Git {sub_command} failed in {cwd}: {line}", where line is Git's first fatal:/error: line (else its first non-empty line), as today;
    - action == CREDENTIAL_ACTION when line holds any of CREDENTIAL_MARKERS (a case-sensitive substring), else ACTION;
    - the failure is logged at ERROR before the raise, and no credential and no URL user information is logged.
    SEGitError is also raised, with ACTION, when Git is missing, cannot start or times out.

Module src/hscaffold/core/git/command/command.py (unchanged)
class GitCommand(AsyncRunnable)
    ACTION: ClassVar[str]
    FIXED_ENVIRONMENT: ClassVar[Dict[str, str]] = {"GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C", "LANGUAGE": "C"}
    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None
    def _environment(self) -> Dict[str, str]   # {**os.environ, **environment, **FIXED_ENVIRONMENT}
    sub_command (property) -> str; exit_code: Optional[int]; stdout: bytes; stderr: bytes
    It starts `<executable> -c core.quotepath=false <arguments>` with stdin DEVNULL, through initialize/run/close and execute() of AsyncRunnable.

Module src/hscaffold/core/git/command/factory/factory.py (unchanged)
class GitCommandFactory(RunnableFactory[GitCommand]): __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None); def create(self) -> GitCommand

Test helper tests/core/git/process/credential_server.py
class CredentialServer: def __init__(self) -> None; def start(self) -> str (returns "http://127.0.0.1:&lt;port>/repo.git"); def stop(self) -> None. It answers every GET and POST with 401 and WWW-Authenticate: Basic realm="hscaffold-test".

### <a id="k03"></a>K03: Tests that the setup and the rule backlog run Git through GitCommand

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/core/git/recording_git.py`
- `tests/module/setup/generation/repository/test_environment.py`
- `tests/module/setup/check/machine/test_git.py`
- `tests/module/rule/pack/backlog/test_git.py`

**Done when:** `uv run pytest tests/module/setup/generation/repository/test_environment.py tests/module/setup/check/machine/test_git.py tests/module/rule/pack/backlog/test_git.py -n 2` runs and fails only on the conversions K10 and K11 make. RecordingGit works with the current RepositoryInit for its recording part.

**Brief:**

Three modules still start git by themselves: RepositoryInit (`git init` through asyncio.create_subprocess_exec), MachineCheck (`git --version` through MachineProbe) and RuleBacklogFile (`git ls-files` through EnforcerCommandRunFactory). Write the tests that prove they run Git through GitCommand once K10 and K11 convert them: the fixed environment, the `-c core.quotepath=false` prefix, and the UTF-8 names. Specification: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09, criteria 1, 2 and 4) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).

1. tests/core/git/recording_git.py, class RecordingGit: a stand-in git executable, described in the interface, that records each call and then runs the real Git. Tests that use it skip on win32 (pytest.mark.skipif) and when git is missing. It is a real program, not a mock (AGENT.md, Tests).
2. tests/module/setup/generation/repository/test_environment.py, class TestRepositoryInitEnvironment:
   - RepositoryInit(tmp_path / "project", executable=str(recording.install())).execute() records one call, whose arguments are ["-c", "core.quotepath=false", "init"], with LC_ALL "C", LANGUAGE "C" and GIT_TERMINAL_PROMPT "0".
   - created is True, and the folder holds .git.
3. tests/module/setup/check/machine/test_git.py, class TestMachineCheckGit:
   - MachineCheck(folder, probe, environment={"PATH": str(recording folder)}).check() records a call whose arguments are ["-c", "core.quotepath=false", "--version"], with LC_ALL "C" and GIT_TERMINAL_PROMPT "0".
   - The "Git" result is OK, its detail starting "git version".
   - Build the probe as tests/module/setup/check/machine/test_check.py does.
4. tests/module/rule/pack/backlog/test_git.py, class TestRuleBacklogGit:
   - In a Git repository holding a tracked `café.py` and an untracked `ünïcode.md`, RuleBacklogFile(root, git=GitProcess(executable=str(recording.install()))).project_files(config) lists both names, with their UTF-8 text unchanged.
   - The recorded call's arguments are ["-c", "core.quotepath=false", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], with LC_ALL "C".
   - Build the config with the helpers of tests/module/rule/pack/backlog/helpers.py.
That folder then holds five Python files, the limit (AGENT.md, File shape). These tests fail until K10 and K11.

Interface (the tests and the code meet on it): Test helper tests/core/git/recording_git.py
class RecordingGit
    def __init__(self, folder: Path) -> None
    def install(self) -> Path
    - It writes folder/"git", an executable Python script (shebang sys.executable, mode 0o755). The script appends one JSON line per call to folder/"calls.jsonl", with the keys "arguments" (sys.argv[1:]), "LC_ALL", "LANGUAGE" and "GIT_TERMINAL_PROMPT" (each a str or null), then runs the real Git (shutil.which("git") resolved at install time, never folder/git) with the same arguments, stdin, stdout and stderr, and exits with its code.
    - It returns the script's path.
    def calls(self) -> List[Dict[str, JsonValue]]   # the recorded lines, in order; [] when none

Module src/hscaffold/module/setup/generation/repository/init.py
class RepositoryInit(AsyncRunnable)
    GIT_FOLDER: ClassVar[str] = ".git"; ALREADY_REPOSITORY: ClassVar[str]; GIT_TIMEOUT_S: ClassVar[int] = 60; ACTION: ClassVar[str]   (unchanged)
    def __init__(self, project_root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None   (unchanged)
    attributes project_root, executable, existing (bool), reason (Optional[str]) and created (bool), unchanged; `process` is replaced by `command: Optional[GitCommand]`, None until run() builds it
    async def initialize(self) -> None   (unchanged)
    async def run(self) -> None: unless existing, builds GitCommandFactory(self.executable, ["init"], self.project_root, self.GIT_TIMEOUT_S).create() into self.command and awaits its execute().
        Raises SERepositoryInitGitFailed (hscaffold.module.setup.generation.repository.exception):
        - from SEGitError when Git is missing, cannot start or times out, with a cause naming the folder and ACTION;
        - when exit_code != 0, with cause f"Git cannot initialise {project_root}: {first non-empty stderr line}" and ACTION.
        On success created = True.
    async def close(self) -> None: stops nothing of its own (GitCommand.execute closes its process), safe when run() never started.

Module src/hscaffold/module/setup/check/machine/machine.py
class MachineCheck (no base)
    GIT_EXECUTABLE: ClassVar[str] = "git"; VERSION_TIMEOUT_S: ClassVar[int] = 10   (unchanged)
    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None   (unchanged)
    async def check(self) -> List[CheckResult]   (unchanged)
    async def _git(self) -> CheckResult
    - path = shutil.which(GIT_EXECUTABLE, path=environment PATH); None gives FAIL "not found".
    - Else it runs GitCommandFactory(path, ["--version"], &lt;self.folder or its nearest existing parent>, VERSION_TIMEOUT_S).create().execute().
    - SEGitError, exit_code != 0 or an empty stdout give FAIL "not found", with a WARNING.
    - Else it gives OK, with detail = stdout decoded as UTF-8 (errors "replace") and stripped.

Module src/hscaffold/module/rule/pack/backlog/backlog.py
class RuleBacklogFile (no base)
    GIT_LISTING: ClassVar[List[str]] = ["ls-files", "--cached", "--others", "--exclude-standard", "-z"]   # no "git" any more
    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None   # new attribute git (GitProcess), GitProcess() when None
    async def project_files(self, config: HarnessConfig) -> List[str]   (unchanged signature)
    - It lists through await self.git.call_bytes(list(GIT_LISTING), self.root) and decodes the output strictly as UTF-8.
    - SEGitError, a UnicodeDecodeError or an output that does not end in NUL make it walk the folders, with a WARNING, as today.
    The other public methods (path, read, render, in_scope, breaking, review) are unchanged.

Used unchanged: GitProcess(executable: str = "git", logger=None) of hscaffold.core.git.process.process; GitCommandFactory(executable, arguments, cwd, timeout_s, environment=None).create() -> GitCommand of hscaffold.core.git.command.factory.factory; GitCommand.exit_code, stdout and stderr; SEGitError of hscaffold.core.git.exception.

### <a id="k04"></a>K04: Tests of the fast-forward of the shared work branch during the sync

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/board/branch/forward/test_forward.py`
- `tests/module/board/branch/prune/test_forward.py`

**Done when:** `uv run pytest tests/module/board/branch/forward/test_forward.py tests/module/board/branch/prune/test_forward.py -n 2` runs and fails only because BranchForward and its use in BranchPrune are missing.

**Brief:**

Write the tests of the fast-forward that the sync adds. With --rebase-live, the prune brings the checked-out shared work branch up to the development branch when it holds no commit of its own (criteria 7 and 8 of TICKET.md). Specifications:
- docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01, the sync-branches row);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);
- docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05);
- docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63);
- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-01: a second run changes nothing).
Use real Git repositories with a bare origin, built as tests/e2e/parity/git/conftest.py builds `project`. The fixtures of tests/module/board/branch/ (prune, repository, survey) show the local helpers. Set GIT_CONFIG_GLOBAL=os.devnull and GIT_CONFIG_NOSYSTEM=1.

1. tests/module/board/branch/forward/test_forward.py, class TestBranchForward, on BranchForward directly:
   - A clean feature/tickets, behind develop and with no commit of its own, is fast-forwarded: HEAD == rev-parse develop, a FORWARDED line is printed, and the result is True.
   - A branch that holds a commit of its own keeps its tip, and an OWN_COMMITS line is printed.
   - On develop or main (in protected), or with a detached HEAD, nothing moves, and the refs of every branch are identical before and after.
   - A branch already at develop prints CURRENT.
   - An uncommitted change to a file the fast-forward would touch is kept byte for byte: the tip is unchanged and REFUSED is printed.
   - An uncommitted change to a file the fast-forward does not touch survives the fast-forward unchanged.
   - A second run changes no ref.
2. tests/module/board/branch/prune/test_forward.py, class TestBranchPruneForward, on BranchPrune(root, rebase_live=True, console=...).prune():
   - The checked-out feature/tickets with no commit of its own ends at develop and still exists; the exit code is SUCCESS.
   - main and develop never move, locally or on origin.
   - With dry_run=True no ref moves.
   - Without rebase_live the branch is not fast-forwarded.
   The prune folder then holds five Python files, the limit.
These tests fail until K12.

Interface (the tests and the code meet on it): Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)
class BranchForward (no base)
    FORWARDED: ClassVar[str] = "Fast-forwarded {branch} to {base}."
    CURRENT: ClassVar[str] = "{branch} already holds {base}."
    OWN_COMMITS: ClassVar[str] = "Left {branch} as it is: it holds commits of its own."
    REFUSED: ClassVar[str] = "Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work."
    SETTINGS: ClassVar[List[str]] = ["-c", "merge.autoStash=false"]
    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)
    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool
    Behaviour, in repository.root through repository.git (a GitProcess):
    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**
    - await repository.ancestor(base_reference, "HEAD") is True: CURRENT line (LineKind.INFORMATION), True.
    - await repository.ancestor("HEAD", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.
    - Else `[*SETTINGS, "merge", "--ff-only", "--no-edit", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.
    - SEGitError (Git missing or timed out): WARNING log, returns False.
    - Never reset, rebase, stash, push, or checkout -f.
    Lines go through console.line(kind, template.format(branch=branch, base=base)).

Module src/hscaffold/module/board/branch/prune/prune.py
class BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)
    async def prune(self) -> ExitCode
    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.
    - **The branch checked out in the main checkout is never deleted by the prune.**
    - A dry run moves nothing.

Module src/hscaffold/module/rule/hook/guard/branch/branch.py
class SyncBranchesHook(Hook)
    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = "board"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)
    COMMAND: ClassVar[Tuple[str, ...]] = ("hscaffold", "board", "prune", "--rebase-live")   # new
    NO_COMMAND_MESSAGE: ClassVar[str] = "The branches were not synchronised: no synchronisation command is set."   # new text
    FAILED_MESSAGE: ClassVar[str] = "The branches could not be synchronised."   (unchanged)
    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)
    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision
    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].
    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].
    - It returns at once, never waiting for the child.

Used unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, "claude-code", HookMode.LOCAL).

### <a id="k05"></a>K05: Tests of the sync-branches hook's default synchronisation command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/rule/hook/guard/branch/test_branch.py`

**Done when:** `uv run pytest tests/module/rule/hook/guard/branch/test_branch.py -n 2` runs and fails only on the default command and the new message that K13 adds.

**Brief:**

Update the tests of SyncBranchesHook: by default it now starts the engine's synchronisation, `hscaffold board prune --rebase-live`, in the background (criterion 9 of TICKET.md). Specifications: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01: sync-branches 'Prunes and rebases the local branches in the background, fast-forwards the shared work branch...'), docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05), docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).

In tests/module/rule/hook/guard/branch/test_branch.py (class TestSyncBranchesHook):
- Replace test_without_a_command_the_hook_allows_and_says_the_verdicts_do_not_exist_yet with test_by_default_the_hook_prunes_and_rebases_the_live_branches. It asserts SyncBranchesHook().command == ["hscaffold", "board", "prune", "--rebase-live"] and SyncBranchesHook.COMMAND == ("hscaffold", "board", "prune", "--rebase-live"), and calls no decide().
- Add test_an_empty_command_allows_and_says_none_is_set: SyncBranchesHook(command=[]) gives ALLOW with exactly [SyncBranchesHook.NO_COMMAND_MESSAGE], and the folder stays empty.
- Keep the other tests (the background run returning at once, silent child output, the unstartable command) unchanged.
The new tests fail until K13.

Interface (the tests and the code meet on it): Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)
class BranchForward (no base)
    FORWARDED: ClassVar[str] = "Fast-forwarded {branch} to {base}."
    CURRENT: ClassVar[str] = "{branch} already holds {base}."
    OWN_COMMITS: ClassVar[str] = "Left {branch} as it is: it holds commits of its own."
    REFUSED: ClassVar[str] = "Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work."
    SETTINGS: ClassVar[List[str]] = ["-c", "merge.autoStash=false"]
    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)
    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool
    Behaviour, in repository.root through repository.git (a GitProcess):
    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**
    - await repository.ancestor(base_reference, "HEAD") is True: CURRENT line (LineKind.INFORMATION), True.
    - await repository.ancestor("HEAD", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.
    - Else `[*SETTINGS, "merge", "--ff-only", "--no-edit", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.
    - SEGitError (Git missing or timed out): WARNING log, returns False.
    - Never reset, rebase, stash, push, or checkout -f.
    Lines go through console.line(kind, template.format(branch=branch, base=base)).

Module src/hscaffold/module/board/branch/prune/prune.py
class BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)
    async def prune(self) -> ExitCode
    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.
    - **The branch checked out in the main checkout is never deleted by the prune.**
    - A dry run moves nothing.

Module src/hscaffold/module/rule/hook/guard/branch/branch.py
class SyncBranchesHook(Hook)
    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = "board"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)
    COMMAND: ClassVar[Tuple[str, ...]] = ("hscaffold", "board", "prune", "--rebase-live")   # new
    NO_COMMAND_MESSAGE: ClassVar[str] = "The branches were not synchronised: no synchronisation command is set."   # new text
    FAILED_MESSAGE: ClassVar[str] = "The branches could not be synchronised."   (unchanged)
    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)
    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision
    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].
    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].
    - It returns at once, never waiting for the child.

Used unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, "claude-code", HookMode.LOCAL).

### <a id="k06"></a>K06: Tests of the board refresh: changed items updated, new items linked, nothing twice, dry run silent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14), [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/board/board/creation/refresh/test_refresh.py`
- `tests/module/board/board/creation/stand_in_tool.py`
- `tests/model/module/board/register/test_register.py`
- `tests/command/board/test_create.py`

**Done when:** `uv run pytest tests/module/board/board/creation tests/model/module/board/register/test_register.py tests/command/board/test_create.py -n 2` runs, the existing tests still pass, and only the new refresh tests fail.

**Brief:**

Write the tests of `hscaffold board refresh` (criteria 10 and 11 of TICKET.md). Specifications:
- docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01, alternative flow 3a: 'creates the new items and links, updates every item whose title or body differs from the pages, and keeps the labels and assignees a person added');
- docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05);
- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-01);
- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19).

1. tests/module/board/board/creation/stand_in_tool.py: update_item(tool_id, title, body, labels) stores the item with the new title (model_copy(update={"title": title})), keeps its other fields, records the call as the helper records its other write calls, and returns it. Keep every existing test of tests/module/board/board/creation/ passing.
2. tests/module/board/board/creation/refresh/test_refresh.py, class TestBoardRefresh. The creation folder already holds five Python files, hence the sub-folder. Use its conftest fixtures and tests/module/board/board/sample_roadmap.py.
   - After a create, a ticket title changed in a phase page gives one update_item call, with title "T1.01 &lt;new title>". The board file's record carries the new title with the same tool id; updated == 1, created == 0, and the UPDATED_LINE is printed.
   - A ticket added to the roadmap is created and linked to its epic, and to a registered prerequisite as blocked-by.
   - A changed blocked-by adds the new blocked-by link.
   - Labels and assignees set on the stand-in item stay: no assign, unassign or remove_label call.
   - A second refresh calls no write operation: updated == 0 and created == 0.
   - --dry-run (dry_run=True) makes no write call and leaves the board file byte for byte; DRY_RUN_UPDATE_LINE is printed when an item would be updated.
   - A registered item whose page left the roadmap is neither updated, closed nor removed from the board file.
3. tests/model/module/board/register/test_register.py: add tests of BoardRegister.replaced. It replaces in place (same position, url kept), gives a register equal to the original when the roadmap id is unknown, and leaves the original unchanged.
4. tests/command/board/test_create.py: `board --help` lists refresh, `board refresh --help` shows --dry-run, and with no tool `board refresh` exits 0 and writes no board file, as the create tests do.
The tests fail until K14, K15 and K16.

Interface (the tests and the code meet on it): Module src/hscaffold/model/module/board/register/register.py
class BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])
    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)
    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)
    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)
    def replaced(self, record: BoardRecord) -> BoardRegister   # new
    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.
    - When no item has that roadmap_id, the new register equals self.
    - It raises nothing of its own, logs nothing, and the model validators still run.

Module src/hscaffold/module/board/board/creation/creation.py
class BoardCreation(BoardFlow) (existing)
    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked
    UPDATED_LINE: ClassVar[str] = "Updated {updated} items whose roadmap pages changed."   # new
    DRY_RUN_UPDATE_LINE: ClassVar[str] = "Dry run: {updated} items would be updated, and nothing was written."   # new
    updated (int)   # new, 0 at construction
    def create(self) -> ExitCode (same Raises as today), after creating the missing records:
    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.
    - For each, adapter.update_item(registered.tool_id, f"{record.roadmap_id} {record.title}", self._body(record), []) is called.
    - A Degradation is printed as a WARNING line, and the registered record stays.
    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.
    - On success, register.replaced(record.model_copy(update={"tool_id": registered.tool_id, "url": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.
    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.
    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.
    - A registered record absent from the roadmap is neither updated, closed nor removed.
    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.
    - A second run gives updated == 0 and created == 0.
    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]

Module src/hscaffold/command/board/create.py
class CreateCommand(LifecycleCommand)
    NAME = "create"; HELP; DRY_RUN_HELP   (unchanged)
    REFRESH_NAME: ClassVar[str] = "refresh"   # new
    REFRESH_HELP: ClassVar[str] = "Create the new items of the roadmap and update those whose pages changed, keeping what a person added."   # new
    def register(self, app: typer.Typer) -> None   # registers "create" (self.create) and "refresh" (self.refresh)
    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option("--dry-run", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic

Test helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:
    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.

Used unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.

### <a id="k07"></a>K07: Parity tests of the branch sync: remove the xfail marks of tickets-sync and sync_branches.py

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/git/test_branch.py`

**Done when:** `uv run pytest tests/e2e/parity/git/test_branch.py -n 2` runs with no xfail mark left in the file, and fails only on the two tests K12 and K13 make pass.

**Brief:**

Criterion 12 of TICKET.md asks for the parity rows tickets-sync and .claude/hooks/session/sync_branches.py to be carried, with their xfail marks removed. Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19), docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63), docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16) and docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05).

In tests/e2e/parity/git/test_branch.py (class TestBranchParity):
- Remove the @pytest.mark.xfail of test_the_checkout_with_no_commit_of_its_own_follows_the_development_branch, and assert also that the prune's exit code is ExitCode.SUCCESS and that develop did not move.
- Remove the @pytest.mark.xfail of test_a_session_start_synchronises_the_branches. Keep its assertions: exit SUCCESS, and NO_COMMAND_MESSAGE absent.
- Keep the docstrings that name the parity rows. Remove the pytest import if nothing uses it any more.
The page docs/technical/parity.md changes in K20, not here. Both tests fail until K12 and K13.

Interface (the tests and the code meet on it): Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)
class BranchForward (no base)
    FORWARDED: ClassVar[str] = "Fast-forwarded {branch} to {base}."
    CURRENT: ClassVar[str] = "{branch} already holds {base}."
    OWN_COMMITS: ClassVar[str] = "Left {branch} as it is: it holds commits of its own."
    REFUSED: ClassVar[str] = "Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work."
    SETTINGS: ClassVar[List[str]] = ["-c", "merge.autoStash=false"]
    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)
    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool
    Behaviour, in repository.root through repository.git (a GitProcess):
    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**
    - await repository.ancestor(base_reference, "HEAD") is True: CURRENT line (LineKind.INFORMATION), True.
    - await repository.ancestor("HEAD", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.
    - Else `[*SETTINGS, "merge", "--ff-only", "--no-edit", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.
    - SEGitError (Git missing or timed out): WARNING log, returns False.
    - Never reset, rebase, stash, push, or checkout -f.
    Lines go through console.line(kind, template.format(branch=branch, base=base)).

Module src/hscaffold/module/board/branch/prune/prune.py
class BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)
    async def prune(self) -> ExitCode
    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.
    - **The branch checked out in the main checkout is never deleted by the prune.**
    - A dry run moves nothing.

Module src/hscaffold/module/rule/hook/guard/branch/branch.py
class SyncBranchesHook(Hook)
    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = "board"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)
    COMMAND: ClassVar[Tuple[str, ...]] = ("hscaffold", "board", "prune", "--rebase-live")   # new
    NO_COMMAND_MESSAGE: ClassVar[str] = "The branches were not synchronised: no synchronisation command is set."   # new text
    FAILED_MESSAGE: ClassVar[str] = "The branches could not be synchronised."   (unchanged)
    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)
    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision
    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].
    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].
    - It returns at once, never waiting for the child.

Used unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, "claude-code", HookMode.LOCAL).

### <a id="k08"></a>K08: Parity test of the board refresh: remove the xfail mark of board-refresh

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/e2e/parity/git/test_board.py`
- `tests/module/board/move/stand_in_tool.py`

**Done when:** `uv run pytest tests/e2e/parity/git/test_board.py tests/module/board/move tests/module/board/sync -n 2` runs with no xfail mark left in test_board.py, and fails only on test_a_title_changed_in_the_roadmap_reaches_the_board.

**Brief:**

Criterion 12 of TICKET.md asks for the parity row board-refresh to be carried, with its xfail mark removed. Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19), docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01) and docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05).

1. tests/module/board/move/stand_in_tool.py: update_item(tool_id, title, body, labels) stores the found item with the new title (self.items[tool_id] = item.model_copy(update={"title": title})), keeps its column, labels and assignee, and returns it. Keep every test that uses this helper passing: tests/module/board/move/, tests/module/board/sync/ and tests/e2e/parity/git/.
2. tests/e2e/parity/git/test_board.py: remove the @pytest.mark.xfail of test_a_title_changed_in_the_roadmap_reaches_the_board and keep its body. Add an assertion that the column BoardSync gave T1.01 is unchanged by the refresh. Remove the pytest import if nothing uses it any more.
The page docs/technical/parity.md changes in K20. The test fails until K15.

Interface (the tests and the code meet on it): Module src/hscaffold/model/module/board/register/register.py
class BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])
    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)
    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)
    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)
    def replaced(self, record: BoardRecord) -> BoardRegister   # new
    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.
    - When no item has that roadmap_id, the new register equals self.
    - It raises nothing of its own, logs nothing, and the model validators still run.

Module src/hscaffold/module/board/board/creation/creation.py
class BoardCreation(BoardFlow) (existing)
    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked
    UPDATED_LINE: ClassVar[str] = "Updated {updated} items whose roadmap pages changed."   # new
    DRY_RUN_UPDATE_LINE: ClassVar[str] = "Dry run: {updated} items would be updated, and nothing was written."   # new
    updated (int)   # new, 0 at construction
    def create(self) -> ExitCode (same Raises as today), after creating the missing records:
    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.
    - For each, adapter.update_item(registered.tool_id, f"{record.roadmap_id} {record.title}", self._body(record), []) is called.
    - A Degradation is printed as a WARNING line, and the registered record stays.
    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.
    - On success, register.replaced(record.model_copy(update={"tool_id": registered.tool_id, "url": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.
    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.
    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.
    - A registered record absent from the roadmap is neither updated, closed nor removed.
    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.
    - A second run gives updated == 0 and created == 0.
    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]

Module src/hscaffold/command/board/create.py
class CreateCommand(LifecycleCommand)
    NAME = "create"; HELP; DRY_RUN_HELP   (unchanged)
    REFRESH_NAME: ClassVar[str] = "refresh"   # new
    REFRESH_HELP: ClassVar[str] = "Create the new items of the roadmap and update those whose pages changed, keeping what a person added."   # new
    def register(self, app: typer.Typer) -> None   # registers "create" (self.create) and "refresh" (self.refresh)
    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option("--dry-run", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic

Test helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:
    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.

Used unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.

### <a id="k09"></a>K09: GitProcess names the credential to set when Git would have prompted

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/git/process/process.py`

**Done when:** `uv run pytest tests/core/git -n 2` passes, and `uv run ruff check src/hscaffold/core/git` and `uv run mypy src/hscaffold/core/git` are clean.

**Brief:**

Implement criterion 5 of REQ-T03-09 in core: a Git call that would ask for a credential fails at once (GIT_TERMINAL_PROMPT=0 already does that) with Git's message, and the engine names the credential to set. Specifications: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md (REQ-T08-03) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).

In src/hscaffold/core/git/process/process.py:
- Add CREDENTIAL_MARKERS and CREDENTIAL_ACTION, as the interface gives them.
- call_bytes picks the action, CREDENTIAL_ACTION or ACTION, from the failure line that _first_line already gives. Add a private helper _action(self, line: str) -> str, with a DEBUG log.
- Document both ClassVars under Attributes:, and record the behaviour under Notes:.
- Never log the failure line itself, since it may quote a URL; keep logging the sub-command, the folder and the exit code.
GitCommand stays unchanged. Follow AGENT.md: banners, Google docstrings, the exception-and-log-messages skill for the raise, and British English.

Interface (the tests and the code meet on it): Module src/hscaffold/core/git/process/process.py
class GitProcess (no base)
    GIT_TIMEOUT_S: ClassVar[int] = 120
    ACTION: ClassVar[str] = GitCommand.ACTION
    ERROR_PREFIXES: ClassVar[Tuple[str, ...]] = ("fatal:", "error:")
    CREDENTIAL_MARKERS: ClassVar[Tuple[str, ...]] = ("terminal prompts disabled", "could not read Username", "could not read Password", "Authentication failed")   # new
    CREDENTIAL_ACTION: ClassVar[str] = "Set the credential of the Git host with hscaffold credentials set, or give Git a credential helper, then run it again."   # new
    def __init__(self, executable: str = "git", logger: Optional[Logger] = None) -> None
    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str
    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes
    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]
    call and call_bytes raise SEGitError (from hscaffold.core.git.exception), whose attributes are cause and action:
    - cause == f"Git {sub_command} failed in {cwd}: {line}", where line is Git's first fatal:/error: line (else its first non-empty line), as today;
    - action == CREDENTIAL_ACTION when line holds any of CREDENTIAL_MARKERS (a case-sensitive substring), else ACTION;
    - the failure is logged at ERROR before the raise, and no credential and no URL user information is logged.
    SEGitError is also raised, with ACTION, when Git is missing, cannot start or times out.

Module src/hscaffold/core/git/command/command.py (unchanged)
class GitCommand(AsyncRunnable)
    ACTION: ClassVar[str]
    FIXED_ENVIRONMENT: ClassVar[Dict[str, str]] = {"GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C", "LANGUAGE": "C"}
    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None
    def _environment(self) -> Dict[str, str]   # {**os.environ, **environment, **FIXED_ENVIRONMENT}
    sub_command (property) -> str; exit_code: Optional[int]; stdout: bytes; stderr: bytes
    It starts `<executable> -c core.quotepath=false <arguments>` with stdin DEVNULL, through initialize/run/close and execute() of AsyncRunnable.

Module src/hscaffold/core/git/command/factory/factory.py (unchanged)
class GitCommandFactory(RunnableFactory[GitCommand]): __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None); def create(self) -> GitCommand

Test helper tests/core/git/process/credential_server.py
class CredentialServer: def __init__(self) -> None; def start(self) -> str (returns "http://127.0.0.1:&lt;port>/repo.git"); def stop(self) -> None. It answers every GET and POST with 401 and WWW-Authenticate: Basic realm="hscaffold-test".

### <a id="k10"></a>K10: Setup: git init and the Git check run through GitCommand

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01), [K03](#k03) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/generation/repository/init.py`
- `src/hscaffold/module/setup/check/machine/machine.py`
- `tests/module/setup/generation/repository/factory/test_factory.py`
- `tests/module/setup/generation/repository/test_init.py`

**Done when:** `uv run pytest tests/module/setup/generation/repository tests/module/setup/check/machine -n 2` passes. `uv run pytest tests/convention/test_repository_conventions.py -n 2` no longer names src/hscaffold/module/setup/. `uv run ruff check src/hscaffold/module/setup` and `uv run mypy src/hscaffold/module/setup` are clean.

**Brief:**

Convert the two Git calls of the setup module to the one Git command class of core, as REQ-T03-09 requires: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).

- RepositoryInit (src/hscaffold/module/setup/generation/repository/init.py) builds a GitCommand through GitCommandFactory and executes it, in place of asyncio.create_subprocess_exec. It maps SEGitError and a non-zero exit code to SERepositoryInitGitFailed as the interface says. The process attribute and the killing in close() go: GitCommand.execute closes its own process. It keeps never committing and never adding a remote (UC-F1-07, D10).
- MachineCheck._git (src/hscaffold/module/setup/check/machine/machine.py) runs `--version` through GitCommandFactory, with the executable found by shutil.which, in place of MachineProbeFactory. MachineProbe stays for whatever else uses it.
- Update the Attributes: and Notes: of both docstrings.
- Existing tests to keep passing: tests/module/setup/generation/repository/, tests/module/setup/check/machine/ and tests/module/setup/ (init flows).
- After this task, the git-command rule of K01 no longer names init.py.
AGENT.md applies: Lifecycle and factories (a runnable built only by its factory), logging at ERROR before each raise, Google docstrings and banners.

Interface (the tests and the code meet on it): Test helper tests/core/git/recording_git.py
class RecordingGit
    def __init__(self, folder: Path) -> None
    def install(self) -> Path
    - It writes folder/"git", an executable Python script (shebang sys.executable, mode 0o755). The script appends one JSON line per call to folder/"calls.jsonl", with the keys "arguments" (sys.argv[1:]), "LC_ALL", "LANGUAGE" and "GIT_TERMINAL_PROMPT" (each a str or null), then runs the real Git (shutil.which("git") resolved at install time, never folder/git) with the same arguments, stdin, stdout and stderr, and exits with its code.
    - It returns the script's path.
    def calls(self) -> List[Dict[str, JsonValue]]   # the recorded lines, in order; [] when none

Module src/hscaffold/module/setup/generation/repository/init.py
class RepositoryInit(AsyncRunnable)
    GIT_FOLDER: ClassVar[str] = ".git"; ALREADY_REPOSITORY: ClassVar[str]; GIT_TIMEOUT_S: ClassVar[int] = 60; ACTION: ClassVar[str]   (unchanged)
    def __init__(self, project_root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None   (unchanged)
    attributes project_root, executable, existing (bool), reason (Optional[str]) and created (bool), unchanged; `process` is replaced by `command: Optional[GitCommand]`, None until run() builds it
    async def initialize(self) -> None   (unchanged)
    async def run(self) -> None: unless existing, builds GitCommandFactory(self.executable, ["init"], self.project_root, self.GIT_TIMEOUT_S).create() into self.command and awaits its execute().
        Raises SERepositoryInitGitFailed (hscaffold.module.setup.generation.repository.exception):
        - from SEGitError when Git is missing, cannot start or times out, with a cause naming the folder and ACTION;
        - when exit_code != 0, with cause f"Git cannot initialise {project_root}: {first non-empty stderr line}" and ACTION.
        On success created = True.
    async def close(self) -> None: stops nothing of its own (GitCommand.execute closes its process), safe when run() never started.

Module src/hscaffold/module/setup/check/machine/machine.py
class MachineCheck (no base)
    GIT_EXECUTABLE: ClassVar[str] = "git"; VERSION_TIMEOUT_S: ClassVar[int] = 10   (unchanged)
    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None   (unchanged)
    async def check(self) -> List[CheckResult]   (unchanged)
    async def _git(self) -> CheckResult
    - path = shutil.which(GIT_EXECUTABLE, path=environment PATH); None gives FAIL "not found".
    - Else it runs GitCommandFactory(path, ["--version"], &lt;self.folder or its nearest existing parent>, VERSION_TIMEOUT_S).create().execute().
    - SEGitError, exit_code != 0 or an empty stdout give FAIL "not found", with a WARNING.
    - Else it gives OK, with detail = stdout decoded as UTF-8 (errors "replace") and stripped.

Module src/hscaffold/module/rule/pack/backlog/backlog.py
class RuleBacklogFile (no base)
    GIT_LISTING: ClassVar[List[str]] = ["ls-files", "--cached", "--others", "--exclude-standard", "-z"]   # no "git" any more
    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None   # new attribute git (GitProcess), GitProcess() when None
    async def project_files(self, config: HarnessConfig) -> List[str]   (unchanged signature)
    - It lists through await self.git.call_bytes(list(GIT_LISTING), self.root) and decodes the output strictly as UTF-8.
    - SEGitError, a UnicodeDecodeError or an output that does not end in NUL make it walk the folders, with a WARNING, as today.
    The other public methods (path, read, render, in_scope, breaking, review) are unchanged.

Used unchanged: GitProcess(executable: str = "git", logger=None) of hscaffold.core.git.process.process; GitCommandFactory(executable, arguments, cwd, timeout_s, environment=None).create() -> GitCommand of hscaffold.core.git.command.factory.factory; GitCommand.exit_code, stdout and stderr; SEGitError of hscaffold.core.git.exception.

### <a id="k11"></a>K11: Rule backlog: the file listing runs through GitProcess

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01), [K03](#k03) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/pack/backlog/backlog.py`

**Done when:** `uv run pytest tests/module/rule/pack/backlog -n 2` passes. `uv run pytest tests/convention/test_repository_conventions.py -n 2` no longer names src/hscaffold/module/rule/. `uv run ruff check src/hscaffold/module/rule/pack` and `uv run mypy src/hscaffold/module/rule/pack` are clean.

**Brief:**

Convert the `git ls-files` of RuleBacklogFile from EnforcerCommandRunFactory to GitProcess, as REQ-T03-09 requires: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09, criteria 1, 2 and 4) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).

- In src/hscaffold/module/rule/pack/backlog/backlog.py, add the git parameter (before logger) and its attribute, as the interface says.
- Drop "git" from GIT_LISTING.
- _listed_by_git calls await self.git.call_bytes(list(self.GIT_LISTING), self.root). It catches SEGitError, and a UnicodeDecodeError from a strict UTF-8 decode, and walks the folders with the same WARNING lines as today. The NUL-ending check stays.
- Remove the imports of EnforcerCommandRunFactory and SERuleEnforcerRunError if nothing else uses them.
- Update the Notes: of the class docstring (Git runs through GitProcess).
- Existing tests to keep passing: tests/module/rule/pack/backlog/ and tests/module/rule/.
- After this task, the git-command rule of K01 no longer names backlog.py.
AGENT.md applies.

Interface (the tests and the code meet on it): Test helper tests/core/git/recording_git.py
class RecordingGit
    def __init__(self, folder: Path) -> None
    def install(self) -> Path
    - It writes folder/"git", an executable Python script (shebang sys.executable, mode 0o755). The script appends one JSON line per call to folder/"calls.jsonl", with the keys "arguments" (sys.argv[1:]), "LC_ALL", "LANGUAGE" and "GIT_TERMINAL_PROMPT" (each a str or null), then runs the real Git (shutil.which("git") resolved at install time, never folder/git) with the same arguments, stdin, stdout and stderr, and exits with its code.
    - It returns the script's path.
    def calls(self) -> List[Dict[str, JsonValue]]   # the recorded lines, in order; [] when none

Module src/hscaffold/module/setup/generation/repository/init.py
class RepositoryInit(AsyncRunnable)
    GIT_FOLDER: ClassVar[str] = ".git"; ALREADY_REPOSITORY: ClassVar[str]; GIT_TIMEOUT_S: ClassVar[int] = 60; ACTION: ClassVar[str]   (unchanged)
    def __init__(self, project_root: Path, executable: str = "git", logger: Optional[Logger] = None) -> None   (unchanged)
    attributes project_root, executable, existing (bool), reason (Optional[str]) and created (bool), unchanged; `process` is replaced by `command: Optional[GitCommand]`, None until run() builds it
    async def initialize(self) -> None   (unchanged)
    async def run(self) -> None: unless existing, builds GitCommandFactory(self.executable, ["init"], self.project_root, self.GIT_TIMEOUT_S).create() into self.command and awaits its execute().
        Raises SERepositoryInitGitFailed (hscaffold.module.setup.generation.repository.exception):
        - from SEGitError when Git is missing, cannot start or times out, with a cause naming the folder and ACTION;
        - when exit_code != 0, with cause f"Git cannot initialise {project_root}: {first non-empty stderr line}" and ACTION.
        On success created = True.
    async def close(self) -> None: stops nothing of its own (GitCommand.execute closes its process), safe when run() never started.

Module src/hscaffold/module/setup/check/machine/machine.py
class MachineCheck (no base)
    GIT_EXECUTABLE: ClassVar[str] = "git"; VERSION_TIMEOUT_S: ClassVar[int] = 10   (unchanged)
    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None   (unchanged)
    async def check(self) -> List[CheckResult]   (unchanged)
    async def _git(self) -> CheckResult
    - path = shutil.which(GIT_EXECUTABLE, path=environment PATH); None gives FAIL "not found".
    - Else it runs GitCommandFactory(path, ["--version"], &lt;self.folder or its nearest existing parent>, VERSION_TIMEOUT_S).create().execute().
    - SEGitError, exit_code != 0 or an empty stdout give FAIL "not found", with a WARNING.
    - Else it gives OK, with detail = stdout decoded as UTF-8 (errors "replace") and stripped.

Module src/hscaffold/module/rule/pack/backlog/backlog.py
class RuleBacklogFile (no base)
    GIT_LISTING: ClassVar[List[str]] = ["ls-files", "--cached", "--others", "--exclude-standard", "-z"]   # no "git" any more
    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None   # new attribute git (GitProcess), GitProcess() when None
    async def project_files(self, config: HarnessConfig) -> List[str]   (unchanged signature)
    - It lists through await self.git.call_bytes(list(GIT_LISTING), self.root) and decodes the output strictly as UTF-8.
    - SEGitError, a UnicodeDecodeError or an output that does not end in NUL make it walk the folders, with a WARNING, as today.
    The other public methods (path, read, render, in_scope, breaking, review) are unchanged.

Used unchanged: GitProcess(executable: str = "git", logger=None) of hscaffold.core.git.process.process; GitCommandFactory(executable, arguments, cwd, timeout_s, environment=None).create() -> GitCommand of hscaffold.core.git.command.factory.factory; GitCommand.exit_code, stdout and stderr; SEGitError of hscaffold.core.git.exception.

### <a id="k12"></a>K12: BranchForward and its use in the prune: the shared work branch follows the development branch

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04), [K07](#k07) | [K20](#k20), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/branch/forward/__init__.py`
- `src/hscaffold/module/board/branch/forward/forward.py`
- `src/hscaffold/module/board/branch/prune/prune.py`
- `src/hscaffold/module/board/branch/judge/judge.py`

**Done when:** `uv run pytest tests/module/board/branch tests/command/board/test_prune.py tests/e2e/parity/git/test_branch.py::TestBranchParity::test_the_checkout_with_no_commit_of_its_own_follows_the_development_branch -n 2` passes. `uv run ruff check src/hscaffold/module/board/branch` and `uv run mypy src/hscaffold/module/board/branch` are clean.

**Brief:**

Implement the fast-forward of the sync. With --rebase-live, after rebasing the live branches, the prune fast-forwards the branch checked out in the main checkout to the development branch when it holds no commit of its own. The main and development branches are never rebased, reset or force-pushed. Specifications:
- docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01);
- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);
- docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05);
- docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63);
- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-01).

1. Create src/hscaffold/module/board/branch/forward/__init__.py (empty) and forward/forward.py, with BranchForward exactly as the interface gives it. Every Git call goes through repository.git, a GitProcess. Uncommitted work is never discarded: the fast-forward relies on `merge --ff-only` with merge.autoStash=false, which refuses to overwrite it, and a refusal is a skipped line, never a failure.
2. In src/hscaffold/module/board/branch/prune/prune.py, call BranchForward after BranchRebase when rebase_live and not dry_run, as the interface says, and update the docstrings.
3. Make sure the prune never deletes or removes the branch checked out in the main checkout, nor its worktree. When the survey's verdicts doom it (a branch with no commit of its own reads as merged), keep it out of the deletions in src/hscaffold/module/board/branch/judge/judge.py, as a checked-out branch is kept. Change judge.py only if the tests of K04 and K07 show it is needed.
Existing tests to keep passing: tests/module/board/branch/ and tests/command/board/test_prune.py. AGENT.md applies: one class per file, banners, async after sync, Google docstrings, logs at each level, and no em dash.

Interface (the tests and the code meet on it): Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)
class BranchForward (no base)
    FORWARDED: ClassVar[str] = "Fast-forwarded {branch} to {base}."
    CURRENT: ClassVar[str] = "{branch} already holds {base}."
    OWN_COMMITS: ClassVar[str] = "Left {branch} as it is: it holds commits of its own."
    REFUSED: ClassVar[str] = "Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work."
    SETTINGS: ClassVar[List[str]] = ["-c", "merge.autoStash=false"]
    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)
    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool
    Behaviour, in repository.root through repository.git (a GitProcess):
    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**
    - await repository.ancestor(base_reference, "HEAD") is True: CURRENT line (LineKind.INFORMATION), True.
    - await repository.ancestor("HEAD", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.
    - Else `[*SETTINGS, "merge", "--ff-only", "--no-edit", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.
    - SEGitError (Git missing or timed out): WARNING log, returns False.
    - Never reset, rebase, stash, push, or checkout -f.
    Lines go through console.line(kind, template.format(branch=branch, base=base)).

Module src/hscaffold/module/board/branch/prune/prune.py
class BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)
    async def prune(self) -> ExitCode
    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.
    - **The branch checked out in the main checkout is never deleted by the prune.**
    - A dry run moves nothing.

Module src/hscaffold/module/rule/hook/guard/branch/branch.py
class SyncBranchesHook(Hook)
    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = "board"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)
    COMMAND: ClassVar[Tuple[str, ...]] = ("hscaffold", "board", "prune", "--rebase-live")   # new
    NO_COMMAND_MESSAGE: ClassVar[str] = "The branches were not synchronised: no synchronisation command is set."   # new text
    FAILED_MESSAGE: ClassVar[str] = "The branches could not be synchronised."   (unchanged)
    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)
    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision
    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].
    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].
    - It returns at once, never waiting for the child.

Used unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, "claude-code", HookMode.LOCAL).

### <a id="k13"></a>K13: The sync-branches hook starts hscaffold board prune --rebase-live by default

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05), [K07](#k07) | [K18](#k18), [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/rule/hook/guard/branch/branch.py`

**Done when:** `uv run pytest tests/module/rule/hook/guard/branch tests/e2e/parity/git/test_branch.py::TestBranchParity::test_a_session_start_synchronises_the_branches tests/e2e/parity/hook -n 2` passes. `uv run ruff check src/hscaffold/module/rule/hook` and `uv run mypy src/hscaffold/module/rule/hook` are clean.

**Brief:**

Give SyncBranchesHook its synchronisation command, so that a session start prunes and rebases the local branches in the background and returns at once. Specifications: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01, the sync-branches row), docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05), docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).

In src/hscaffold/module/rule/hook/guard/branch/branch.py:
- Add COMMAND, and the default self.command = list(self.COMMAND) when command is None.
- Change the text of NO_COMMAND_MESSAGE, which is now used only for an explicitly empty command.
- Keep FAILED_MESSAGE, TIME_LIMIT_S and the detached BranchSyncJob unchanged.
- Rewrite the Notes: of the docstring: 'The command is built by P6' no longer holds. Record that the program is the hscaffold console script, looked up on the PATH where the hook runs, and that only the program's name is ever logged.
- HookFlow builds SyncBranchesHook() unchanged, in src/hscaffold/module/rule/hook/flow.py, which this task does not change.
AGENT.md applies.

Interface (the tests and the code meet on it): Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)
class BranchForward (no base)
    FORWARDED: ClassVar[str] = "Fast-forwarded {branch} to {base}."
    CURRENT: ClassVar[str] = "{branch} already holds {base}."
    OWN_COMMITS: ClassVar[str] = "Left {branch} as it is: it holds commits of its own."
    REFUSED: ClassVar[str] = "Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work."
    SETTINGS: ClassVar[List[str]] = ["-c", "merge.autoStash=false"]
    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)
    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None
    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool
    Behaviour, in repository.root through repository.git (a GitProcess):
    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**
    - await repository.ancestor(base_reference, "HEAD") is True: CURRENT line (LineKind.INFORMATION), True.
    - await repository.ancestor("HEAD", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.
    - Else `[*SETTINGS, "merge", "--ff-only", "--no-edit", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.
    - SEGitError (Git missing or timed out): WARNING log, returns False.
    - Never reset, rebase, stash, push, or checkout -f.
    Lines go through console.line(kind, template.format(branch=branch, base=base)).

Module src/hscaffold/module/board/branch/prune/prune.py
class BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)
    async def prune(self) -> ExitCode
    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.
    - **The branch checked out in the main checkout is never deleted by the prune.**
    - A dry run moves nothing.

Module src/hscaffold/module/rule/hook/guard/branch/branch.py
class SyncBranchesHook(Hook)
    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = "board"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)
    COMMAND: ClassVar[Tuple[str, ...]] = ("hscaffold", "board", "prune", "--rebase-live")   # new
    NO_COMMAND_MESSAGE: ClassVar[str] = "The branches were not synchronised: no synchronisation command is set."   # new text
    FAILED_MESSAGE: ClassVar[str] = "The branches could not be synchronised."   (unchanged)
    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)
    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision
    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].
    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].
    - It returns at once, never waiting for the child.

Used unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, "claude-code", HookMode.LOCAL).

### <a id="k14"></a>K14: BoardRegister.replaced: a register with one record replaced in place

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K15](#k15), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/board/register/register.py`

**Done when:** `uv run pytest tests/model/module/board/register -n 2` passes, and `uv run ruff check src/hscaffold/model/module/board` and `uv run mypy src/hscaffold/model/module/board` are clean.

**Brief:**

Add BoardRegister.replaced to the board's tracked register model, so that the refresh can record an updated item under its same tool id and position. Specifications: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01, flow 3a) and docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05).

In src/hscaffold/model/module/board/register/register.py, add `replaced` beside `added` and `located`, built the same way (model_copy or a new validated register). AGENT.md, Models (D37): it imports only hscaffold.model and hscaffold.core.exception, never logs, uses no @classmethod, and has a Google docstring with Args: and Returns:.

Interface (the tests and the code meet on it): Module src/hscaffold/model/module/board/register/register.py
class BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])
    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)
    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)
    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)
    def replaced(self, record: BoardRecord) -> BoardRegister   # new
    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.
    - When no item has that roadmap_id, the new register equals self.
    - It raises nothing of its own, logs nothing, and the model validators still run.

Module src/hscaffold/module/board/board/creation/creation.py
class BoardCreation(BoardFlow) (existing)
    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked
    UPDATED_LINE: ClassVar[str] = "Updated {updated} items whose roadmap pages changed."   # new
    DRY_RUN_UPDATE_LINE: ClassVar[str] = "Dry run: {updated} items would be updated, and nothing was written."   # new
    updated (int)   # new, 0 at construction
    def create(self) -> ExitCode (same Raises as today), after creating the missing records:
    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.
    - For each, adapter.update_item(registered.tool_id, f"{record.roadmap_id} {record.title}", self._body(record), []) is called.
    - A Degradation is printed as a WARNING line, and the registered record stays.
    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.
    - On success, register.replaced(record.model_copy(update={"tool_id": registered.tool_id, "url": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.
    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.
    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.
    - A registered record absent from the roadmap is neither updated, closed nor removed.
    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.
    - A second run gives updated == 0 and created == 0.
    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]

Module src/hscaffold/command/board/create.py
class CreateCommand(LifecycleCommand)
    NAME = "create"; HELP; DRY_RUN_HELP   (unchanged)
    REFRESH_NAME: ClassVar[str] = "refresh"   # new
    REFRESH_HELP: ClassVar[str] = "Create the new items of the roadmap and update those whose pages changed, keeping what a person added."   # new
    def register(self, app: typer.Typer) -> None   # registers "create" (self.create) and "refresh" (self.refresh)
    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option("--dry-run", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic

Test helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:
    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.

Used unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.

### <a id="k19"></a>K19: README of tests/convention: the git-command rule

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 2 | [K01](#k01) | none |

**Files** (only this task may change them in its wave):

- `tests/convention/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/convention` prints nothing.

**Brief:**

Add the git-command rule to tests/convention/README.md (TKT-29, the readme skill in .claude/skills/readme/; draw no graph and touch no .graphify/ folder):
- its scanner, tests/convention/scanner/git/call.py (GitCallScanner), and what it flags: a process-start call in a file of src/ holding the constant "git", or a list or tuple starting with "git", outside src/hscaffold/core/git/;
- its broken fixture, fixtures/git-command/;
- the requirement it enforces, linked relative to the README: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09).
Keep the README's table of rules and its Mermaid diagram in step with the catalogue. British English, no em dash.

### <a id="k15"></a>K15: BoardCreation refreshes the items whose roadmap pages changed

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K08](#k08), [K14](#k14) | [K16](#k16), [K20](#k20), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/board/creation/creation.py`

**Done when:** `uv run pytest tests/module/board/board tests/e2e/parity/git/test_board.py -n 2` passes. `uv run ruff check src/hscaffold/module/board/board` and `uv run mypy src/hscaffold/module/board/board` are clean.

**Brief:**

Implement flow 3a of UC-F6-01 in BoardCreation.create(): create the new items and their links, update every registered item whose title or body differs from the pages, and keep the labels and assignees a person added. A second run changes nothing, and a dry run makes no write call. Specifications:
- docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01);
- docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05);
- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-01);
- docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md (REQ-T08-03: no credential in a body or a log).

In src/hscaffold/module/board/board/creation/creation.py:
- Add UPDATED_LINE, DRY_RUN_UPDATE_LINE and updated, with the helpers _changed and _update, as the interface gives them.
- The updates come after the creations, so that a prerequisite created in this run can be linked.
- Write the register after each update, as for each creation, so a failed run resumes.
- Extend _preview to print DRY_RUN_UPDATE_LINE.
- Update the class docstring: Attributes:, and a Notes: bullet on the refresh, that it never deletes or closes an item whose page left the roadmap.
Existing tests to keep passing: tests/module/board/board/ and tests/e2e/parity/git/test_board.py. AGENT.md applies.

Interface (the tests and the code meet on it): Module src/hscaffold/model/module/board/register/register.py
class BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])
    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)
    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)
    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)
    def replaced(self, record: BoardRecord) -> BoardRegister   # new
    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.
    - When no item has that roadmap_id, the new register equals self.
    - It raises nothing of its own, logs nothing, and the model validators still run.

Module src/hscaffold/module/board/board/creation/creation.py
class BoardCreation(BoardFlow) (existing)
    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked
    UPDATED_LINE: ClassVar[str] = "Updated {updated} items whose roadmap pages changed."   # new
    DRY_RUN_UPDATE_LINE: ClassVar[str] = "Dry run: {updated} items would be updated, and nothing was written."   # new
    updated (int)   # new, 0 at construction
    def create(self) -> ExitCode (same Raises as today), after creating the missing records:
    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.
    - For each, adapter.update_item(registered.tool_id, f"{record.roadmap_id} {record.title}", self._body(record), []) is called.
    - A Degradation is printed as a WARNING line, and the registered record stays.
    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.
    - On success, register.replaced(record.model_copy(update={"tool_id": registered.tool_id, "url": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.
    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.
    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.
    - A registered record absent from the roadmap is neither updated, closed nor removed.
    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.
    - A second run gives updated == 0 and created == 0.
    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]

Module src/hscaffold/command/board/create.py
class CreateCommand(LifecycleCommand)
    NAME = "create"; HELP; DRY_RUN_HELP   (unchanged)
    REFRESH_NAME: ClassVar[str] = "refresh"   # new
    REFRESH_HELP: ClassVar[str] = "Create the new items of the roadmap and update those whose pages changed, keeping what a person added."   # new
    def register(self, app: typer.Typer) -> None   # registers "create" (self.create) and "refresh" (self.refresh)
    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option("--dry-run", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic

Test helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:
    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.

Used unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.

### <a id="k18"></a>K18: READMEs of module/setup and module/rule: Git through GitCommand, the sync hook's command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K10](#k10), [K11](#k11), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/setup/README.md`
- `src/hscaffold/module/rule/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` print nothing.

**Brief:**

Update two READMEs (TKT-29, the readme skill in .claude/skills/readme/; draw no graph and touch no .graphify/ folder).

src/hscaffold/module/setup/README.md: `git init` (RepositoryInit) and the Git check (MachineCheck) now run through GitCommand of core, untranslated, with no prompt and no standard input.

src/hscaffold/module/rule/README.md:
- the rule backlog lists the files through GitProcess, keeping non-ASCII names;
- the sync-branches hook now starts `hscaffold board prune --rebase-live` in the background, the console script looked up on the PATH, and returns at once;
- NO_COMMAND_MESSAGE is said only for an empty command.
Update the hook catalogue's Mermaid diagram or table where it says the command does not exist yet.

Specifications to link, relative to each README: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63). British English, no em dash.

### <a id="k16"></a>K16: hscaffold board refresh: the command beside board create

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K15](#k15) | [K17](#k17), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/board/create.py`

**Done when:** `uv run pytest tests/command/board -n 2` passes, and `uv run ruff check src/hscaffold/command/board` and `uv run mypy src/hscaffold/command/board` are clean.

**Brief:**

Add the `hscaffold board refresh [--dry-run]` command that UC-F6-01 lists under 'Commands and configuration': 'hscaffold board refresh is the same command run again after the roadmap changed'. Specifications: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01) and docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05).

src/hscaffold/command/board/ already holds five Python files, so the command goes into CreateCommand of src/hscaffold/command/board/create.py, the way BranchesCommand registers both branches and prune. register() adds `refresh`, and refresh() calls BoardCreation, as the interface says.

AGENT.md, the command rules: Typer only in command/, and a command class holds no logic (no branch, loop, try, with or comprehension) and calls a module. Update the class docstring's Attributes:.

Interface (the tests and the code meet on it): Module src/hscaffold/model/module/board/register/register.py
class BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])
    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)
    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)
    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)
    def replaced(self, record: BoardRecord) -> BoardRegister   # new
    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.
    - When no item has that roadmap_id, the new register equals self.
    - It raises nothing of its own, logs nothing, and the model validators still run.

Module src/hscaffold/module/board/board/creation/creation.py
class BoardCreation(BoardFlow) (existing)
    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked
    UPDATED_LINE: ClassVar[str] = "Updated {updated} items whose roadmap pages changed."   # new
    DRY_RUN_UPDATE_LINE: ClassVar[str] = "Dry run: {updated} items would be updated, and nothing was written."   # new
    updated (int)   # new, 0 at construction
    def create(self) -> ExitCode (same Raises as today), after creating the missing records:
    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.
    - For each, adapter.update_item(registered.tool_id, f"{record.roadmap_id} {record.title}", self._body(record), []) is called.
    - A Degradation is printed as a WARNING line, and the registered record stays.
    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.
    - On success, register.replaced(record.model_copy(update={"tool_id": registered.tool_id, "url": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.
    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.
    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.
    - A registered record absent from the roadmap is neither updated, closed nor removed.
    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.
    - A second run gives updated == 0 and created == 0.
    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]

Module src/hscaffold/command/board/create.py
class CreateCommand(LifecycleCommand)
    NAME = "create"; HELP; DRY_RUN_HELP   (unchanged)
    REFRESH_NAME: ClassVar[str] = "refresh"   # new
    REFRESH_HELP: ClassVar[str] = "Create the new items of the roadmap and update those whose pages changed, keeping what a person added."   # new
    def register(self, app: typer.Typer) -> None   # registers "create" (self.create) and "refresh" (self.refresh)
    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option("--dry-run", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic

Test helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:
    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.

Used unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.

### <a id="k20"></a>K20: Parity checklist: board-refresh, tickets-sync and sync_branches.py turn carried

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K07](#k07), [K08](#k08), [K12](#k12), [K13](#k13), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `docs/technical/parity.md`

**Done when:** `uv run pytest tests/e2e/parity -n 2` passes, the check of tests/e2e/parity/check included, with the three rows `carried` and no xfail mark left on their tests.

**Brief:**

Turn the three parity rows of this ticket from `failing` to `carried`, as REQ-T06-19 and D63 require: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).

In docs/technical/parity.md:
- set the state of the rows `tickets-sync` (TestBranchParity.test_the_checkout_with_no_commit_of_its_own_follows_the_development_branch), `board-refresh` (TestBoardParity.test_a_title_changed_in_the_roadmap_reaches_the_board) and `.claude/hooks/session/sync_branches.py` (TestBranchParity.test_a_session_start_synchronises_the_branches) to `carried`;
- remove their three bullets from the list of what the engine lacks;
- update any count of failing rows on the page.
Change nothing else.

**This file is held by the open ticket T9.54 (TKT-16).** The start rule holds T9.61 until T9.54 is done, unless the person approves otherwise. Rebase on T9.54's version of the page before editing it.

### <a id="k17"></a>K17: READMEs of module/board and model/module/board: the fast-forward and the refresh

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K12](#k12), [K14](#k14), [K15](#k15), [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/board/README.md`
- `src/hscaffold/model/module/board/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.

**Brief:**

Update the READMEs of the board module and of its models (TKT-29, the readme skill in .claude/skills/readme/: the root README's shape, prose on how it works, and a Mermaid diagram; draw no graph and touch no .graphify/ folder).

src/hscaffold/module/board/README.md:
- the sync with --rebase-live now fast-forwards the checked-out shared work branch to the development branch when it holds no commit of its own (BranchForward in branch/forward/);
- main and development are never rebased, reset or force-pushed;
- uncommitted work is never discarded, and the branch is left as it is when Git cannot fast-forward it;
- `hscaffold board refresh [--dry-run]` creates the new items and links, updates the changed ones, keeps labels and assignees, and neither closes nor deletes an item whose page left the roadmap.
Update the Mermaid diagrams that show the prune and the creation.

src/hscaffold/model/module/board/README.md: BoardRegister.replaced.

Specifications to link, relative to each README: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01), docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05), docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05), docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16) and docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01). British English, no em dash.

### <a id="k21"></a>K21: Manual: hscaffold board refresh in the board chapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `docs/manual/f06-board-gitflow-and-release.md`

**Done when:** `uv run --all-packages pytest tests/layout/documentation/manual -n 2` passes.

**Brief:**

Plan change after the run's stop in Verify: the manual does not document the new command `hscaffold board refresh` (K16), so tests/layout/documentation/manual/help/test_coverage.py and tests/layout/documentation/manual/run/test_run.py fail on f06-board-gitflow-and-release. Both tests are correct guards and stay unchanged (TKT-19). In docs/manual/f06-board-gitflow-and-release.md:
1. In the `$ hscaffold board --help` transcript under 'Show the board in the terminal', add this line under `Commands:` between `create` and `gantt`, with the same indentation as its neighbours: `  refresh   Create the new items of the roadmap and update those whose...`. Copy the exact text that `uv run hscaffold board --help` prints.
2. In 'Create the board from the roadmap', after the `board create` part, add a short paragraph and a &#96;&#96;&#96;console block holding `$ hscaffold board refresh --help` and its output, as `uv run hscaffold board refresh --help` prints it. The paragraph says that `refresh` creates the new items, updates every item whose title or body differs from the roadmap pages, and keeps the labels and assignees a person added (UC-F6-01, alternative flow 3a, linked as the neighbouring sections link their use cases), and names `--dry-run`.
British English, no em dash. No task draws a graph or touches a .graphify/ folder.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Convention rule git-command: a test that fails on a module starting git outside core/git/",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/convention/scanner/git/call.py",
      "tests/convention/fixtures/git-command/src/hscaffold/pkg/clone.py.txt",
      "tests/convention/catalog/rule_catalog.py",
      "AGENT.md",
      "tests/convention/fixtures/clean/src/hscaffold/module/ticket/check/check.py.txt"
    ],
    "brief": "Write the convention rule that the first criterion of REQ-T03-09 asks for: 'a test fails on a module that starts git in any other way' than the one Git command class of core. Its Tests section reads: 'a convention test lists every module of src/hscaffold/ that starts a process named git and fails on one outside core/git/'. Specification: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09), and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).\n\nDo:\n1. Create tests/convention/scanner/git/call.py with GitCallScanner, built like tests/convention/scanner/lifecycle/process.py (ProcessScanner), whose STARTERS and OS_PREFIXES it copies. The folder scanner/lifecycle/ already holds five files, hence the new folder scanner/git/.\n2. Create the broken fixture tests/convention/fixtures/git-command/src/hscaffold/pkg/clone.py.txt: one AsyncRunnable class, built like fixtures/process-runnable/src/hscaffold/pkg/probe.py.txt, whose run() starts asyncio.create_subprocess_exec(\"git\", \"clone\", ...). It breaks git-command exactly once and no other rule: docstrings, logging before each raise, banners, imports and annotations as in probe.py.txt.\n3. Register ConventionRule(\"git-command\", GitCallScanner, \"starts git outside GitCommand\") in tests/convention/catalog/rule_catalog.py, beside process-runnable.\n4. Add one row to the table of the first section of AGENT.md (above the '---' line), right after the process-runnable row: | `git-command` | Git calls (REQ-T03-09): `git` starts only through `GitCommand` of `core/git/` | `scanner/git/call.py` | `fixtures/git-command/` |. This is the only change to AGENT.md. tests/convention/test_agent_md.py checks it.\n5. Run the scanner on the repository. The expected breaches are src/hscaffold/module/setup/generation/repository/init.py (its create_subprocess_exec) and src/hscaffold/module/rule/pack/backlog/backlog.py (GIT_LISTING). K10 and K11 fix them, so test_repository_conventions stays red on git-command until then. Report any other breach in your result. Refine the scanner only for a false positive (a node that starts no Git), never with an exemption list. AGENT.md, 'The convention tests', applies: fixtures/clean/ and a new empty package pass every rule.\nThe clean fixture tests/convention/fixtures/clean/src/hscaffold/module/ticket/check/check.py.txt starts Git itself (line 46, asyncio.create_subprocess_exec(\"git\", \"status\", cwd=self.folder)), so the new rule rightly fails on it: change that call to asyncio.create_subprocess_exec(\"ruff\", \"check\", cwd=self.folder) and its docstrings and logs to match, so that fixtures/clean/ breaks no rule again. Change nothing else in it.\n\nInterface (the tests and the code meet on it): Module tests/convention/scanner/git/call.py (test code, no counterpart implementer):\n\nclass GitCallScanner(RuleScanner)   # from tests.convention.base.rule import RuleScanner\n    \"\"\"A Git call of ``src/`` starts only through ``GitCommand`` of ``core/git/`` (REQ-T03-09).\"\"\"\n    ALLOWED: ClassVar[str] = \"src/hscaffold/core/git/\"\n    PROGRAM: ClassVar[str] = \"git\"\n    STARTERS: ClassVar[Dict[str, FrozenSet[str]]] = {\"subprocess\": {run, Popen, call, check_call, check_output, getoutput, getstatusoutput}, \"asyncio\": {create_subprocess_exec, create_subprocess_shell}, \"os\": {system, popen, startfile, posix_spawn, posix_spawnp}}   (as frozensets, the same as ProcessScanner)\n    OS_PREFIXES: ClassVar[FrozenSet[str]] = frozenset({\"spawn\", \"exec\"})\n    def breaches(self) -> List[str]\n\nRules of breaches():\n- It reads self.source_files() only (src/), never tests/. It skips a file whose self.relative(path) starts with ALLOWED.\n- (a) In a file that holds the string constant \"git\" outside a docstring, every process-start call (a STARTERS name, imported or as module.attribute, or an os exec*/spawn* call) is one breach.\n- (b) Every list or tuple literal whose first element is the string constant \"git\" is one breach.\n- Each breach is the string f\"{self.where(path, node.lineno)} starts git outside GitCommand\". The list is sorted.\n\nCatalogue entry, in tests/convention/catalog/rule_catalog.py: ConventionRule(\"git-command\", GitCallScanner, \"starts git outside GitCommand\").\nFixture: tests/convention/fixtures/git-command/src/hscaffold/pkg/clone.py.txt (one breach, of rule (a)).",
    "done_when": "`uv run pytest tests/convention/test_broken_fixtures.py tests/convention/test_agent_md.py tests/convention/test_new_package.py -n 2` passes. `uv run pytest tests/convention/test_repository_conventions.py -n 2` fails only on git-command, naming src/hscaffold/module/setup/generation/repository/init.py and src/hscaffold/module/rule/pack/backlog/backlog.py.",
    "interface": "Module tests/convention/scanner/git/call.py (test code, no counterpart implementer):\n\nclass GitCallScanner(RuleScanner)   # from tests.convention.base.rule import RuleScanner\n    \"\"\"A Git call of ``src/`` starts only through ``GitCommand`` of ``core/git/`` (REQ-T03-09).\"\"\"\n    ALLOWED: ClassVar[str] = \"src/hscaffold/core/git/\"\n    PROGRAM: ClassVar[str] = \"git\"\n    STARTERS: ClassVar[Dict[str, FrozenSet[str]]] = {\"subprocess\": {run, Popen, call, check_call, check_output, getoutput, getstatusoutput}, \"asyncio\": {create_subprocess_exec, create_subprocess_shell}, \"os\": {system, popen, startfile, posix_spawn, posix_spawnp}}   (as frozensets, the same as ProcessScanner)\n    OS_PREFIXES: ClassVar[FrozenSet[str]] = frozenset({\"spawn\", \"exec\"})\n    def breaches(self) -> List[str]\n\nRules of breaches():\n- It reads self.source_files() only (src/), never tests/. It skips a file whose self.relative(path) starts with ALLOWED.\n- (a) In a file that holds the string constant \"git\" outside a docstring, every process-start call (a STARTERS name, imported or as module.attribute, or an os exec*/spawn* call) is one breach.\n- (b) Every list or tuple literal whose first element is the string constant \"git\" is one breach.\n- Each breach is the string f\"{self.where(path, node.lineno)} starts git outside GitCommand\". The list is sorted.\n\nCatalogue entry, in tests/convention/catalog/rule_catalog.py: ConventionRule(\"git-command\", GitCallScanner, \"starts git outside GitCommand\").\nFixture: tests/convention/fixtures/git-command/src/hscaffold/pkg/clone.py.txt (one breach, of rule (a)).",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the core Git call: translated locale, UTF-8 names, no stdin, credential naming, caller untouched",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/git/command/test_locale.py",
      "tests/core/git/process/test_credential.py",
      "tests/core/git/process/credential_server.py"
    ],
    "brief": "Write the tests of criteria 2 to 6 of REQ-T03-09 against the core Git classes: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md (REQ-T08-03), docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63) and docs/specs/05-non-functional/platforms.md (NFR-PLAT-01). Use real Git, and the sample_repository fixture of tests/core/git/conftest.py. AGENT.md, 'Tests', applies: one Test class per file, sentence names, no unittest.mock, asyncio.run for coroutines.\n\n1. tests/core/git/command/test_locale.py, class TestGitCommandLocale:\n   - With LANG, LC_ALL and LC_MESSAGES set to fr_FR.UTF-8 and LANGUAGE=fr in os.environ (monkeypatch), and LC_ALL=fr_FR.UTF-8 also given as the caller's environment, a failing call (`rev-parse --verify no-such-ref-xyz`) gives SEGitError with the same cause as under the C locale.\n   - GitCommand(...)._environment() holds LC_ALL=C, LANGUAGE=C and GIT_TERMINAL_PROMPT=0 over the process's and the caller's values, the caller's GIT_TERMINAL_PROMPT=1 included.\n   - os.environ and the caller's dictionary are unchanged after a call (criterion 6).\n   - `hash-object --stdin` through GitProcess().call returns the hash of the empty blob, e69de29bb2d1d6434b8b29ae775ad8c2e48c5391, so Git has no standard input.\n   - A file named with non-ASCII characters (`café-ü.txt`), once added, is listed by `ls-files -z` through call_bytes with its UTF-8 bytes unchanged.\n2. tests/core/git/process/credential_server.py, class CredentialServer: a stand-in HTTP server on 127.0.0.1, in a thread, that answers every request with 401 and `WWW-Authenticate: Basic realm=\"hscaffold-test\"`.\n3. tests/core/git/process/test_credential.py, class TestGitProcessCredential:\n   - With GIT_CONFIG_GLOBAL=os.devnull and GIT_CONFIG_NOSYSTEM=1 set, and GIT_ASKPASS and SSH_ASKPASS removed (monkeypatch), `ls-remote <server url>` raises SEGitError within 10 seconds.\n   - Its cause quotes Git's fatal line (it holds 'terminal prompts disabled' or 'could not read Username').\n   - Its action equals GitProcess.CREDENTIAL_ACTION.\n   - Another failure (an unknown reference) keeps the action GitProcess.ACTION.\n   - Skip the test when the git executable is missing.\nThe credential tests fail until K09.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/core/git/process/process.py\nclass GitProcess (no base)\n    GIT_TIMEOUT_S: ClassVar[int] = 120\n    ACTION: ClassVar[str] = GitCommand.ACTION\n    ERROR_PREFIXES: ClassVar[Tuple[str, ...]] = (\"fatal:\", \"error:\")\n    CREDENTIAL_MARKERS: ClassVar[Tuple[str, ...]] = (\"terminal prompts disabled\", \"could not read Username\", \"could not read Password\", \"Authentication failed\")   # new\n    CREDENTIAL_ACTION: ClassVar[str] = \"Set the credential of the Git host with hscaffold credentials set, or give Git a credential helper, then run it again.\"   # new\n    def __init__(self, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str\n    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes\n    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]\n    call and call_bytes raise SEGitError (from hscaffold.core.git.exception), whose attributes are cause and action:\n    - cause == f\"Git {sub_command} failed in {cwd}: {line}\", where line is Git's first fatal:/error: line (else its first non-empty line), as today;\n    - action == CREDENTIAL_ACTION when line holds any of CREDENTIAL_MARKERS (a case-sensitive substring), else ACTION;\n    - the failure is logged at ERROR before the raise, and no credential and no URL user information is logged.\n    SEGitError is also raised, with ACTION, when Git is missing, cannot start or times out.\n\nModule src/hscaffold/core/git/command/command.py (unchanged)\nclass GitCommand(AsyncRunnable)\n    ACTION: ClassVar[str]\n    FIXED_ENVIRONMENT: ClassVar[Dict[str, str]] = {\"GIT_TERMINAL_PROMPT\": \"0\", \"LC_ALL\": \"C\", \"LANGUAGE\": \"C\"}\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    def _environment(self) -> Dict[str, str]   # {**os.environ, **environment, **FIXED_ENVIRONMENT}\n    sub_command (property) -> str; exit_code: Optional[int]; stdout: bytes; stderr: bytes\n    It starts `<executable> -c core.quotepath=false <arguments>` with stdin DEVNULL, through initialize/run/close and execute() of AsyncRunnable.\n\nModule src/hscaffold/core/git/command/factory/factory.py (unchanged)\nclass GitCommandFactory(RunnableFactory[GitCommand]): __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None); def create(self) -> GitCommand\n\nTest helper tests/core/git/process/credential_server.py\nclass CredentialServer: def __init__(self) -> None; def start(self) -> str (returns \"http://127.0.0.1:<port>/repo.git\"); def stop(self) -> None. It answers every GET and POST with 401 and WWW-Authenticate: Basic realm=\"hscaffold-test\".",
    "done_when": "`uv run pytest tests/core/git/command/test_locale.py -n 2` passes on the current code. `uv run pytest tests/core/git/process/test_credential.py -n 2` fails only because GitProcess.CREDENTIAL_ACTION and CREDENTIAL_MARKERS are missing.",
    "interface": "Module src/hscaffold/core/git/process/process.py\nclass GitProcess (no base)\n    GIT_TIMEOUT_S: ClassVar[int] = 120\n    ACTION: ClassVar[str] = GitCommand.ACTION\n    ERROR_PREFIXES: ClassVar[Tuple[str, ...]] = (\"fatal:\", \"error:\")\n    CREDENTIAL_MARKERS: ClassVar[Tuple[str, ...]] = (\"terminal prompts disabled\", \"could not read Username\", \"could not read Password\", \"Authentication failed\")   # new\n    CREDENTIAL_ACTION: ClassVar[str] = \"Set the credential of the Git host with hscaffold credentials set, or give Git a credential helper, then run it again.\"   # new\n    def __init__(self, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str\n    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes\n    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]\n    call and call_bytes raise SEGitError (from hscaffold.core.git.exception), whose attributes are cause and action:\n    - cause == f\"Git {sub_command} failed in {cwd}: {line}\", where line is Git's first fatal:/error: line (else its first non-empty line), as today;\n    - action == CREDENTIAL_ACTION when line holds any of CREDENTIAL_MARKERS (a case-sensitive substring), else ACTION;\n    - the failure is logged at ERROR before the raise, and no credential and no URL user information is logged.\n    SEGitError is also raised, with ACTION, when Git is missing, cannot start or times out.\n\nModule src/hscaffold/core/git/command/command.py (unchanged)\nclass GitCommand(AsyncRunnable)\n    ACTION: ClassVar[str]\n    FIXED_ENVIRONMENT: ClassVar[Dict[str, str]] = {\"GIT_TERMINAL_PROMPT\": \"0\", \"LC_ALL\": \"C\", \"LANGUAGE\": \"C\"}\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    def _environment(self) -> Dict[str, str]   # {**os.environ, **environment, **FIXED_ENVIRONMENT}\n    sub_command (property) -> str; exit_code: Optional[int]; stdout: bytes; stderr: bytes\n    It starts `<executable> -c core.quotepath=false <arguments>` with stdin DEVNULL, through initialize/run/close and execute() of AsyncRunnable.\n\nModule src/hscaffold/core/git/command/factory/factory.py (unchanged)\nclass GitCommandFactory(RunnableFactory[GitCommand]): __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None); def create(self) -> GitCommand\n\nTest helper tests/core/git/process/credential_server.py\nclass CredentialServer: def __init__(self) -> None; def start(self) -> str (returns \"http://127.0.0.1:<port>/repo.git\"); def stop(self) -> None. It answers every GET and POST with 401 and WWW-Authenticate: Basic realm=\"hscaffold-test\".",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests that the setup and the rule backlog run Git through GitCommand",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/git/recording_git.py",
      "tests/module/setup/generation/repository/test_environment.py",
      "tests/module/setup/check/machine/test_git.py",
      "tests/module/rule/pack/backlog/test_git.py"
    ],
    "brief": "Three modules still start git by themselves: RepositoryInit (`git init` through asyncio.create_subprocess_exec), MachineCheck (`git --version` through MachineProbe) and RuleBacklogFile (`git ls-files` through EnforcerCommandRunFactory). Write the tests that prove they run Git through GitCommand once K10 and K11 convert them: the fixed environment, the `-c core.quotepath=false` prefix, and the UTF-8 names. Specification: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09, criteria 1, 2 and 4) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).\n\n1. tests/core/git/recording_git.py, class RecordingGit: a stand-in git executable, described in the interface, that records each call and then runs the real Git. Tests that use it skip on win32 (pytest.mark.skipif) and when git is missing. It is a real program, not a mock (AGENT.md, Tests).\n2. tests/module/setup/generation/repository/test_environment.py, class TestRepositoryInitEnvironment:\n   - RepositoryInit(tmp_path / \"project\", executable=str(recording.install())).execute() records one call, whose arguments are [\"-c\", \"core.quotepath=false\", \"init\"], with LC_ALL \"C\", LANGUAGE \"C\" and GIT_TERMINAL_PROMPT \"0\".\n   - created is True, and the folder holds .git.\n3. tests/module/setup/check/machine/test_git.py, class TestMachineCheckGit:\n   - MachineCheck(folder, probe, environment={\"PATH\": str(recording folder)}).check() records a call whose arguments are [\"-c\", \"core.quotepath=false\", \"--version\"], with LC_ALL \"C\" and GIT_TERMINAL_PROMPT \"0\".\n   - The \"Git\" result is OK, its detail starting \"git version\".\n   - Build the probe as tests/module/setup/check/machine/test_check.py does.\n4. tests/module/rule/pack/backlog/test_git.py, class TestRuleBacklogGit:\n   - In a Git repository holding a tracked `café.py` and an untracked `ünïcode.md`, RuleBacklogFile(root, git=GitProcess(executable=str(recording.install()))).project_files(config) lists both names, with their UTF-8 text unchanged.\n   - The recorded call's arguments are [\"-c\", \"core.quotepath=false\", \"ls-files\", \"--cached\", \"--others\", \"--exclude-standard\", \"-z\"], with LC_ALL \"C\".\n   - Build the config with the helpers of tests/module/rule/pack/backlog/helpers.py.\nThat folder then holds five Python files, the limit (AGENT.md, File shape). These tests fail until K10 and K11.\n\nInterface (the tests and the code meet on it): Test helper tests/core/git/recording_git.py\nclass RecordingGit\n    def __init__(self, folder: Path) -> None\n    def install(self) -> Path\n    - It writes folder/\"git\", an executable Python script (shebang sys.executable, mode 0o755). The script appends one JSON line per call to folder/\"calls.jsonl\", with the keys \"arguments\" (sys.argv[1:]), \"LC_ALL\", \"LANGUAGE\" and \"GIT_TERMINAL_PROMPT\" (each a str or null), then runs the real Git (shutil.which(\"git\") resolved at install time, never folder/git) with the same arguments, stdin, stdout and stderr, and exits with its code.\n    - It returns the script's path.\n    def calls(self) -> List[Dict[str, JsonValue]]   # the recorded lines, in order; [] when none\n\nModule src/hscaffold/module/setup/generation/repository/init.py\nclass RepositoryInit(AsyncRunnable)\n    GIT_FOLDER: ClassVar[str] = \".git\"; ALREADY_REPOSITORY: ClassVar[str]; GIT_TIMEOUT_S: ClassVar[int] = 60; ACTION: ClassVar[str]   (unchanged)\n    def __init__(self, project_root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None   (unchanged)\n    attributes project_root, executable, existing (bool), reason (Optional[str]) and created (bool), unchanged; `process` is replaced by `command: Optional[GitCommand]`, None until run() builds it\n    async def initialize(self) -> None   (unchanged)\n    async def run(self) -> None: unless existing, builds GitCommandFactory(self.executable, [\"init\"], self.project_root, self.GIT_TIMEOUT_S).create() into self.command and awaits its execute().\n        Raises SERepositoryInitGitFailed (hscaffold.module.setup.generation.repository.exception):\n        - from SEGitError when Git is missing, cannot start or times out, with a cause naming the folder and ACTION;\n        - when exit_code != 0, with cause f\"Git cannot initialise {project_root}: {first non-empty stderr line}\" and ACTION.\n        On success created = True.\n    async def close(self) -> None: stops nothing of its own (GitCommand.execute closes its process), safe when run() never started.\n\nModule src/hscaffold/module/setup/check/machine/machine.py\nclass MachineCheck (no base)\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"; VERSION_TIMEOUT_S: ClassVar[int] = 10   (unchanged)\n    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None   (unchanged)\n    async def check(self) -> List[CheckResult]   (unchanged)\n    async def _git(self) -> CheckResult\n    - path = shutil.which(GIT_EXECUTABLE, path=environment PATH); None gives FAIL \"not found\".\n    - Else it runs GitCommandFactory(path, [\"--version\"], <self.folder or its nearest existing parent>, VERSION_TIMEOUT_S).create().execute().\n    - SEGitError, exit_code != 0 or an empty stdout give FAIL \"not found\", with a WARNING.\n    - Else it gives OK, with detail = stdout decoded as UTF-8 (errors \"replace\") and stripped.\n\nModule src/hscaffold/module/rule/pack/backlog/backlog.py\nclass RuleBacklogFile (no base)\n    GIT_LISTING: ClassVar[List[str]] = [\"ls-files\", \"--cached\", \"--others\", \"--exclude-standard\", \"-z\"]   # no \"git\" any more\n    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None   # new attribute git (GitProcess), GitProcess() when None\n    async def project_files(self, config: HarnessConfig) -> List[str]   (unchanged signature)\n    - It lists through await self.git.call_bytes(list(GIT_LISTING), self.root) and decodes the output strictly as UTF-8.\n    - SEGitError, a UnicodeDecodeError or an output that does not end in NUL make it walk the folders, with a WARNING, as today.\n    The other public methods (path, read, render, in_scope, breaking, review) are unchanged.\n\nUsed unchanged: GitProcess(executable: str = \"git\", logger=None) of hscaffold.core.git.process.process; GitCommandFactory(executable, arguments, cwd, timeout_s, environment=None).create() -> GitCommand of hscaffold.core.git.command.factory.factory; GitCommand.exit_code, stdout and stderr; SEGitError of hscaffold.core.git.exception.",
    "done_when": "`uv run pytest tests/module/setup/generation/repository/test_environment.py tests/module/setup/check/machine/test_git.py tests/module/rule/pack/backlog/test_git.py -n 2` runs and fails only on the conversions K10 and K11 make. RecordingGit works with the current RepositoryInit for its recording part.",
    "interface": "Test helper tests/core/git/recording_git.py\nclass RecordingGit\n    def __init__(self, folder: Path) -> None\n    def install(self) -> Path\n    - It writes folder/\"git\", an executable Python script (shebang sys.executable, mode 0o755). The script appends one JSON line per call to folder/\"calls.jsonl\", with the keys \"arguments\" (sys.argv[1:]), \"LC_ALL\", \"LANGUAGE\" and \"GIT_TERMINAL_PROMPT\" (each a str or null), then runs the real Git (shutil.which(\"git\") resolved at install time, never folder/git) with the same arguments, stdin, stdout and stderr, and exits with its code.\n    - It returns the script's path.\n    def calls(self) -> List[Dict[str, JsonValue]]   # the recorded lines, in order; [] when none\n\nModule src/hscaffold/module/setup/generation/repository/init.py\nclass RepositoryInit(AsyncRunnable)\n    GIT_FOLDER: ClassVar[str] = \".git\"; ALREADY_REPOSITORY: ClassVar[str]; GIT_TIMEOUT_S: ClassVar[int] = 60; ACTION: ClassVar[str]   (unchanged)\n    def __init__(self, project_root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None   (unchanged)\n    attributes project_root, executable, existing (bool), reason (Optional[str]) and created (bool), unchanged; `process` is replaced by `command: Optional[GitCommand]`, None until run() builds it\n    async def initialize(self) -> None   (unchanged)\n    async def run(self) -> None: unless existing, builds GitCommandFactory(self.executable, [\"init\"], self.project_root, self.GIT_TIMEOUT_S).create() into self.command and awaits its execute().\n        Raises SERepositoryInitGitFailed (hscaffold.module.setup.generation.repository.exception):\n        - from SEGitError when Git is missing, cannot start or times out, with a cause naming the folder and ACTION;\n        - when exit_code != 0, with cause f\"Git cannot initialise {project_root}: {first non-empty stderr line}\" and ACTION.\n        On success created = True.\n    async def close(self) -> None: stops nothing of its own (GitCommand.execute closes its process), safe when run() never started.\n\nModule src/hscaffold/module/setup/check/machine/machine.py\nclass MachineCheck (no base)\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"; VERSION_TIMEOUT_S: ClassVar[int] = 10   (unchanged)\n    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None   (unchanged)\n    async def check(self) -> List[CheckResult]   (unchanged)\n    async def _git(self) -> CheckResult\n    - path = shutil.which(GIT_EXECUTABLE, path=environment PATH); None gives FAIL \"not found\".\n    - Else it runs GitCommandFactory(path, [\"--version\"], <self.folder or its nearest existing parent>, VERSION_TIMEOUT_S).create().execute().\n    - SEGitError, exit_code != 0 or an empty stdout give FAIL \"not found\", with a WARNING.\n    - Else it gives OK, with detail = stdout decoded as UTF-8 (errors \"replace\") and stripped.\n\nModule src/hscaffold/module/rule/pack/backlog/backlog.py\nclass RuleBacklogFile (no base)\n    GIT_LISTING: ClassVar[List[str]] = [\"ls-files\", \"--cached\", \"--others\", \"--exclude-standard\", \"-z\"]   # no \"git\" any more\n    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None   # new attribute git (GitProcess), GitProcess() when None\n    async def project_files(self, config: HarnessConfig) -> List[str]   (unchanged signature)\n    - It lists through await self.git.call_bytes(list(GIT_LISTING), self.root) and decodes the output strictly as UTF-8.\n    - SEGitError, a UnicodeDecodeError or an output that does not end in NUL make it walk the folders, with a WARNING, as today.\n    The other public methods (path, read, render, in_scope, breaking, review) are unchanged.\n\nUsed unchanged: GitProcess(executable: str = \"git\", logger=None) of hscaffold.core.git.process.process; GitCommandFactory(executable, arguments, cwd, timeout_s, environment=None).create() -> GitCommand of hscaffold.core.git.command.factory.factory; GitCommand.exit_code, stdout and stderr; SEGitError of hscaffold.core.git.exception.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the fast-forward of the shared work branch during the sync",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/branch/forward/test_forward.py",
      "tests/module/board/branch/prune/test_forward.py"
    ],
    "brief": "Write the tests of the fast-forward that the sync adds. With --rebase-live, the prune brings the checked-out shared work branch up to the development branch when it holds no commit of its own (criteria 7 and 8 of TICKET.md). Specifications:\n- docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01, the sync-branches row);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);\n- docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05);\n- docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63);\n- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-01: a second run changes nothing).\nUse real Git repositories with a bare origin, built as tests/e2e/parity/git/conftest.py builds `project`. The fixtures of tests/module/board/branch/ (prune, repository, survey) show the local helpers. Set GIT_CONFIG_GLOBAL=os.devnull and GIT_CONFIG_NOSYSTEM=1.\n\n1. tests/module/board/branch/forward/test_forward.py, class TestBranchForward, on BranchForward directly:\n   - A clean feature/tickets, behind develop and with no commit of its own, is fast-forwarded: HEAD == rev-parse develop, a FORWARDED line is printed, and the result is True.\n   - A branch that holds a commit of its own keeps its tip, and an OWN_COMMITS line is printed.\n   - On develop or main (in protected), or with a detached HEAD, nothing moves, and the refs of every branch are identical before and after.\n   - A branch already at develop prints CURRENT.\n   - An uncommitted change to a file the fast-forward would touch is kept byte for byte: the tip is unchanged and REFUSED is printed.\n   - An uncommitted change to a file the fast-forward does not touch survives the fast-forward unchanged.\n   - A second run changes no ref.\n2. tests/module/board/branch/prune/test_forward.py, class TestBranchPruneForward, on BranchPrune(root, rebase_live=True, console=...).prune():\n   - The checked-out feature/tickets with no commit of its own ends at develop and still exists; the exit code is SUCCESS.\n   - main and develop never move, locally or on origin.\n   - With dry_run=True no ref moves.\n   - Without rebase_live the branch is not fast-forwarded.\n   The prune folder then holds five Python files, the limit.\nThese tests fail until K12.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)\nclass BranchForward (no base)\n    FORWARDED: ClassVar[str] = \"Fast-forwarded {branch} to {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} already holds {base}.\"\n    OWN_COMMITS: ClassVar[str] = \"Left {branch} as it is: it holds commits of its own.\"\n    REFUSED: ClassVar[str] = \"Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work.\"\n    SETTINGS: ClassVar[List[str]] = [\"-c\", \"merge.autoStash=false\"]\n    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool\n    Behaviour, in repository.root through repository.git (a GitProcess):\n    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**\n    - await repository.ancestor(base_reference, \"HEAD\") is True: CURRENT line (LineKind.INFORMATION), True.\n    - await repository.ancestor(\"HEAD\", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.\n    - Else `[*SETTINGS, \"merge\", \"--ff-only\", \"--no-edit\", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.\n    - SEGitError (Git missing or timed out): WARNING log, returns False.\n    - Never reset, rebase, stash, push, or checkout -f.\n    Lines go through console.line(kind, template.format(branch=branch, base=base)).\n\nModule src/hscaffold/module/board/branch/prune/prune.py\nclass BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)\n    async def prune(self) -> ExitCode\n    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.\n    - **The branch checked out in the main checkout is never deleted by the prune.**\n    - A dry run moves nothing.\n\nModule src/hscaffold/module/rule/hook/guard/branch/branch.py\nclass SyncBranchesHook(Hook)\n    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)\n    COMMAND: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\")   # new\n    NO_COMMAND_MESSAGE: ClassVar[str] = \"The branches were not synchronised: no synchronisation command is set.\"   # new text\n    FAILED_MESSAGE: ClassVar[str] = \"The branches could not be synchronised.\"   (unchanged)\n    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)\n    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].\n    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].\n    - It returns at once, never waiting for the child.\n\nUsed unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, \"claude-code\", HookMode.LOCAL).",
    "done_when": "`uv run pytest tests/module/board/branch/forward/test_forward.py tests/module/board/branch/prune/test_forward.py -n 2` runs and fails only because BranchForward and its use in BranchPrune are missing.",
    "interface": "Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)\nclass BranchForward (no base)\n    FORWARDED: ClassVar[str] = \"Fast-forwarded {branch} to {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} already holds {base}.\"\n    OWN_COMMITS: ClassVar[str] = \"Left {branch} as it is: it holds commits of its own.\"\n    REFUSED: ClassVar[str] = \"Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work.\"\n    SETTINGS: ClassVar[List[str]] = [\"-c\", \"merge.autoStash=false\"]\n    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool\n    Behaviour, in repository.root through repository.git (a GitProcess):\n    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**\n    - await repository.ancestor(base_reference, \"HEAD\") is True: CURRENT line (LineKind.INFORMATION), True.\n    - await repository.ancestor(\"HEAD\", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.\n    - Else `[*SETTINGS, \"merge\", \"--ff-only\", \"--no-edit\", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.\n    - SEGitError (Git missing or timed out): WARNING log, returns False.\n    - Never reset, rebase, stash, push, or checkout -f.\n    Lines go through console.line(kind, template.format(branch=branch, base=base)).\n\nModule src/hscaffold/module/board/branch/prune/prune.py\nclass BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)\n    async def prune(self) -> ExitCode\n    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.\n    - **The branch checked out in the main checkout is never deleted by the prune.**\n    - A dry run moves nothing.\n\nModule src/hscaffold/module/rule/hook/guard/branch/branch.py\nclass SyncBranchesHook(Hook)\n    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)\n    COMMAND: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\")   # new\n    NO_COMMAND_MESSAGE: ClassVar[str] = \"The branches were not synchronised: no synchronisation command is set.\"   # new text\n    FAILED_MESSAGE: ClassVar[str] = \"The branches could not be synchronised.\"   (unchanged)\n    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)\n    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].\n    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].\n    - It returns at once, never waiting for the child.\n\nUsed unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, \"claude-code\", HookMode.LOCAL).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the sync-branches hook's default synchronisation command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/rule/hook/guard/branch/test_branch.py"
    ],
    "brief": "Update the tests of SyncBranchesHook: by default it now starts the engine's synchronisation, `hscaffold board prune --rebase-live`, in the background (criterion 9 of TICKET.md). Specifications: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01: sync-branches 'Prunes and rebases the local branches in the background, fast-forwards the shared work branch...'), docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05), docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).\n\nIn tests/module/rule/hook/guard/branch/test_branch.py (class TestSyncBranchesHook):\n- Replace test_without_a_command_the_hook_allows_and_says_the_verdicts_do_not_exist_yet with test_by_default_the_hook_prunes_and_rebases_the_live_branches. It asserts SyncBranchesHook().command == [\"hscaffold\", \"board\", \"prune\", \"--rebase-live\"] and SyncBranchesHook.COMMAND == (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\"), and calls no decide().\n- Add test_an_empty_command_allows_and_says_none_is_set: SyncBranchesHook(command=[]) gives ALLOW with exactly [SyncBranchesHook.NO_COMMAND_MESSAGE], and the folder stays empty.\n- Keep the other tests (the background run returning at once, silent child output, the unstartable command) unchanged.\nThe new tests fail until K13.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)\nclass BranchForward (no base)\n    FORWARDED: ClassVar[str] = \"Fast-forwarded {branch} to {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} already holds {base}.\"\n    OWN_COMMITS: ClassVar[str] = \"Left {branch} as it is: it holds commits of its own.\"\n    REFUSED: ClassVar[str] = \"Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work.\"\n    SETTINGS: ClassVar[List[str]] = [\"-c\", \"merge.autoStash=false\"]\n    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool\n    Behaviour, in repository.root through repository.git (a GitProcess):\n    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**\n    - await repository.ancestor(base_reference, \"HEAD\") is True: CURRENT line (LineKind.INFORMATION), True.\n    - await repository.ancestor(\"HEAD\", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.\n    - Else `[*SETTINGS, \"merge\", \"--ff-only\", \"--no-edit\", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.\n    - SEGitError (Git missing or timed out): WARNING log, returns False.\n    - Never reset, rebase, stash, push, or checkout -f.\n    Lines go through console.line(kind, template.format(branch=branch, base=base)).\n\nModule src/hscaffold/module/board/branch/prune/prune.py\nclass BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)\n    async def prune(self) -> ExitCode\n    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.\n    - **The branch checked out in the main checkout is never deleted by the prune.**\n    - A dry run moves nothing.\n\nModule src/hscaffold/module/rule/hook/guard/branch/branch.py\nclass SyncBranchesHook(Hook)\n    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)\n    COMMAND: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\")   # new\n    NO_COMMAND_MESSAGE: ClassVar[str] = \"The branches were not synchronised: no synchronisation command is set.\"   # new text\n    FAILED_MESSAGE: ClassVar[str] = \"The branches could not be synchronised.\"   (unchanged)\n    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)\n    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].\n    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].\n    - It returns at once, never waiting for the child.\n\nUsed unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, \"claude-code\", HookMode.LOCAL).",
    "done_when": "`uv run pytest tests/module/rule/hook/guard/branch/test_branch.py -n 2` runs and fails only on the default command and the new message that K13 adds.",
    "interface": "Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)\nclass BranchForward (no base)\n    FORWARDED: ClassVar[str] = \"Fast-forwarded {branch} to {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} already holds {base}.\"\n    OWN_COMMITS: ClassVar[str] = \"Left {branch} as it is: it holds commits of its own.\"\n    REFUSED: ClassVar[str] = \"Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work.\"\n    SETTINGS: ClassVar[List[str]] = [\"-c\", \"merge.autoStash=false\"]\n    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool\n    Behaviour, in repository.root through repository.git (a GitProcess):\n    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**\n    - await repository.ancestor(base_reference, \"HEAD\") is True: CURRENT line (LineKind.INFORMATION), True.\n    - await repository.ancestor(\"HEAD\", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.\n    - Else `[*SETTINGS, \"merge\", \"--ff-only\", \"--no-edit\", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.\n    - SEGitError (Git missing or timed out): WARNING log, returns False.\n    - Never reset, rebase, stash, push, or checkout -f.\n    Lines go through console.line(kind, template.format(branch=branch, base=base)).\n\nModule src/hscaffold/module/board/branch/prune/prune.py\nclass BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)\n    async def prune(self) -> ExitCode\n    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.\n    - **The branch checked out in the main checkout is never deleted by the prune.**\n    - A dry run moves nothing.\n\nModule src/hscaffold/module/rule/hook/guard/branch/branch.py\nclass SyncBranchesHook(Hook)\n    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)\n    COMMAND: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\")   # new\n    NO_COMMAND_MESSAGE: ClassVar[str] = \"The branches were not synchronised: no synchronisation command is set.\"   # new text\n    FAILED_MESSAGE: ClassVar[str] = \"The branches could not be synchronised.\"   (unchanged)\n    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)\n    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].\n    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].\n    - It returns at once, never waiting for the child.\n\nUsed unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, \"claude-code\", HookMode.LOCAL).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the board refresh: changed items updated, new items linked, nothing twice, dry run silent",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/board/board/creation/refresh/test_refresh.py",
      "tests/module/board/board/creation/stand_in_tool.py",
      "tests/model/module/board/register/test_register.py",
      "tests/command/board/test_create.py"
    ],
    "brief": "Write the tests of `hscaffold board refresh` (criteria 10 and 11 of TICKET.md). Specifications:\n- docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01, alternative flow 3a: 'creates the new items and links, updates every item whose title or body differs from the pages, and keeps the labels and assignees a person added');\n- docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05);\n- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-01);\n- docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19).\n\n1. tests/module/board/board/creation/stand_in_tool.py: update_item(tool_id, title, body, labels) stores the item with the new title (model_copy(update={\"title\": title})), keeps its other fields, records the call as the helper records its other write calls, and returns it. Keep every existing test of tests/module/board/board/creation/ passing.\n2. tests/module/board/board/creation/refresh/test_refresh.py, class TestBoardRefresh. The creation folder already holds five Python files, hence the sub-folder. Use its conftest fixtures and tests/module/board/board/sample_roadmap.py.\n   - After a create, a ticket title changed in a phase page gives one update_item call, with title \"T1.01 <new title>\". The board file's record carries the new title with the same tool id; updated == 1, created == 0, and the UPDATED_LINE is printed.\n   - A ticket added to the roadmap is created and linked to its epic, and to a registered prerequisite as blocked-by.\n   - A changed blocked-by adds the new blocked-by link.\n   - Labels and assignees set on the stand-in item stay: no assign, unassign or remove_label call.\n   - A second refresh calls no write operation: updated == 0 and created == 0.\n   - --dry-run (dry_run=True) makes no write call and leaves the board file byte for byte; DRY_RUN_UPDATE_LINE is printed when an item would be updated.\n   - A registered item whose page left the roadmap is neither updated, closed nor removed from the board file.\n3. tests/model/module/board/register/test_register.py: add tests of BoardRegister.replaced. It replaces in place (same position, url kept), gives a register equal to the original when the roadmap id is unknown, and leaves the original unchanged.\n4. tests/command/board/test_create.py: `board --help` lists refresh, `board refresh --help` shows --dry-run, and with no tool `board refresh` exits 0 and writes no board file, as the create tests do.\nThe tests fail until K14, K15 and K16.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/module/board/register/register.py\nclass BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])\n    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)\n    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)\n    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)\n    def replaced(self, record: BoardRecord) -> BoardRegister   # new\n    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.\n    - When no item has that roadmap_id, the new register equals self.\n    - It raises nothing of its own, logs nothing, and the model validators still run.\n\nModule src/hscaffold/module/board/board/creation/creation.py\nclass BoardCreation(BoardFlow) (existing)\n    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked\n    UPDATED_LINE: ClassVar[str] = \"Updated {updated} items whose roadmap pages changed.\"   # new\n    DRY_RUN_UPDATE_LINE: ClassVar[str] = \"Dry run: {updated} items would be updated, and nothing was written.\"   # new\n    updated (int)   # new, 0 at construction\n    def create(self) -> ExitCode (same Raises as today), after creating the missing records:\n    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.\n    - For each, adapter.update_item(registered.tool_id, f\"{record.roadmap_id} {record.title}\", self._body(record), []) is called.\n    - A Degradation is printed as a WARNING line, and the registered record stays.\n    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.\n    - On success, register.replaced(record.model_copy(update={\"tool_id\": registered.tool_id, \"url\": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.\n    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.\n    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.\n    - A registered record absent from the roadmap is neither updated, closed nor removed.\n    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.\n    - A second run gives updated == 0 and created == 0.\n    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]\n\nModule src/hscaffold/command/board/create.py\nclass CreateCommand(LifecycleCommand)\n    NAME = \"create\"; HELP; DRY_RUN_HELP   (unchanged)\n    REFRESH_NAME: ClassVar[str] = \"refresh\"   # new\n    REFRESH_HELP: ClassVar[str] = \"Create the new items of the roadmap and update those whose pages changed, keeping what a person added.\"   # new\n    def register(self, app: typer.Typer) -> None   # registers \"create\" (self.create) and \"refresh\" (self.refresh)\n    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic\n\nTest helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:\n    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.\n\nUsed unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.",
    "done_when": "`uv run pytest tests/module/board/board/creation tests/model/module/board/register/test_register.py tests/command/board/test_create.py -n 2` runs, the existing tests still pass, and only the new refresh tests fail.",
    "interface": "Module src/hscaffold/model/module/board/register/register.py\nclass BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])\n    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)\n    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)\n    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)\n    def replaced(self, record: BoardRecord) -> BoardRegister   # new\n    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.\n    - When no item has that roadmap_id, the new register equals self.\n    - It raises nothing of its own, logs nothing, and the model validators still run.\n\nModule src/hscaffold/module/board/board/creation/creation.py\nclass BoardCreation(BoardFlow) (existing)\n    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked\n    UPDATED_LINE: ClassVar[str] = \"Updated {updated} items whose roadmap pages changed.\"   # new\n    DRY_RUN_UPDATE_LINE: ClassVar[str] = \"Dry run: {updated} items would be updated, and nothing was written.\"   # new\n    updated (int)   # new, 0 at construction\n    def create(self) -> ExitCode (same Raises as today), after creating the missing records:\n    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.\n    - For each, adapter.update_item(registered.tool_id, f\"{record.roadmap_id} {record.title}\", self._body(record), []) is called.\n    - A Degradation is printed as a WARNING line, and the registered record stays.\n    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.\n    - On success, register.replaced(record.model_copy(update={\"tool_id\": registered.tool_id, \"url\": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.\n    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.\n    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.\n    - A registered record absent from the roadmap is neither updated, closed nor removed.\n    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.\n    - A second run gives updated == 0 and created == 0.\n    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]\n\nModule src/hscaffold/command/board/create.py\nclass CreateCommand(LifecycleCommand)\n    NAME = \"create\"; HELP; DRY_RUN_HELP   (unchanged)\n    REFRESH_NAME: ClassVar[str] = \"refresh\"   # new\n    REFRESH_HELP: ClassVar[str] = \"Create the new items of the roadmap and update those whose pages changed, keeping what a person added.\"   # new\n    def register(self, app: typer.Typer) -> None   # registers \"create\" (self.create) and \"refresh\" (self.refresh)\n    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic\n\nTest helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:\n    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.\n\nUsed unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Parity tests of the branch sync: remove the xfail marks of tickets-sync and sync_branches.py",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/git/test_branch.py"
    ],
    "brief": "Criterion 12 of TICKET.md asks for the parity rows tickets-sync and .claude/hooks/session/sync_branches.py to be carried, with their xfail marks removed. Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19), docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63), docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16) and docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05).\n\nIn tests/e2e/parity/git/test_branch.py (class TestBranchParity):\n- Remove the @pytest.mark.xfail of test_the_checkout_with_no_commit_of_its_own_follows_the_development_branch, and assert also that the prune's exit code is ExitCode.SUCCESS and that develop did not move.\n- Remove the @pytest.mark.xfail of test_a_session_start_synchronises_the_branches. Keep its assertions: exit SUCCESS, and NO_COMMAND_MESSAGE absent.\n- Keep the docstrings that name the parity rows. Remove the pytest import if nothing uses it any more.\nThe page docs/technical/parity.md changes in K20, not here. Both tests fail until K12 and K13.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)\nclass BranchForward (no base)\n    FORWARDED: ClassVar[str] = \"Fast-forwarded {branch} to {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} already holds {base}.\"\n    OWN_COMMITS: ClassVar[str] = \"Left {branch} as it is: it holds commits of its own.\"\n    REFUSED: ClassVar[str] = \"Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work.\"\n    SETTINGS: ClassVar[List[str]] = [\"-c\", \"merge.autoStash=false\"]\n    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool\n    Behaviour, in repository.root through repository.git (a GitProcess):\n    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**\n    - await repository.ancestor(base_reference, \"HEAD\") is True: CURRENT line (LineKind.INFORMATION), True.\n    - await repository.ancestor(\"HEAD\", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.\n    - Else `[*SETTINGS, \"merge\", \"--ff-only\", \"--no-edit\", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.\n    - SEGitError (Git missing or timed out): WARNING log, returns False.\n    - Never reset, rebase, stash, push, or checkout -f.\n    Lines go through console.line(kind, template.format(branch=branch, base=base)).\n\nModule src/hscaffold/module/board/branch/prune/prune.py\nclass BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)\n    async def prune(self) -> ExitCode\n    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.\n    - **The branch checked out in the main checkout is never deleted by the prune.**\n    - A dry run moves nothing.\n\nModule src/hscaffold/module/rule/hook/guard/branch/branch.py\nclass SyncBranchesHook(Hook)\n    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)\n    COMMAND: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\")   # new\n    NO_COMMAND_MESSAGE: ClassVar[str] = \"The branches were not synchronised: no synchronisation command is set.\"   # new text\n    FAILED_MESSAGE: ClassVar[str] = \"The branches could not be synchronised.\"   (unchanged)\n    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)\n    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].\n    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].\n    - It returns at once, never waiting for the child.\n\nUsed unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, \"claude-code\", HookMode.LOCAL).",
    "done_when": "`uv run pytest tests/e2e/parity/git/test_branch.py -n 2` runs with no xfail mark left in the file, and fails only on the two tests K12 and K13 make pass.",
    "interface": "Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)\nclass BranchForward (no base)\n    FORWARDED: ClassVar[str] = \"Fast-forwarded {branch} to {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} already holds {base}.\"\n    OWN_COMMITS: ClassVar[str] = \"Left {branch} as it is: it holds commits of its own.\"\n    REFUSED: ClassVar[str] = \"Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work.\"\n    SETTINGS: ClassVar[List[str]] = [\"-c\", \"merge.autoStash=false\"]\n    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool\n    Behaviour, in repository.root through repository.git (a GitProcess):\n    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**\n    - await repository.ancestor(base_reference, \"HEAD\") is True: CURRENT line (LineKind.INFORMATION), True.\n    - await repository.ancestor(\"HEAD\", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.\n    - Else `[*SETTINGS, \"merge\", \"--ff-only\", \"--no-edit\", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.\n    - SEGitError (Git missing or timed out): WARNING log, returns False.\n    - Never reset, rebase, stash, push, or checkout -f.\n    Lines go through console.line(kind, template.format(branch=branch, base=base)).\n\nModule src/hscaffold/module/board/branch/prune/prune.py\nclass BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)\n    async def prune(self) -> ExitCode\n    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.\n    - **The branch checked out in the main checkout is never deleted by the prune.**\n    - A dry run moves nothing.\n\nModule src/hscaffold/module/rule/hook/guard/branch/branch.py\nclass SyncBranchesHook(Hook)\n    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)\n    COMMAND: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\")   # new\n    NO_COMMAND_MESSAGE: ClassVar[str] = \"The branches were not synchronised: no synchronisation command is set.\"   # new text\n    FAILED_MESSAGE: ClassVar[str] = \"The branches could not be synchronised.\"   (unchanged)\n    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)\n    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].\n    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].\n    - It returns at once, never waiting for the child.\n\nUsed unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, \"claude-code\", HookMode.LOCAL).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Parity test of the board refresh: remove the xfail mark of board-refresh",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/parity/git/test_board.py",
      "tests/module/board/move/stand_in_tool.py"
    ],
    "brief": "Criterion 12 of TICKET.md asks for the parity row board-refresh to be carried, with its xfail mark removed. Specifications: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19), docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01) and docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05).\n\n1. tests/module/board/move/stand_in_tool.py: update_item(tool_id, title, body, labels) stores the found item with the new title (self.items[tool_id] = item.model_copy(update={\"title\": title})), keeps its column, labels and assignee, and returns it. Keep every test that uses this helper passing: tests/module/board/move/, tests/module/board/sync/ and tests/e2e/parity/git/.\n2. tests/e2e/parity/git/test_board.py: remove the @pytest.mark.xfail of test_a_title_changed_in_the_roadmap_reaches_the_board and keep its body. Add an assertion that the column BoardSync gave T1.01 is unchanged by the refresh. Remove the pytest import if nothing uses it any more.\nThe page docs/technical/parity.md changes in K20. The test fails until K15.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/module/board/register/register.py\nclass BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])\n    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)\n    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)\n    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)\n    def replaced(self, record: BoardRecord) -> BoardRegister   # new\n    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.\n    - When no item has that roadmap_id, the new register equals self.\n    - It raises nothing of its own, logs nothing, and the model validators still run.\n\nModule src/hscaffold/module/board/board/creation/creation.py\nclass BoardCreation(BoardFlow) (existing)\n    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked\n    UPDATED_LINE: ClassVar[str] = \"Updated {updated} items whose roadmap pages changed.\"   # new\n    DRY_RUN_UPDATE_LINE: ClassVar[str] = \"Dry run: {updated} items would be updated, and nothing was written.\"   # new\n    updated (int)   # new, 0 at construction\n    def create(self) -> ExitCode (same Raises as today), after creating the missing records:\n    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.\n    - For each, adapter.update_item(registered.tool_id, f\"{record.roadmap_id} {record.title}\", self._body(record), []) is called.\n    - A Degradation is printed as a WARNING line, and the registered record stays.\n    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.\n    - On success, register.replaced(record.model_copy(update={\"tool_id\": registered.tool_id, \"url\": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.\n    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.\n    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.\n    - A registered record absent from the roadmap is neither updated, closed nor removed.\n    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.\n    - A second run gives updated == 0 and created == 0.\n    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]\n\nModule src/hscaffold/command/board/create.py\nclass CreateCommand(LifecycleCommand)\n    NAME = \"create\"; HELP; DRY_RUN_HELP   (unchanged)\n    REFRESH_NAME: ClassVar[str] = \"refresh\"   # new\n    REFRESH_HELP: ClassVar[str] = \"Create the new items of the roadmap and update those whose pages changed, keeping what a person added.\"   # new\n    def register(self, app: typer.Typer) -> None   # registers \"create\" (self.create) and \"refresh\" (self.refresh)\n    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic\n\nTest helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:\n    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.\n\nUsed unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.",
    "done_when": "`uv run pytest tests/e2e/parity/git/test_board.py tests/module/board/move tests/module/board/sync -n 2` runs with no xfail mark left in test_board.py, and fails only on test_a_title_changed_in_the_roadmap_reaches_the_board.",
    "interface": "Module src/hscaffold/model/module/board/register/register.py\nclass BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])\n    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)\n    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)\n    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)\n    def replaced(self, record: BoardRecord) -> BoardRegister   # new\n    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.\n    - When no item has that roadmap_id, the new register equals self.\n    - It raises nothing of its own, logs nothing, and the model validators still run.\n\nModule src/hscaffold/module/board/board/creation/creation.py\nclass BoardCreation(BoardFlow) (existing)\n    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked\n    UPDATED_LINE: ClassVar[str] = \"Updated {updated} items whose roadmap pages changed.\"   # new\n    DRY_RUN_UPDATE_LINE: ClassVar[str] = \"Dry run: {updated} items would be updated, and nothing was written.\"   # new\n    updated (int)   # new, 0 at construction\n    def create(self) -> ExitCode (same Raises as today), after creating the missing records:\n    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.\n    - For each, adapter.update_item(registered.tool_id, f\"{record.roadmap_id} {record.title}\", self._body(record), []) is called.\n    - A Degradation is printed as a WARNING line, and the registered record stays.\n    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.\n    - On success, register.replaced(record.model_copy(update={\"tool_id\": registered.tool_id, \"url\": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.\n    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.\n    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.\n    - A registered record absent from the roadmap is neither updated, closed nor removed.\n    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.\n    - A second run gives updated == 0 and created == 0.\n    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]\n\nModule src/hscaffold/command/board/create.py\nclass CreateCommand(LifecycleCommand)\n    NAME = \"create\"; HELP; DRY_RUN_HELP   (unchanged)\n    REFRESH_NAME: ClassVar[str] = \"refresh\"   # new\n    REFRESH_HELP: ClassVar[str] = \"Create the new items of the roadmap and update those whose pages changed, keeping what a person added.\"   # new\n    def register(self, app: typer.Typer) -> None   # registers \"create\" (self.create) and \"refresh\" (self.refresh)\n    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic\n\nTest helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:\n    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.\n\nUsed unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "GitProcess names the credential to set when Git would have prompted",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/core/git/process/process.py"
    ],
    "brief": "Implement criterion 5 of REQ-T03-09 in core: a Git call that would ask for a credential fails at once (GIT_TERMINAL_PROMPT=0 already does that) with Git's message, and the engine names the credential to set. Specifications: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md (REQ-T08-03) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).\n\nIn src/hscaffold/core/git/process/process.py:\n- Add CREDENTIAL_MARKERS and CREDENTIAL_ACTION, as the interface gives them.\n- call_bytes picks the action, CREDENTIAL_ACTION or ACTION, from the failure line that _first_line already gives. Add a private helper _action(self, line: str) -> str, with a DEBUG log.\n- Document both ClassVars under Attributes:, and record the behaviour under Notes:.\n- Never log the failure line itself, since it may quote a URL; keep logging the sub-command, the folder and the exit code.\nGitCommand stays unchanged. Follow AGENT.md: banners, Google docstrings, the exception-and-log-messages skill for the raise, and British English.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/core/git/process/process.py\nclass GitProcess (no base)\n    GIT_TIMEOUT_S: ClassVar[int] = 120\n    ACTION: ClassVar[str] = GitCommand.ACTION\n    ERROR_PREFIXES: ClassVar[Tuple[str, ...]] = (\"fatal:\", \"error:\")\n    CREDENTIAL_MARKERS: ClassVar[Tuple[str, ...]] = (\"terminal prompts disabled\", \"could not read Username\", \"could not read Password\", \"Authentication failed\")   # new\n    CREDENTIAL_ACTION: ClassVar[str] = \"Set the credential of the Git host with hscaffold credentials set, or give Git a credential helper, then run it again.\"   # new\n    def __init__(self, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str\n    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes\n    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]\n    call and call_bytes raise SEGitError (from hscaffold.core.git.exception), whose attributes are cause and action:\n    - cause == f\"Git {sub_command} failed in {cwd}: {line}\", where line is Git's first fatal:/error: line (else its first non-empty line), as today;\n    - action == CREDENTIAL_ACTION when line holds any of CREDENTIAL_MARKERS (a case-sensitive substring), else ACTION;\n    - the failure is logged at ERROR before the raise, and no credential and no URL user information is logged.\n    SEGitError is also raised, with ACTION, when Git is missing, cannot start or times out.\n\nModule src/hscaffold/core/git/command/command.py (unchanged)\nclass GitCommand(AsyncRunnable)\n    ACTION: ClassVar[str]\n    FIXED_ENVIRONMENT: ClassVar[Dict[str, str]] = {\"GIT_TERMINAL_PROMPT\": \"0\", \"LC_ALL\": \"C\", \"LANGUAGE\": \"C\"}\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    def _environment(self) -> Dict[str, str]   # {**os.environ, **environment, **FIXED_ENVIRONMENT}\n    sub_command (property) -> str; exit_code: Optional[int]; stdout: bytes; stderr: bytes\n    It starts `<executable> -c core.quotepath=false <arguments>` with stdin DEVNULL, through initialize/run/close and execute() of AsyncRunnable.\n\nModule src/hscaffold/core/git/command/factory/factory.py (unchanged)\nclass GitCommandFactory(RunnableFactory[GitCommand]): __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None); def create(self) -> GitCommand\n\nTest helper tests/core/git/process/credential_server.py\nclass CredentialServer: def __init__(self) -> None; def start(self) -> str (returns \"http://127.0.0.1:<port>/repo.git\"); def stop(self) -> None. It answers every GET and POST with 401 and WWW-Authenticate: Basic realm=\"hscaffold-test\".",
    "done_when": "`uv run pytest tests/core/git -n 2` passes, and `uv run ruff check src/hscaffold/core/git` and `uv run mypy src/hscaffold/core/git` are clean.",
    "interface": "Module src/hscaffold/core/git/process/process.py\nclass GitProcess (no base)\n    GIT_TIMEOUT_S: ClassVar[int] = 120\n    ACTION: ClassVar[str] = GitCommand.ACTION\n    ERROR_PREFIXES: ClassVar[Tuple[str, ...]] = (\"fatal:\", \"error:\")\n    CREDENTIAL_MARKERS: ClassVar[Tuple[str, ...]] = (\"terminal prompts disabled\", \"could not read Username\", \"could not read Password\", \"Authentication failed\")   # new\n    CREDENTIAL_ACTION: ClassVar[str] = \"Set the credential of the Git host with hscaffold credentials set, or give Git a credential helper, then run it again.\"   # new\n    def __init__(self, executable: str = \"git\", logger: Optional[Logger] = None) -> None\n    async def call(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> str\n    async def call_bytes(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> bytes\n    async def probe(self, arguments: List[str], cwd: Path, environment: Optional[Dict[str, str]] = None) -> Tuple[int, str]\n    call and call_bytes raise SEGitError (from hscaffold.core.git.exception), whose attributes are cause and action:\n    - cause == f\"Git {sub_command} failed in {cwd}: {line}\", where line is Git's first fatal:/error: line (else its first non-empty line), as today;\n    - action == CREDENTIAL_ACTION when line holds any of CREDENTIAL_MARKERS (a case-sensitive substring), else ACTION;\n    - the failure is logged at ERROR before the raise, and no credential and no URL user information is logged.\n    SEGitError is also raised, with ACTION, when Git is missing, cannot start or times out.\n\nModule src/hscaffold/core/git/command/command.py (unchanged)\nclass GitCommand(AsyncRunnable)\n    ACTION: ClassVar[str]\n    FIXED_ENVIRONMENT: ClassVar[Dict[str, str]] = {\"GIT_TERMINAL_PROMPT\": \"0\", \"LC_ALL\": \"C\", \"LANGUAGE\": \"C\"}\n    def __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None) -> None\n    def _environment(self) -> Dict[str, str]   # {**os.environ, **environment, **FIXED_ENVIRONMENT}\n    sub_command (property) -> str; exit_code: Optional[int]; stdout: bytes; stderr: bytes\n    It starts `<executable> -c core.quotepath=false <arguments>` with stdin DEVNULL, through initialize/run/close and execute() of AsyncRunnable.\n\nModule src/hscaffold/core/git/command/factory/factory.py (unchanged)\nclass GitCommandFactory(RunnableFactory[GitCommand]): __init__(self, executable: str, arguments: List[str], cwd: Path, timeout_s: int, environment: Optional[Dict[str, str]] = None, logger: Optional[Logger] = None); def create(self) -> GitCommand\n\nTest helper tests/core/git/process/credential_server.py\nclass CredentialServer: def __init__(self) -> None; def start(self) -> str (returns \"http://127.0.0.1:<port>/repo.git\"); def stop(self) -> None. It answers every GET and POST with 401 and WWW-Authenticate: Basic realm=\"hscaffold-test\".",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Setup: git init and the Git check run through GitCommand",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K03"
    ],
    "files": [
      "src/hscaffold/module/setup/generation/repository/init.py",
      "src/hscaffold/module/setup/check/machine/machine.py",
      "tests/module/setup/generation/repository/factory/test_factory.py",
      "tests/module/setup/generation/repository/test_init.py"
    ],
    "brief": "Convert the two Git calls of the setup module to the one Git command class of core, as REQ-T03-09 requires: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).\n\n- RepositoryInit (src/hscaffold/module/setup/generation/repository/init.py) builds a GitCommand through GitCommandFactory and executes it, in place of asyncio.create_subprocess_exec. It maps SEGitError and a non-zero exit code to SERepositoryInitGitFailed as the interface says. The process attribute and the killing in close() go: GitCommand.execute closes its own process. It keeps never committing and never adding a remote (UC-F1-07, D10).\n- MachineCheck._git (src/hscaffold/module/setup/check/machine/machine.py) runs `--version` through GitCommandFactory, with the executable found by shutil.which, in place of MachineProbeFactory. MachineProbe stays for whatever else uses it.\n- Update the Attributes: and Notes: of both docstrings.\n- Existing tests to keep passing: tests/module/setup/generation/repository/, tests/module/setup/check/machine/ and tests/module/setup/ (init flows).\n- After this task, the git-command rule of K01 no longer names init.py.\nAGENT.md applies: Lifecycle and factories (a runnable built only by its factory), logging at ERROR before each raise, Google docstrings and banners.\n\nInterface (the tests and the code meet on it): Test helper tests/core/git/recording_git.py\nclass RecordingGit\n    def __init__(self, folder: Path) -> None\n    def install(self) -> Path\n    - It writes folder/\"git\", an executable Python script (shebang sys.executable, mode 0o755). The script appends one JSON line per call to folder/\"calls.jsonl\", with the keys \"arguments\" (sys.argv[1:]), \"LC_ALL\", \"LANGUAGE\" and \"GIT_TERMINAL_PROMPT\" (each a str or null), then runs the real Git (shutil.which(\"git\") resolved at install time, never folder/git) with the same arguments, stdin, stdout and stderr, and exits with its code.\n    - It returns the script's path.\n    def calls(self) -> List[Dict[str, JsonValue]]   # the recorded lines, in order; [] when none\n\nModule src/hscaffold/module/setup/generation/repository/init.py\nclass RepositoryInit(AsyncRunnable)\n    GIT_FOLDER: ClassVar[str] = \".git\"; ALREADY_REPOSITORY: ClassVar[str]; GIT_TIMEOUT_S: ClassVar[int] = 60; ACTION: ClassVar[str]   (unchanged)\n    def __init__(self, project_root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None   (unchanged)\n    attributes project_root, executable, existing (bool), reason (Optional[str]) and created (bool), unchanged; `process` is replaced by `command: Optional[GitCommand]`, None until run() builds it\n    async def initialize(self) -> None   (unchanged)\n    async def run(self) -> None: unless existing, builds GitCommandFactory(self.executable, [\"init\"], self.project_root, self.GIT_TIMEOUT_S).create() into self.command and awaits its execute().\n        Raises SERepositoryInitGitFailed (hscaffold.module.setup.generation.repository.exception):\n        - from SEGitError when Git is missing, cannot start or times out, with a cause naming the folder and ACTION;\n        - when exit_code != 0, with cause f\"Git cannot initialise {project_root}: {first non-empty stderr line}\" and ACTION.\n        On success created = True.\n    async def close(self) -> None: stops nothing of its own (GitCommand.execute closes its process), safe when run() never started.\n\nModule src/hscaffold/module/setup/check/machine/machine.py\nclass MachineCheck (no base)\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"; VERSION_TIMEOUT_S: ClassVar[int] = 10   (unchanged)\n    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None   (unchanged)\n    async def check(self) -> List[CheckResult]   (unchanged)\n    async def _git(self) -> CheckResult\n    - path = shutil.which(GIT_EXECUTABLE, path=environment PATH); None gives FAIL \"not found\".\n    - Else it runs GitCommandFactory(path, [\"--version\"], <self.folder or its nearest existing parent>, VERSION_TIMEOUT_S).create().execute().\n    - SEGitError, exit_code != 0 or an empty stdout give FAIL \"not found\", with a WARNING.\n    - Else it gives OK, with detail = stdout decoded as UTF-8 (errors \"replace\") and stripped.\n\nModule src/hscaffold/module/rule/pack/backlog/backlog.py\nclass RuleBacklogFile (no base)\n    GIT_LISTING: ClassVar[List[str]] = [\"ls-files\", \"--cached\", \"--others\", \"--exclude-standard\", \"-z\"]   # no \"git\" any more\n    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None   # new attribute git (GitProcess), GitProcess() when None\n    async def project_files(self, config: HarnessConfig) -> List[str]   (unchanged signature)\n    - It lists through await self.git.call_bytes(list(GIT_LISTING), self.root) and decodes the output strictly as UTF-8.\n    - SEGitError, a UnicodeDecodeError or an output that does not end in NUL make it walk the folders, with a WARNING, as today.\n    The other public methods (path, read, render, in_scope, breaking, review) are unchanged.\n\nUsed unchanged: GitProcess(executable: str = \"git\", logger=None) of hscaffold.core.git.process.process; GitCommandFactory(executable, arguments, cwd, timeout_s, environment=None).create() -> GitCommand of hscaffold.core.git.command.factory.factory; GitCommand.exit_code, stdout and stderr; SEGitError of hscaffold.core.git.exception.",
    "done_when": "`uv run pytest tests/module/setup/generation/repository tests/module/setup/check/machine -n 2` passes. `uv run pytest tests/convention/test_repository_conventions.py -n 2` no longer names src/hscaffold/module/setup/. `uv run ruff check src/hscaffold/module/setup` and `uv run mypy src/hscaffold/module/setup` are clean.",
    "interface": "Test helper tests/core/git/recording_git.py\nclass RecordingGit\n    def __init__(self, folder: Path) -> None\n    def install(self) -> Path\n    - It writes folder/\"git\", an executable Python script (shebang sys.executable, mode 0o755). The script appends one JSON line per call to folder/\"calls.jsonl\", with the keys \"arguments\" (sys.argv[1:]), \"LC_ALL\", \"LANGUAGE\" and \"GIT_TERMINAL_PROMPT\" (each a str or null), then runs the real Git (shutil.which(\"git\") resolved at install time, never folder/git) with the same arguments, stdin, stdout and stderr, and exits with its code.\n    - It returns the script's path.\n    def calls(self) -> List[Dict[str, JsonValue]]   # the recorded lines, in order; [] when none\n\nModule src/hscaffold/module/setup/generation/repository/init.py\nclass RepositoryInit(AsyncRunnable)\n    GIT_FOLDER: ClassVar[str] = \".git\"; ALREADY_REPOSITORY: ClassVar[str]; GIT_TIMEOUT_S: ClassVar[int] = 60; ACTION: ClassVar[str]   (unchanged)\n    def __init__(self, project_root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None   (unchanged)\n    attributes project_root, executable, existing (bool), reason (Optional[str]) and created (bool), unchanged; `process` is replaced by `command: Optional[GitCommand]`, None until run() builds it\n    async def initialize(self) -> None   (unchanged)\n    async def run(self) -> None: unless existing, builds GitCommandFactory(self.executable, [\"init\"], self.project_root, self.GIT_TIMEOUT_S).create() into self.command and awaits its execute().\n        Raises SERepositoryInitGitFailed (hscaffold.module.setup.generation.repository.exception):\n        - from SEGitError when Git is missing, cannot start or times out, with a cause naming the folder and ACTION;\n        - when exit_code != 0, with cause f\"Git cannot initialise {project_root}: {first non-empty stderr line}\" and ACTION.\n        On success created = True.\n    async def close(self) -> None: stops nothing of its own (GitCommand.execute closes its process), safe when run() never started.\n\nModule src/hscaffold/module/setup/check/machine/machine.py\nclass MachineCheck (no base)\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"; VERSION_TIMEOUT_S: ClassVar[int] = 10   (unchanged)\n    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None   (unchanged)\n    async def check(self) -> List[CheckResult]   (unchanged)\n    async def _git(self) -> CheckResult\n    - path = shutil.which(GIT_EXECUTABLE, path=environment PATH); None gives FAIL \"not found\".\n    - Else it runs GitCommandFactory(path, [\"--version\"], <self.folder or its nearest existing parent>, VERSION_TIMEOUT_S).create().execute().\n    - SEGitError, exit_code != 0 or an empty stdout give FAIL \"not found\", with a WARNING.\n    - Else it gives OK, with detail = stdout decoded as UTF-8 (errors \"replace\") and stripped.\n\nModule src/hscaffold/module/rule/pack/backlog/backlog.py\nclass RuleBacklogFile (no base)\n    GIT_LISTING: ClassVar[List[str]] = [\"ls-files\", \"--cached\", \"--others\", \"--exclude-standard\", \"-z\"]   # no \"git\" any more\n    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None   # new attribute git (GitProcess), GitProcess() when None\n    async def project_files(self, config: HarnessConfig) -> List[str]   (unchanged signature)\n    - It lists through await self.git.call_bytes(list(GIT_LISTING), self.root) and decodes the output strictly as UTF-8.\n    - SEGitError, a UnicodeDecodeError or an output that does not end in NUL make it walk the folders, with a WARNING, as today.\n    The other public methods (path, read, render, in_scope, breaking, review) are unchanged.\n\nUsed unchanged: GitProcess(executable: str = \"git\", logger=None) of hscaffold.core.git.process.process; GitCommandFactory(executable, arguments, cwd, timeout_s, environment=None).create() -> GitCommand of hscaffold.core.git.command.factory.factory; GitCommand.exit_code, stdout and stderr; SEGitError of hscaffold.core.git.exception.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Rule backlog: the file listing runs through GitProcess",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K03"
    ],
    "files": [
      "src/hscaffold/module/rule/pack/backlog/backlog.py"
    ],
    "brief": "Convert the `git ls-files` of RuleBacklogFile from EnforcerCommandRunFactory to GitProcess, as REQ-T03-09 requires: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09, criteria 1, 2 and 4) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).\n\n- In src/hscaffold/module/rule/pack/backlog/backlog.py, add the git parameter (before logger) and its attribute, as the interface says.\n- Drop \"git\" from GIT_LISTING.\n- _listed_by_git calls await self.git.call_bytes(list(self.GIT_LISTING), self.root). It catches SEGitError, and a UnicodeDecodeError from a strict UTF-8 decode, and walks the folders with the same WARNING lines as today. The NUL-ending check stays.\n- Remove the imports of EnforcerCommandRunFactory and SERuleEnforcerRunError if nothing else uses them.\n- Update the Notes: of the class docstring (Git runs through GitProcess).\n- Existing tests to keep passing: tests/module/rule/pack/backlog/ and tests/module/rule/.\n- After this task, the git-command rule of K01 no longer names backlog.py.\nAGENT.md applies.\n\nInterface (the tests and the code meet on it): Test helper tests/core/git/recording_git.py\nclass RecordingGit\n    def __init__(self, folder: Path) -> None\n    def install(self) -> Path\n    - It writes folder/\"git\", an executable Python script (shebang sys.executable, mode 0o755). The script appends one JSON line per call to folder/\"calls.jsonl\", with the keys \"arguments\" (sys.argv[1:]), \"LC_ALL\", \"LANGUAGE\" and \"GIT_TERMINAL_PROMPT\" (each a str or null), then runs the real Git (shutil.which(\"git\") resolved at install time, never folder/git) with the same arguments, stdin, stdout and stderr, and exits with its code.\n    - It returns the script's path.\n    def calls(self) -> List[Dict[str, JsonValue]]   # the recorded lines, in order; [] when none\n\nModule src/hscaffold/module/setup/generation/repository/init.py\nclass RepositoryInit(AsyncRunnable)\n    GIT_FOLDER: ClassVar[str] = \".git\"; ALREADY_REPOSITORY: ClassVar[str]; GIT_TIMEOUT_S: ClassVar[int] = 60; ACTION: ClassVar[str]   (unchanged)\n    def __init__(self, project_root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None   (unchanged)\n    attributes project_root, executable, existing (bool), reason (Optional[str]) and created (bool), unchanged; `process` is replaced by `command: Optional[GitCommand]`, None until run() builds it\n    async def initialize(self) -> None   (unchanged)\n    async def run(self) -> None: unless existing, builds GitCommandFactory(self.executable, [\"init\"], self.project_root, self.GIT_TIMEOUT_S).create() into self.command and awaits its execute().\n        Raises SERepositoryInitGitFailed (hscaffold.module.setup.generation.repository.exception):\n        - from SEGitError when Git is missing, cannot start or times out, with a cause naming the folder and ACTION;\n        - when exit_code != 0, with cause f\"Git cannot initialise {project_root}: {first non-empty stderr line}\" and ACTION.\n        On success created = True.\n    async def close(self) -> None: stops nothing of its own (GitCommand.execute closes its process), safe when run() never started.\n\nModule src/hscaffold/module/setup/check/machine/machine.py\nclass MachineCheck (no base)\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"; VERSION_TIMEOUT_S: ClassVar[int] = 10   (unchanged)\n    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None   (unchanged)\n    async def check(self) -> List[CheckResult]   (unchanged)\n    async def _git(self) -> CheckResult\n    - path = shutil.which(GIT_EXECUTABLE, path=environment PATH); None gives FAIL \"not found\".\n    - Else it runs GitCommandFactory(path, [\"--version\"], <self.folder or its nearest existing parent>, VERSION_TIMEOUT_S).create().execute().\n    - SEGitError, exit_code != 0 or an empty stdout give FAIL \"not found\", with a WARNING.\n    - Else it gives OK, with detail = stdout decoded as UTF-8 (errors \"replace\") and stripped.\n\nModule src/hscaffold/module/rule/pack/backlog/backlog.py\nclass RuleBacklogFile (no base)\n    GIT_LISTING: ClassVar[List[str]] = [\"ls-files\", \"--cached\", \"--others\", \"--exclude-standard\", \"-z\"]   # no \"git\" any more\n    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None   # new attribute git (GitProcess), GitProcess() when None\n    async def project_files(self, config: HarnessConfig) -> List[str]   (unchanged signature)\n    - It lists through await self.git.call_bytes(list(GIT_LISTING), self.root) and decodes the output strictly as UTF-8.\n    - SEGitError, a UnicodeDecodeError or an output that does not end in NUL make it walk the folders, with a WARNING, as today.\n    The other public methods (path, read, render, in_scope, breaking, review) are unchanged.\n\nUsed unchanged: GitProcess(executable: str = \"git\", logger=None) of hscaffold.core.git.process.process; GitCommandFactory(executable, arguments, cwd, timeout_s, environment=None).create() -> GitCommand of hscaffold.core.git.command.factory.factory; GitCommand.exit_code, stdout and stderr; SEGitError of hscaffold.core.git.exception.",
    "done_when": "`uv run pytest tests/module/rule/pack/backlog -n 2` passes. `uv run pytest tests/convention/test_repository_conventions.py -n 2` no longer names src/hscaffold/module/rule/. `uv run ruff check src/hscaffold/module/rule/pack` and `uv run mypy src/hscaffold/module/rule/pack` are clean.",
    "interface": "Test helper tests/core/git/recording_git.py\nclass RecordingGit\n    def __init__(self, folder: Path) -> None\n    def install(self) -> Path\n    - It writes folder/\"git\", an executable Python script (shebang sys.executable, mode 0o755). The script appends one JSON line per call to folder/\"calls.jsonl\", with the keys \"arguments\" (sys.argv[1:]), \"LC_ALL\", \"LANGUAGE\" and \"GIT_TERMINAL_PROMPT\" (each a str or null), then runs the real Git (shutil.which(\"git\") resolved at install time, never folder/git) with the same arguments, stdin, stdout and stderr, and exits with its code.\n    - It returns the script's path.\n    def calls(self) -> List[Dict[str, JsonValue]]   # the recorded lines, in order; [] when none\n\nModule src/hscaffold/module/setup/generation/repository/init.py\nclass RepositoryInit(AsyncRunnable)\n    GIT_FOLDER: ClassVar[str] = \".git\"; ALREADY_REPOSITORY: ClassVar[str]; GIT_TIMEOUT_S: ClassVar[int] = 60; ACTION: ClassVar[str]   (unchanged)\n    def __init__(self, project_root: Path, executable: str = \"git\", logger: Optional[Logger] = None) -> None   (unchanged)\n    attributes project_root, executable, existing (bool), reason (Optional[str]) and created (bool), unchanged; `process` is replaced by `command: Optional[GitCommand]`, None until run() builds it\n    async def initialize(self) -> None   (unchanged)\n    async def run(self) -> None: unless existing, builds GitCommandFactory(self.executable, [\"init\"], self.project_root, self.GIT_TIMEOUT_S).create() into self.command and awaits its execute().\n        Raises SERepositoryInitGitFailed (hscaffold.module.setup.generation.repository.exception):\n        - from SEGitError when Git is missing, cannot start or times out, with a cause naming the folder and ACTION;\n        - when exit_code != 0, with cause f\"Git cannot initialise {project_root}: {first non-empty stderr line}\" and ACTION.\n        On success created = True.\n    async def close(self) -> None: stops nothing of its own (GitCommand.execute closes its process), safe when run() never started.\n\nModule src/hscaffold/module/setup/check/machine/machine.py\nclass MachineCheck (no base)\n    GIT_EXECUTABLE: ClassVar[str] = \"git\"; VERSION_TIMEOUT_S: ClassVar[int] = 10   (unchanged)\n    def __init__(self, folder: Path, probe: ModeProbe, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None   (unchanged)\n    async def check(self) -> List[CheckResult]   (unchanged)\n    async def _git(self) -> CheckResult\n    - path = shutil.which(GIT_EXECUTABLE, path=environment PATH); None gives FAIL \"not found\".\n    - Else it runs GitCommandFactory(path, [\"--version\"], <self.folder or its nearest existing parent>, VERSION_TIMEOUT_S).create().execute().\n    - SEGitError, exit_code != 0 or an empty stdout give FAIL \"not found\", with a WARNING.\n    - Else it gives OK, with detail = stdout decoded as UTF-8 (errors \"replace\") and stripped.\n\nModule src/hscaffold/module/rule/pack/backlog/backlog.py\nclass RuleBacklogFile (no base)\n    GIT_LISTING: ClassVar[List[str]] = [\"ls-files\", \"--cached\", \"--others\", \"--exclude-standard\", \"-z\"]   # no \"git\" any more\n    def __init__(self, root: Path, enforcer: Optional[RuleEnforcer] = None, text: Optional[TextFile] = None, packs: Optional[PackSet] = None, git: Optional[GitProcess] = None, logger: Optional[Logger] = None) -> None   # new attribute git (GitProcess), GitProcess() when None\n    async def project_files(self, config: HarnessConfig) -> List[str]   (unchanged signature)\n    - It lists through await self.git.call_bytes(list(GIT_LISTING), self.root) and decodes the output strictly as UTF-8.\n    - SEGitError, a UnicodeDecodeError or an output that does not end in NUL make it walk the folders, with a WARNING, as today.\n    The other public methods (path, read, render, in_scope, breaking, review) are unchanged.\n\nUsed unchanged: GitProcess(executable: str = \"git\", logger=None) of hscaffold.core.git.process.process; GitCommandFactory(executable, arguments, cwd, timeout_s, environment=None).create() -> GitCommand of hscaffold.core.git.command.factory.factory; GitCommand.exit_code, stdout and stderr; SEGitError of hscaffold.core.git.exception.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "BranchForward and its use in the prune: the shared work branch follows the development branch",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/board/branch/forward/__init__.py",
      "src/hscaffold/module/board/branch/forward/forward.py",
      "src/hscaffold/module/board/branch/prune/prune.py",
      "src/hscaffold/module/board/branch/judge/judge.py"
    ],
    "brief": "Implement the fast-forward of the sync. With --rebase-live, after rebasing the live branches, the prune fast-forwards the branch checked out in the main checkout to the development branch when it holds no commit of its own. The main and development branches are never rebased, reset or force-pushed. Specifications:\n- docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01);\n- docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16);\n- docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05);\n- docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63);\n- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-01).\n\n1. Create src/hscaffold/module/board/branch/forward/__init__.py (empty) and forward/forward.py, with BranchForward exactly as the interface gives it. Every Git call goes through repository.git, a GitProcess. Uncommitted work is never discarded: the fast-forward relies on `merge --ff-only` with merge.autoStash=false, which refuses to overwrite it, and a refusal is a skipped line, never a failure.\n2. In src/hscaffold/module/board/branch/prune/prune.py, call BranchForward after BranchRebase when rebase_live and not dry_run, as the interface says, and update the docstrings.\n3. Make sure the prune never deletes or removes the branch checked out in the main checkout, nor its worktree. When the survey's verdicts doom it (a branch with no commit of its own reads as merged), keep it out of the deletions in src/hscaffold/module/board/branch/judge/judge.py, as a checked-out branch is kept. Change judge.py only if the tests of K04 and K07 show it is needed.\nExisting tests to keep passing: tests/module/board/branch/ and tests/command/board/test_prune.py. AGENT.md applies: one class per file, banners, async after sync, Google docstrings, logs at each level, and no em dash.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)\nclass BranchForward (no base)\n    FORWARDED: ClassVar[str] = \"Fast-forwarded {branch} to {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} already holds {base}.\"\n    OWN_COMMITS: ClassVar[str] = \"Left {branch} as it is: it holds commits of its own.\"\n    REFUSED: ClassVar[str] = \"Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work.\"\n    SETTINGS: ClassVar[List[str]] = [\"-c\", \"merge.autoStash=false\"]\n    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool\n    Behaviour, in repository.root through repository.git (a GitProcess):\n    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**\n    - await repository.ancestor(base_reference, \"HEAD\") is True: CURRENT line (LineKind.INFORMATION), True.\n    - await repository.ancestor(\"HEAD\", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.\n    - Else `[*SETTINGS, \"merge\", \"--ff-only\", \"--no-edit\", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.\n    - SEGitError (Git missing or timed out): WARNING log, returns False.\n    - Never reset, rebase, stash, push, or checkout -f.\n    Lines go through console.line(kind, template.format(branch=branch, base=base)).\n\nModule src/hscaffold/module/board/branch/prune/prune.py\nclass BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)\n    async def prune(self) -> ExitCode\n    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.\n    - **The branch checked out in the main checkout is never deleted by the prune.**\n    - A dry run moves nothing.\n\nModule src/hscaffold/module/rule/hook/guard/branch/branch.py\nclass SyncBranchesHook(Hook)\n    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)\n    COMMAND: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\")   # new\n    NO_COMMAND_MESSAGE: ClassVar[str] = \"The branches were not synchronised: no synchronisation command is set.\"   # new text\n    FAILED_MESSAGE: ClassVar[str] = \"The branches could not be synchronised.\"   (unchanged)\n    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)\n    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].\n    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].\n    - It returns at once, never waiting for the child.\n\nUsed unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, \"claude-code\", HookMode.LOCAL).",
    "done_when": "`uv run pytest tests/module/board/branch tests/command/board/test_prune.py tests/e2e/parity/git/test_branch.py::TestBranchParity::test_the_checkout_with_no_commit_of_its_own_follows_the_development_branch -n 2` passes. `uv run ruff check src/hscaffold/module/board/branch` and `uv run mypy src/hscaffold/module/board/branch` are clean.",
    "interface": "Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)\nclass BranchForward (no base)\n    FORWARDED: ClassVar[str] = \"Fast-forwarded {branch} to {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} already holds {base}.\"\n    OWN_COMMITS: ClassVar[str] = \"Left {branch} as it is: it holds commits of its own.\"\n    REFUSED: ClassVar[str] = \"Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work.\"\n    SETTINGS: ClassVar[List[str]] = [\"-c\", \"merge.autoStash=false\"]\n    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool\n    Behaviour, in repository.root through repository.git (a GitProcess):\n    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**\n    - await repository.ancestor(base_reference, \"HEAD\") is True: CURRENT line (LineKind.INFORMATION), True.\n    - await repository.ancestor(\"HEAD\", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.\n    - Else `[*SETTINGS, \"merge\", \"--ff-only\", \"--no-edit\", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.\n    - SEGitError (Git missing or timed out): WARNING log, returns False.\n    - Never reset, rebase, stash, push, or checkout -f.\n    Lines go through console.line(kind, template.format(branch=branch, base=base)).\n\nModule src/hscaffold/module/board/branch/prune/prune.py\nclass BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)\n    async def prune(self) -> ExitCode\n    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.\n    - **The branch checked out in the main checkout is never deleted by the prune.**\n    - A dry run moves nothing.\n\nModule src/hscaffold/module/rule/hook/guard/branch/branch.py\nclass SyncBranchesHook(Hook)\n    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)\n    COMMAND: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\")   # new\n    NO_COMMAND_MESSAGE: ClassVar[str] = \"The branches were not synchronised: no synchronisation command is set.\"   # new text\n    FAILED_MESSAGE: ClassVar[str] = \"The branches could not be synchronised.\"   (unchanged)\n    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)\n    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].\n    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].\n    - It returns at once, never waiting for the child.\n\nUsed unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, \"claude-code\", HookMode.LOCAL).",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "The sync-branches hook starts hscaffold board prune --rebase-live by default",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K07"
    ],
    "files": [
      "src/hscaffold/module/rule/hook/guard/branch/branch.py"
    ],
    "brief": "Give SyncBranchesHook its synchronisation command, so that a session start prunes and rebases the local branches in the background and returns at once. Specifications: docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01, the sync-branches row), docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05), docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).\n\nIn src/hscaffold/module/rule/hook/guard/branch/branch.py:\n- Add COMMAND, and the default self.command = list(self.COMMAND) when command is None.\n- Change the text of NO_COMMAND_MESSAGE, which is now used only for an explicitly empty command.\n- Keep FAILED_MESSAGE, TIME_LIMIT_S and the detached BranchSyncJob unchanged.\n- Rewrite the Notes: of the docstring: 'The command is built by P6' no longer holds. Record that the program is the hscaffold console script, looked up on the PATH where the hook runs, and that only the program's name is ever logged.\n- HookFlow builds SyncBranchesHook() unchanged, in src/hscaffold/module/rule/hook/flow.py, which this task does not change.\nAGENT.md applies.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)\nclass BranchForward (no base)\n    FORWARDED: ClassVar[str] = \"Fast-forwarded {branch} to {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} already holds {base}.\"\n    OWN_COMMITS: ClassVar[str] = \"Left {branch} as it is: it holds commits of its own.\"\n    REFUSED: ClassVar[str] = \"Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work.\"\n    SETTINGS: ClassVar[List[str]] = [\"-c\", \"merge.autoStash=false\"]\n    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool\n    Behaviour, in repository.root through repository.git (a GitProcess):\n    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**\n    - await repository.ancestor(base_reference, \"HEAD\") is True: CURRENT line (LineKind.INFORMATION), True.\n    - await repository.ancestor(\"HEAD\", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.\n    - Else `[*SETTINGS, \"merge\", \"--ff-only\", \"--no-edit\", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.\n    - SEGitError (Git missing or timed out): WARNING log, returns False.\n    - Never reset, rebase, stash, push, or checkout -f.\n    Lines go through console.line(kind, template.format(branch=branch, base=base)).\n\nModule src/hscaffold/module/board/branch/prune/prune.py\nclass BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)\n    async def prune(self) -> ExitCode\n    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.\n    - **The branch checked out in the main checkout is never deleted by the prune.**\n    - A dry run moves nothing.\n\nModule src/hscaffold/module/rule/hook/guard/branch/branch.py\nclass SyncBranchesHook(Hook)\n    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)\n    COMMAND: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\")   # new\n    NO_COMMAND_MESSAGE: ClassVar[str] = \"The branches were not synchronised: no synchronisation command is set.\"   # new text\n    FAILED_MESSAGE: ClassVar[str] = \"The branches could not be synchronised.\"   (unchanged)\n    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)\n    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].\n    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].\n    - It returns at once, never waiting for the child.\n\nUsed unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, \"claude-code\", HookMode.LOCAL).",
    "done_when": "`uv run pytest tests/module/rule/hook/guard/branch tests/e2e/parity/git/test_branch.py::TestBranchParity::test_a_session_start_synchronises_the_branches tests/e2e/parity/hook -n 2` passes. `uv run ruff check src/hscaffold/module/rule/hook` and `uv run mypy src/hscaffold/module/rule/hook` are clean.",
    "interface": "Module src/hscaffold/module/board/branch/forward/forward.py (new; forward/__init__.py empty)\nclass BranchForward (no base)\n    FORWARDED: ClassVar[str] = \"Fast-forwarded {branch} to {base}.\"\n    CURRENT: ClassVar[str] = \"{branch} already holds {base}.\"\n    OWN_COMMITS: ClassVar[str] = \"Left {branch} as it is: it holds commits of its own.\"\n    REFUSED: ClassVar[str] = \"Left {branch} as it is: Git cannot fast-forward it without touching uncommitted work.\"\n    SETTINGS: ClassVar[List[str]] = [\"-c\", \"merge.autoStash=false\"]\n    attributes: repository (BranchRepository), console (TerminalConsole), logger (Logger)\n    def __init__(self, repository: BranchRepository, console: TerminalConsole, logger: Optional[Logger] = None) -> None\n    async def forward(self, protected: List[str], base: str, base_reference: str) -> bool\n    Behaviour, in repository.root through repository.git (a GitProcess):\n    - branch = `branch --show-current`. Empty (detached) or in protected: nothing is done, and it returns True. **main and development are never rebased, reset, force-pushed or moved.**\n    - await repository.ancestor(base_reference, \"HEAD\") is True: CURRENT line (LineKind.INFORMATION), True.\n    - await repository.ancestor(\"HEAD\", base_reference) is False: OWN_COMMITS line (LineKind.SKIPPED), True, nothing moves.\n    - Else `[*SETTINGS, \"merge\", \"--ff-only\", \"--no-edit\", base_reference]` through repository.git.probe. Exit 0: FORWARDED line (LineKind.DONE), True. Non-zero: REFUSED line (LineKind.SKIPPED), True; Git has left HEAD and the files unchanged.\n    - SEGitError (Git missing or timed out): WARNING log, returns False.\n    - Never reset, rebase, stash, push, or checkout -f.\n    Lines go through console.line(kind, template.format(branch=branch, base=base)).\n\nModule src/hscaffold/module/board/branch/prune/prune.py\nclass BranchPrune(BoardFlow): __init__(self, root: Path, dry_run: bool = False, rebase_live: bool = False, force: bool = False, host: Optional[GitHostAdapter] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) (unchanged)\n    async def prune(self) -> ExitCode\n    - When rebase_live and not dry_run, after BranchRebase it awaits BranchForward(survey.repository, self.console).forward([config.git.main_branch, config.git.development_branch], report.base, report.base_reference); succeeded = succeeded and forwarded.\n    - **The branch checked out in the main checkout is never deleted by the prune.**\n    - A dry run moves nothing.\n\nModule src/hscaffold/module/rule/hook/guard/branch/branch.py\nclass SyncBranchesHook(Hook)\n    NAME: ClassVar[HookName] = HookName.SYNC_BRANCHES; MODULE: ClassVar[str] = \"board\"; TIME_LIMIT_S: ClassVar[Optional[float]] = 9.0   (unchanged)\n    COMMAND: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"prune\", \"--rebase-live\")   # new\n    NO_COMMAND_MESSAGE: ClassVar[str] = \"The branches were not synchronised: no synchronisation command is set.\"   # new text\n    FAILED_MESSAGE: ClassVar[str] = \"The branches could not be synchronised.\"   (unchanged)\n    def __init__(self, command: Optional[Sequence[str]] = None, logger: Optional[Logger] = None) -> None   # self.command = list(COMMAND) when command is None, else list(command)\n    async def decide(self, event: HookEvent, settings: RuleHooksConfig) -> HookDecision\n    - An empty command gives ALLOW with [NO_COMMAND_MESSAGE].\n    - Else BranchSyncJobFactory(self.command, Path(event.cwd)).create() is executed, detached. Not started: ALLOW with [FAILED_MESSAGE]. Started: ALLOW with [].\n    - It returns at once, never waiting for the child.\n\nUsed unchanged: BranchRepository(root: Path, git: Optional[GitProcess] = None, logger=None) with root, git, async ancestor(self, reference: str, base: str) -> bool (True when reference is reachable from base); TerminalConsole of hscaffold.core.terminal.output.console.console; LineKind of hscaffold.core.terminal.output.theme.enums; ExitCode of hscaffold.core.exception.enums; HookFlow(source=..., out=..., err=...).answer(name, False, \"claude-code\", HookMode.LOCAL).",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "BoardRegister.replaced: a register with one record replaced in place",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/model/module/board/register/register.py"
    ],
    "brief": "Add BoardRegister.replaced to the board's tracked register model, so that the refresh can record an updated item under its same tool id and position. Specifications: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01, flow 3a) and docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05).\n\nIn src/hscaffold/model/module/board/register/register.py, add `replaced` beside `added` and `located`, built the same way (model_copy or a new validated register). AGENT.md, Models (D37): it imports only hscaffold.model and hscaffold.core.exception, never logs, uses no @classmethod, and has a Google docstring with Args: and Returns:.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/module/board/register/register.py\nclass BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])\n    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)\n    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)\n    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)\n    def replaced(self, record: BoardRecord) -> BoardRegister   # new\n    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.\n    - When no item has that roadmap_id, the new register equals self.\n    - It raises nothing of its own, logs nothing, and the model validators still run.\n\nModule src/hscaffold/module/board/board/creation/creation.py\nclass BoardCreation(BoardFlow) (existing)\n    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked\n    UPDATED_LINE: ClassVar[str] = \"Updated {updated} items whose roadmap pages changed.\"   # new\n    DRY_RUN_UPDATE_LINE: ClassVar[str] = \"Dry run: {updated} items would be updated, and nothing was written.\"   # new\n    updated (int)   # new, 0 at construction\n    def create(self) -> ExitCode (same Raises as today), after creating the missing records:\n    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.\n    - For each, adapter.update_item(registered.tool_id, f\"{record.roadmap_id} {record.title}\", self._body(record), []) is called.\n    - A Degradation is printed as a WARNING line, and the registered record stays.\n    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.\n    - On success, register.replaced(record.model_copy(update={\"tool_id\": registered.tool_id, \"url\": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.\n    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.\n    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.\n    - A registered record absent from the roadmap is neither updated, closed nor removed.\n    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.\n    - A second run gives updated == 0 and created == 0.\n    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]\n\nModule src/hscaffold/command/board/create.py\nclass CreateCommand(LifecycleCommand)\n    NAME = \"create\"; HELP; DRY_RUN_HELP   (unchanged)\n    REFRESH_NAME: ClassVar[str] = \"refresh\"   # new\n    REFRESH_HELP: ClassVar[str] = \"Create the new items of the roadmap and update those whose pages changed, keeping what a person added.\"   # new\n    def register(self, app: typer.Typer) -> None   # registers \"create\" (self.create) and \"refresh\" (self.refresh)\n    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic\n\nTest helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:\n    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.\n\nUsed unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.",
    "done_when": "`uv run pytest tests/model/module/board/register -n 2` passes, and `uv run ruff check src/hscaffold/model/module/board` and `uv run mypy src/hscaffold/model/module/board` are clean.",
    "interface": "Module src/hscaffold/model/module/board/register/register.py\nclass BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])\n    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)\n    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)\n    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)\n    def replaced(self, record: BoardRecord) -> BoardRegister   # new\n    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.\n    - When no item has that roadmap_id, the new register equals self.\n    - It raises nothing of its own, logs nothing, and the model validators still run.\n\nModule src/hscaffold/module/board/board/creation/creation.py\nclass BoardCreation(BoardFlow) (existing)\n    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked\n    UPDATED_LINE: ClassVar[str] = \"Updated {updated} items whose roadmap pages changed.\"   # new\n    DRY_RUN_UPDATE_LINE: ClassVar[str] = \"Dry run: {updated} items would be updated, and nothing was written.\"   # new\n    updated (int)   # new, 0 at construction\n    def create(self) -> ExitCode (same Raises as today), after creating the missing records:\n    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.\n    - For each, adapter.update_item(registered.tool_id, f\"{record.roadmap_id} {record.title}\", self._body(record), []) is called.\n    - A Degradation is printed as a WARNING line, and the registered record stays.\n    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.\n    - On success, register.replaced(record.model_copy(update={\"tool_id\": registered.tool_id, \"url\": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.\n    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.\n    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.\n    - A registered record absent from the roadmap is neither updated, closed nor removed.\n    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.\n    - A second run gives updated == 0 and created == 0.\n    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]\n\nModule src/hscaffold/command/board/create.py\nclass CreateCommand(LifecycleCommand)\n    NAME = \"create\"; HELP; DRY_RUN_HELP   (unchanged)\n    REFRESH_NAME: ClassVar[str] = \"refresh\"   # new\n    REFRESH_HELP: ClassVar[str] = \"Create the new items of the roadmap and update those whose pages changed, keeping what a person added.\"   # new\n    def register(self, app: typer.Typer) -> None   # registers \"create\" (self.create) and \"refresh\" (self.refresh)\n    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic\n\nTest helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:\n    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.\n\nUsed unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.",
    "wave": 2
  },
  {
    "id": "K19",
    "title": "README of tests/convention: the git-command rule",
    "agent": "doc-writer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "tests/convention/README.md"
    ],
    "brief": "Add the git-command rule to tests/convention/README.md (TKT-29, the readme skill in .claude/skills/readme/; draw no graph and touch no .graphify/ folder):\n- its scanner, tests/convention/scanner/git/call.py (GitCallScanner), and what it flags: a process-start call in a file of src/ holding the constant \"git\", or a list or tuple starting with \"git\", outside src/hscaffold/core/git/;\n- its broken fixture, fixtures/git-command/;\n- the requirement it enforces, linked relative to the README: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09).\nKeep the README's table of rules and its Mermaid diagram in step with the catalogue. British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/convention` prints nothing.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "BoardCreation refreshes the items whose roadmap pages changed",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K08",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/board/board/creation/creation.py"
    ],
    "brief": "Implement flow 3a of UC-F6-01 in BoardCreation.create(): create the new items and their links, update every registered item whose title or body differs from the pages, and keep the labels and assignees a person added. A second run changes nothing, and a dry run makes no write call. Specifications:\n- docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01);\n- docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05);\n- docs/specs/05-non-functional/reliability-and-repeatability.md (NFR-REL-01);\n- docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md (REQ-T08-03: no credential in a body or a log).\n\nIn src/hscaffold/module/board/board/creation/creation.py:\n- Add UPDATED_LINE, DRY_RUN_UPDATE_LINE and updated, with the helpers _changed and _update, as the interface gives them.\n- The updates come after the creations, so that a prerequisite created in this run can be linked.\n- Write the register after each update, as for each creation, so a failed run resumes.\n- Extend _preview to print DRY_RUN_UPDATE_LINE.\n- Update the class docstring: Attributes:, and a Notes: bullet on the refresh, that it never deletes or closes an item whose page left the roadmap.\nExisting tests to keep passing: tests/module/board/board/ and tests/e2e/parity/git/test_board.py. AGENT.md applies.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/module/board/register/register.py\nclass BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])\n    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)\n    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)\n    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)\n    def replaced(self, record: BoardRecord) -> BoardRegister   # new\n    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.\n    - When no item has that roadmap_id, the new register equals self.\n    - It raises nothing of its own, logs nothing, and the model validators still run.\n\nModule src/hscaffold/module/board/board/creation/creation.py\nclass BoardCreation(BoardFlow) (existing)\n    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked\n    UPDATED_LINE: ClassVar[str] = \"Updated {updated} items whose roadmap pages changed.\"   # new\n    DRY_RUN_UPDATE_LINE: ClassVar[str] = \"Dry run: {updated} items would be updated, and nothing was written.\"   # new\n    updated (int)   # new, 0 at construction\n    def create(self) -> ExitCode (same Raises as today), after creating the missing records:\n    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.\n    - For each, adapter.update_item(registered.tool_id, f\"{record.roadmap_id} {record.title}\", self._body(record), []) is called.\n    - A Degradation is printed as a WARNING line, and the registered record stays.\n    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.\n    - On success, register.replaced(record.model_copy(update={\"tool_id\": registered.tool_id, \"url\": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.\n    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.\n    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.\n    - A registered record absent from the roadmap is neither updated, closed nor removed.\n    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.\n    - A second run gives updated == 0 and created == 0.\n    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]\n\nModule src/hscaffold/command/board/create.py\nclass CreateCommand(LifecycleCommand)\n    NAME = \"create\"; HELP; DRY_RUN_HELP   (unchanged)\n    REFRESH_NAME: ClassVar[str] = \"refresh\"   # new\n    REFRESH_HELP: ClassVar[str] = \"Create the new items of the roadmap and update those whose pages changed, keeping what a person added.\"   # new\n    def register(self, app: typer.Typer) -> None   # registers \"create\" (self.create) and \"refresh\" (self.refresh)\n    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic\n\nTest helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:\n    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.\n\nUsed unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.",
    "done_when": "`uv run pytest tests/module/board/board tests/e2e/parity/git/test_board.py -n 2` passes. `uv run ruff check src/hscaffold/module/board/board` and `uv run mypy src/hscaffold/module/board/board` are clean.",
    "interface": "Module src/hscaffold/model/module/board/register/register.py\nclass BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])\n    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)\n    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)\n    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)\n    def replaced(self, record: BoardRecord) -> BoardRegister   # new\n    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.\n    - When no item has that roadmap_id, the new register equals self.\n    - It raises nothing of its own, logs nothing, and the model validators still run.\n\nModule src/hscaffold/module/board/board/creation/creation.py\nclass BoardCreation(BoardFlow) (existing)\n    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked\n    UPDATED_LINE: ClassVar[str] = \"Updated {updated} items whose roadmap pages changed.\"   # new\n    DRY_RUN_UPDATE_LINE: ClassVar[str] = \"Dry run: {updated} items would be updated, and nothing was written.\"   # new\n    updated (int)   # new, 0 at construction\n    def create(self) -> ExitCode (same Raises as today), after creating the missing records:\n    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.\n    - For each, adapter.update_item(registered.tool_id, f\"{record.roadmap_id} {record.title}\", self._body(record), []) is called.\n    - A Degradation is printed as a WARNING line, and the registered record stays.\n    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.\n    - On success, register.replaced(record.model_copy(update={\"tool_id\": registered.tool_id, \"url\": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.\n    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.\n    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.\n    - A registered record absent from the roadmap is neither updated, closed nor removed.\n    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.\n    - A second run gives updated == 0 and created == 0.\n    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]\n\nModule src/hscaffold/command/board/create.py\nclass CreateCommand(LifecycleCommand)\n    NAME = \"create\"; HELP; DRY_RUN_HELP   (unchanged)\n    REFRESH_NAME: ClassVar[str] = \"refresh\"   # new\n    REFRESH_HELP: ClassVar[str] = \"Create the new items of the roadmap and update those whose pages changed, keeping what a person added.\"   # new\n    def register(self, app: typer.Typer) -> None   # registers \"create\" (self.create) and \"refresh\" (self.refresh)\n    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic\n\nTest helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:\n    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.\n\nUsed unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "READMEs of module/setup and module/rule: Git through GitCommand, the sync hook's command",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/setup/README.md",
      "src/hscaffold/module/rule/README.md"
    ],
    "brief": "Update two READMEs (TKT-29, the readme skill in .claude/skills/readme/; draw no graph and touch no .graphify/ folder).\n\nsrc/hscaffold/module/setup/README.md: `git init` (RepositoryInit) and the Git check (MachineCheck) now run through GitCommand of core, untranslated, with no prompt and no standard input.\n\nsrc/hscaffold/module/rule/README.md:\n- the rule backlog lists the files through GitProcess, keeping non-ASCII names;\n- the sync-branches hook now starts `hscaffold board prune --rebase-live` in the background, the console script looked up on the PATH, and returns at once;\n- NO_COMMAND_MESSAGE is said only for an empty command.\nUpdate the hook catalogue's Mermaid diagram or table where it says the command does not exist yet.\n\nSpecifications to link, relative to each README: docs/specs/03-technical/t03-git-host-adapters/requirements/req-t03-09-every-git-call-runs-untranslated-and-never-prompts.md (REQ-T03-09), docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63). British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/rule` print nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K16",
    "title": "hscaffold board refresh: the command beside board create",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K15"
    ],
    "files": [
      "src/hscaffold/command/board/create.py"
    ],
    "brief": "Add the `hscaffold board refresh [--dry-run]` command that UC-F6-01 lists under 'Commands and configuration': 'hscaffold board refresh is the same command run again after the roadmap changed'. Specifications: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01) and docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05).\n\nsrc/hscaffold/command/board/ already holds five Python files, so the command goes into CreateCommand of src/hscaffold/command/board/create.py, the way BranchesCommand registers both branches and prune. register() adds `refresh`, and refresh() calls BoardCreation, as the interface says.\n\nAGENT.md, the command rules: Typer only in command/, and a command class holds no logic (no branch, loop, try, with or comprehension) and calls a module. Update the class docstring's Attributes:.\n\nInterface (the tests and the code meet on it): Module src/hscaffold/model/module/board/register/register.py\nclass BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])\n    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)\n    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)\n    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)\n    def replaced(self, record: BoardRecord) -> BoardRegister   # new\n    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.\n    - When no item has that roadmap_id, the new register equals self.\n    - It raises nothing of its own, logs nothing, and the model validators still run.\n\nModule src/hscaffold/module/board/board/creation/creation.py\nclass BoardCreation(BoardFlow) (existing)\n    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked\n    UPDATED_LINE: ClassVar[str] = \"Updated {updated} items whose roadmap pages changed.\"   # new\n    DRY_RUN_UPDATE_LINE: ClassVar[str] = \"Dry run: {updated} items would be updated, and nothing was written.\"   # new\n    updated (int)   # new, 0 at construction\n    def create(self) -> ExitCode (same Raises as today), after creating the missing records:\n    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.\n    - For each, adapter.update_item(registered.tool_id, f\"{record.roadmap_id} {record.title}\", self._body(record), []) is called.\n    - A Degradation is printed as a WARNING line, and the registered record stays.\n    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.\n    - On success, register.replaced(record.model_copy(update={\"tool_id\": registered.tool_id, \"url\": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.\n    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.\n    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.\n    - A registered record absent from the roadmap is neither updated, closed nor removed.\n    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.\n    - A second run gives updated == 0 and created == 0.\n    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]\n\nModule src/hscaffold/command/board/create.py\nclass CreateCommand(LifecycleCommand)\n    NAME = \"create\"; HELP; DRY_RUN_HELP   (unchanged)\n    REFRESH_NAME: ClassVar[str] = \"refresh\"   # new\n    REFRESH_HELP: ClassVar[str] = \"Create the new items of the roadmap and update those whose pages changed, keeping what a person added.\"   # new\n    def register(self, app: typer.Typer) -> None   # registers \"create\" (self.create) and \"refresh\" (self.refresh)\n    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic\n\nTest helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:\n    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.\n\nUsed unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.",
    "done_when": "`uv run pytest tests/command/board -n 2` passes, and `uv run ruff check src/hscaffold/command/board` and `uv run mypy src/hscaffold/command/board` are clean.",
    "interface": "Module src/hscaffold/model/module/board/register/register.py\nclass BoardRegister(BaseModel) (existing, frozen; fields items: List[BoardRecord] and url: Optional[str])\n    def find(self, roadmap_id: str) -> Optional[BoardRecord]   (unchanged)\n    def added(self, record: BoardRecord) -> BoardRegister   (unchanged)\n    def located(self, url: Optional[str]) -> BoardRegister   (unchanged)\n    def replaced(self, record: BoardRecord) -> BoardRegister   # new\n    - It gives a new register in which the item of the same roadmap_id is replaced by record, at the same position, with the other items and url unchanged.\n    - When no item has that roadmap_id, the new register equals self.\n    - It raises nothing of its own, logs nothing, and the model validators still run.\n\nModule src/hscaffold/module/board/board/creation/creation.py\nclass BoardCreation(BoardFlow) (existing)\n    unchanged: NO_TOOL_LINE, DRY_RUN_LINE, CREATED_LINE (same text), BOARD_LINE, CREDENTIALS_ACTION, PLURALS; __init__(self, root: Path, dry_run: bool = False, console: Optional[TerminalConsole] = None, adapter: Optional[ProjectToolAdapter] = None, outline: Optional[BoardOutline] = None, board_file: Optional[BoardFile] = None, logger: Optional[Logger] = None); attributes created, existing, linked\n    UPDATED_LINE: ClassVar[str] = \"Updated {updated} items whose roadmap pages changed.\"   # new\n    DRY_RUN_UPDATE_LINE: ClassVar[str] = \"Dry run: {updated} items would be updated, and nothing was written.\"   # new\n    updated (int)   # new, 0 at construction\n    def create(self) -> ExitCode (same Raises as today), after creating the missing records:\n    - A changed record is a roadmap record already registered whose title, parent or blocked_by differs from its registered record.\n    - For each, adapter.update_item(registered.tool_id, f\"{record.roadmap_id} {record.title}\", self._body(record), []) is called.\n    - A Degradation is printed as a WARNING line, and the registered record stays.\n    - An SEProjectToolError raises SEBoardCreationToolFailed through _fail, the updates already made being written.\n    - On success, register.replaced(record.model_copy(update={\"tool_id\": registered.tool_id, \"url\": registered.url})) is written to the board file at once, updated += 1, and a LinkKind.BLOCKED_BY link is made for each prerequisite in record.blocked_by that the registered record lacked and that is registered.\n    - UPDATED_LINE (LineKind.DONE) is printed after CREATED_LINE when updated > 0.\n    - Dry run: no write call (ensure_project, ensure_milestone, create_item, update_item, link) and no file written; DRY_RUN_LINE as today, then DRY_RUN_UPDATE_LINE (LineKind.INFORMATION) when updated would be > 0.\n    - A registered record absent from the roadmap is neither updated, closed nor removed.\n    - Labels [] are passed, and assign, unassign and remove_label are never called, so what a person added stays.\n    - A second run gives updated == 0 and created == 0.\n    new private helpers: def _changed(self, register: BoardRegister, records: List[BoardRecord]) -> List[BoardRecord]; def _update(self, adapter: ProjectToolAdapter, register: BoardRegister, record: BoardRecord) -> Union[BoardRegister, SEProjectToolError]\n\nModule src/hscaffold/command/board/create.py\nclass CreateCommand(LifecycleCommand)\n    NAME = \"create\"; HELP; DRY_RUN_HELP   (unchanged)\n    REFRESH_NAME: ClassVar[str] = \"refresh\"   # new\n    REFRESH_HELP: ClassVar[str] = \"Create the new items of the roadmap and update those whose pages changed, keeping what a person added.\"   # new\n    def register(self, app: typer.Typer) -> None   # registers \"create\" (self.create) and \"refresh\" (self.refresh)\n    def refresh(self, ctx: typer.Context, dry_run: Annotated[bool, typer.Option(\"--dry-run\", help=CreateCommand.DRY_RUN_HELP)] = False) -> None   # code = BoardCreation(self._roots().project, dry_run).create(); self._leave(ctx, code); no logic\n\nTest helpers tests/module/board/board/creation/stand_in_tool.py and tests/module/board/move/stand_in_tool.py:\n    update_item(self, tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation] stores and returns the item with the new title, every other field (column, labels, assignee) kept.\n\nUsed unchanged: ProjectToolAdapter.update_item(tool_id: str, title: str, body: str, labels: List[str]) -> Union[BoardItem, Degradation]; LinkKind.PARENT and LinkKind.BLOCKED_BY of hscaffold.model.extension.adapter.pm.enums; BoardRecord (roadmap_id, kind, title, tool_id, url, parent, blocked_by, milestone; frozen); BoardFile(root).read() -> BoardRegister and write(register); BoardSync(root, console=..., adapter=...).sync() -> ExitCode.",
    "wave": 4
  },
  {
    "id": "K20",
    "title": "Parity checklist: board-refresh, tickets-sync and sync_branches.py turn carried",
    "agent": "doc-writer",
    "depends_on": [
      "K07",
      "K08",
      "K12",
      "K13",
      "K15"
    ],
    "files": [
      "docs/technical/parity.md"
    ],
    "brief": "Turn the three parity rows of this ticket from `failing` to `carried`, as REQ-T06-19 and D63 require: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md (REQ-T06-19) and docs/specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md (D63).\n\nIn docs/technical/parity.md:\n- set the state of the rows `tickets-sync` (TestBranchParity.test_the_checkout_with_no_commit_of_its_own_follows_the_development_branch), `board-refresh` (TestBoardParity.test_a_title_changed_in_the_roadmap_reaches_the_board) and `.claude/hooks/session/sync_branches.py` (TestBranchParity.test_a_session_start_synchronises_the_branches) to `carried`;\n- remove their three bullets from the list of what the engine lacks;\n- update any count of failing rows on the page.\nChange nothing else.\n\n**This file is held by the open ticket T9.54 (TKT-16).** The start rule holds T9.61 until T9.54 is done, unless the person approves otherwise. Rebase on T9.54's version of the page before editing it.",
    "done_when": "`uv run pytest tests/e2e/parity -n 2` passes, the check of tests/e2e/parity/check included, with the three rows `carried` and no xfail mark left on their tests.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K17",
    "title": "READMEs of module/board and model/module/board: the fast-forward and the refresh",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K14",
      "K15",
      "K16"
    ],
    "files": [
      "src/hscaffold/module/board/README.md",
      "src/hscaffold/model/module/board/README.md"
    ],
    "brief": "Update the READMEs of the board module and of its models (TKT-29, the readme skill in .claude/skills/readme/: the root README's shape, prose on how it works, and a Mermaid diagram; draw no graph and touch no .graphify/ folder).\n\nsrc/hscaffold/module/board/README.md:\n- the sync with --rebase-live now fast-forwards the checked-out shared work branch to the development branch when it holds no commit of its own (BranchForward in branch/forward/);\n- main and development are never rebased, reset or force-pushed;\n- uncommitted work is never discarded, and the branch is left as it is when Git cannot fast-forward it;\n- `hscaffold board refresh [--dry-run]` creates the new items and links, updates the changed ones, keeps labels and assignees, and neither closes nor deletes an item whose page left the roadmap.\nUpdate the Mermaid diagrams that show the prune and the creation.\n\nsrc/hscaffold/model/module/board/README.md: BoardRegister.replaced.\n\nSpecifications to link, relative to each README: docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-01-create-the-board-from-the-roadmap.md (UC-F6-01), docs/specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md (UC-F6-05), docs/specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md (BR-F6-05), docs/specs/02-functional/f05-tickets/business-rules/br-f5-16-a-ticket-starts-only-in-a-checkout-that-holds-its-merged-prerequisites.md (BR-F5-16) and docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md (REQ-T13-01). British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/board` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/board` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K21",
    "title": "Manual: hscaffold board refresh in the board chapter",
    "agent": "doc-writer",
    "depends_on": [
      "K16"
    ],
    "files": [
      "docs/manual/f06-board-gitflow-and-release.md"
    ],
    "brief": "Plan change after the run's stop in Verify: the manual does not document the new command `hscaffold board refresh` (K16), so tests/layout/documentation/manual/help/test_coverage.py and tests/layout/documentation/manual/run/test_run.py fail on f06-board-gitflow-and-release. Both tests are correct guards and stay unchanged (TKT-19). In docs/manual/f06-board-gitflow-and-release.md:\n1. In the `$ hscaffold board --help` transcript under 'Show the board in the terminal', add this line under `Commands:` between `create` and `gantt`, with the same indentation as its neighbours: `  refresh   Create the new items of the roadmap and update those whose...`. Copy the exact text that `uv run hscaffold board --help` prints.\n2. In 'Create the board from the roadmap', after the `board create` part, add a short paragraph and a ```console block holding `$ hscaffold board refresh --help` and its output, as `uv run hscaffold board refresh --help` prints it. The paragraph says that `refresh` creates the new items, updates every item whose title or body differs from the roadmap pages, and keeps the labels and assignees a person added (UC-F6-01, alternative flow 3a, linked as the neighbouring sections link their use cases), and names `--dry-run`.\nBritish English, no em dash. No task draws a graph or touches a .graphify/ folder.",
    "done_when": "`uv run --all-packages pytest tests/layout/documentation/manual -n 2` passes.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
