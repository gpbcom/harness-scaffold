# 🎫 T9.48: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The company is named by `extends`, at an exact version, signed and hash-checked against the lock; it holds only shared keys, overrides and `locked` ([REQ-T01-13](../../specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md)).
- No level weakens a control, and a locked key stays locked ([BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).
- The shared configuration changes only through a pull request ([BR-F9-05](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)).
- A project with no `extends` behaves as before, byte for byte ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- A company level by source, not by server ([D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)).
- Layers import only downwards, so `core` cannot import `extension` ([D54](../../specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)).
- Data goes in YAML catalogues, and a command class holds no logic ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the company is resolved | Inside every configuration load | Each command resolves it | A whole-file write-back would copy company keys |
| [📜 D2](#d2) | When the signature is checked | As the lock records it on read, cryptographically at fetch | Verify the tag on every read | A read trusts the lock |
| [📜 D3](#d3) | How a weakened control is refused | Allow-list of shared keys | List the forbidden values | A new shared key needs code |
| [📜 D4](#d4) | Where the shared-key list lives | A class constant | A catalogue in the application configuration | Data in Python |
| [📜 D5](#d5) | How `locked` names keys | Dotted key paths | Top-level keys only | A syntax the specifications do not give |
| [📜 D6](#d6) | How `core` hashes a pack folder | A shared `FolderDigest` | A second hashing in `core` | The lock name and store folders are repeated |
| [📜 D7](#d7) | How company overrides are merged | A subclass of the overrides folder | Company support in the base class | A second reader per scope |
| [📜 D8](#d8) | How the manifest records both levels | A new `layers` field | Change the meaning of `override` | Two fields to read |
| [📜 D9](#d9) | What the update preview shows | Changed keys and override files | Full re-render | Not every rendered file is listed |
| [📜 D10](#d10) | How an update reaches the project | Write the working tree after confirmation | Commit and open the pull request | The person makes the pull request |
| [📜 D11](#d11) | Company packs against project pins | Add only the missing ones | Replace the project's pin | A project can keep an older pack |
| [📜 D12](#d12) | Where setup asks and installs | After the steps, installed on preview, removed on cancel | Install after the summary | An undo path to maintain |
| [📜 D13](#d13) | How doctor finds a newer version | The preview of the update | Skip or cache when offline | A fetch on every run |
| [📜 D14](#d14) | Where the README describes the company repository layout | One paragraph in Company level | A new sub-section | None noted beyond length |
| [📜 D15](#d15) | Where the manual describes the update | A section at the end of the page | Before "Work from several machines" | Read last |
| [📜 D16](#d16) | Wording on where the company pin and signature live | Company lock pins offered packs; project lock holds the pin | Drop the lock mention | A longer sentence |

## <a id="d1"></a>📜 D1: Where the company is resolved

**Chosen:** `HarnessConfigFile.load` returns the resolved configuration · **Where:** [`src/hscaffold/core/config/file.py:365`](../../../src/hscaffold/core/config/file.py#L365) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Resolve inside `load` | Criterion 3 asks every reading command to refuse a locked key, and no caller has to change | A caller that writes a loaded configuration back copies the company's keys into the project |
| Each command calls a resolve step | `load` stays the project's own file | A command that forgot would ignore the lock |

**Trade-off:** the class docstring warns of the write-back, in [`src/hscaffold/core/config/file.py:50-51`](../../../src/hscaffold/core/config/file.py#L50-L51), and `update` changes one key with `write_keys`. The plan says the other callers were not audited; round 1 of [REVIEW.md](REVIEW.md) found the only whole-file writer writes the wizard's own configuration.

**Revisit when:** a new caller saves a loaded configuration as a whole.

## <a id="d2"></a>📜 D2: When the signature is checked

**Chosen:** the pin must be recorded as signed and match `extends`; the tag is verified when fetched · **Where:** [`src/hscaffold/core/config/company/company.py:122-130`](../../../src/hscaffold/core/config/company/company.py#L122-L130) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Trust the lock on read | A read needs no Git and no network; same as every pack (REQ-T01-07); the folder hash is still checked | A hand-edited lock and folder pass a read |
| Verify the tag's signature on every read | Catches an edited lock | Every command would have to fetch or keep the repository |

**Trade-off:** the check of authorship happens once, at preview and install, in [`src/hscaffold/extension/registry/source/source.py:358`](../../../src/hscaffold/extension/registry/source/source.py#L358).

**Revisit when:** the lock can be changed by someone who is not trusted to review it.

## <a id="d3"></a>📜 D3: How a weakened control is refused

**Chosen:** a company may hold only the shared keys of REQ-T01-13 criterion 2 · **Where:** [`src/hscaffold/model/core/config/company/company.py:119-121`](../../../src/hscaffold/model/core/config/company/company.py#L119-L121) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Allow-list | The person's controls are no key of it, so plan approval cannot be turned off; unknown keys are refused | A new shared key needs a code change |
| Refuse listed weakening values | Keeps any other key | A control added later would be open until listed |

**Trade-off:** a company pack that adds a gate still goes through the existing control checks of packs, not through this list.

**Revisit when:** a shared key can itself weaken a control.

## <a id="d4"></a>📜 D4: Where the shared-key list lives

**Chosen:** `SHARED_KEYS` class constant · **Where:** [`src/hscaffold/model/core/config/company/company.py:48`](../../../src/hscaffold/model/core/config/company/company.py#L48) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Class constant | The list is in the model that enforces it | [`AGENT.md`](../../../AGENT.md) puts data in catalogues |
| A list in [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Follows the data rule | The file was held by other tickets when the model was written |

**Trade-off:** data in Python, for a reason of scheduling that the model's docstring records.

**Revisit when:** now that the holding tickets have merged, if the person wants the list moved.

## <a id="d5"></a>📜 D5: How `locked` names keys

**Chosen:** dotted key paths such as `rules.packs`; a project value at or below one is refused, and so is a non-mapping above one · **Where:** [`src/hscaffold/core/config/file.py:336-343`](../../../src/hscaffold/core/config/file.py#L336-L343) · **Source:** plan, approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ Dotted paths | Locks one setting and leaves its siblings to the project | A syntax the specifications do not give |
| Top-level keys only | Simpler to check | Locking one setting would lock its whole section |

**Trade-off:** more code in the refusal, for a narrower lock.

**Revisit when:** the specifications give a syntax.

## <a id="d6"></a>📜 D6: How `core` hashes a pack folder

**Chosen:** a `FolderDigest` in `core`, used by the pack store too · **Where:** [`src/hscaffold/core/file/digest/digest.py:13`](../../../src/hscaffold/core/file/digest/digest.py#L13) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Move the hash down to `core` | One algorithm for the store and the company level, as D54 allows | The store rewraps its errors by reading the name from the message, in [`src/hscaffold/extension/registry/source/store/store.py:94-122`](../../../src/hscaffold/extension/registry/source/store/store.py#L94-L122) |
| Hash again inside the company reader | No change to the pack store | Two hashes that could drift apart |

**Trade-off:** the lock file name and store folders are repeated as class constants in [`src/hscaffold/core/config/company/company.py:46-47`](../../../src/hscaffold/core/config/company/company.py#L46-L47), and the store's messages depend on the wording of the digest's.

**Revisit when:** the digest errors carry the file name as a field.

## <a id="d7"></a>📜 D7: How company overrides are merged

**Chosen:** `CompanyOverrideFolder` extends `OverrideFolder` · **Where:** [`src/hscaffold/engine/managed/override/company/company.py:20`](../../../src/hscaffold/engine/managed/override/company/company.py#L20) · **Source:** plan and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Subclass | A project with no company keeps the base class unchanged | Holds a second folder reader, and `merge_all` is rewritten |
| Company support inside `OverrideFolder` | One merge loop | Every project's overrides would go through the company branch |

**Trade-off:** a second merge loop to keep in step with the base.

**Revisit when:** the personal level of T9.49 adds a third layer.

## <a id="d8"></a>📜 D8: How the manifest records both levels

**Chosen:** `override` keeps meaning the project's file; `layers` records both, left out when empty · **Where:** [`src/hscaffold/model/engine/managed/file/file.py:53-57`](../../../src/hscaffold/model/engine/managed/file/file.py#L53-L57) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ New `layers` field | Existing readers of `override` are unchanged; a manifest without it keeps its bytes (D47) | The project's path appears in two fields |
| Point `override` at whichever file applied | One field | A company file would be read as the project's |

**Trade-off:** some duplication in the manifest.

**Revisit when:** a manifest version change allows one structure.

## <a id="d9"></a>📜 D9: What the update preview shows

**Chosen:** changed resolved keys and changed company override files · **Where:** [`src/hscaffold/module/lifecycle/company/update/update.py:328`](../../../src/hscaffold/module/lifecycle/company/update/update.py#L328) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Keys and override files | No generation is needed to preview | Criterion 6 says "rendered file"; a key that changes a rendered file is shown as a key only |
| Render both versions and compare | Shows each file that would change | A full generation twice for a preview |

**Trade-off:** the preview reads less than the criterion's words. The follow-up in [EXPLAIN.md](EXPLAIN.md) asks the manual to say so.

**Revisit when:** the person wants the files of criterion 6 read literally.

## <a id="d10"></a>📜 D10: How an update reaches the project

**Chosen:** after a confirmation that defaults to no, write the configuration key, the lock and the store; commit and push nothing · **Where:** [`src/hscaffold/module/lifecycle/company/update/update.py:303-321`](../../../src/hscaffold/module/lifecycle/company/update/update.py#L303-L321) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Write the working tree | Nothing without the person's confirmation; the person reviews the change | The pull request of BR-F9-05 is left to the person, and the command only says so |
| Commit and open the pull request | The pull request cannot be forgotten | Takes a Git action the person did not ask for |

**Trade-off:** the most conservative option where the specifications are silent.

**Revisit when:** the specifications ask the command to open the pull request.

## <a id="d11"></a>📜 D11: Company packs against project pins

**Chosen:** install only the packs the project does not pin, and refuse one whose content differs from the company lock · **Where:** [`src/hscaffold/module/lifecycle/company/pin/pin.py:89-122`](../../../src/hscaffold/module/lifecycle/company/pin/pin.py#L89-L122) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Add the missing ones | A project's own choice stays | A project can stay on an older pack than the company pins |
| Replace the project's pin | Projects converge on the company's versions | The project's value would lose, against criterion 3 for unlocked keys |

**Trade-off:** convergence is not enforced for packs.

**Revisit when:** a company needs to force a pack version.

## <a id="d12"></a>📜 D12: Where setup asks and installs

**Chosen:** an unnumbered question after the steps; installed when its preview is confirmed, removed if setup is not confirmed · **Where:** [`src/hscaffold/module/setup/wizard/wizard.py:190`](../../../src/hscaffold/module/setup/wizard/wizard.py#L190) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Install on preview, undo on cancel | The "Step N of 5" headers are unchanged; `extends` is a checked version in the answers | An undo to maintain; round 1 noted that `adopt` leaves the pin when cancelled after the preview, and that empty store folders may remain |
| Install after the summary is confirmed | Nothing to undo (BR-F1-01) | Open point: no reason for rejecting it is recorded |

**Trade-off:** files exist before the summary is confirmed.

**Revisit when:** the adoption follow-up of [REVIEW.md](REVIEW.md) is taken up.

## <a id="d13"></a>📜 D13: How doctor finds a newer version

**Chosen:** call the update's preview of the newest version and discard it · **Where:** [`src/hscaffold/module/lifecycle/doctor/company/company.py:82-90`](../../../src/hscaffold/module/lifecycle/doctor/company/company.py#L82-L90) · **Source:** read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse the preview | The same version rule as `update`; an unreadable source is only a warning | Each run fetches and checks out the company repository |
| Cache the tags or skip when offline | Cheaper and works offline | New state or a network test to build |

**Trade-off:** cost on every `doctor` run, recorded as a follow-up in [REVIEW.md](REVIEW.md).

**Revisit when:** `doctor` must stay fast without a network.

## <a id="d14"></a>📜 D14: Where the README describes the company repository layout

**Chosen:** one paragraph after the `FolderDigest` paragraph · **Where:** [`src/hscaffold/core/config/README.md:293`](../../../src/hscaffold/core/config/README.md#L293) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ One paragraph in "Company level" | The section stays short, and the layout sits next to the code that reads it | Harder to link to than a heading |
| A new "Company repository layout" sub-section | Easy to find | A longer section |
| Name the layout only in the registry README | Next to the pack kinds | Away from the reader of the company level |

**Trade-off:** no heading of its own.

**Revisit when:** the layout grows.

## <a id="d15"></a>📜 D15: Where the manual describes the update

**Chosen:** a section at the end of the page, with the company group named in the chapter's command list · **Where:** [`docs/manual/f09-team-collaboration.md:220`](../../../docs/manual/f09-team-collaboration.md#L220) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Append, and name the group in the introduction | Existing sections are unchanged, and the coverage test sees the command | Read last |
| Insert before "Work from several machines" | Nearer the other shared settings | Moves existing text |
| Name the command only in the new section | A shorter change | The introduction's list would be incomplete |

**Trade-off:** order over proximity.

**Revisit when:** the chapter is reorganised.

## <a id="d16"></a>📜 D16: Wording on where the company pin and signature live

**Chosen:** the company lock is optional and pins the packs offered; the company pin and signature are in the project's lock · **Where:** [`src/hscaffold/core/config/README.md:293-296`](../../../src/hscaffold/core/config/README.md#L293-L296) · **Source:** K18, after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Name both locks | Matches `CompanyPins`, `PackSource` and `CompanyLevelFile.pin` | A longer sentence |
| Drop the lock mention | Shorter | The reader would not know the company lock exists |
| Keep "the lock signs the company pin" | No change | False, as the review found |

**Trade-off:** length for accuracy.

**Revisit when:** where the pin is signed changes.

## 🧐 Assumptions behind the choices

Round 2 of the review accepted no new assumption. The round 1 note in [REVIEW.md](REVIEW.md) records these as accepted:

- The company layout, the `locked` syntax and reading criterion 5 as "not a key": supports [D3](#d3) and [D5](#d5).
- The signature checked as the lock records it: supports [D2](#d2).
- Undo on "No" or an error before confirmation, and keeping the pin once the summary is confirmed: supports [D12](#d12).
