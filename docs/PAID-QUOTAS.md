# 💸 Paid quotas: every paying tool Harness-Scaffold works with

**Date:** 2026-12-06. **For:** the owner, after GitHub's alert "You have used 90% of the Actions minutes included for
the gpbcom account" (1,818 of 2,000 minutes, reset on 2027-01-01). The study covers that alert first, then every other
tool that bills or limits Harness-Scaffold: the AI coding tools, the Git hosts and their CI, the project-management
tools, distribution and signing, the documentation site, and the QA containers and browsers.

**Measured from:** the 241 workflow runs and 634 jobs of `gpbcom/harness-scaffold` since 2026-12-01, read job by job
from the GitHub API; every Claude Code API call in this project's transcripts since 2026-12-03 (8,838 calls, 504M
tokens, each counted once); the P1 efficiency report; and each vendor's pricing and limits pages, read the same day.
Where a vendor's page gave no figure, this report says **not found** (TKT-8).

## 🧾 In short

- **The AI coding tools are the bill; GitHub Actions is the alert.** In 2026-12-03 to 2026-12-06 the harness's Claude
  Code calls would have cost **$303 at API list price**, against **$12.91** of Actions minutes in 2026-12-01 to
  2026-12-06: AI is about 23 times CI. **No `ANTHROPIC_API_KEY` is set on this machine, so Claude Code draws on a
  subscription plan,** not on per-token billing. At that pace a month would cost over $2,000 at API prices, ten times
  the dearest plan, so the plan is the right choice. The risk is its 5-hour and weekly limits, which every agent
  shares with your own chats.
- **P1 cost about $151 at list price, about $12.55 a ticket.** Opus made 61 % of it on 31 % of the tokens. Haiku made
  3 % on 31 % of the tokens. **Cache writes are 40 % of the money**, as much as output. Every one of the 1,403 agents
  started since 2026-12-03 loads about 15k tokens of project instructions, most of it AGENT.md's text that applies only to the source project.
- **GitHub Actions is past its included $12** (my rebuild: $12.91 by 2026-12-06), and artifact storage is past its
  500 MB (1.8 GB). Three causes: macOS on every pull request (60 %), rounding per job (39 %), and the full matrix for
  every change. One pull request to `.github/workflows/` brings a pull request from about $0.21 to about $0.03.
- **The engine will spend its users' quotas too, and their free tiers are smaller:** GitLab Free has 400 CI minutes a
  month (macOS counts 6×), Bitbucket Free 50. GitHub's content-creation limit is 500 writes an hour, and a roadmap's
  board is several hundred. **The pipelines, boards and agent runs the engine generates must be frugal by default.**
  That means proposals for [REQ-T03-06](specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md),
  the project-management adapters, the AI tool adapters and
  [Q11](specs/07-questions/q11-cost-limits-of-agent-runs.md), listed in
  [🧭 What the engine should do for its users](#-what-the-engine-should-do-for-its-users).
- **Two decisions of the specifications run into a paid wall.** GitHub Pages, chosen for the documentation site
  ([D18](specs/06-decisions/distribution/d18-mkdocs-material-site.md)), needs a public repository on GitHub Free, and
  MkDocs Material reaches its end of life on 2027-05-05. Platform code signing
  ([Q4](specs/07-questions/q4-code-signing-of-the-binaries.md)) costs $99 a year for Apple and from $9.99 a month for
  Windows. Sigstore, PyPI Trusted Publishing, the Homebrew tap, winget and Scoop are free.
- **One decision would remove most of the GitHub costs:** a public repository runs standard runners and Pages for
  free. The licence is already Apache-2.0 ([D8](specs/06-decisions/vision/d8-apache-2-licence.md)).

## 🗺️ The tools at a glance

"Here" is this repository and its bootstrap harness; "the engine" is what `hscaffold` does in its users' projects.

| Tool | Who spends it | Billing unit | Free tier | Measured here | Risk | First lever |
|---|---|---|---|---|---|---|
| 🤖 **Claude Code** | Here (every agent), the engine ([REQ-T05-02](specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md)) | Plan limits (5-hour and weekly), or tokens with an API key | None for Claude Code | $303 at list price in 4 days; P1 $151 | 🔴 weekly limit reached mid-phase | Fewer, leaner agents; no plan rerun |
| 🤖 **Codex** | The engine ([REQ-T05-03](specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md)) | Plan messages per 5 hours, or API tokens in CI | Not in the CLI | Not used | 🟡 | Pin the auth mode per run |
| 🤖 **Gemini CLI, Antigravity CLI** | The engine ([REQ-T05-04](specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md), [REQ-T05-08](specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md)) | API tokens, or Antigravity plan quota | Gemini 4 Hydrogen free on the API | Not used | 🔴 Gemini CLI lost consumer plans on 2026-06-18 | Antigravity for plans, API key for CI |
| 🤖 **Cursor, now Grok Build** | The engine ([REQ-T05-05](specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md)) | Plan pool, third-party models extra | Limited agent requests | Not used | 🟡 renamed 2026-11-30 | Re-check the adapter's name and flags |
| 🤖 **GitHub Copilot** | Nobody yet (no adapter) | AI credits, plus Actions minutes for review and cloud agent | 2,000 completions a month | Not used | 🟡 bills twice | Keep its review off private repositories |
| ⚙️ **GitHub Actions** | Here, the engine's GitHub pipelines | Minutes ($0.006 Linux, $0.062 macOS), storage | $12 a month, 500 MB | $12.91 in 6 days, 1.8 GB | 🔴 past the included amount | Linux only on pull requests |
| ⚙️ **GitLab CI** | The engine ([REQ-T03-03](specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)) | Compute minutes × cost factor | 400 a month | Not used | 🔴 a 3-system matrix spends it in days | Linux only by default; self-hosted runner |
| ⚙️ **Bitbucket Pipelines** | The engine ([REQ-T03-04](specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)) | Build minutes × runner size | 50 a month | Not used | 🔴 50 minutes is one day | Self-hosted runner (100 free) |
| 📋 **GitHub Projects, Jira, GitLab boards** | Here (`board.py`), the engine ([T4](specs/03-technical/t04-project-management-adapters/README.md)) | API requests per hour | Yes (rate limits) | Not measured | 🟡 board creation hits the write limits | Pace, resume, retry on 429 |
| 📦 **PyPI, Homebrew, winget, Scoop** | The engine's releases ([T10](specs/03-technical/t10-distribution/requirements/README.md)) | None (size limits) | Free | Not used | 🟢 | A formula, not a cask |
| 🔏 **Code signing** | The engine's releases ([Q4](specs/07-questions/q4-code-signing-of-the-binaries.md)) | $99 a year (Apple), $9.99 a month and up (Windows) | Sigstore is free | Not used | 🟡 warnings without it | Sigstore first; platform signing in the release only |
| 📚 **GitHub Pages, MkDocs Material** | The documentation site ([D18](specs/06-decisions/distribution/d18-mkdocs-material-site.md)) | Free on a public repository | Public only, on Free | Not used | 🔴 private repository: no Pages; MkDocs Material end of life 2027-05-05 | Publish when public; plan Zensical |
| 🐳 **Docker Desktop, Docker Hub** | The QA fleet (P8, `qa/docker/` of [P10](specs/00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md)) | Seat licence above 250 people or $10M; pull limits | 100 pulls in 6 hours anonymous | Not used | 🟡 | Podman or Colima; authenticated pulls |
| 🎭 **Playwright** | The rendering ([T12](specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)), the TypeScript pack | Free (Apache-2.0) | Free | Not used | 🟢 browsers downloaded on every CI run | Cache the browsers |
| 🔑 **Operating system keyring, plain Git** | The engine ([REQ-T08-01](specs/03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md), [REQ-T03-05](specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)) | None | Free | | 🟢 | Nothing to do |

**The method for each tool:** measure it per ticket, use the free tier first, use the free local machine before a
metered service, cap it, and warn before the cap.

---

## 🤖 Part 1: the AI coding tools

### 📊 What Claude Code cost, measured

Every assistant API call in this project's transcripts, each counted once (lines sharing a message and request id are
one call), priced at the Claude API's list prices: Opus 5.5 $4 input, $20 output, $5 cache write (5 minutes), $0.20
cache read per million tokens; Sonnet 5.5 $2, $10, $2.50, $0.10; Haiku 5.5 $0.10, $0.50, $0.125, $0.01.

