# 🎫 T9.38: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A team-owned file is never changed or removed by an engine command ([REQ-T07-10](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)).
- A manifest written before this ticket behaves as before, and a second run changes no file ([TICKET.md](TICKET.md), criterion 1; [reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)).
- A name clash is never decided by adoption alone ([BR-F2-07](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md)).
- Nothing is written without the person's approval ([D49](../../specs/06-decisions/product/d49-nothing-written-without-the-person-s-approval.md)).
- The `command` layer holds no logic, and layers import only downwards ([`AGENT.md`](../../../AGENT.md)).
- At most five Python files a folder, one class a file ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How an old manifest stays unchanged | Omit `owner` for engine entries | Write `owner` everywhere | A missing key means engine |
| [📜 D2](#d2) | Which files are a clash | Differing rendered files inside tool folders | Every differing rendered file | Files outside the folders keep replace after backup |
| [📜 D3](#d3) | Where the clash logic lives | One resolver in `own/clash/` | One in each flow | Adoption and upgrade depend on the `own` package |
| [📜 D4](#d4) | How a team file is renamed | Suffix the entity folder, else the stem | Suffix the file only | Front matter keeps the old name |
| [📜 D5](#d5) | Recording a changed team file | Silent with no finding, ask when there is one | Ask for every change | A clean edit is accepted unseen |
| [📜 D6](#d6) | Doctor status for team files | Warn on findings, fail on unlisted files | Fail on findings | CI does not stop on a finding |
| [📜 D7](#d7) | Uninstall and the manifest | Delete it when no engine entry is left | Keep it with team entries | Team marks are lost |
| [📜 D8](#d8) | Protecting team paths in generation | Skip with a warning | Raise | A caller's mistake does not stop the run |
| [📜 D9](#d9) | Failure after a rename | Undo in adoption only | Undo in upgrade too | A failed upgrade can leave renamed files |
| [📜 D10](#d10) | `own` without a terminal | Project scope, no `--yes` | Add `--yes` | Not usable unattended |
| [📜 D11](#d11) | Where the new settings live | `app.yaml` | A new `harness.yaml` key | A project cannot change the suffix |
| [📜 D12](#d12) | Kind of a team file | Folder mapping, default `skeleton` | Ask the adapters | Unmapped folders never count in the budget |
| [📜 D13](#d13) | Help transcript in the manual | Copied from a real run | From memory, or omitted | The text must follow the help |
| [📜 D14](#d14) | Errors in the README | Name the `SEOwnError` family | A table, or nothing | The full list stays in the code |
| [📜 D15](#d15) | Usage table of `ToolFolder` and `OwnedFileReview` | Name callers by class and folder | Line numbers | Less precise navigation |
| [📜 D16](#d16) | Ways out, step 4 | Rewrite the sentence with its callers | Add callers only | No line links |
| [📜 D17](#d17) | Wording of the name clash | 'at the same path' with why | Keep 'at another path' | A slightly longer sentence |
| [📜 D18](#d18) | Cross-reference of the unmarking step | Point to step 6 | Leave step 5 | None of note |

## <a id="d1"></a>📜 D1: How an old manifest stays unchanged

**Chosen:** write no `owner` key for an engine entry, keep `manifest-version` 1 · **Where:** [`src/hscaffold/engine/managed/file/manifest/manifest.py:199-201`](../../../src/hscaffold/engine/managed/file/manifest/manifest.py#L199-L201) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Omit the key for engine entries | An old manifest is read and saved byte for byte | The renderer has a special case |
| Write `owner` on every entry, with or without a new version | The file is explicit | The first save rewrites every existing manifest, against the second-run measure |

**Trade-off:** absence means engine, so a reader of the raw file must know the default.

**Revisit when:** `manifest-version` is raised for another reason.

## <a id="d2"></a>📜 D2: Which files are a name clash

**Chosen:** a rendered file inside a chosen tool's folder, different on disk and not an engine entry, with key-managed settings files left out · **Where:** [`src/hscaffold/module/lifecycle/own/clash/clash.py:201-207`](../../../src/hscaffold/module/lifecycle/own/clash/clash.py#L201-L207) and [`src/hscaffold/module/adoption/install/install.py:321`](../../../src/hscaffold/module/adoption/install/install.py#L321) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Tool folders only | Matches the team-owned definition of [REQ-T07-10](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md) | A file such as [`CLAUDE.md`](../../../CLAUDE.md) is still replaced after its backup |
| Every differing rendered file | One rule for every file | Changes the existing replacement of [UC-F2-07](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) |

At upgrade, only clashes with a team-owned entry are asked about, in [`src/hscaffold/module/lifecycle/upgrade/upgrade.py:535`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L535).

**Trade-off:** the key-by-key merge of settings files is left to T9.39.

**Revisit when:** T9.39 merges settings files.

## <a id="d3"></a>📜 D3: Where the clash logic lives

**Chosen:** one `NameClashResolver` used by adoption and upgrade · **Where:** [`src/hscaffold/module/lifecycle/own/clash/clash.py:22`](../../../src/hscaffold/module/lifecycle/own/clash/clash.py#L22) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ One resolver | [`AGENT.md`](../../../AGENT.md) writes similar logic once | Both flows import from `own` |
| A copy in each flow | Each flow stands alone | The two questions could drift apart |

**Trade-off:** a module package imports another, which the `module` layer allows.

**Revisit when:** a third flow needs different choices.

## <a id="d4"></a>📜 D4: How a team file is renamed

**Chosen:** suffix the entity folder when the file sits in one, else the file stem, adding `-2`, `-3` while taken · **Where:** [`src/hscaffold/module/lifecycle/own/clash/clash.py:221-245`](../../../src/hscaffold/module/lifecycle/own/clash/clash.py#L221-L245) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Entity folder, else stem | A skill keeps its files together | The `name:` in a skill's front matter is not changed |
| Suffix only the clashing file | Less is moved | The skill would split over two folders |

**Trade-off:** the front matter and double suffixes are open, see the follow-ups in [EXPLAIN.md](EXPLAIN.md).

**Revisit when:** a tool shows two skills with one name.

## <a id="d5"></a>📜 D5: Recording a changed team file

**Chosen:** record the new hash at once when the scan finds nothing, ask per file when it finds something, default no · **Where:** [`src/hscaffold/engine/managed/drift/owned/owned.py:169-186`](../../../src/hscaffold/engine/managed/drift/owned/owned.py#L169-L186) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Ask only on findings | A team may edit its own files with no question ([REQ-T07-10](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-10-team-owned-files-are-never-rewritten-and-never-drift.md)) | A clean edit is recorded unseen |
| Ask for every change | Every change is seen | The team is asked about its own routine edits |

**Trade-off:** a finding that is refused, or cannot be answered, is asked again next time.

**Revisit when:** the scan is found to miss changes that matter.

## <a id="d6"></a>📜 D6: Doctor status for team files

**Chosen:** findings are warnings, unlisted files and overrides of team files fail · **Where:** [`src/hscaffold/module/lifecycle/doctor/doctor.py:269`](../../../src/hscaffold/module/lifecycle/doctor/doctor.py#L269) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Warn on findings | Criterion 3 says the drift check does not fail | CI goes on with a finding |
| Fail on findings | Stops an unreviewed network call | Contradicts criterion 3 of [TICKET.md](TICKET.md) |

**Trade-off:** the finding is listed, not enforced.

**Revisit when:** the specification asks the check to fail.

## <a id="d7"></a>📜 D7: What uninstall leaves of the manifest

**Chosen:** delete the manifest when no engine entry is left, leave the team files · **Where:** [`src/hscaffold/module/lifecycle/uninstall/uninstall.py:298-303`](../../../src/hscaffold/module/lifecycle/uninstall/uninstall.py#L298-L303) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Delete it | The scope is left uninstalled | A later install must find the team files again |
| Keep it with the team entries | The marks survive | A manifest would remain after uninstall |

**Trade-off:** the marks go, the files stay.

**Revisit when:** reinstalling over a marked project must keep the marks.

## <a id="d8"></a>📜 D8: Protecting team paths in generation

**Chosen:** skip a team-owned path and log a warning · **Where:** [`src/hscaffold/engine/managed/generation/generation.py:107-109`](../../../src/hscaffold/engine/managed/generation/generation.py#L107-L109) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Skip | A safety net behind the upgrade and adoption checks, the rest of the batch is written | A caller's mistake shows only in the log |
| Raise | The mistake is loud | One path would stop the whole generation |

**Trade-off:** quiet safety over failing fast.

**Revisit when:** a caller is found relying on the skip.

## <a id="d9"></a>📜 D9: Putting renamed files back after a failure

**Chosen:** adoption restores backups and undoes its renames · **Where:** [`src/hscaffold/module/adoption/install/install.py:638-643`](../../../src/hscaffold/module/adoption/install/install.py#L638-L643) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Undo in adoption | A failed adoption leaves the team's files in place | Upgrade has no equivalent in [`src/hscaffold/module/lifecycle/upgrade/upgrade.py:186-195`](../../../src/hscaffold/module/lifecycle/upgrade/upgrade.py#L186-L195) |
| Undo in upgrade as well | Both flows behave alike | More code, and no criterion of [TICKET.md](TICKET.md) asks for it |

**Trade-off:** open point: the reason upgrade has no undo is not recorded. Its settling saves the manifest with the renamed entries before the harness's files are written.

**Revisit when:** a failed upgrade leaves a renamed file that confuses a user.

## <a id="d10"></a>📜 D10: `own` without a terminal

**Chosen:** project scope only, no `--yes`, write nothing and fail with no terminal · **Where:** [`src/hscaffold/module/lifecycle/own/own.py:146-171`](../../../src/hscaffold/module/lifecycle/own/own.py#L146-L171) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ No `--yes` | Keeps D49, a person confirms every mark | Scripts cannot mark files |
| Add `--yes` | Works unattended | No specification asks for it, and findings would pass unread |

**Trade-off:** the command is for a person; the findings are shown and never refuse the addition.

**Revisit when:** a use case describes unattended marking.

## <a id="d11"></a>📜 D11: Where the new settings live

**Chosen:** `adoption.rename-suffix` and `team-file-kinds` in `app.yaml` · **Where:** [`src/hscaffold/conf/app.yaml:7200-7212`](../../../src/hscaffold/conf/app.yaml#L7200-L7212) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ `app.yaml` | Data in catalogues, and the name is still Proposed | A project cannot choose its suffix |
| A `harness.yaml` key | Set per project | Needs a model for a name the owner has not confirmed |

**Trade-off:** fixed per engine for now.

**Revisit when:** the owner confirms the Proposed items of [BR-F2-07](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-07-a-name-clash-at-adoption-asks-the-person.md).

## <a id="d12"></a>📜 D12: The kind of a team file

**Chosen:** take it from the first folder below the tool folder, else `skeleton` · **Where:** [`src/hscaffold/module/lifecycle/own/entry/entry.py:149-164`](../../../src/hscaffold/module/lifecycle/own/entry/entry.py#L149-L164) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Folder mapping | Simple data, and the manifest needs a kind ([E-F3-01](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)) | No specification gives the mapping, and unmapped folders are not counted by the budget |
| Ask each adapter which files it loads | The budget would be exact | Adds to the adapter interface, which T9.42 may cover |

**Trade-off:** the budget counts instruction and rule kinds only, in [`src/hscaffold/module/rule/budget/budget.py:192`](../../../src/hscaffold/module/rule/budget/budget.py#L192).

**Revisit when:** T9.42 sets the session byte budget of each tool.

## <a id="d13"></a>📜 D13: The help transcript in the manual

**Chosen:** a console block copied from a real run of `uv run hscaffold own --help` · **Where:** [`docs/manual/f03-harness-lifecycle.md:93-104`](../../../docs/manual/f03-harness-lifecycle.md#L93-L104) · **Source:** K32

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy a real run | Exact, and the manual test passes | Changes when the help changes |
| Write it from memory | Quicker | May be wrong |
| Omit the transcript | Nothing to keep in step | The reader sees no help text |

**Trade-off:** upkeep for accuracy.

**Revisit when:** the manual is generated from the command.

## <a id="d14"></a>📜 D14: Errors of `own` in the lifecycle README

**Chosen:** name the `SEOwnError` family and its file in the team-owned section · **Where:** [`src/hscaffold/module/lifecycle/README.md:434`](../../../src/hscaffold/module/lifecycle/README.md#L434) · **Source:** K32

| Option | For | Against |
| --- | --- | --- |
| ✅ One sentence | Keeps the README short | The full list stays in the file |
| A separate errors table | Every error visible | Longer, and repeats the code |
| Leave it unnamed | Shortest | The reader cannot find the errors |

**Trade-off:** brevity over completeness.

**Revisit when:** users need each error's remedy in the README.

## <a id="d15"></a>📜 D15: The usage table of the engine README

**Chosen:** move `ToolFolder` and `OwnedFileReview` to the in-use table, naming callers by class and folder · **Where:** [`src/hscaffold/engine/README.md:113-114`](../../../src/hscaffold/engine/README.md#L113-L114) · **Source:** K31

| Option | For | Against |
| --- | --- | --- |
| ✅ Class and folder | Stable when lines move | Less precise navigation |
| Keep them under 'no caller' and reword the note | Smallest edit | The table would be wrong |
| List every caller file and line | Precise | Goes stale quickly |

**Trade-off:** stability over precision.

**Revisit when:** the tables are generated.

## <a id="d16"></a>📜 D16: Step 4 of 'Ways out'

**Chosen:** rewrite it to name `Doctor` and `OwnedFileSearch.find` as callers of `ToolFolder` · **Where:** [`src/hscaffold/engine/managed/README.md:604-606`](../../../src/hscaffold/engine/managed/README.md#L604-L606) · **Source:** K31

| Option | For | Against |
| --- | --- | --- |
| ✅ Short prose | Stays accurate | No link to the lines |
| Keep the sentence and only add the callers | Smaller edit | No reason recorded against it beyond clarity |
| Link to the caller lines | Precise | Links go stale |

**Trade-off:** accuracy over navigation.

**Revisit when:** the callers change.

## <a id="d17"></a>📜 D17: Wording of the name clash

**Chosen:** 'at the same path as a rendered file, which a newer template would generate' · **Where:** [`src/hscaffold/module/lifecycle/README.md:439-440`](../../../src/hscaffold/module/lifecycle/README.md#L439-L440) · **Source:** K32

| Option | For | Against |
| --- | --- | --- |
| ✅ Same path, with why | Matches `NameClashResolver.find` and the upgrade's filter | Longer |
| Keep 'at another path' | No edit | The claim is wrong |
| 'at the same path' with no explanation | Shorter | Does not say why it is a clash |

**Trade-off:** one more clause.

**Revisit when:** the follow-up on unlisted files rewords step 4.

## <a id="d18"></a>📜 D18: Cross-reference of the unmarking step

**Chosen:** point to step 6, the doctor · **Where:** [`src/hscaffold/module/lifecycle/README.md:433`](../../../src/hscaffold/module/lifecycle/README.md#L433) · **Source:** K32

| Option | For | Against |
| --- | --- | --- |
| ✅ Step 6 | The doctor is step 6 in the list | Numbered references break if steps move |
| Leave 'see step 5' | No edit | Step 5 is the uninstall |

**Trade-off:** none beyond upkeep of the numbering.

**Revisit when:** the list is renumbered.

## 🧐 Assumptions behind the choices

None.
