# OmniCaliber dogfood report

## 0.23.0

On 2026-12-31 we upgraded from 0.22.0 on Apple silicon running macOS. With only
the installer, worker and script lock changed, both versions exited 0 with no
findings on the uncached repository check, and all 36 plugin cases passed.
Before we changed the worker, `version-pins` caught the hook-only bump again.

### What we adopted in 0.23.0

**Comparing two dotfiles directly.** This was the first bug in our last report,
and it's fixed. `.nvmrc` and `.python-version` are now compared with
`.tool-versions` instead of with seven workflows. Putting `22` in `.nvmrc` gives
2 errors, where the old comparison gave 6. On 0.22.0 the new configuration exits
0 with the same mistake.

We also added `--error-on missing-comparison-file` to the hook, because of the
first item below. We made eight breaking edits in a scratch copy: wrong versions
in each kind of file, deleted dotfiles, an empty `.nvmrc` and a missing `nodejs`
line. With the option, the check failed for all of them.

### Problems in 0.23.0

1. **Deleting one dotfile still passes without a message.** Compare `.nvmrc`
   with `.tool-versions`, with `require_match: true` on both sides, and delete
   `.nvmrc`. `check .` exits 0 and prints nothing. The command-line reference
   does say that a scan checks the pair "when it finds both files", and
   `--error-on missing-comparison-file` gives exit 2 and names the file. But an
   empty `.nvmrc` stops the run and a deleted one doesn't, which is hard to
   guess. We expected `require_match` to cover both, or at least a warning.
2. **The docs at the v0.23.0 tag still describe 0.22.0.** The pre-commit and
   Python guides pin 0.22.0. The sections on `workflow-pins` and `comment_spans`
   say "Unreleased", next to a `TODO(release:0.23.0)` comment. The rules
   reference for `name-sets` still says to name a file explicitly "when
   discovery skips it", which this release made unnecessary for a pair. This is
   the fifth report with this problem. A release check that fails on those TODO
   comments would catch most of it.

### Requests for 0.23.0

- **`comment_spans` in file sets.** Our comments name rule IDs in backticks, and
  a rename can leave them stale. `abs/known-rule-ids` already compares Markdown
  with the catalog, so we added a set of source files that requires `source` and
  `comment_spans`. The run exits 2 with "requires must list any of prose,
  source, front_matter, data, references, and declarations". Only a document
  rule can ask for comments, and it can't read the catalog. The guide doesn't
  mention the limit. A trial document rule worked well: it read every
  TypeScript, JavaScript and Python file that we gave it and found 64 IDs. One
  isn't a rule, because it names a factory, and none is stale.
- **Major and minor versions in `workflow-pins`.** Our workflows use `24`,
  `'3.14'` and `1.3.x`. The rule needs X.Y.Z, so it exits 2 with 13 messages.
  With exact Bun versions in a scratch copy it worked, and a wrong one gave a
  single error that said which version to use. Let a pin compare only the parts
  that the workflow gives. We'd then replace three comparisons and their regular
  expressions, and a quoted version couldn't slip past a pattern.

### What we liked and disliked in 0.23.0

The dotfile fix arrived a day after we reported it, and it made our
configuration shorter. The coverage report now lists all eleven comparisons with
the number of names on each side, and marks a pair that didn't run as
`unstarted`. That's the first place we'd look if we doubted a check.

We still don't like that a configured comparison can be skipped with exit 0. We
have to know about the option, and pass it in every command. It should be the
default for exact paths.

### What we skipped in 0.23.0

- **`workflow-pins` and `comment_spans`.** See the requests above. We didn't pin
  CI to exact versions just to use the rule.
- **Cache publishing, `--cache-access`, failure reasons and request estimates.**
  We have no remote cache and no rule that calls a model.
- **The glossary rule.** We didn't try it again. OpenRouter still returns HTTP
  401 for our key, so we spent nothing.

### Earlier feedback, retested on 0.23.0

