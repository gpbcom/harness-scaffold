# 🎫 T2.04: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Two packs claiming a file, or two paths differing only by case, are refused before anything is written, with exit 2 (criterion 2 of [TICKET.md](TICKET.md), [Platforms](../../specs/05-non-functional/platforms.md#statement)).
- One manifest lists each file once with its pack (criterion 3).
- A single-pack project behaves as before (criterion 4).
- Q7 is open and the folders are only Proposed, so no language name may enter the engine ([TICKET.md](TICKET.md)).
- The generation itself stays as it is: [`pack_claim.py:167`](../../../src/hscaffold/managed/pack_claims/pack_claim.py#L167) hands it the checked batch.
- AGENT.md: one class per file, models in `models/`, never logging ([`pack_ownership.py:17`](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py#L17)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the several-packs rules live | A separate `PackClaim` check before `Generation` | Change `Generation` itself | One more class, and nothing calls it yet |
| [📜 D2](#d2) | Where the folders come from | An input of `PackOwnership`, default `.` | Fix `backend/` and `frontend/` in the engine | The caller must supply folders |
| [📜 D3](#d3) | Order of the refusals | Owners, clashes, then folders | Folders before clashes | A foreign file reads as a clash, not an outside-folders error |
| [📜 D4](#d4) | The pnpm file of the TypeScript pack (K12) | Written for `default` and `jest`, in this ticket | Leave T2.03's pack untouched | Changes single-pack TypeScript output, against criterion 4 |
| [📜 D5](#d5) | Keys of `pnpm-workspace.yaml` (K12) | `allowBuilds` and `onlyBuiltDependencies`, with `@parcel/watcher` | `allowBuilds` with `esbuild` only, or a jest-only template | Approves a build vitest never uses |
| [📜 D6](#d6) | Which toolchains get the file (K12) | `PNPM_TOOLCHAINS`, appended last | Key it on the test runner, or `COMMON_FILES` | One more constant |
| [📜 D7](#d7) | How the README presents the check (K11) | A prose subsection and its own flowchart, plus table, tree and errors rows | Extend the batch diagram, or only a status callout | A longer README to keep in step |

## <a id="d1"></a>📜 D1: Where the several-packs rules live

**Chosen:** `PackClaim` runs `check` then `Generation.generate` · **Where:** [`pack_claim.py:144`](../../../src/hscaffold/managed/pack_claims/pack_claim.py#L144) · **Source:** PLAN.md, read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ A separate check class | `Generation` is unchanged, so one pack behaves as before (criterion 4); the check runs before any write, so nothing is written on failure | An extra class and entity folder |
| Change `Generation` | One place | Puts pack rules into a class single-pack projects use, which risks criterion 4 |

**Trade-off:** nothing calls `PackClaim` yet, so the check is proven in tests only.

**Revisit when:** the ticket wiring `hscaffold init` lands; it must send every generation through `PackClaim.generate`.

## <a id="d2"></a>📜 D2: Where the folders come from

**Chosen:** `folders` is an input, default `["."]` · **Where:** [`pack_ownership.py:35`](../../../src/hscaffold/models/managed/pack_ownerships/pack_ownership.py#L35) · **Source:** TICKET.md assumptions, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Input with a neutral default | No language name in the engine; Q7 stays open | The caller chooses the folders |
| Fix `backend/` and `frontend/` | Matches the proposed requirement | They are only Proposed, and the engine would name languages |

**Trade-off:** the folder choice is deferred to T2.05, S07 and T2.13.

**Revisit when:** Q7 is answered.

## <a id="d3"></a>📜 D3: Order of the refusals

**Chosen:** owners, clashes, folders · **Where:** [`pack_claim.py:137-139`](../../../src/hscaffold/managed/pack_claims/pack_claim.py#L137-L139) · **Source:** read from the diff; the review asks to look at it first

| Option | For | Against |
| --- | --- | --- |
| ✅ Clashes before folders | Both packs and the file are named, as criterion 2 asks | A pack writing another pack's file is a clash (exit 2), not an outside-folders error (exit 1) |
| Folders before clashes | Reports the pack at fault | Not shown to be required by the criteria; the reason for the choice is an open point |

**Trade-off:** the clash message wording needs work (follow-up).

**Revisit when:** the command level tests exit codes.

## <a id="d4"></a>📜 D4: The pnpm file of the TypeScript pack (K12)

**Chosen:** write `pnpm-workspace.yaml` in this ticket, for `default` and `jest` · **Where:** [`skeleton.py:133`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L133) · **Source:** approved plan change K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Change the T2.03 pack here | The mixed project installs with recent pnpm (criterion 1); the person approved it | A single-pack TypeScript project gets a new file, which criterion 4 does not allow |
| Leave the pack alone | Criterion 4 holds strictly | Criterion 1 would need an install that fails (pnpm 12 gave `ERR_PNPM_IGNORED_BUILDS`) |

**Trade-off:** a deliberate, person-approved change to T2.03's pack, separate from the several-packs work. It is not part of `PackClaim`.

**Revisit when:** a later review wants it split into its own ticket.

## <a id="d5"></a>📜 D5: Keys of `pnpm-workspace.yaml` (K12)

**Chosen:** both keys, both builds · **Where:** [`pnpm-workspace.yaml.tpl:1`](../../../src/hscaffold/packs/typescript/templates/common/pnpm-workspace.yaml.tpl#L1) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Both keys, one template | pnpm 12 accepted both in a real install of `default` and `jest`; one template | Approves `@parcel/watcher`, unused by vitest; pnpm 10 not run |
| `allowBuilds` with `esbuild` only | Smaller | pnpm 12 failed the jest install for `@parcel/watcher` |
| A jest-only template | Approves only what is used | Two templates |

**Trade-off:** a build approved without need for vitest, for one template.

**Revisit when:** pnpm 10 and 11 are checked (follow-up).

## <a id="d6"></a>📜 D6: Which toolchains get the file (K12)

**Chosen:** `PNPM_TOOLCHAINS = (default, jest)`, `PNPM_FILES` appended after the runner files · **Where:** [`skeleton.py:48-49`](../../../src/hscaffold/packs/typescript/skeletons/skeleton.py#L48-L49) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Key on the toolchain | npm shares vitest with `default`, so a runner key would give npm the file | One more constant |
| Key on the test runner | No new constant | npm would get a pnpm file |
| `COMMON_FILES` | Simple | Every toolchain, npm included |

**Trade-off:** appending last keeps the order of the existing files.

**Revisit when:** a toolchain is added.

## <a id="d7"></a>📜 D7: How the README presents the check (K11)

**Chosen:** a subsection in execution order and a separate flowchart; a table row, a tree entry and exit codes in Errors · **Where:** [`README.md:280`](../../../src/hscaffold/managed/README.md#L280) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Subsection and diagram | The order of the refusals is explicit | A longer section |
| Extend the batch diagram only | Shorter | The order is less clear |
| A status callout only | Least work | Entities are not findable |

**Trade-off:** more rows to keep in step with the code.

**Revisit when:** the check is wired and the README moves from planned to used.

## 🧐 Assumptions behind the choices

- Q7 open, folders only Proposed: supports [D2](#d2).
- pnpm 10 reads `onlyBuiltDependencies` and ignores `allowBuilds`; only pnpm 12.21 was run: supports [D5](#d5).
- The npm toolchain failure belongs to T2.03: supports [D6](#d6).
- Graphify is dormant here, so graphs of `managed/` are left: supports [D7](#d7).
