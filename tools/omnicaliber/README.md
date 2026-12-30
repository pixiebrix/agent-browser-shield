# OmniCaliber checks

[OmniCaliber](https://www.omnicaliber.com/) checks that files which must agree
still do. [ADR-0020](../../decisions/0020-cross-file-checks-with-omnicaliber.md)
records why, and what stays in the other linters. [DOGFOOD.md](./DOGFOOD.md)
holds our feedback on the tool.

## Run it

pre-commit installs the CLI, and CI's pre-commit job runs the same hooks.

```sh
pre-commit run omnicaliber --all-files             # check the repository
pre-commit run omnicaliber-rule-tests --all-files  # test the abs/* rules
```

## Checks

| Rule                                        | What must agree                                                                                                                                                                                                                        |
| ------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `omnicaliber/version-pins`                  | The pre-commit installer, Python worker dependency and resolved script lock agree                                                                                                                                                      |
| `omnicaliber/name-sets`                     | Node, Python and Bun versions in the workflows, dotfiles and `packageManager` fields. Environment variables that the scripts read and `env.sample`. Reserved keys of the build's defaults file, the install docs and the install skill |
| `abs/rule-catalog-parity`                   | `RULE_DEFAULTS`, the rule list in the config skill, and the docs Rules page: the same rules and the same defaults. Docs headings match the groups in `rule-groups.ts`                                                                  |
| `abs/site-rule-types-parity`                | `SITE_DATA_RULE_IDS` and *Rule types* in the site-rules skill                                                                                                                                                                          |
| `abs/known-rule-ids`                        | Rule IDs in inline code and JSON keys in docs, skills, and specs exist                                                                                                                                                                 |
| `abs/known-dom-markers`                     | `data-abs-*` attributes named in docs, skills, and specs are declared in `dom-markers.ts`                                                                                                                                              |
| `abs/adr-index-parity`                      | The index in `decisions/README.md` lists every record with its status                                                                                                                                                                  |
| `omnicaliber/references-exist`              | Links, heading anchors, docs-site routes, and `ADR-NNNN` mentions resolve. So do repository paths in inline code, except in `decisions/`, where accepted records describe the past                                                     |
| `omnicaliber/required-sections`             | Specs have the sections of `specs/_template.md`, and decision records have the main MADR sections. None is empty. Spec 0014 is exempt, because it has its own layout                                                                   |
| `omnicaliber/link-text-matches-destination` | A link labeled `ADR-NNNN` opens that record                                                                                                                                                                                            |

The checks read the working tree, including files that Git doesn't track yet. A
broken link in an untracked note fails locally, and a link to a file that you
forgot to `git add` fails only in CI.

A `name-sets` comparison starts only from a file that the run discovers.
`.nvmrc`, `.python-version`, `.tool-versions` and `env.sample` aren't
discovered, so compare each one with a file that is, such as a workflow. A pair
of undiscovered files passes without a check.

A rule that can't read one of its files stops the run with exit code 2. It never
passes by accident.

## Change a check

- `omnicaliber.json5` at the repository root selects rules and their files.
- `plugin.json` is the manifest for the `abs/*` rules. `rules.py` registers
  them, and each module beside it holds one subject.
- The rules read TypeScript constants through `member.declarations`, not with
  regular expressions. A fixture for a TypeScript file must therefore be valid
  TypeScript.
- `rules.cases.json` holds the rule tests. Add a passing case and a failing case
  for each behavior. The cases share one worker process (`reuse_workers`), so a
  rule must not keep state between requests. Keep case names unique for
  `--case`. Use `fixture` for shared files in `fixtures/`. Fixture paths are
  relative to the suite.
- `references.json` configures links and paths.

To accept a finding in one place, add a suppression comment with a reason.

## Upgrade

Change `rev` in `.pre-commit-config.yaml` and the `omnicaliber-worker` version
in `rules.py` together, then run `uv lock --script tools/omnicaliber/rules.py`.
Dependabot changes only `rev`. The worker runs with `--locked` so a check cannot
silently refresh a stale lock.

Then read the release notes, and update [DOGFOOD.md](./DOGFOOD.md) with what we
adopted, what we didn't and why, and any new problem.