| Item                                            | Status in 0.23.0                                        |
| ----------------------------------------------- | ------------------------------------------------------- |
| A pair of undiscovered files never runs         | Fixed if both files exist, see problem 1                |
| `--rule-coverage` hides that pair               | Fixed                                                   |
| An array under `stop` in `plugin test-suite`    | Fixed: the message says only project tests accept it    |
| Current pins in the guides                      | Open, see problem 2                                     |
| Optional patterns in test cases                 | Done: use `optional_files`. 0.22.0 had it, we missed it |
| One finding for one wrong name                  | Open: a wrong Node version in `.tool-versions` gives 8  |
| Several peers for one side                      | Open: three comparisons still repeat the Bun block      |
| `--case` accepts the full name from `--list`    | Open                                                    |
| Text summary for `pack try`                     | Open: still 5,934 bytes of JSON                         |
| Name the worker version when its API is too old | Open: "Worker version unknown"                          |
| uv supplied by the hook                         | Open: the guide says to have it on `PATH`               |
| Suppression for a paragraph                     | Open: not in the docs                                   |
| Section order in `required-sections`            | Open: swapping two sections exits 0                     |
| An override that inherits required options      | Open: omitting `level` still exits 2                    |
| Items of a named TypeScript array               | Open: "expected an object literal"                      |
| Stop after a rejected key                       | Not retested                                            |
| Warn about a line that a pattern almost reads   | Not retested                                            |

## 0.22.0

On 2026-12-30 we upgraded from 0.21.0 on Apple silicon running macOS. With only
the installer, worker and script lock changed, both versions exited 0 with no
findings on the uncached repository check, and all 36 plugin cases passed. Speed
didn't change (about 1.1 s for each, including `uvx` startup).

### What we adopted

**`omnicaliber/name-sets`, with eleven comparisons.** It has been available
since 0.18.0 and we had overlooked these pairs. The 0.22.0 example that compares
`.env.example` with code sent us looking. It found three problems on `main`,
with every other check passing:

- `.tool-versions` and `extension/package.json` pinned Bun 1.1.38, and CI used
  1.3. With `--frozen-lockfile`, 1.1.38 exits 0 but doesn't follow our
  `bun.lock`: 117 of 482 packages that we compared had another version. With
  1.3.14, none did.
- Two scripts read `OPENROUTER_API_KEY`, and `env.sample` didn't mention it.
- Two lists of the keys in the build's defaults file each lacked one:
  `debugTrace` in the install skill, and `placeholderAdaptivePalette` in the
  root README.

We then made 16 breaking edits in scratch copies, and all of them failed the
check. A wrong name gave exit 1 in 13 cases. Deleting a file, renaming a file
and renaming a helper function stopped the run with exit 2. We needed no Python
for any of this.

### Bugs in 0.22.0

1. **A comparison between two undiscovered files never runs on a directory.**
   Put `24` in `.nvmrc` and `nodejs 25` in `.tool-versions`. Compare them with
   `name-sets`, and set `require_match: true` on both sides. `check .` exits 0
   and prints nothing. `check . .nvmrc` exits 1 with the mismatch.
   `--error-on missing-comparison-file` doesn't help, because both files exist.
   The rules reference says that an exact path "does not expand discovery", but
   `require_match` reads like a promise that the comparison ran. We expected
   exit 2, or at least a warning. Our workaround pairs each dotfile with a
   workflow, which discovery does find, and a comment in `omnicaliber.json5`
   explains why. 0.21.0 also skips such a pair.
2. **`--rule-coverage` hides that comparison.** If another comparison ran, the
   text report lists only that one. The skipped one shows up as a higher count
   for "Paths outside all comparison patterns". Please list each configured
   comparison, including those that didn't start. If none ran, the report does
   say "No comparison ran".
3. **`plugin test-suite` rejects an array under `stop`.** It exits 2 with
   "invalid type: map, expected a string". The release note says "Project tests"
   and the reference documents the array for `omnicaliber test`, so this may be
   intended. The message doesn't say so. We wanted one case in which the skill
   and the docs page both fail to parse.
4. **The docs at the v0.22.0 tag still describe 0.21.0.** The pre-commit and
   Python guides pin 0.21.0. Several 0.22.0 features, such as `case_sensitive`
   and test plans, are marked "Unreleased". This is the fourth report with this
   problem.

### Requests

- **Several peers for one side.** We compare the Bun version in CI with three
  files, so the same `left` block appears three times. Our eleven comparisons
  take 178 lines. Let `right` take a list, or let us name a selector and reuse
  it.
- **One finding for one wrong name.** Changing Bun in `.tool-versions` gave 8
  errors: one for the wrong version, and one for each of the 7 places in the
  workflows that have the right one. One finding with related locations would be
  easier to read.
