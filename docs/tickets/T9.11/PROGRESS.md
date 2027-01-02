# 🎫 T9.11: Progress

**Status:** 📋 Planned

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T11-01](../../specs/03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md)
- [📜 D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md)
- [📌 REQ-T11-02](../../specs/03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)
- [📜 D31: Repository description and topics, battle tested on the source project](../../specs/06-decisions/distribution/d31-repository-description-and-topics.md)
- [📌 REQ-T11-03: User manual](../../specs/03-technical/t11-documentation/requirements/req-t11-03-user-manual.md)
- [📌 REQ-T10-01: Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)
- [📌 REQ-T10-02: PyPI package](../../specs/03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md)
- [📌 REQ-T10-03: Homebrew tap](../../specs/03-technical/t10-distribution/requirements/req-t10-03-homebrew-tap.md)
- [📌 REQ-T10-04: winget and Scoop](../../specs/03-technical/t10-distribution/requirements/req-t10-04-winget-and-scoop.md)
- [📌 REQ-T10-05: Install scripts](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md)
- [⚙️ T11 Documentation](../../specs/03-technical/t11-documentation/README.md)
- [🧹 Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Licences of dependencies](../../specs/05-non-functional/licences-of-dependencies.md#measure)
<!-- /ticket:specs -->

## 📆 Events

| Time | Event | By | Result |
| --- | --- | --- | --- |
| 2026-12-28 11:17 | Plan written: 10 tasks, 4 waves | ticket-plan | ⏳ Awaiting approval |
| 2026-12-28 11:20 | Plan approved by the person (group approval) | 👤 person | 🟢 Approved |
| 2026-12-28 12:59 | Integrate (Waves) | runner | ✅ 5 integrated, 0 blocked, not committed |
| 2026-12-28 12:59 | Wave 1: 5 of 5 tasks done | workers | ✅ |
| 2026-12-28 12:59 | Wave 2: 1 blocking file(s) sent to their owners: tests/layout/documentation/readme/test_quickstart.py | workers | 🔁 |
| 2026-12-28 12:59 | Integrate (Waves) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-28 12:59 | Integrate (Waves) | runner | ✅ 2 integrated, 0 blocked, not committed |
| 2026-12-28 12:59 | Wave 2: 2 of 2 tasks done | workers | ✅ |
| 2026-12-28 12:59 | Wave 3: 1 of 1 tasks done | workers | ✅ |
| 2026-12-28 12:59 | Wave 4: 2 of 2 tasks done | workers | ✅ |
| 2026-12-28 12:59 | Verify 1 (1 not applicable) | verifier | ✅ passed |
| 2026-12-28 12:59 | Review 1 (full) | reviewer | ⚠️ 3 blocking, 4 follow-ups |
| 2026-12-28 12:59 | Integrate (Review) | runner | ✅ 1 integrated, 0 blocked, not committed |
| 2026-12-28 12:59 | Review 2 (confirm fixes) | reviewer | ⚠️ 1 blocking, 3 follow-ups |
| 2026-12-28 12:59 | Review 3 (confirm fixes) | reviewer | ✅ 0 blocking, 1 follow-ups |
| 2026-12-28 12:59 | Waiting for the person's code review: nothing is committed or pushed until PLAN.md says **Push:** 🟢 Approved (TKT-18) | workflow | 👀 |
| 2026-12-28 14:02 | Push approved after the code review | 👤 person | 🟢 |
| 2026-12-28 14:02 | Verify 1 (1 not applicable) | verifier | ✅ passed |

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| tests/layout/documentation/readme/mermaid/mermaid.py tests/layout/documentation/readme/mermaid/test_mermaid.py | Brackets are balanced line by line for every diagram type. A valid erDiagram (`A \|\|--o{ B : has`) and a multi-line classDiagram body (`class A {` ... `}`) would be reported as unbalanced. A trailing `;` on a flowchart line, which Mermaid accepts, is also refused. No README uses these today. Limit the bracket rule to flowchart, graph and sequenceDiagram, or skip the `{`/`}` of erDiagram relations. This needs a change to the plan's interface. |
| tests/layout/README.md | 'uv run pytest tests/layout/documentation/readme -q' is not quiet: pytest prints dots and a summary. Either name a command that prints the gaps and nothing else, or state that 'prints nothing' means ReadmeCheck.gaps() is empty. |
| docs/tickets/T9.11/TICKET.md | The first assumption ('The owner has not yet provided the logo') is out of date now that D23 records the owner's keep of 2026-12-28. Update it so that criterion 2 reads as not applying. |
| tests/layout/documentation/readme/test_readme.py tests/layout/documentation/readme/test_quickstart.py | Both test classes scan fences with their own toggle on a line starting with three backticks, apart from ReadmeCheck._scan, which follows CommonMark. Reuse ReadmeCheck (for example a public sections or lines reader) so that a nested fence is read the same way everywhere. |
| tests/layout/README.md | Business logic, lines 63 and 64: the fix adds a second bullet that also starts '**The root README keeps one shape**', right below the existing one. Merge the two, or start the new one with '**Every folder README keeps the readme skill's shape**'. Line 114 is also longer than the 120 characters of the other prose lines, so wrap it. |
| README.md | Lines 54 to 56 and 59 run past 120 characters, unlike the rest of the README. Wrap them as the neighbouring bullets are wrapped. |
| README.md | D23 records that the owner kept Claude's proposal on 2026-12-28. 'Provided by the owner (D23)' follows D23's title, so it can stay. 'The owner's logo, kept on 2026-12-28 (D23)' would match D23's consequence more closely. |
| README.md | The rewritten 'Board and GitFlow' bullet (line 59) is one long line, longer than its neighbours, and strings four 'through' clauses together. Wrap it at 120 characters like the bullets around it, and consider shorter wording, for example 'The branches and their pruning (`branches`, `prune`), publishing with automerge (`publish`) and the release (`release`).' |

<!-- timings -->
## ⏱️ Timings

Measured from the agents' transcripts by `python3 .claude/scripts/reports/progress.py timings --ticket T9.11` (TKT-10).

| Measure | Value |
| --- | --- |
| 🕒 Ticket started | 2026-12-28 11:07:52 |
| 🕒 Last activity | 2026-12-28 14:03:00 |
| ⏱️ **Overall ticket time** (first start to last activity) | **2h55m08s** |
| 🤖 Time with agents working (sum of runs) | 2h07m43s |
| ⏸️ Time between runs (approvals, fixes) | 47m25s |
| 🔁 Workflow runs | 3 |
| 🪙 **Tokens consumed** (input, output, cache write, cache read) | **14.84M** |
| 📦 Context of a step's first call (smallest · median · largest) | 30k · 32k · 40k |

#### 🪙 Tokens by model

| Model | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- |
| 🟢 haiku | 0k | 86k | 1.52M | 3.09M | **4.70M** |
| 🔵 sonnet | 0k | 106k | 859k | 3.84M | **4.80M** |
| 🟣 opus | 0k | 77k | 336k | 4.92M | **5.34M** |
| **All models** | 0k | 271k | 2.72M | 11.85M | **14.84M** |

### 1. ticket-plan · 2026-12-28 11:07:52 to 11:17:46 · ⏱️ 9m54s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Ticket | 11:07:52 | 11:09:06 | 1m14s | 3 |
| Check | 11:09:06 | 11:09:19 | 0m12s | 1 |
| Plan | 11:09:19 | 11:17:25 | 8m06s | 1 |
| Write | 11:17:25 | 11:17:46 | 0m20s | 2 |

Tokens of this run: 0k · 68k · 385k · 3.25M · **3.70M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ done check T9.11 | 🟢 haiku | 11:07:52 | 11:07:58 | 0m06s | 0k | 0k | 35k | 32k | **67k** |
| ✅ claim T9.11 | 🟢 haiku | 11:08:00 | 11:08:05 | 0m05s | 0k | 0k | 32k | 35k | **67k** |
| ✅ ticket-writer T9.11 | 🔵 sonnet | 11:08:07 | 11:09:06 | 0m58s | 0k | 10k | 84k | 429k | **524k** |
| ✅ check TICKET.md T9.11 | 🟢 haiku | 11:09:06 | 11:09:19 | 0m12s | 0k | 0k | 33k | 35k | **69k** |
| ✅ planner T9.11 | 🟣 opus | 11:09:19 | 11:17:25 | 8m06s | 0k | 55k | 131k | 2.64M | **2.83M** |
| ✅ plan.py write T9.11 | 🟢 haiku | 11:17:25 | 11:17:28 | 0m03s | 0k | 0k | 33k | 35k | **68k** |
| ✅ check PLAN.md T9.11 | 🟢 haiku | 11:17:29 | 11:17:46 | 0m17s | 0k | 1k | 34k | 36k | **72k** |

### 2. ticket-run · 2026-12-28 11:22:47 to 13:00:58 · ⏱️ 1h38m10s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 11:22:47 | 11:23:21 | 0m33s | 2 |
| Waves | 11:23:21 | 11:56:05 | 32m43s | 17 |
| Verify | 11:56:05 | 12:16:12 | 20m06s | 2 |
| Review | 12:16:12 | 12:58:57 | 42m44s | 13 |
| Finish | 12:58:57 | 13:00:58 | 2m01s | 5 |

Tokens of this run: 0k · 193k · 2.05M · 8.39M · **10.63M** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.11 | 🟢 haiku | 11:22:47 | 11:23:14 | 0m27s | 0k | 3k | 35k | 35k | **73k** |
| ✅ outline 1/1 T9.11 | 🟢 haiku | 11:23:14 | 11:23:21 | 0m06s | 0k | 1k | 32k | 33k | **67k** |
| ✅ K01 test-writer | 🔵 sonnet | 11:23:21 | 11:28:03 | 4m41s | 0k | 9k | 62k | 239k | **312k** |
| ✅ K02 test-writer | 🔵 sonnet | 11:23:22 | 11:28:04 | 4m42s | 0k | 13k | 69k | 340k | **422k** |
| ✅ K03 test-writer | 🔵 sonnet | 11:23:22 | 11:26:24 | 3m01s | 0k | 10k | 64k | 366k | **441k** |
| ✅ K04 test-writer | 🔵 sonnet | 11:23:23 | 11:26:37 | 3m13s | 0k | 8k | 65k | 362k | **436k** |
| ✅ K05 test-writer | 🔵 sonnet | 11:23:24 | 11:27:32 | 4m08s | 0k | 4k | 47k | 180k | **233k** |
| ✅ integrate Waves | 🟢 haiku | 11:28:08 | 11:28:17 | 0m09s | 0k | 0k | 31k | 33k | **66k** |
| ❌ K06 implementer | 🔵 sonnet | 11:28:18 | 11:43:49 | 15m30s | 0k | 12k | 127k | 564k | **704k** |
| ✅ K09 doc-writer | 🟢 haiku | 11:28:19 | 11:28:45 | 0m26s | 0k | 4k | 48k | 256k | **309k** |
| ✅ K04 test-writer (fix) | 🔵 sonnet | 11:43:54 | 11:46:00 | 2m06s | 0k | 1k | 44k | 170k | **216k** |
| ✅ integrate Waves | 🟢 haiku | 11:46:04 | 11:46:11 | 0m07s | 0k | 0k | 34k | 30k | **65k** |
| ✅ K06 implementer | 🔵 sonnet | 11:46:13 | 11:50:38 | 4m25s | 0k | 10k | 64k | 307k | **382k** |
| ✅ integrate Waves | 🟢 haiku | 11:50:41 | 11:50:49 | 0m07s | 0k | 0k | 31k | 33k | **66k** |
| ✅ K07 implementer | 🔵 sonnet | 11:50:50 | 11:53:34 | 2m43s | 0k | 8k | 53k | 191k | **252k** |
| ✅ integrate Waves | 🟢 haiku | 11:53:38 | 11:53:45 | 0m06s | 0k | 0k | 31k | 33k | **65k** |
| ✅ K08 doc-writer | 🟢 haiku | 11:53:47 | 11:55:57 | 2m10s | 0k | 24k | 102k | 699k | **827k** |
| ✅ K10 doc-writer | 🟢 haiku | 11:53:47 | 11:54:50 | 1m02s | 0k | 12k | 77k | 700k | **790k** |
| ✅ integrate Waves | 🟢 haiku | 11:55:57 | 11:56:05 | 0m07s | 0k | 0k | 31k | 33k | **66k** |
| ✅ verifier round 1 | 🟢 haiku | 11:56:05 | 12:16:04 | 19m58s | 0k | 0k | 69k | 0k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 12:16:05 | 12:16:12 | 0m07s | 0k | 1k | 35k | 30k | **68k** |
| ✅ reviewer round 1 | 🟣 opus | 12:16:12 | 12:19:03 | 2m50s | 0k | 15k | 105k | 1.89M | **2.01M** |
| ✅ FIX-K09+K08+K10 doc-writer (fix) | 🟢 haiku | 12:19:04 | 12:19:31 | 0m26s | 0k | 5k | 47k | 298k | **350k** |
| ✅ integrate Review | 🟢 haiku | 12:19:31 | 12:19:37 | 0m05s | 0k | 0k | 31k | 33k | **66k** |
| ✅ READMEs of review fix 1 | 🟢 haiku | 12:19:37 | 12:19:47 | 0m09s | 0k | 2k | 33k | 34k | **69k** |
| ✅ verifier after review 1 | 🟢 haiku | 12:19:47 | 12:38:25 | 18m37s | 0k | 0k | 59k | 9k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 12:38:26 | 12:38:33 | 0m07s | 0k | 1k | 32k | 33k | **68k** |
| ✅ reviewer round 2 | 🟣 opus | 12:38:33 | 12:39:26 | 0m52s | 0k | 4k | 54k | 267k | **326k** |
| ✅ FIX-K09+K08+K10 doc-writer (fix) | 🟢 haiku | 12:39:26 | 12:39:40 | 0m13s | 0k | 1k | 41k | 73k | **116k** |
| ✅ integrate Review | 🟢 haiku | 12:39:43 | 12:39:50 | 0m06s | 0k | 0k | 31k | 33k | **66k** |
| ✅ READMEs of review fix 2 | 🟢 haiku | 12:39:50 | 12:39:59 | 0m08s | 0k | 2k | 33k | 34k | **69k** |
| ✅ verifier after review 2 | 🟢 haiku | 12:39:59 | 12:58:23 | 18m24s | 0k | 0k | 64k | 4k | **69k** |
| ✅ verdict page 0 | 🟢 haiku | 12:58:25 | 12:58:32 | 0m07s | 0k | 1k | 32k | 33k | **68k** |
| ✅ reviewer round 3 | 🟣 opus | 12:58:32 | 12:58:57 | 0m24s | 0k | 2k | 45k | 121k | **168k** |
| ✅ events T9.11 | 🟢 haiku | 12:58:57 | 12:59:04 | 0m07s | 0k | 1k | 33k | 34k | **70k** |
| ✅ scribe T9.11 | 🟢 haiku | 12:59:05 | 12:59:25 | 0m20s | 0k | 4k | 47k | 120k | **172k** |
| ✅ explainer T9.11 | 🔵 sonnet | 12:59:05 | 13:00:49 | 1m44s | 0k | 15k | 135k | 647k | **798k** |
| ✅ docs check T9.11 1 | 🟢 haiku | 13:00:49 | 13:00:53 | 0m04s | 0k | 0k | 31k | 33k | **65k** |
| ✅ timings T9.11 | 🟢 haiku | 13:00:54 | 13:00:58 | 0m04s | 0k | 0k | 31k | 33k | **65k** |

### 3. ticket-run · 2026-12-28 13:43:22 to 14:03:00 · ⏱️ 19m38s

| Phase | Start | End | Elapsed | Steps |
| --- | --- | --- | --- | --- |
| Gate | 13:43:22 | 13:44:08 | 0m46s | 2 |
| Waves | | | not run | 0 |
| Verify | 13:44:08 | 14:02:44 | 18m35s | 2 |
| Review | | | not run | 0 |
| Finish | 14:02:44 | 14:03:00 | 0m16s | 3 |

Tokens of this run: 0k · 8k · 277k · 213k · **500k** (input · output · cache write · cache read · total)

| Step | Model | Start | End | Elapsed | Input | Output | Cache write | Cache read | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ✅ gate T9.11 | 🟢 haiku | 13:43:22 | 13:44:01 | 0m39s | 0k | 3k | 36k | 36k | **76k** |
| ✅ outline 1/1 T9.11 | 🟢 haiku | 13:44:02 | 13:44:08 | 0m06s | 0k | 1k | 33k | 34k | **69k** |
| ✅ verifier round 1 | 🟢 haiku | 13:44:08 | 14:02:35 | 18m27s | 0k | 0k | 66k | 4k | **71k** |
| ✅ verdict page 0 | 🟢 haiku | 14:02:36 | 14:02:44 | 0m07s | 0k | 1k | 36k | 31k | **70k** |
| ✅ events T9.11 | 🟢 haiku | 14:02:44 | 14:02:51 | 0m06s | 0k | 0k | 32k | 35k | **68k** |
| ✅ docs check T9.11 1 | 🟢 haiku | 14:02:52 | 14:02:55 | 0m03s | 0k | 0k | 32k | 34k | **67k** |
| 🔄 integrator finish T9.11 | 🔵 sonnet | 14:02:56 | 14:03:00 | 0m04s | 0k | 0k | 39k | 35k | **75k** |
<!-- /timings -->
