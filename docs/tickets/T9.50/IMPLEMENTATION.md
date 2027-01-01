# 🎫 T9.50: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The sandbox applies to one writing headless run, with writes limited to the worktree and the network to the hosts needed ([`REQ-T13-15`](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md), [TICKET.md](TICKET.md) criteria 1 to 3).
- An unavailable sandbox is reported, or the run is refused when required ([`REQ-T05-07`](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criterion 4).
- Personal settings are never written into the project ([`REQ-T13-04`](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md), criterion 6).
- Layers, data in YAML, enums, one class per file and process calls in an `AsyncRunnable` ([`AGENT.md`](../../../AGENT.md)).
- Files held by other open tickets were to be changed by a few lines only ([`TKT-16`](../../../docs/harness/rules/tkt-16.md), [PLAN.md](PLAN.md)).
- Changed folders need their READMEs updated ([`TKT-29`](../../../docs/harness/rules/tkt-29.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the sandbox settings reach a run | Inline JSON given to `--settings` on that run only | Write them to the project settings file | The keys rest on the vendor's format |
| [📜 D2](#d2) | What the settings contain | `enabled`, `allowUnsandboxedCommands: false` and the allowed domains, with no filesystem key | Explicit filesystem settings | Relies on a vendor default |
| [📜 D3](#d3) | Where the sandbox policy travels | A `SandboxPolicy` model on `AgentRequest`, filled by a reader in the module layer | The adapter reads the configuration | Callers must apply it |
| [📜 D4](#d4) | Which runs get the policy | Only the `TaskWorker` runs of tickets | Apply on the shared agent path | Other writing agents have no hosts |
| [📜 D5](#d5) | Where the sandbox logic lives | A new class `ClaudeCodeSandbox`, with a few lines of wiring in the adapter | Inside the adapter | One more injected object |
| [📜 D6](#d6) | How availability is decided | Look the programs up on `PATH`; start no process | Start a trial sandbox | Start failures are not seen |
| [📜 D7](#d7) | How the lack is reported | A `tool-limits` lack from `lacks_for`; `lacks()` unchanged; the doctor reports through its own check | A new capability | The name is generic |
| [📜 D8](#d8) | How a blocked command reaches the journal | Read denied `Bash` entries of `permission_denials` as refusals of a `sandbox` hook | A neutral hook name | Other refusals are mislabelled |
| [📜 D9](#d9) | Where the package indexes come from | An optional `LanguagePack.package_indexes` operation reading `package-indexes` from `app.yaml` | An abstract operation | A pack can omit its indexes |
| [📜 D10](#d10) | Where the Git hosts' network hosts come from | A `sandbox.git-hosts` catalogue in `app.yaml`, plus the host name of `git.site` | `git.site` only | A list to maintain |
| [📜 D11](#d11) | Shape of the configuration key | An optional one-value enum, left out of the dump when unset | A boolean | One value only |
| [📜 D12](#d12) | What a missing or broken `harness.yaml` means for a worker | Missing gives the default policy; invalid fails the task | Fail when missing | No hosts without the file |
| [📜 D13](#d13) | How the doctor reports the sandbox | A separate `SandboxCheck` section: `FAIL` only when required and unavailable, otherwise `INFO` | Methods in `Doctor` | Tool-specific section |
| [📜 D14](#d14) | Starting point of the four configuration documents | Rebuild them from `origin/develop` and add only this ticket's text | Edit the shared copies | Earlier prose lost |
| [📜 D15](#d15) | Where configuration.md documents the key | A third bullet of the orchestrator section, after `routing`, with a snippet and the refusal | A separate heading | Less visible |
| [📜 D16](#d16) | How the conf README presents both network lists | One new section before the logging file, plus a `sandbox` row in the table | Two sections | Follow-up on the `pack` row |
| [📜 D17](#d17) | How the model README documents the key | A business-rule bullet, a sentence in step 6, a key table row and an exception row | A dedicated subsection | Spread over places |
| [📜 D18](#d18) | Order of `package_indexes` in the interface page | After `mergeable_files`, following the source | End of the block | None of substance |
| [📜 D19](#d19) | How the adapter README names the allowed domains | `request.sandbox.hosts`, set by `SandboxPolicyReader` | Keep the old wording | Code-level wording |
| [📜 D20](#d20) | What the adapter README says about `interactive_on` | That `hscaffold doctor` calls it through `SandboxCheck` | Keep the old sentence | Reference can go stale |
| [📜 D21](#d21) | Whether the ticket README claims D61 layering | No: it says what is read and that no personal level is read | Keep the claim | D61 gap remains |
| [📜 D22](#d22) | How the ticket README states the coverage | Writing Claude Code runs where the sandbox can run; others run without it unless the project requires it | The blanket claim | Last clause too wide |

## <a id="d1"></a>📜 D1: How the sandbox settings reach a run

**Chosen:** Inline JSON given to `--settings` on that run only · **Where:** [`src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py:151-165`](../../../src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py#L151-L165) · **Source:** plan, acceptance criteria 1 and 6

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline `--settings` per run | Criterion 1 of [`REQ-T13-15`](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) asks for settings given to one headless run. No file is written, so interactive sessions are untouched. | The key names were proposed and the planner could not check them against the vendor's pages. |
| Write the keys into the project's settings file | Visible to the team in one file. | It would turn the sandbox on for the person's own sessions, which criterion 6 and [`REQ-T13-04`](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md) exclude. |

**Trade-off:** The settings are visible only on the command line of the run. The plan had task K12 check the keys against the vendor's documentation; what that check found is not recorded in the decisions given here, so it is an open point.

**Revisit when:** the vendor changes its settings keys or offers a settings file for one run that reads better.

## <a id="d2"></a>📜 D2: What the settings contain

**Chosen:** `enabled`, `allowUnsandboxedCommands: false` and the allowed domains, with no filesystem key · **Where:** [`src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py:130-149`](../../../src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py#L130-L149) · **Source:** plan and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Default write access, unsandboxed commands forbidden | The plan states that the default write access is the worktree and the tool's temporary folder, which is what criterion 1 asks. | The write limit rests on the vendor's default, which no automated test runs. |
| Write explicit filesystem settings | The write limit would be stated by the engine. | The plan chose to write no key that repeats the default. |
| Leave `allowUnsandboxedCommands` unset | One key fewer. | A command could then be allowed to leave the sandbox if the vendor's default permits it; the ticket did not record what that default is. |

**Trade-off:** The write limit is not asserted by the engine itself.

**Revisit when:** a real sandboxed run is automated and shows a write outside the worktree.

## <a id="d3"></a>📜 D3: Where the sandbox policy travels

**Chosen:** A `SandboxPolicy` model on `AgentRequest`, filled by a reader in the module layer · **Where:** [`src/hscaffold/model/extension/adapter/ai/run/request/request.py:76`](../../../src/hscaffold/model/extension/adapter/ai/run/request/request.py#L76) · **Source:** plan (K09, K15)

| Option | For | Against |
| --- | --- | --- |
| ✅ Policy on the request | The adapter stays free of configuration reading and follows the layers of [`AGENT.md`](../../../AGENT.md) (D54). A request without a policy still works. | Every caller that wants a policy must apply it. |
| The adapter reads `harness.yaml` itself | Every writing run would get the hosts and the requirement. | An adapter would load project configuration and language packs; it is not what the plan chose. |

**Trade-off:** Callers that do not apply the policy get the sandbox with no allowed host and no requirement.

**Revisit when:** the follow-up on the other writing agents is taken.

## <a id="d4"></a>📜 D4: Which runs get the policy

**Chosen:** Only the `TaskWorker` runs of tickets · **Where:** [`src/hscaffold/module/ticket/run/worker/worker.py:195`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L195) · **Source:** plan assumption, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ `TaskWorker` only | A change of a few lines in one file. | Writing runs of the integrator, spec and adoption agents get no allowed domain and are never refused. |
| Apply on the shared agent path | Every writing run would be treated alike. | The plan left it as a follow-up. |

**Trade-off:** Part of the writing runs has a closed network and ignores `required`.

**Revisit when:** the follow-up is planned, or one of those agents needs the network.

## <a id="d5"></a>📜 D5: Where the sandbox logic lives

**Chosen:** A new class `ClaudeCodeSandbox`, with a few lines of wiring in the adapter · **Where:** [`src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py:22`](../../../src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py#L22) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate class | [`src/hscaffold/extension/adapter/ai/claude/claude.py`](../../../src/hscaffold/extension/adapter/ai/claude/claude.py) was held by another open ticket ([`TKT-16`](../../../docs/harness/rules/tkt-16.md)), and the class can be given a platform and a search path by tests. | One more object injected into the adapter, and the doctor imports it from the adapter. |
| Methods inside `ClaudeCodeAdapter` | No new file or constructor parameter. | A larger change to a file another ticket held. |

**Trade-off:** An extra parameter on the adapter constructor.

**Revisit when:** another adapter needs the same logic, which would call for a shared base class.

## <a id="d6"></a>📜 D6: How availability is decided

**Chosen:** Look the programs up on `PATH`; start no process · **Where:** [`src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py:113-128`](../../../src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py#L113-L128) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Look up programs | Synchronous and cheap, and [`AGENT.md`](../../../AGENT.md) allows a process call only in an `AsyncRunnable`. Tests set the platform and search path. | WSL1 is not told apart from WSL2, and a sandbox that fails at run time is not detected. |
| Start a trial sandbox | Would detect a sandbox that fails to start, which criterion 4 names. | Needs an asynchronous process run in the command builder path. |

**Trade-off:** Criterion 4's "fails to start" is not detected in advance.

**Revisit when:** a run fails at start on a machine that passes the lookup.

## <a id="d7"></a>📜 D7: How the lack is reported

**Chosen:** A `tool-limits` lack from `lacks_for`; `lacks()` unchanged; the doctor reports through its own check · **Where:** [`src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py:177-190`](../../../src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py#L177-L190) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ `TOOL_LIMITS` in `lacks_for` | The run path already reports that capability ([`src/hscaffold/engine/orchestrator/run/agent/agent.py:71`](../../../src/hscaffold/engine/orchestrator/run/agent/agent.py#L71)), and Codex uses it for its sandbox ([`src/hscaffold/extension/adapter/ai/codex/codex.py:174`](../../../src/hscaffold/extension/adapter/ai/codex/codex.py#L174)). Existing reports do not depend on the machine. | The capability does not say "sandbox" by itself; the message does. |
| A new capability | A precise name. | Its enum file was held by another open ticket. |
| Add it to `lacks()` | The doctor would get it with the other lacks. | Existing reports and tests would depend on whether the programs are installed. |

**Trade-off:** Two places report the same fact, as [`REQ-T05-07`](../../../docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) asks for both.

**Revisit when:** a sandbox capability is added to the enum.

## <a id="d8"></a>📜 D8: How a blocked command reaches the journal

**Chosen:** Read denied `Bash` entries of `permission_denials` as refusals of a `sandbox` hook · **Where:** [`src/hscaffold/extension/adapter/ai/claude/output/output.py:159`](../../../src/hscaffold/extension/adapter/ai/claude/output/output.py#L159) · **Source:** plan assumption, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse `AgentOutput.refusals` | It already reaches the journal, so no journal code changes, as [`REQ-T06-27`](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md) needs. | A refusal by a deny list, a hook or the permission mode is also labelled `sandbox`. |
| A neutral hook name | Would not blame the sandbox wrongly. | The review proposes it once the vendor's output format is confirmed. |

**Trade-off:** The journal may name the wrong guard.

**Revisit when:** the vendor's output format is confirmed to tell denials apart.

## <a id="d9"></a>📜 D9: Where the package indexes come from

**Chosen:** An optional `LanguagePack.package_indexes` operation reading `package-indexes` from `app.yaml` · **Where:** [`src/hscaffold/extension/pack/pack.py:148`](../../../src/hscaffold/extension/pack/pack.py#L148) · **Source:** plan (K08, K11)

| Option | For | Against |
| --- | --- | --- |
| ✅ Optional operation, data in `app.yaml` | Criterion 2 names the packs' declarations; data stays in YAML and existing packs need no change. | A pack that lists none adds no host, silently but for a debug log. |
| An abstract operation of `OPERATIONS` | Every pack would have to answer. | Changes the contract every pack is checked against. |
| A host list in the adapter | One place to read. | An adapter would hold data about language packs, against the data rule of [`AGENT.md`](../../../AGENT.md). |

**Trade-off:** A new pack can forget the key.

**Revisit when:** a pack is added without indexes and its runs fail to install.

## <a id="d10"></a>📜 D10: Where the Git hosts' network hosts come from

**Chosen:** A `sandbox.git-hosts` catalogue in `app.yaml`, plus the host name of `git.site` · **Where:** [`src/hscaffold/conf/app.yaml:6930-6936`](../../../src/hscaffold/conf/app.yaml#L6930-L6936) · **Source:** plan (K14)

| Option | For | Against |
| --- | --- | --- |
| ✅ Catalogue in `app.yaml` | [`AGENT.md`](../../../AGENT.md) keeps data in YAML; the model refuses an unknown Git host. | The list must be kept by hand. The plain host lists none. |
| Derive the hosts from `git.site` only | No list to keep. | Gives no host when `git.site` is unset. |

**Trade-off:** The engine ships the host list.

**Revisit when:** a Git provider needs another host, for example for large files.

## <a id="d11"></a>📜 D11: Shape of the configuration key

**Chosen:** An optional one-value enum, left out of the dump when unset · **Where:** [`src/hscaffold/model/core/config/orchestrator/config.py:413`](../../../src/hscaffold/model/core/config/orchestrator/config.py#L413) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ `required` or absent | The specifications name no other value ([`REQ-T13-15`](../../../docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)). An existing `harness.yaml` is unchanged. | Adding a value later changes the enum and the validator. |
| A boolean | Simpler to validate. | The specifications write the key as `orchestrator.sandbox: required`. |

**Trade-off:** One value only.

**Revisit when:** the specifications name a second value.

## <a id="d12"></a>📜 D12: What a missing or broken `harness.yaml` means for a worker

**Chosen:** Missing gives the default policy; invalid fails the task · **Where:** [`src/hscaffold/module/ticket/run/sandbox/sandbox.py:158-177`](../../../src/hscaffold/module/ticket/run/sandbox/sandbox.py#L158-L177) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Default when missing, fail when invalid | Existing worker tests are unchanged, and a broken `required` is never ignored. | A project without the file gets no allowed host. |
| Fail when missing too | No run without a known policy. | The existing worker tests run without the file. |
| Default when invalid | The run goes on. | An unreadable file could hide `required`. |

**Trade-off:** A silent-looking default, logged as a warning.

**Revisit when:** every project is guaranteed to have the file.

## <a id="d13"></a>📜 D13: How the doctor reports the sandbox

**Chosen:** A separate `SandboxCheck` section: `FAIL` only when required and unavailable, otherwise `INFO` · **Where:** [`src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py:95-122`](../../../src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py#L95-L122) · **Source:** plan (K16)

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate section | A few lines in [`src/hscaffold/module/lifecycle/doctor/doctor.py`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py), which another ticket held. `INFO` leaves the exit code unchanged. | The doctor imports a class of the Claude adapter directly. |
| Methods in `Doctor` | No new file. | Larger change to a held file. |

**Trade-off:** The section is specific to Claude Code.

**Revisit when:** another tool gets a sandbox check.

## <a id="d14"></a>📜 D14: Starting point of the four configuration documents

**Chosen:** Rebuild them from `origin/develop` and add only this ticket's text · **Where:** [`docs/technical/configuration.md:202`](../../../docs/technical/configuration.md#L202) · **Source:** task K20 (reported twice)

| Option | For | Against |
| --- | --- | --- |
| ✅ Reset to develop, then add | The diff against develop is almost only additions, as the fix required. | Earlier uncommitted prose of the ticket in two READMEs was lost and the sandbox text had to be typed again. |
| Edit the shared branch's copies | Keeps the earlier prose. | Those copies carried other tickets' deletions. |

**Trade-off:** The lost prose must be re-derived if it was wanted.

**Revisit when:** a document of the shared branch holds no other ticket's edits.

## <a id="d15"></a>📜 D15: Where configuration.md documents the key

**Chosen:** A third bullet of the orchestrator section, after `routing`, with a snippet and the refusal · **Where:** [`docs/technical/configuration.md:202-214`](../../../docs/technical/configuration.md#L202-L214) · **Source:** task K20 (reported twice)

| Option | For | Against |
| --- | --- | --- |
| ✅ Bullet after `routing` | The intro and the list agree on three optional keys. | A reader searching for the sandbox must find it under `orchestrator`. |
| A separate heading | Easier to find. | Splits the list of optional keys. |
| Keep it after the D43 paragraph, as on the shared branch | No rewording of the intro. | The intro and the list would not agree. |

**Trade-off:** Found by section rather than by heading.

**Revisit when:** the key gains more values or settings.

## <a id="d16"></a>📜 D16: How the conf README presents both network lists

**Chosen:** One new section before the logging file, plus a `sandbox` row in the table · **Where:** [`src/hscaffold/conf/README.md:268`](../../../src/hscaffold/conf/README.md#L268) · **Source:** task K20

| Option | For | Against |
| --- | --- | --- |
| ✅ One section and a row | Covers both allowances the sandbox reads and keeps the table complete. | The review found the `pack` row now reads badly, which is a follow-up. |
| Two sections, one per key | Each key has its own heading. | Splits one subject. |
| Mention only in the `pack` row | Shortest. | The catalogue table would miss the `sandbox` section. |

**Trade-off:** One longer section.

**Revisit when:** the section gains unrelated keys.

## <a id="d17"></a>📜 D17: How the model README documents the key

**Chosen:** A business-rule bullet, a sentence in step 6, a key table row and an exception row · **Where:** [`src/hscaffold/model/core/config/README.md:278`](../../../src/hscaffold/model/core/config/README.md#L278) · **Source:** task K20 (reported twice)

| Option | For | Against |
| --- | --- | --- |
| ✅ Fit into the existing structure | The key table keeps one row per key; no new section. | The mechanism is spread over several places. |
| A dedicated subsection | Gathers the mechanism. | More words for one key. |
| Prose only, no table row | Shorter. | The table would miss a key. |

**Trade-off:** Spread out rather than gathered.

**Revisit when:** the sandbox gains more configuration.

## <a id="d18"></a>📜 D18: Order of `package_indexes` in the interface page

**Chosen:** After `mergeable_files`, following the source · **Where:** [`docs/technical/interfaces/language-pack.md:62`](../../../docs/technical/interfaces/language-pack.md#L62) · **Source:** task K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Source order | Matches the class. | None found; the interface test passes either way. |
| At the end of the block | Easy to append. | Would differ from the source order. |

**Trade-off:** None of substance.

**Revisit when:** the class is reordered.

## <a id="d19"></a>📜 D19: How the adapter README names the allowed domains

**Chosen:** `request.sandbox.hosts`, set by `SandboxPolicyReader` · **Where:** [`src/hscaffold/extension/adapter/ai/claude/README.md:431`](../../../src/hscaffold/extension/adapter/ai/claude/README.md#L431) · **Source:** task K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the request field | Points at what the code reads. | The reader sees the source of the hosts, not the requirement. |
| Keep the `orchestrator.sandbox` wording | Names the key a person writes. | That key only sets `required`, not the hosts. |

**Trade-off:** More code-level wording.

**Revisit when:** the policy is filled elsewhere.

## <a id="d20"></a>📜 D20: What the adapter README says about `interactive_on`

**Chosen:** That `hscaffold doctor` calls it through `SandboxCheck` · **Where:** [`src/hscaffold/extension/adapter/ai/claude/README.md:447-448`](../../../src/hscaffold/extension/adapter/ai/claude/README.md#L447-L448) · **Source:** task K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Name the caller | It exists, at [`src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py:117`](../../../src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py#L117). | Must be updated if the caller changes. |
| Keep "No command calls it yet" | No edit. | It is no longer true. |

**Trade-off:** A cross-module reference in a README.

**Revisit when:** the caller moves.

## <a id="d21"></a>📜 D21: Whether the ticket README claims D61 layering

**Chosen:** No: it says what is read and that no personal level is read · **Where:** [`src/hscaffold/module/ticket/README.md:715`](../../../src/hscaffold/module/ticket/README.md#L715) · **Source:** task K18

| Option | For | Against |
| --- | --- | --- |
| ✅ State what the code reads | Matches the reader, and the gap against D61 stays visible. | The gap is not closed. |
| Keep the claim with a note | Shows the intent. | The claim would not hold. |
| Make the reader read a personal level | The claim would hold. | Code work in a README task. |

**Trade-off:** The gap against [`D61`](../../../docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) remains. Open point: the adapter README still ties the personal level to `interactive_on` ([`src/hscaffold/extension/adapter/ai/claude/README.md:452-454`](../../../src/hscaffold/extension/adapter/ai/claude/README.md#L452-L454)), which only reports the person's own sessions and does not feed the policy.

**Revisit when:** a ticket adds the personal level to the policy.

## <a id="d22"></a>📜 D22: How the ticket README states the coverage

**Chosen:** Writing Claude Code runs where the sandbox can run; others run without it unless the project requires it · **Where:** [`src/hscaffold/module/ticket/README.md:718-720`](../../../src/hscaffold/module/ticket/README.md#L718-L720) · **Source:** task K18, review follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Qualified statement | Follows the adapter's constants and docstring. | A longer paragraph, and the review found its last clause too wide. |
| Keep "every run is sandboxed" | Short. | Not true for read-only runs, other tools or a machine without the sandbox. |

**Trade-off:** One clause still overstates `required`, listed as a follow-up.

**Revisit when:** the follow-up wording is applied.

## 🧐 Assumptions behind the choices

None.