- **Stop after a rejected key.** Our glossary trial sent all 24 requests after
  the first one returned HTTP 401.
- **Warn about a line that a pattern almost reads.** Our first version pattern
  didn't allow quotes. One workflow with `bun-version: "1.1.38"` passed, because
  the other workflows still satisfied `require_match`. A review caught it. We
  now capture any value. An option for the expected number of matches, or for a
  match in every file, would help.
- **An array selector for TypeScript.** It would let us select the items of
  `RESERVED_KEYS`. We match the optional fields of an interface with a regular
  expression, and exempt one name that isn't a key.

### What we liked and disliked

`require_match` is the best part of `name-sets`. When we renamed the helper that
reads environment variables, the check stopped instead of comparing an empty
list. The new coverage layout is also much easier to read, with both sides of
each comparison and their counts. We'd miss `version-pins` most: it caught the
hook-only bump again during this upgrade.

The first bug bothers us most. We found it only because we tested a dotfile pair
before writing the real configuration. A check that looks configured and never
runs is worse than no check.

### What we skipped

- **Ignoring case, and `max_files`.** Our names must match exactly. The largest
  group is 21 scripts, below the default of 32.
- **Baseline notices.** We have no baseline.
- **`pack try --summary`.** It cuts the output for our records from 58,892 to
  5,934 bytes, but it's still JSON on one line, and we asked for text. With
  `--full-excerpts` it prints 66,718 bytes, more than the full report.
- **`plugin preview-view --summary`.** We have no semantic views.
- **The cache flags.** We have no remote cache. `--require-remote` without one
  exits 2 and prints only `remote_required`. Say which setting is missing.
- **`omnicaliber/member-names`.** It reviews Rust, and we have none.
- **Fixtures for local links.** Our tests use `plugin test-suite`.
- **The glossary rule.** We tried again with eight invented sentences about our
  rule verbs. `--plan` was useful: it priced three rounds at $0.000446544
  without a request. The real run returned HTTP 401 for every request, so we
  still have no scores. The ledger estimates the same amount and reports 24
  unknown charges. No paid checks run in hooks or CI.

### Earlier feedback, retested

| Item                                               | Status in 0.22.0                            |
| -------------------------------------------------- | ------------------------------------------- |
| `--case` accepts the full name from `--list`       | Open                                        |
| Current pins in the guides                         | Open, see bug 4                             |
| Show `require_match` in the first registry example | Partly: the examples README now explains it |
| Text summary for `pack try`                        | Partly: shorter, still JSON                 |
| Name the worker version when its API is too old    | Open: "Worker version unknown"              |
| uv supplied by the hook                            | Open                                        |
| Suppression for a paragraph                        | Open: not in the docs                       |
| Section order in `required-sections`               | Open: the reference says "any order"        |
| Optional patterns in test cases                    | Open: `"optional/*.ts" matches no file`     |
| An override that inherits required options         | Open: omitting `level` still exits 2        |
| Items of a named TypeScript array                  | Open: `keys` reads objects, not arrays      |

## 0.17.0 through 0.21.0

On 2026-12-29 we upgraded from 0.16.0 to 0.21.0 on Apple silicon running macOS.
We changed only the installer, worker and script lock first. Both versions
exited 0 with no findings on the uncached repository check and passed all 36
plugin cases.

### What we kept

I'd miss `omnicaliber/version-pins` most. Dependabot updates the hook alone.
Changing just the hook to v0.22.0 in a scratch copy made the check exit 1 and
point to all three pins. Restoring the hook and copying back the 0.16.0 lock
gave exit 1 on the lock alone. The whole run exited 2 and explained both the
mismatch and the worker failure. We added `--locked` to the worker command so uv
leaves the evidence intact. We compared the lock byte for byte. Removing it also
stopped the check.

Two tests now require the finding to quote the missing rule's name. With
`part.key_evidence` they show `"ads-hide"` where we used to get `true`.
`part.children` let us delete the code that grouped parts by parent.
`plugin preview-declarations` showed the key IDs and confirmed that object and
array spreads now both have kind `spread`.

Four shared fixtures replace 55 escaped strings. Changing a key in the shared
defaults made the focused "every copy agrees" test fail and quote the changed
key. Restoring it gave us 36 passing cases again.

