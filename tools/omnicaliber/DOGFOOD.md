# OmniCaliber dogfood report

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
