---
status: accepted
date: 2026-12-19
---

# Check cross-file consistency with OmniCaliber

## Context and Problem Statement

Several facts live in more than one file. `AGENTS.md` §"Skills" asks
contributors to update a skill whenever a rule or schema changes, and the specs
name the source files behind each requirement. Nothing checked these copies. On
2026-12-19 the config skill lacked 12 of 39 rules, the site-rules skill lacked
one of five rule types, and the docs and specs had broken links and paths
([report](../tools/omnicaliber/DOGFOOD.md)).

Biome, ESLint, Stylelint, and Ruff read one file or one language at a time, so
they can't see this drift. The Jest catalog test compares TypeScript modules
with each other, but not with Markdown.

## Considered Options

- Keep relying on the instructions in `AGENTS.md`.
- Extend the Jest catalog test to read Markdown.
- Add a check script for each copy.
- Run [OmniCaliber](https://www.omnicaliber.com/) as a pre-commit hook.

## Decision Outcome

Chosen option: **OmniCaliber**, first for files that must agree across languages
or formats, and for links and paths in Markdown. It can also check single files.
What decides the tool is what the check needs: OmniCaliber rules get source
text, parsed data, or prose, but no TypeScript syntax tree or type information.

This adds to [ADR-0012](./0012-biome-plus-eslint-split.md) and keeps its
principle that no two tools check the same thing:

| Check                                                 | Tool                                         |
| ----------------------------------------------------- | -------------------------------------------- |
| Formatting and general lint for TS, JS, JSON          | Biome, then ESLint for what Biome lacks      |
| A project rule that needs TypeScript syntax or types  | ESLint (`extension/eslint-rules/`)           |
| CSS                                                   | Stylelint                                    |
| Python                                                | Ruff, Bandit, Pyright                        |
| TypeScript modules that must agree                    | The type checker or Jest (`catalog.test.ts`) |
| Files in different languages that must agree          | OmniCaliber                                  |
| Links, anchors, and paths in Markdown                 | OmniCaliber                                  |
| A project rule about one Markdown, YAML, or JSON file | OmniCaliber, if no linter above has the rule |

### Consequences

- Good, because adding or renaming a defense rule fails until the skill and docs
  follow.
- Good, because a finding names the line in each file, and a rule that can't
  read a file fails instead of passing.
- Bad, because OmniCaliber is alpha software, and its CLI and worker versions
  must move together by hand.
- Bad, because it is one more tool to know. The table above says when to use it.
- Neutral, because the project rules are plain Python, so they can become
  scripts if we drop the tool.

### Confirmation

The `omnicaliber` hook checks the whole repository on every commit and in CI.
The `omnicaliber-rule-tests` hook tests the project rules.

## Pros and Cons of the Options

### Instructions only

- Bad, because the copies had already drifted under this approach.

### Jest

- Good, because it needs no new dependency and imports the TypeScript values
  directly.
- Bad, because link, anchor, and path checks would need a Markdown parser, and a
  test failure doesn't point at a line in the document.

### Scripts

- Good, because they need no alpha dependency.
- Bad, because each script needs its own file discovery, reporting, and
  exceptions.

## More Information

- [`tools/omnicaliber/README.md`](../tools/omnicaliber/README.md) lists the
  checks.
- [`AGENTS.md`](../AGENTS.md) §"Skills" and §"Linting"