### Friction and requests

- **Case selection.** Run `plugin test-suite --case "missing from the skill"` on
  one suite with two rules that use that case name. The error lists both rules,
  then suggests "Pass one suite or rename duplicate cases." We already passed
  one suite. Passing the full line from `--list` gives "no case named" and sends
  us back to `--list`. We renamed the cases. Let us select a rule alongside
  `--case`, or accept the full name printed by `--list`.
- **Release docs still lag.** The pre-commit and Python guides at the v0.21.0
  tag both use 0.20.0. We got the current pins from the release notes.
- **Empty comparisons.** With two patterns that match nothing, `name-sets`
  exited 0 silently. That's documented and useful for optional lists. Setting
  `require_match` on both sides gave exit 2 and named both empty selections.
  Please show that setting in the first registry example.
- **Earlier requests.** The version check catches drift, though we still edit
  both pins. With worker 0.13.0 the new hint names the missing API and CLI
  version and suggests refreshing the lock. It says "Worker version unknown",
  but the pin finding supplies it. A missing executable now gets one summary
  followed by a line per set. We still supply uv in the hook. `pack try adr@1`
  now exits 2 on the wrong directory. With
  `--records decisions --section "Decision Outcome"` it still prints 58,892
  bytes of JSON. I'd like a text summary.
- **Still open in the docs.** Paragraph suppressions and section order. We still
  use paired directives and accept sections in any order. Two other requests
  remain open. Adding an unmatched `optional/*.ts` pattern to a populated test
  set failed the case (exit 1). Omitting `level` from the ADR override failed
  validation (exit 2) even though the base rule sets it.

### What we left out

With `check --rule-coverage`, `name-sets` counted 39 keys in the TypeScript
catalog and 39 IDs in the skill when we named only the catalog. That answers our
earlier request for set equality. Our rule also checks duplicate entries,
defaults and group headings. The simpler site rule needs a selector for items in
a named TypeScript array, including a way to stop on a spread. `items_at` takes
a JSON Pointer in JSON or YAML. A regex would lose that safeguard. We kept the
Python checks. They also handle marker families and ADR statuses.

We planned a glossary check on four invented sentences about hide and redact.
The plan grouped all four in one request. OpenRouter returned HTTP 401, so we
got no scores and stopped. The accounting report estimated $0.000055692 for the
attempt. We couldn't verify a charge. No paid checks run in hooks or CI.

The ADR pack overlaps our section and link rules. We have no replacement field,
shared constants across languages, route inventories to compare, or saved runs
to diff. Our workers read declarations directly, so there's no separate view to
preview or share. We kept the full local check. A changed-file run can miss
links to a deleted file. We have no remote cache, browser bindings, media review
or external fact checks in this workflow.

## Earlier reports

Feedback from using OmniCaliber in this repository. We set it up on 2026-12-19
with 0.12.0 and went to 0.16.0 in one step on 2026-12-22, so this report also
covers 0.13.0 to 0.15.0. Everything was observed on aarch64-apple-darwin with
the matching `omnicaliber-worker`, run through `uv run --script`, and about 550
tracked files.

## What 0.13.0 to 0.16.0 changed here

The upgrade was clean. With only the version pins changed, 0.16.0 gave the same
result as 0.12.0: no findings, and all 32 rule tests passed.

### Adopted

- **`member.declarations`** (0.14.0). The rules now read `RULE_DEFAULTS`,
  `RULE_GROUPS`, `SITE_DATA_RULE_IDS`, and the DOM markers from parsed
  TypeScript. This replaced seven regular expressions and the code that counted
  lines to notice an entry in an unknown shape. A spread or a renamed constant
  stops the run, and we added a test for each.
- **`omnicaliber/required-sections`** (0.13.0), with `require_body` (0.16.0).
  Each spec except 0014 needs the eight sections of the template, and each
  decision record needs four MADR sections. No section may be empty. Nothing
  checked this before. All 34 files passed, so it is protection only.
- **`reuse_workers`** (0.14.0). The rule tests take 2.9 s, from 5.3 s.
- **The cache's own `.gitignore`** (0.13.0). We removed our entry.
- **Quiet by default** (0.14.0). A passing run prints nothing.

### Not adopted

