🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🧩 [T2 Language packs](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright

# 📌 REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## <a id="statement"></a>🗣️ Statement

The TypeScript pack must generate a TypeScript project and give the engine its toolchain, with pnpm, Vite, ESLint, Prettier, Vitest and Playwright as its default toolchain, npm in place of pnpm as its `npm` toolchain, and Jest in place of Vitest as its `jest` toolchain ([D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), Proposed).

## 💭 Why

[D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), which supersedes [D22](../../../06-decisions/product/d22-one-default-toolchain-per-pack.md), has each pack offer its toolchains in the wizard, its default first. Most teams that use Python also build a web front end, so the second pack proves that the interface is not Python's.

## ☑️ Acceptance criteria

1. Given a temporary folder, when `hscaffold init` generates the TypeScript skeleton, then the project holds a Vite application, the configuration of ESLint, Prettier and Vitest, and a Playwright test.
2. Given that project, when `pnpm install`, `pnpm run lint`, `pnpm run test` and `pnpm run build` run, then each passes, and the Playwright test passes, on Windows, macOS and Linux.
3. Given the pack, when the engine asks for its commands, then it gets install (`pnpm install`), format (`pnpm exec prettier --write`), lint (`pnpm run lint`), type check (`pnpm run typecheck`, Proposed) and test (`pnpm run test`), with the end-to-end command (`pnpm exec playwright test`) listed apart (Proposed).
4. Given `hscaffold adopt` on a TypeScript project, when the pack reads its configuration, then ESLint, Prettier and `tsconfig` settings become rules with their source file and line ([UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md)).
5. Given a file the hook formats, when `hook format` runs on a `.ts` or `.vue` file, then Prettier runs on that file only.
6. Given the pack's CI steps, when a Git host adapter renders its pipeline, then the steps run with a Node and pnpm version the pack states ([REQ-T03-06](../../../03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)).
7. Given the `npm` or the `jest` toolchain is chosen, when the skeleton is generated, then its install, lint, test and build commands pass with npm, or with Jest in place of Vitest, and the engine gets those commands for it ([REQ-T02-05](req-t02-05-variants-of-a-pack-for-other-tools.md)).
8. Given the pack, when the engine asks for its mergeable files, then it gets `package.json` as a list and the toolchain's lock file (`pnpm-lock.yaml`, or `package-lock.json`) as generated (Proposed, [D52](../../../06-decisions/product/d52-tickets-that-share-only-mergeable-files-run-at-once.md)).

## 📊 Measure

Generated TypeScript projects that pass their commands and their Playwright test on each system: 100 %.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[F1](../../../02-functional/f01-project-setup/README.md), [F2](../../../02-functional/f02-project-adoption/README.md), [F5](../../../02-functional/f05-tickets/README.md), [F7](../../../02-functional/f07-rules-and-enforcement/README.md), [F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) (the front end's mock-ups and screenshots).

## <a id="tests"></a>🧪 Tests

`tests/extension/pack/typescript/` generates the project in a temporary folder and runs its commands in CI on the three systems ([P2](../../../00-vision/roadmap/phases/03-p2-language-packs-and-init.md), ticket T2.03). Browsers for Playwright are installed by the CI job.

## ❓ Open questions

None.

---

⬅️ [REQ-T02-02 Python pack: uv, ruff, mypy, pytest](req-t02-02-python-pack-uv-ruff-mypy-pytest.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T02-04 Several packs in one repository](req-t02-04-several-packs-in-one-repository.md)