**2026-12-03 to 2026-12-06** (the end of P1, the harness's fixes, the P1 efficiency report and this study).

| Model | Calls | Tokens | Output | Cache write | Cache read | Cost at list price | Share |
|---|---|---|---|---|---|---|---|
| 🟣 Opus 5.5 | 2,445 | 244.10M | 4.61M | 14.59M | 224.89M | $210.20 | 69 % |
| 🔵 Sonnet 5.5 | 3,008 | 146.89M | 2.68M | 18.91M | 125.30M | $86.60 | 29 % |
| 🟢 Haiku 5.5 | 2,385 | 113.07M | 3.59M | 31.14M | 78.34M | $6.50 | 2 % |
| **Total** | 8,838 | 504.06M | | | | **$303** | |

**By kind of cost:** output $121 (40 %), cache writes $124 (41 %), cache reads $58 (19 %), uncached input $0.05. **By
kind of session:** the agents (1,403 transcripts) made most of the tokens. The main session made 26 % of the cost,
which includes this study's own research, not only the harness. The planner made 30 %, the workers and the reviewer
about 11 % each.

**Phase P1** (12 tickets), priced from its report's tokens by model
([HARNESS-EFFICIENCY-P1](tickets/HARNESS-EFFICIENCY-P1.md)):

| Model | Output | Cache write | Cache read | Cost at list price | Share of cost | Share of tokens |
|---|---|---|---|---|---|---|
| 🟣 Opus (planner, reviewer) | 2.50M | 5.74M | 67.79M | $92.26 | 61 % | 31 % |
| 🔵 Sonnet (workers) | 1.72M | 11.59M | 78.65M | $54.05 | 36 % | 38 % |
| 🟢 Haiku (documents, fixed commands) | 2.52M | 19.87M | 54.26M | $4.28 | 3 % | 31 % |
| **Total** | | | | **$150.59, $12.55 a ticket** | | |

Output is 45 % of P1's cost, cache writes 40 %, cache reads 15 %.

### 🔍 What it shows

1. **You pay a plan, not these dollars, and that is right.** No `ANTHROPIC_API_KEY` is set, so `claude` and every
   agent it starts draw on your subscription. $303 in four days is about $75 a day at API prices. The dearest plan is
   $200 a month (Ultra: ten times Pro's weekly limit, and no 5-hour limit on a verified account). **The constraint is
   the limit, not the money:** the 5-hour and weekly limits are shared between Claude and Claude Code, so a phase run
   by many agents can stop on the weekly limit, and so can your own use the same week.
2. **One environment variable would turn the plan into a bill.** When `ANTHROPIC_API_KEY` is set, `claude -p` and the
   agents use it and bill at API rates. A key exported in a shell profile for another project would make the next
   phase cost hundreds of dollars without a warning.
3. **Opus is the money, Haiku is not.** Haiku's 31 % of P1's tokens cost 3 % of its money: replacing the `runner`,
   `scribe` and other Haiku agents saves time and limits, little money. Opus's output ($50 in P1, $92 in December) is
   the planner's plans and the reviewer's findings. The 11 plan runs P1 threw away (37.96M tokens, 16 %) were mostly
   Opus.
4. **Cache writes cost as much as output.** Each new agent writes its whole starting context into the cache at 1.25×
   the input price. About 15k tokens of it are the same project instructions every time: AGENT.md (46 KB), the TKT
   index (11 KB) and CLAUDE.md (4.5 KB). Over 1,403 agents, that is **up to 21M of the 64.6M cache-write tokens**
   (less where agents of one kind start within five minutes of each other and share the cache). More than half of
   AGENT.md is the source project's text that its own preamble says does not apply here (FastAPI layers, mono-repo, front ends).

### 🛠️ What to change in the harness, ranked

| # | Change | Saving | Trade-off |
|---|---|---|---|
| 1 | **Never pay API rates by accident:** the harness's hooks (a `SessionStart` check) warn when `ANTHROPIC_API_KEY` is set in a ticket run, and the workflows unset it for the agents they start | Avoids a bill of hundreds of dollars a phase | None |
| 2 | **Stop the plan reruns:** P1's report already ranks them first (11 runs, 37.96M tokens, 16 % of P1). Check `TICKET.md` before the planner starts and keep the planner's inputs to the ticket's own pages | About 16 % of a phase's tokens, mostly Opus | None found |
| 3 | **A lean instructions file for agents:** agents that never write code (`runner`, `scribe`, `verifier`, `outline`, `events`, `timings`) load no AGENT.md; coding agents load only the sections that apply here. AGENT.md is a verbatim copy by decision ([D21](specs/06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)), so this needs your choice: keep the copy for people, give agents a generated subset | Up to a third of the cache writes, and faster starts | Two files to keep in step; a generated subset avoids hand drift |
| 4 | **Fewer, longer agents for small steps:** P1 started 135 `runner` steps, 97 `integrate` steps and 99 `outline` steps, each paying its own starting context. Batch a gate's fixed commands into one step (TKT-7 already asks it) and let the workflow script run fixed commands itself, without an agent | Time and plan limits more than money (Haiku) | The engine's orchestrator does this by design ([REQ-T06-03](specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)) |
| 5 | **Keep the reviewer's later rounds short:** round 1 is the one full review, later rounds only confirm the fixes (TKT-12). Measure Opus output per round in `efficiency.py` | Part of Opus output | None |
| 6 | **Watch the weekly limit:** `/usage` shows it. Plan a phase's big runs at the start of the week, not after a heavy week of your own use; `efficiency.py collect` adds the tokens priced per model, so each phase report shows dollars beside tokens | Avoids a phase stopped by the limit | None |
| 7 | **The research of the main session on Sonnet:** this study and the benchmark ran their web research in Sonnet agents; the synthesis stays on Opus | Small | None |

### 🧾 The other AI coding tools the engine drives

None is used in this repository. What each one bills, for the adapters of
[T5](specs/03-technical/t05-ai-coding-tool-adapters/requirements/README.md):

| Tool | Plans | Limits | Headless and CI billing | Hard cap per run |
|---|---|---|---|---|
| **Claude Code** | Pro $20 ($17 a year), Max $100, Ultra $200; Team $25 standard seat, $125 premium; Enterprise $20 a seat plus API usage | 5-hour and weekly, shared with chat; a separate weekly limit for Fable on Max | `claude -p` on a plan draws on the plan; with `ANTHROPIC_API_KEY`, API rates. Max, Ultra and Team get monthly API credits ($100, $200, $20 or $100 a seat), usable only with your own Console key | `--max-budget-usd`; Team and Console spend limits |
| **Codex** | Plus $20, Pro $100 to $500, Business $25 a user | Messages per 5 hours by model (GPT-6.2 Sol: 17 to 180 on Plus), weekly limits may apply; Pro has no 5-hour limit | `codex exec` uses the saved login; the docs recommend `CODEX_API_KEY` in CI, billed at API rates (GPT-6.2 Sol $2 input, $0.10 cached, $10 output). ChatGPT login in CI only on trusted runners | Not found |
| **Gemini CLI** | Code Assist Standard and Enterprise only, since 2026-06-18 (prices not found) | | A Gemini API key: Gemini 4 Carbon $4 and $20, Neon $3 and $15, Hydrogen $1.50 and $7.50, batch half price; Hydrogen free on the API | Not found |
| **Antigravity CLI** (`agy`) | Free, Plus, Pro, Ultra (prices not found) | Pro and Ultra refresh every 5 hours up to a weekly limit; Free and Plus weekly | `agy -p` needs a prior interactive sign-in; a Gemini API key with `modelProvider: "gemini"`. **A permission it cannot ask for is denied and the run still exits 0** | Only `--print-timeout` |
| **Grok Build** (Cursor until 2026-11-30) | Plus $8, Premium $30, Super $100, Ultra $200 | A shared pool (Premium 4× Plus); third-party models billed apart | Headless runs exist; the flag and API-key billing seen only in secondary sources | Not found |
| **GitHub Copilot** (no adapter) | Pro $10 (1,500 AI credits), Pro+ $39, Max $100; Business $19 a seat | AI credits ($0.01 each) since 2026-06-01 | Code review: AI credits (about $0.25 to $10 a review) **plus** Actions minutes | Spending budgets |

**What a harness running many headless sessions must know:**

1. **The auth mode decides the bill,** and each tool picks it differently: a saved login uses the plan, an API key in
   the environment switches to per-token billing. The engine should choose it per run and say which one it used.
2. **Subscription windows are shared:** interactive and headless use, local and cloud tasks, all draw on one
   allowance. Eight agents at once (TKT-4) drain a 5-hour window eight times faster.
3. **Cache reads cost 2.5 % to 10 % of fresh input** on every vendor (Codex $0.10 against $2, Gemini Carbon $0.20
   against $4). Stable prompt prefixes and long-lived agents are the cheapest lever everywhere.
4. **Hard caps are rare.** Only Claude Code has a per-run budget flag. The engine must enforce its own limit from the
   tokens each adapter reads back ([I-T05-01](specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
   already returns "the tokens per model or `not known`").
5. **A run that exits 0 may have done nothing:** Antigravity denies an approval it cannot ask for and still exits 0.
   The engine's "exit code decides" rule ([REQ-T06-03](specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md))
   needs the adapter to check the output too, or a paid run is wasted silently.

---

## ⚙️ Part 2: GitHub Actions, this repository

### 📊 Where the money went

All figures are for 2026-12-01 to 2026-12-06, rebuilt from each job's start and end, rounded up to the minute per job,
at GitHub's rates: Linux 2-core $0.006, Windows $0.010, macOS $0.062 a minute. Jobs that never got a runner (macOS
jobs cancelled after 15 minutes in the queue, "not acquired by Runner of type hosted") are not counted, as GitHub does
not bill a queue. **The account is on GitHub Free:** $12 of included compute a month (2,000 Linux minutes) and 500 MB
of artifact storage. Only `harness-scaffold` spends it: the project the engine was extracted from, being public, runs free.

**By runner.**

| Runner | Minutes billed | Rate | Cost | Share |
|---|---|---|---|---|
| macOS | 124 | $0.062 | $7.69 | 60 % |
| Linux | 581 | $0.006 | $3.49 | 27 % |
| Windows | 174 | $0.010 | $1.74 | 13 % |
| **Total** | 879 | | **$12.91** | 2,152 Linux-equivalent minutes |

**By job** (the minutes are billed minutes; the median is the actual length of a successful run).

| Workflow | Job | Jobs | Minutes | Median length | What it costs per commit |
|---|---|---|---|---|---|
| CI | Freeze · macos-latest | 41 | 62 | 69 s | 2 minutes × $0.062 |
| CI | macos-latest · Python 3.11 | 68 | 62 | 35 s | 1 minute × $0.062 |
| CI | Bootstrap harness · ubuntu-latest · Python 3.13 | 63 | 247 | 219 s | 4 minutes × $0.006 |
| CI | windows-latest · Python 3.11 | 68 | 100 | 60 s | 1 or 2 minutes × $0.010 |
| CI | Freeze · windows-latest | 41 | 74 | 76 s | 2 minutes × $0.010 |
| automerge | merge | 117 | 99 | 9 s | 2 jobs, one after CI and one after gitflow |
| CI | ubuntu-latest · Python 3.11 | 68 | 68 | 32 s | 1 minute |
| CI | ubuntu-latest · Python 3.14 | 68 | 67 | 28 s | 1 minute |
| gitflow | rules | 59 | 59 | 3 s | 1 minute |
| CI | Freeze · ubuntu-latest | 41 | 41 | 26 s | 1 minute |

**By event.** 89 % of the cost is CI on pull requests; the push to `develop` costs 3.5 %, since a merge made with
`GITHUB_TOKEN` starts no workflow. One CI run costs $0.196 on average, and $0.212 with its `automerge` and `gitflow`
jobs. 62 CI runs ran for 62 commits: no commit was tested twice, so the cancel-in-progress concurrency and the harness's
one commit per ticket already work. Re-runs cost $1.39, 11 % (5 runs re-run by hand after the macOS queue timed out).

**By day.** 2026-12-03 $0.81, 2026-12-04 $7.64 (most of the harness's fixes after P1), 2026-12-06 $4.46. At that pace
December costs about $67, so about $55 above the included $12, unless a $0 budget blocks Actions first, which would
stop `automerge.yml` and with it every ticket's merge.

**Storage.** 101 live artifacts hold 1.8 GB, against 500 MB included: every CI run uploads three frozen binaries
(about 48 MB) and keeps them 90 days. Nobody downloads them. The store would reach tens of GB at $0.25 per GB-month.
The Actions cache holds 207 MB of its separate 10 GB: nothing to do there.

### 🔍 Why it costs that much

1. **The engine's matrix is tested on every pull request.** CI tests Windows, macOS and Linux on each commit
   ([`ci.yml`](../.github/workflows/ci.yml)), as T0.03 asked. What breaks on one system and not another (paths, line
   ends, the frozen binary) is rare and changes slowly; testing it on every commit of every ticket pays the
   macOS price ten times over for that rare event.
2. **Small jobs pay a whole minute each.** The matrix splits the work into ten jobs, eight of which end in under a
   minute and two in seconds. With rounding per job, 39 % of the bill ($5.07 of $12.91) pays for time nobody used.
3. **`automerge` runs twice per commit.** It is triggered by the end of `CI` and by the end of `gitflow`; the run after
   `gitflow` almost always finds CI still running and exits. Both are billed one minute.
4. **No path filter.** A pull request that changes only `docs/` runs every test on three systems, and the 4-minute
   bootstrap-harness job runs whether or not a harness file changed (32 of 49 pull requests changed none).
5. **Binaries uploaded for every commit, kept 90 days.** The freeze job uploads three binaries per run with the
   repository's default retention of 90 days, so a binary of a commit merged three months ago is still billed.
6. **The macOS queue.** "Due to capacity constraints, jobs targeting macOS arm64 runners may experience longer queue
   times": five runs waited 15 minutes, were cancelled, and were re-run by hand. The queue is not billed, but it held
   five merges and cost the re-runs.

### 🛠️ What to change in CI, ranked by saving

Each saving is an estimate from the measured jobs; none was tried. Changes to `.github/workflows/` are merged by a
person (TKT-15).

| # | Change | Saving | Trade-off |
|---|---|---|---|
| 1 | **macOS and Windows off the pull requests:** Linux only on `pull_request`; the full matrix in a scheduled workflow on `develop` once a day when it changed, on `release/*` and `hotfix/*` pull requests, and by hand (`workflow_dispatch`) or with a label such as `full-matrix` for a change known to touch paths, encodings or packaging | about 70 % (the macOS and Windows minutes of pull requests) | A Windows or macOS break is found the next morning, not before the merge; a release still cannot ship without it |
| 2 | **Fewer, larger jobs:** one Linux job runs lint, format, types and tests on 3.11, then the freeze test; 3.14 joins the daily matrix; the daily macOS and Windows jobs each run checks and freeze in one job | 1 to 2 Linux minutes per run, and one macOS minute a day | Less parallelism: a pull request's CI ends about a minute later |
| 3 | **The bootstrap-harness job only when its files change:** a first `changes` job compares the paths (`.claude/`, `tests/harness/`, `tests/ci/`, `.github/scripts/`, `pyproject.toml`, `uv.lock`) and the harness job runs only then | 4 minutes for about 65 % of pull requests | A change elsewhere that breaks the harness is found when the harness next changes, or by the daily run, which keeps the job |
| 4 | **Pages no test reads, no tests:** the same job skips the engine's jobs when only `docs/specs/`, `docs/tickets/`, `docs/harness/` or the harness's files other than Python change. **Corrected on 2026-12-08:** the engine's tests read `AGENT.md`, `README.md`, `mkdocs.yml`, `assets/` and the site's pages, and ruff and the convention tests read every Python file, so "only `docs/`, `*.md` and `assets/`" would have skipped tests those changes can break | the whole run, for pull requests of specifications only | None found: the specification checks are not in this CI yet |
| 5 | ~~**`automerge` after `CI` only**~~ **Dropped on 2026-12-08:** `automerge` waits for both workflows on purpose, since the last one to end may merge (a title fixed after CI passed re-runs only `gitflow`), and `test_gitflow_workflows.py` pins it. It moves to `ubuntu-slim` instead (change 6) | none | |
| 6 | **The 1-core runner for the tiny jobs:** `runs-on: ubuntu-slim` for `gitflow`, `automerge` and the `changes` job, at $0.002 a minute instead of $0.006. Check first that its image holds `gh`, `jq` and `python3` | two thirds of those jobs' cost | A single-CPU container, not a VM: fine for API calls, not for tests |
| 7 | **Artifacts only for a release:** upload the frozen binaries only on `release/*`, a tag or `workflow_dispatch`, with `retention-days: 7` elsewhere if they stay; set the repository's retention to the minimum needed; delete the 101 live artifacts now | storage back under 500 MB | A binary of an ordinary commit must be rebuilt to be tried |
| 8 | **A fast failure before the dear jobs:** in the daily and release matrix, the Windows and macOS jobs `needs:` the Linux job, so a lint or test failure costs no macOS minute | small (failures were 3 % of the cost) | The matrix ends a minute or two later |
| 9 | **A self-hosted runner for the Linux jobs** on the owner's machine: self-hosted runners use no included compute (GitHub postponed its planned $0.002 a minute for them, with no new date) | every Linux minute | The machine was saturated by agent runs in the source project's P0; a runner must stay off when tickets run, and must never serve a public repository |

**What the pull request path would look like** (a sketch, not tested):

```yaml
on:
  pull_request:
  workflow_dispatch:

jobs:
  changes:
    runs-on: ubuntu-slim
    timeout-minutes: 3
    outputs:
      code: ${{ steps.filter.outputs.code }}
      harness: ${{ steps.filter.outputs.harness }}
    steps:
      - uses: actions/checkout@v5
        with:
          fetch-depth: 0
      - id: filter
        env:
          BASE: ${{ github.event.pull_request.base.sha }}
        run: |
          files=$(git diff --name-only "$BASE" HEAD)
          code=false; harness=false
          echo "$files" | grep -qvE '^(docs/|assets/)|\.md$' && code=true
          echo "$files" | grep -qE '^(\.claude/|tests/(harness|ci)/|\.github/scripts/|pyproject\.toml|uv\.lock)' && harness=true
          echo "code=$code" >> "$GITHUB_OUTPUT"
          echo "harness=$harness" >> "$GITHUB_OUTPUT"

  linux:
    needs: changes
    if: needs.changes.outputs.code == 'true'
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      # checkout, setup-uv on 3.11, uv sync --locked, then lint, format, types, tests and the freeze test in one job

  harness:
    needs: changes
    if: needs.changes.outputs.harness == 'true'
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      # unchanged
```

The daily matrix is the current `ci.yml` under `on: schedule` and `on: pull_request` with
`branches: [master]`, with a first step that ends the run when `develop` has no commit since the last successful one.

### 🧰 What to change in the harness for CI

1. **Count CI money per ticket.** The script behind this report reads every job of a run and prices it. Run by
   `efficiency.py collect` (TKT-30), it would put CI dollars beside the tokens in `PROGRESS.md` and in each phase's
   efficiency report.
2. **Warn before the quota is spent.** Before `publish.py` or `ticket_tree.py finish` pushes, read the month's spend
   so far and warn past 80 % of the included amount. Past 100 %, push without starting the full matrix.
3. **Make the rule enforceable (TKT-22).** A rule such as "CI spends its quota where it finds faults", enforced by a
   test in `tests/ci/` that reads the workflows and fails when a `pull_request` job runs on macOS or Windows without a
   condition, when an `upload-artifact` step has no `retention-days`, or when a job has no `timeout-minutes`.
4. **Clean the artifacts it leaves (TKT-27).** `tickets.py prune` could delete the artifacts of every branch it
   deletes.
5. **Keep the local done check first.** `checks.py` already runs the checks on the owner's machine for free (TKT-6);
   CI should keep to what the machine cannot run (other Python versions, other systems, a clean environment).
6. **Group small changes.** The harness's fixes of 2026-12-04 came as many small pull requests, each paying a full CI
   run.
7. **Re-run only what failed:** `gh run rerun --failed` re-runs the timed-out macOS job alone, not the eight.

### 📈 The effect, estimated

At December's pace: about 10 pull requests a day, so about 310 a month.

| | Per pull request | A month at that pace |
|---|---|---|
| Today | $0.21 | about $65 to $67, plus storage |
| Changes 1 to 7 | about $0.03 (Linux checks $0.012, freeze $0.006, harness job $0.024 for one pull request in three, the small jobs on `ubuntu-slim`) | about $9, plus a daily matrix of about $0.23 on the days `develop` changes, about $5: **$10 to $14** |
| With a weekly instead of daily matrix | the same | **about $10** |
| Public repository | $0 | **$0** on standard runners |

**GitHub Pro** ($18 of included compute and 1 GB of storage) or paying the overage are the other ways out. Neither
fixes the waste: at December's pace, Pro's allowance would be gone in ten days too.

---

## 🌐 Part 3: the Git hosts and their CI, for the engine's users

The engine generates each host's pipeline ([REQ-T03-06](specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)),
modelled on the source project's `.github/workflows/`. On a free account, that model would spend a GitLab month in days and
a Bitbucket month in one.

| | GitHub Free | GitLab Free | Bitbucket Free |
|---|---|---|---|
| **CI included** | $12 a month (2,000 Linux minutes); public repositories free | 400 compute minutes per top-level group, **public projects included** | 50 build minutes |
| **Expensive runners** | macOS $0.062 (10× Linux), Windows $0.010 | macOS M1 6×, M2 Pro 12×; Windows 1× (beta); larger Linux 2× to 12× | Minutes weighted by runner size; no cloud macOS or Windows found |
| **Extra minutes** | Pay as you go, with a budget | $10 per 1,000, valid 12 months | $10 per 1,000 a month |
| **Self-hosted runners** | Free (a planned charge postponed) | GitLab Runner, MIT | Up to 100 free per workspace |
| **Storage** | 500 MB artifacts and packages | 10 GiB a repository with LFS; 1 GB per artifact | 1 GB LFS a workspace plus 1 GB a repository |
| **Users on a private free plan** | Unlimited | 5 per top-level group | 5 |
| **Required approvals, protected branches** | Unclear on Free private repositories; test it | Protected branches yes; approvals optional, required approvals need Premium ($29 a user) | Enforced merge checks need Premium ($8 a user) |
| **Auto-merge** | Not on a free private repository (why `automerge.yml` exists) | Yes, on Free | Not found |
| **API** | 5,000 requests an hour (personal token); `GITHUB_TOKEN` 1,000 per repository; writes 80 a minute, 500 an hour | 100 requests a minute on Free | 1,000 to 10,000 an hour for repository data |

**What follows for the engine:**

- **The merge rule ([BR-F6-01](specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md))
  is enforced by the host only on paid plans** for GitLab approvals and Bitbucket merge checks. On free plans the
  engine's own hooks and generated pipeline are the enforcer, and `doctor` should say so rather than claim the host
  enforces it ([REQ-T05-07](specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
  is the same principle for AI tools).
- **A three-system matrix is affordable only on a public GitHub repository.** A CI run like this repository's
  (about 7 Linux, 3.5 Windows and 3 macOS minutes) would cost about 28 GitLab minutes with macOS at 6×: GitLab Free
  would allow about 14 pull requests a month. Linux only (about 8 minutes) allows about 50 on GitLab Free and about
  6 on Bitbucket Free.

---

## 📋 Part 4: the project-management tools

The board holds one issue per phase, epic and ticket (TKT-17), and the engine creates it from the roadmap
([T4](specs/03-technical/t04-project-management-adapters/README.md)). This roadmap has 118 tickets, plus its phases
and epics. Each one is an issue, a project item and several field values: **several hundred writes.**

| Tool | Limit that binds when a board is created | What happens past it |
|---|---|---|
| **GitHub Issues and Projects** | Writes: 80 a minute and **500 an hour** (secondary limit); a GraphQL mutation costs 5 points of 2,000 a minute; `GITHUB_TOKEN` 1,000 requests an hour per repository | 403 or 429 with a wait; repeated abuse can block the token longer |
| **Jira Cloud** | 100 GET or POST a second per endpoint; 20 writes to one issue in 2 seconds; 65,000 points an hour (a write costs 1 point) for apps (API tokens keep the older burst limits) | 429 with `Retry-After`, until the hour resets |
| **GitLab issues and boards** | 100 requests a minute on Free (5,000 an hour) | 429 |

**What follows:** a board of several hundred items takes more than an hour on GitHub at its write limit. The adapter
must pace its writes below the limits, honour `Retry-After`, and resume where it stopped. TKT-23's "can run again and
does nothing twice" is exactly that, and `board.py` should be checked against it before the engine copies it. A
personal token (5,000 an hour) beats `GITHUB_TOKEN` (1,000 per repository) for the first creation. Jira Free is capped
at 10 users and 150 automation steps a month, so the engine should move cards through the API, not through Jira
automation rules.

---

## 📦 Part 5: distribution and signing

The release pipeline ([REQ-T10-07](specs/03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md))
publishes to every channel. All channels are free; signing is the only possible bill.

| Channel | Cost | Limit or condition | What to do |
|---|---|---|---|
| **PyPI** ([REQ-T10-02](specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md)) | Free | 100 MB a file, 10 GB a project; deleting frees space, yanking does not | Trusted Publishing from the release workflow (no token to keep); PEP 740 attestations |
| **Homebrew tap** ([REQ-T10-03](specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md)) | Free | Homebrew disables unsigned casks failing Gatekeeper from September 2026 | **A formula that installs from source or the PyPI package, not a cask of the frozen binary**, until the binary is signed and notarised |
| **winget, Scoop** ([REQ-T10-04](specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md)) | Free | A manifest pull request to a public repository | Nothing to pay |
| **Checksums and Sigstore** ([REQ-T10-06](specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)) | Free | An OIDC identity, such as the CI workflow's | Sign every release artefact; it proves origin, though it does not silence Gatekeeper or SmartScreen |
| **Apple Developer ID and notarisation** ([Q4](specs/07-questions/q4-code-signing-of-the-binaries.md)) | $99 a year | A paid membership | Only if macOS users must run the frozen binary without a warning; the formula avoids the need |
| **Windows: Artifact Signing** | From $9.99 a month (5,000 signatures) | A paid Azure subscription; individuals in the US or Canada only, organisations in the US, Canada, EU, UK and some others | The cheapest Windows option if eligible; sign only in the release workflow |
| **Windows: OV certificate** | About $220 to $440 a year (resellers) | Valid 459 days at most | The fallback if Artifact Signing is not open to you. **Not EV:** it no longer bypasses SmartScreen |

**Signing never removes the first warnings:** SmartScreen builds a reputation over "several weeks and hundreds of
clean installs", signed or not. A release workflow runs once per version, so its macOS and Windows minutes are a few
cents; the cost of signing is the account, not the CI.

---

## 📚 Part 6: the documentation site

[D18](specs/06-decisions/distribution/d18-mkdocs-material-site.md) and
[REQ-T11-02](specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)
publish a MkDocs Material site on GitHub Pages at each release.

- **Pages needs a public repository on GitHub Free.** While Harness-Scaffold is private, the site cannot be published
  without a paid plan. Its deploy runs are free once the repository is public. Limits: 1 GB a site, 100 GB a month
  (soft).
- **MkDocs Material reaches its end of life on 2027-05-05**, with critical maintenance until then. Its team builds
  Zensical as a "compatible successor" that "remains free and open source" (its own licence was not found; it lists
  paid options, Studio and Spark). The site is planned for P9, close to that date, so D18 deserves a second look
  before T11's tickets are planned.
- **`mkdocs build --strict` on pull requests that change `docs/`** (REQ-T11-02's test) is one Linux minute: put it in
  the Linux job, behind the path filter of Part 2, never on three systems.

---

## 🐳 Part 7: QA containers, browsers and the rest

| Tool | Cost | What to do |
|---|---|---|
| **Docker Desktop** | Free below 250 employees **and** $10M revenue; otherwise from $9 to $15 a user a month | The engine should not require it: Podman (free), Colima (MIT) and Rancher Desktop (Apache-2.0) run the same images. OrbStack is $8 a user a month for commercial use |
| **Docker Hub pulls** | 100 pulls in 6 hours anonymous, 200 signed in (the pricing page says 100 an hour; the two pages disagree) | Authenticate in CI, cache images, or publish the QA images to the GitHub container registry (free, with notice before any charge) |
| **Playwright** | Free (Apache-2.0) | Cache the browsers between CI runs; render mock-ups on the local machine, not in CI ([REQ-T12-01](specs/03-technical/t12-rendering-and-capture/requirements/req-t12-01-mock-ups-rendered-by-a-headless-browser.md)) |
| **Git LFS on GitHub** | 10 GiB storage and 10 GiB transfer a month on Free | Keep images small, as the logo's SVG already is |
| **Paid AI APIs in tests**, if any appear | Money per run | The cost guard the source project's other projects use ($20 per ticket, a run refused when its estimate does not fit) is the pattern |
| **Operating system keyring, plain Git** | Free | Nothing |

---

## 🧭 What the engine should do for its users

Proposals for the specifications, each to be written as a question or a decision page and confirmed by you (TKT-8).
None of them is in the specifications today.

| # | Proposal | Where | Why |
|---|---|---|---|
| 1 | **Extend the answer to [Q11](specs/07-questions/q11-cost-limits-of-agent-runs.md)** ([D41](specs/06-decisions/technical/d41-one-credit-check-shared-by-every-session.md), decided on 2026-12-08, keeps the per-run and per-ticket limit, off by default)**:** a per-run, per-ticket and per-phase limit in `harness.yaml`, in tokens and in money, priced from a catalogue of each tool's prices (data, not code); the run paused when reached; a warning at 80 % | Q11, T5, T6 | Only Claude Code has a per-run cap; the other tools have none |
| 2 | **The adapter pins and reports the auth mode** (plan or API key) of every run, and refuses an API key it was not told to use | [I-T05-01](specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) | A stray key turns a plan into a bill |
| 3 | **Concurrency sized to the plan's window:** the orchestrator's "at most 8 agents" becomes a setting, with a lower default on a personal plan, and pauses until the window resets instead of failing when a limit message comes back | [REQ-T06-01](specs/03-technical/t06-orchestrator/requirements/req-t06-01-task-graph-run-in-waves-with-file-ownership.md) | Windows are shared with the person's own use |
| 4 | **A lean context per agent:** the engine composes each agent's instructions from the rules that apply to its role, never the whole rule book | T5, T13 | Cache writes are 40 % of the money |
| 5 | **The generated pipelines are frugal by default:** Linux only on pull requests, the full matrix on a schedule and on releases, path filters (REQ-T03-06 already proposes "only for what changed"), `timeout-minutes` on every job, artifacts only for releases with a short retention, one automerge trigger; `init` prints an estimate of minutes a month against the host's free tier | [REQ-T03-06](specs/03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md) | GitLab Free 400 minutes, Bitbucket Free 50 |
| 6 | **The host's enforcement is checked, not assumed:** `doctor` reports when the host cannot block a merge on the project's plan (GitLab and Bitbucket free tiers) and says the engine's hooks are the enforcer | T3, F6 | Required approvals are paid on GitLab and Bitbucket |
| 7 | **The board is created at a steady pace and resumes:** writes paced below each tool's limits, `Retry-After` honoured, a second run creates nothing twice | T4 | GitHub allows 500 writes an hour |
| 8 | **Exit code and output decide a paid run together:** an adapter that reads a denied permission in the output reports a failure even when the tool exits 0 | T5, [REQ-T06-03](specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) | Antigravity exits 0 after denying |
| 9 | **The adapters' facts re-checked before P1's adapters are relied on:** Gemini CLI no longer serves consumer plans (Antigravity does), Cursor is now Grok Build | [REQ-T05-04](specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md), [REQ-T05-05](specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md) | Both changed in 2026 |
| 10 | **D18 revisited** for MkDocs Material's end of life, and **Q4 answered** with Sigstore for every release and platform signing as an option the owner turns on | D18, Q4 | Dates and costs above |

## ✅ To do now

1. **In GitHub's billing settings**, look whether a budget is set for Actions. Set one with alerts at 75 %, 90 % and
   100 %; choose between a small paid budget (CI keeps running, at a known cost) and a $0 budget (no cost, but
   `automerge.yml` and every merge stop until 2027-01-01).
2. **Delete the 101 artifacts** and set the repository's artifact retention to a few days: the storage charge accrues
   every hour.
3. **Merge [#216](https://github.com/gpbcom/harness-scaffold/pull/216)** by hand (it changes `.github/workflows/`): CI changes 1 to 4, 6 and 7, with decision [D42](specs/06-decisions/technical/d42-ci-minutes-spent-where-they-find-faults.md).
4. **Keep `ANTHROPIC_API_KEY` out of the shell** that runs tickets, and look at `/usage` before starting a phase.
5. **Decide when the repository goes public.** It makes CI and Pages free, and settles part of D18.
6. **Choose whether agents get a lean instructions file** (harness change 3 of Part 1). Q11 is answered by D41.

## 📏 Method and limits

- **Actions minutes are rebuilt, not read.** This machine's GitHub token has no `user` scope, so GitHub's billing API
  was refused; the figures come from every job's start and end, rounded up per job, at the published rates. GitHub's
  own count was 1,818 minutes when its alert was sent; the rebuild gives 2,152 Linux-equivalent minutes at 16:00 UTC
  on 2026-12-06, after more runs. `gh auth refresh -s user` would let the billing API confirm it. Queued jobs are not
  counted and cancelled running jobs are; if GitHub bills differently, the macOS figure moves by up to $5.
- **Claude Code dollars are list prices, not what you pay.** You pay a plan; the dollars only compare the models,
  the agents and the tools. The tokens come from the transcripts under this project's folder of
  `~/.claude-swarm/projects/`. The main session's share includes work outside the harness, such as this study. P1's
  money is priced from its report's tokens by model, at the same prices.
- **The "up to 21M" cache-write figure** multiplies the agents by the size of the instruction files (about 4 bytes a
  token). Agents of one kind starting within five minutes share the cache, so the real figure is lower. It was not
  measured per agent.
- **The other vendors' facts** come from their pages, most of them undated, read on 2026-12-06 by research agents.
  Facts seen only in secondary sources are marked as such above: the Grok Build headless flag and API billing, and
  the rename itself. Prices that were not found are written as such. Vendor prices change often: check before you
  buy.
- **The savings are estimates;** none of the changes was tried. The pace of December (10 pull requests a day) is the
  pace of P1's end and of the harness's fixes.

## 🔗 Sources

All read on 2026-12-06.

**Measured here.** GitHub API: `repos/gpbcom/harness-scaffold/actions/runs` and each run's `jobs` (241 runs, 634 jobs
since 2026-12-01), `actions/artifacts`, `actions/cache/usage`, `actions/permissions/artifact-and-log-retention`,
`users/gpbcom` (plan `free`), `gh repo list gpbcom`, the pull requests since 2026-12-01 with their files, the
annotations of the cancelled macOS jobs. Claude Code transcripts of this project since 2026-12-03 (8,838 API calls,
1,403 agent transcripts). [HARNESS-EFFICIENCY-P1.md](tickets/HARNESS-EFFICIENCY-P1.md); the sizes of `AGENT.md`,
`CLAUDE.md` and `.claude/rules/tickets.md`; the roadmap's
[`ticket-graph.json`](specs/00-vision/roadmap/phases/gantt/ticket-graph.json) (118 tickets).

**GitHub.** Actions billing https://docs.github.com/en/billing/concepts/product-billing/github-actions and
https://docs.github.com/en/billing/reference/actions-runner-pricing; runners
https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job;
Packages https://docs.github.com/en/billing/concepts/product-billing/github-packages; Git LFS
https://docs.github.com/en/billing/concepts/product-billing/git-lfs; REST limits
https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api; GraphQL limits
https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api; plans
https://docs.github.com/en/get-started/learning-about-github/githubs-plans and https://github.com/pricing; Pages
https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits and
https://docs.github.com/en/pages/getting-started-with-github-pages/creating-a-github-pages-site; self-hosted runner
pricing https://github.blog/changelog/2025-12-16-coming-soon-simpler-pricing-and-a-better-experience-for-github-actions/;
Copilot https://docs.github.com/en/copilot/get-started/plans,
https://docs.github.com/en/copilot/reference/copilot-billing/models-and-pricing,
https://github.blog/changelog/2026-06-01-updates-to-github-copilot-billing-and-plans/.

**AI coding tools.** Claude: https://claude.com/pricing,
https://support.claude.com/en/articles/11145838-using-claude-code-effectively,
https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-plan,
https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans,
https://code.claude.com/docs/en/costs, and the Claude API prices of the `claude-api` skill (prompt caching:
cache reads 0.05× on Opus 5.5 and Sonnet 5.5). Codex: https://learn.chatgpt.com/docs/pricing,
https://learn.chatgpt.com/docs/non-interactive-mode,
https://help.openai.com/en/articles/20001106-codex-rate-card. Gemini and Antigravity:
https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/ (2026-05-19),
https://aistudio.google.com/docs/pricing, https://www.antigravity.google/docs/plans,
https://www.antigravity.google/docs/cli/headless, https://www.antigravity.google/docs/cli/credits. Grok Build:
https://grok.com/pricing, https://docs.grok.com/developers/pricing, https://docs.grok.com/build.

**Other hosts and tools.** GitLab: https://about.gitlab.com/pricing/,
https://about.gitlab.com/pricing/faq-compute-minutes/, https://docs.gitlab.com/ci/pipelines/compute_minutes/,
https://docs.gitlab.com/user/gitlab_com/, https://docs.gitlab.com/user/gitlab_com/rate_limits/,
https://docs.gitlab.com/user/project/merge_requests/approvals/,
https://docs.gitlab.com/user/project/merge_requests/auto_merge/. Bitbucket:
https://www.atlassian.com/software/bitbucket/pricing,
https://www.atlassian.com/blog/bitbucket/announcing-the-next-chapter-for-bitbucket-pipelines-runners,
https://support.atlassian.com/bitbucket-cloud/docs/api-request-limits/. Jira:
https://www.atlassian.com/software/jira/pricing, https://developer.atlassian.com/cloud/jira/platform/rate-limiting/.
Distribution: https://developer.apple.com/programs/, https://brew.sh/2025/11/12/homebrew-5.0.0,
https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation,
https://learn.microsoft.com/en-us/azure/artifact-signing/faq,
https://learn.microsoft.com/en-us/azure/artifact-signing/quickstart, https://docs.sigstore.dev/about/overview/,
https://docs.pypi.org/trusted-publishers/, https://docs.pypi.org/attestations/,
https://docs.pypi.org/project-management/storage-limits/, https://docs.brew.sh/Acceptable-Formulae,
https://learn.microsoft.com/en-us/windows/package-manager/package/. Documentation:
https://squidfunk.github.io/mkdocs-material/, https://zensical.org/. Containers:
https://docs.docker.com/subscription/desktop-license/, https://www.docker.com/pricing/,
https://docs.docker.com/docker-hub/usage/pulls/, https://orbstack.dev/pricing,
https://github.com/rancher-sandbox/rancher-desktop, https://github.com/abiosoft/colima. Playwright:
https://github.com/microsoft/playwright/blob/main/LICENSE.

**This repository.** [`ci.yml`](../.github/workflows/ci.yml), [`automerge.yml`](../.github/workflows/automerge.yml),
[`gitflow.yml`](../.github/workflows/gitflow.yml), [Q4](specs/07-questions/q4-code-signing-of-the-binaries.md),
[Q11](specs/07-questions/q11-cost-limits-of-agent-runs.md), [D8](specs/06-decisions/vision/d8-apache-2-licence.md),
[D18](specs/06-decisions/distribution/d18-mkdocs-material-site.md), and the T3, T4, T5, T6, T10, T11 and T12 pages
linked above.

---

⬆️ [Documentation](index.md) · ⚖️ [Benchmark](BENCHMARK.md)