- **`omnicaliber/sync` for lists, sets, and nested entries:** It now reads both
  pairs that 0.12.0 couldn't. Both are TypeScript on each side, which ADR-0020
  leaves to the type checker and Jest. The thresholds in
  `encoded-payload-redact.property.test.ts` can import `RULE_OPTION_DEFAULTS`,
  and the test's `AUTOFILL_TOKENS` is a subset on purpose. We found no constant
  repeated across languages.
- **The `adr@1` pack:** It runs with our directory and section names, but it
  checks labels and sections that our configuration already covers, and
  `pack init` is for a project without a configuration.
- **`omnicaliber/valid-adr-replacement`:** It reads a replacement field. Our
  convention is the status `Superseded by ADR-NNNN`, and no record is superseded
  yet.
- **`omnicaliber test`, with `fixture` files, `--case`, and `out_of_scope`:** It
  tests one document against the policy. Our tests cover rules that compare
  files, which need `plugin test-suite`.
- **`--error-on unmatched-override` with file arguments:** It works now, but our
  hook checks the whole repository on purpose: a deleted file or a renamed
  heading breaks links in files that the commit doesn't touch.
- **`--worktree-cache`, `Document.cache()`:** A full run takes 0.35 s, and 0.32
  s without any cache.
- **`declaration.operand` and computed keys:** Our constants use neither.
- **`rule explain`, `reference preview`, `--rule-coverage`:** Commands for
  debugging, with nothing to configure. `--rule-coverage` confirmed that
  `required-sections` reads the 34 files we meant.
- **`run-diff`, `baseline-diff`, `report_subjects`:** We keep no baseline and no
  saved runs.
- **Fact checks, Pangram, remote capture, source workers:** They send text to a
  service or read from one. Our hook works on local files, without keys.
- **The GitHub setup action, the Astro plugin:** pre-commit installs the CLI,
  and we have no prose in Astro components.

`omnicaliber/no-em-dash` is now off by default. We keep our `enabled: false`, so
that the choice stays visible.

## What the first setup found

All of these were on `main` with every linter and test passing.

| Problem                                                            | Count | Result   |
| ------------------------------------------------------------------ | ----: | -------- |
| Rules missing from the config skill's rule list                    |    12 | Fixed    |
| Rule whose skill entry didn't say it is off by default             |     1 | Fixed    |
| Rule type missing from the site-rules skill ("only these four")    |     1 | Fixed    |
| Broken links or anchors on the docs site                           |     3 | Fixed    |
| Paths to files that moved or never existed, in specs and AGENTS.md |     6 | Fixed    |
| Links to a form URL or policy file that doesn't exist yet          |     6 | Baseline |

`references-exist` reported one path that is correct: a file that a script
downloads and Git ignores. We suppressed it with a reason. The documented
defaults, docs groupings, ADR index, rule IDs, and DOM markers had not drifted,
so those checks are protection only.

For each version, we also broke files in a scratch copy. On 0.16.0 we changed a
default, added a rule, spread an object into the catalog, renamed a marker, a
group, a site rule type, and an ADR heading, and emptied a spec section. Each
change gave a finding or stopped the run.

## Bugs

1. **A baseline run fails on image files that no rule reads.** **Fixed** by
   0.16.0.
2. **`--pre-commit` rejects `.` with a message about another option.** **Fixed**
   by 0.16.0: the message names the cause and gives the command to run.
3. **A worker older than the CLI API fails with a Python error.** **Still open**
   in 0.16.0. Workers 0.12.0 and 0.13.0 give
   `AttributeError: 'Member' object has no attribute 'declarations'`, and 0.11.0
   still gives the error for `declare_dependencies`. Neither message names the
   two versions. The Python guide now explains it. Expected: "worker 0.13.0
   doesn't match CLI 0.16.0".
4. **`--quiet` still prints "Some rules don't apply to 459 files".** **Fixed**
   by 0.16.0.
5. **The documentation for 0.16.0 describes 0.15.0.** On the site and at the
   `v0.16.0` tag, the pre-commit and Python guides pin 0.15.0. `require_body`,
   sets in `sync`, `--case`, and computed keys are marked "Unreleased. Build the
   CLI from `main`", although 0.16.0 has them. The first report had the same
   problem with 0.12.0.
