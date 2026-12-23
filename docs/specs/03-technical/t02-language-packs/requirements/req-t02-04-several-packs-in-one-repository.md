🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🧩 [T2 Language packs](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T02-04 Several packs in one repository

# 📌 REQ-T02-04 Several packs in one repository

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The engine should allow one repository to list several packs in `languages`, each pack owning its own folders, with the files of every pack listed in one manifest and a file claimed by two packs refused.

## 💭 Why

SimpleERP, which moves onto the tool ([D26](../../../06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md)), mixes Python and TypeScript in one repository. The owner chose single packs in [D3](../../../06-decisions/product/d3-language-packs.md), so this is proposed and asked in [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md). It is built behind the pack interface so that single-pack projects work whatever the answer.

## ☑️ Acceptance criteria

1. Given a `harness.yaml` with `languages: [python, typescript]`, when `hscaffold init` runs, then both skeletons are generated, each in its own folders (Proposed: `backend/` and `frontend/`), and each passes its own commands.
2. Given two packs that claim the same file, when the generation plans its files, then it stops before writing, names both packs and the file, and exits 2.
3. Given the generated files of both packs, when the manifest is read, then it lists every file once with the pack that owns it ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)).
4. Given a pull request that changes files of one pack only, when the done check runs, then only that pack's checks run (Proposed, [UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).
5. Given `hscaffold adopt` on a mixed repository, when it scans, then each pack that recognises a folder is listed with the folders it owns ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).
6. Given a project that lists one pack, when it runs, then nothing of this requirement changes its behaviour.

## 📊 Measure

Mixed projects (Python and TypeScript) that generate and pass the commands of both packs on each system: 100 %. Conflicts between packs that are detected before writing: all.

## 🚦 Priority

Should (Proposed, waiting for the owner's answer).

## 🔗 Capabilities served

[F1](../../../02-functional/f01-project-setup/README.md), [F2](../../../02-functional/f02-project-adoption/README.md), [F5](../../../02-functional/f05-tickets/README.md), [T7](../../../03-technical/t07-templates-and-managed-files/README.md), [P10](../../../00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md).

## 🧪 Tests

`tests/extension/pack/` generates a mixed project in a temporary folder and runs both packs' commands; a fixture pack that claims a file of another fails with both names. Run on the three systems ([P2](../../../00-vision/roadmap/phases/03-p2-language-packs-and-init.md), ticket T2.04).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (may one project combine several language packs).

---

⬅️ [REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright](req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T02-05 Variants of a pack for other tools](req-t02-05-variants-of-a-pack-for-other-tools.md)
