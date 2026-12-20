# Contributing to agent-browser-shield

Thanks for your interest in `agent-browser-shield`. This document covers how to
set up a local dev environment, what we expect from a pull request, and the
legal boilerplate (CLA + license) you'll be agreeing to.

## TL;DR

1. Fork, clone, and run the setup below.
2. Create a feature branch off `main`.
3. Make your change. Add or update tests. Run `bun run check && bun run test`.
4. Commit with `git commit -s` to agree to the [CLA](./.github/CLA.md), and open
   a PR.
5. A maintainer will review.

## Project status

`agent-browser-shield` is a prototype. Public APIs, rule contracts, and the
skill specifications may change between minor versions. Pin a commit if you need
stability.

## Setting up

### Prerequisites

- **Node** ≥ 24 and **Bun** ≥ 1.3 (the extension and demo site use Bun)
- **uv** (for Python benchmark scripts) — `brew install uv` or `pip install uv`.
  The repo pins Python 3.14 via `.python-version`; scripts work on 3.11+.
- **Chrome / Chromium 148+** to load the unpacked extension
- **Pre-commit** — `pip install pre-commit && pre-commit install`

### Extension

```sh
cd extension
bun install
bun run build       # writes extension/dist/
bun run watch       # rebuilds on change
bun run test        # Jest unit tests
bun run check       # Biome (lint + format) + ESLint (unicorn + custom rules)
bun run preflight   # everything CI gates on: codegen + lint + typecheck + knip + test
```

Run `bun run preflight` before opening a PR — it runs the same checks CI does in
the same order, so green locally means green in CI.

Load `extension/dist/` as unpacked at `chrome://extensions`.

### Demo site

Live deployment: <https://shield-dark-pattern-demo.vercel.app/>. To run it
locally:

```sh
cd demo-site
bun install
bun run dev         # http://localhost:5173
```

### Benchmark harness

```sh
cp env.sample .env  # fill in BROWSERBASE_API_KEY etc.
uv run scripts/benchmark_run.py --help
```

See [`benchmark/README.md`](./benchmark/README.md) for the full workflow.

## What we look for in a PR

- **One topic per PR.** Smaller PRs land faster.
- **Tests.** New rules need unit tests under `extension/src/rules/__tests__/`.
  Bug fixes need a regression test where practical.
- **No unrelated cleanup.** Drive-by refactors in unrelated files are hard to
  review — split them into their own PR.
- **Skill docs in sync.** If you add, remove, or rename a rule, update
  `skills/agent-browser-shield-config/SKILL.md`. If you change DOM markers or
  the required agent behavior, update `skills/agent-browser-shield/SKILL.md`.
  The trace bundle layout has a separate skill at
  `skills/agent-browser-shield-diagnose/SKILL.md`.
- **Commit messages.** Imperative mood, brief subject, body explains motivation
  when it's not obvious.
- **Don't bypass hooks.** Pre-commit hooks run gitleaks, Biome, ESLint, Ruff,
  markdownlint, and [OmniCaliber](./tools/omnicaliber/README.md), which checks
  that docs, skills, and code agree. Fix the issue rather than passing
  `--no-verify`.

## Adding a new rule

A "rule" is a small TypeScript module under `extension/src/rules/` that inspects
the page and mutates the DOM in a targeted way. `extension/src/rules/index.ts`
is the single source of truth — adding the rule's import there derives
`RULE_IDS`, the `RuleId` union, the default rule-state map in
`extension/src/lib/storage.ts`, and the UI surfaces automatically. No separate
registration step.

Walkthrough:

1. Copy a small existing rule (`scarcity-redact.ts` is a good starter).
2. Implement the `Rule` interface from `extension/src/rules/types.ts` — `id`,
   `label`, `description`, `defaultEnabled`, `apply()`. The custom ESLint rule
   `agent-browser-shield/rule-id-matches-filename` enforces that `id` matches
   the filename.
3. Add tests in `extension/src/rules/__tests__/<your-rule>.test.ts` using jsdom
   fixtures.
4. Append the rule's import to `RULES_TUPLE` in `extension/src/rules/index.ts`.
   That's the only registration needed.
5. Update `skills/agent-browser-shield-config/SKILL.md` so the rule appears in
   the list there.

### Rule ID naming

Rule IDs follow `<target>-<verb>`. Pick the verb that names what the rule
actually does to the DOM, not the threat it addresses.
[ADR-0002](./decisions/0002-rule-id-naming-taxonomy.md) defines the verbs, and
`extension/src/rules/rule-metadata.ts` lists the existing IDs.

Picking between `hide` and `redact`: if the user can still meaningfully act on
the element when it's gone (e.g. a floating overlay they would never read),
prefer `hide` with an in-place `display: none`. If the element occupies in-flow
content the user/agent might want back on demand, prefer `redact` with a
click-to-reveal placeholder.

The `-helper` suffix is reserved for agent-affordance rules that aren't
defensive — they sit outside the verb taxonomy because they add capability
rather than remove a problem.

URL gating uses
[`urlpattern-polyfill`](https://github.com/kenchris/urlpattern-polyfill). Use
`URLPattern` for path/host matching; regex over URLs has historically led to
bugs like `/order` matching `/orders`.

## Reporting bugs / requesting features

Use the GitHub issue templates. For security vulnerabilities, use the private
[Report a vulnerability](https://github.com/pixiebrix/agent-browser-shield/security/advisories/new)
form or email <security@pixiebrix.com>. Don't open a public issue for security
problems — see [SECURITY.md](./SECURITY.md).

## Legal: license and CLA

`agent-browser-shield` is licensed under the [PolyForm Shield 1.0.0](./LICENSE)
license. Read [`LICENSING.md`](./LICENSING.md) for what that allows and how to
obtain a commercial license if you intend to build a competing product.

To contribute, you must agree to the
[PixieBrix Contributor License Agreement](./.github/CLA.md) (CLA). The CLA
grants PixieBrix the right to relicense your contribution under commercial
terms; you retain copyright in your work.

Sign the CLA by adding a `Signed-off-by` line to each commit. Git adds it for
you, with the name and email address from your Git configuration:

```sh
git commit -s
```

In this repository, the line means that you agree to the CLA, not only to the
Developer Certificate of Origin that other projects use it for.

If you forgot it, sign off the commits on your branch and force-push:

```sh
git fetch https://github.com/pixiebrix/agent-browser-shield main
git rebase --signoff FETCH_HEAD
git push --force-with-lease
```

Sign off only your own commits. If a commit has a co-author, they must agree
too, with their own `Signed-off-by` line.

PixieBrix employees who push branches to this repository don't need to sign off.
Before you push someone else's commits here, make sure that their author signed
them off, because CI checks only pull requests from forks.

If your employer owns the IP you create on the clock, please get them to
authorize your contribution (or sign a corporate CLA) before submitting.

## Code of conduct

Be kind. Assume good faith. This project follows the Contributor Covenant: see
[CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md).