6. **`pack try` prints the whole report as JSON.** `pack try adr@1` on this
   repository, with our directory and sections, printed 59 KB for a run without
   findings, and it has no option for the text format of `check`.

## Feature requests

01. **Keep the CLI and worker versions together.** Let the hook supply the
    matching worker, or let the manifest ask for "the CLI's version". Today the
    version is in two files, and an update bot knows about one. **Still open.**
    The release notes now list the matching pins, which helps. Our rules also
    ran on workers 0.14.0 and 0.15.0, so a documented range of supported workers
    would be enough.
02. **Compare more shapes in `omnicaliber/sync`.** **Done** in 0.13.0 (nested
    entries) and 0.16.0 (a list and a set). Our first report said that the two
    `AUTOFILL_TOKENS` have the same members. They don't: the test's list is a
    subset.
03. **A built-in "same set of names" rule.** Three of our five rules extract
    names from a block in one file and compare them with names in another. A
    rule configured with a pattern and an optional section for each side would
    replace them without any Python. **Still open.** With declarations, one side
    could be the name of a constant.
04. **A TypeScript syntax tree in the worker.** **Done** for our needs in 0.14.0
    with `member.declarations`.
05. **Optional patterns in test cases.** Each pattern of a set must match a
    file, so a case needs filler files that have nothing to do with it. **Still
    open.**
06. **A readable format for test cases.** File contents are escaped strings in
    JSON. YAML block strings or fixture directories would be easier to review.
    **Partly done** in 0.16.0: `omnicaliber test` takes a `fixture` file and
    `--case`, but `plugin test-suite` takes neither, and that is the command for
    rules that compare files.
07. **A smaller baseline.** **Done** by 0.16.0: six accepted findings take 7.6
    KB, from 15 KB.
08. **A suppression for a paragraph.** mdformat reflows text, so
    `omnicaliber-disable-next-line` stops matching when the path wraps to a
    later line. We used a `disable` and `enable` pair. **Still open.**
09. **Ship uv with the hook, or document it.** The guide says to make sure that
    uv is on `PATH`. We added `additional_dependencies: ["uv==…"]`, so that a
    clean CI environment has it. **Still open.**
10. **The location of a static key.** `LiteralPart` has `computed_key_evidence`
    but nothing for a plain key. In `"ads-hide": true` the name is the key, so
    our finding "ads-hide is missing from the docs" now quotes `true`. With
    regular expressions it quoted `ads-hide`.
11. **One kind for a spread.** In an array, a spread is a part with the kind
    `spread`. In an object, it is a leaf without a key and with the reason
    "dynamic object property". A rule has to handle both.
12. **A helper for `declaration.parts`.** The parts are a flat list with parent
    IDs. Each rule that reads an object must first group them by parent.
    `common.py` has 15 lines for this. `part.children` or a plain Python value
    with evidence would replace them.
13. **Order in `required-sections`.** Our spec template sets the order of the
    sections, and the rule accepts any order.

## Ergonomics

Good:

- The built-in link rule gave useful findings within minutes, from about ten
  lines of configuration. `site_routes` fits a Starlight site well.
- A file-set rule needs little code. The framework finds files, maps positions,
  and prints the related line.
- `Incomplete` and the `stop` test case make it easy to write a rule that can't
  pass by accident, and to prove it. The parser also rejected our fixtures that
  weren't valid TypeScript, with the position of the error.
- `unused-suppression` told us at once that our first suppression didn't work.
- The "Upgrading from" sections in the release notes made a jump of four
  versions easy to plan.

Could be better:

- **Fixed:** a passing `stop` case printed "fixture failed". It now prints
  "expected stop".
- If uv is missing, each rule lists each of its sets. One message for the worker
  would do. **Still open.**
- An override that needs other options repeats all of them. Our two
  `required-sections` entries differ only in `names`, but both also set `level`
  and `require_body`.

## Performance

Median of three runs on one computer, one at a time, with the uv environment
cached.

| Run               | 0.12.0 | 0.16.0 |
| ----------------- | -----: | -----: |
| Whole repository  | 0.38 s | 0.35 s |
| One Markdown file | 0.21 s | 0.25 s |
| Rule tests        |  3.3 s |  2.9 s |

The rule tests grew from 22 cases in the first measurement to 36. The
whole-repository run is fast enough for every commit, so we don't need a
changed-files hook.
