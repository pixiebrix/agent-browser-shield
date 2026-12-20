# OmniCaliber dogfood report

Feedback from setting up OmniCaliber in this repository. Everything here was
observed on 2026-12-19 with CLI 0.12.0 (aarch64-apple-darwin),
`omnicaliber-worker` 0.12.0 run through `uv run --script`, and about 550 tracked
files.

## What it found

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

We also broke files in a scratch copy: a default, a new rule, a marker name, a
heading, an ADR status, an ADR link label, and a deleted file. Each one gave a
finding at the right line. An unrelated edit to a file with accepted findings
passed.

## Bugs

1. **A baseline run fails on image files that no rule reads.**
   `--write-baseline` and `--baseline` exit with code 2: "baselines are not
   supported for this media input". Expected: skip them. We excluded image
   extensions while we had a baseline.
2. **`--pre-commit` rejects `.` with a message about another option.** With
   `--pre-commit --error-on unmatched-override .`, the CLI says that
   `--error-on unmatched-override` "requires a directory input that contains the
   configuration's directory", which `.` is. Expected: say that `--pre-commit`
   takes file names literally. We replace the hook's `entry`.
3. **A worker older than the CLI API fails with a Python error.** With the pin
   at 0.11.0, every rule reports
   `AttributeError: 'CollectedSets' object has no attribute 'declare_dependencies'`.
   Expected: "worker 0.11.0 doesn't match CLI 0.12.0". Dependabot bumps only the
   hook's `rev`, so contributors will meet a version mismatch.
4. **`--quiet` still prints "Some rules don't apply to 459 files".** The help
   says it shows only error findings.

## Feature requests

1. **Keep the CLI and worker versions together.** Let the hook supply the
   matching worker, or let the manifest ask for "the CLI's version". Today the
   version is in two files, and an update bot knows about one.
2. **Compare more shapes in `omnicaliber/sync`.** We left the rule off, because
   it couldn't read any pair we tried:
   - A nested object entry: `MIN_BASE64_LENGTH` in a test and
     `RULE_OPTION_DEFAULTS["encoded-payload-redact"].subRules.base64.minLength`.
   - A list and a set with the same members: the two `AUTOFILL_TOKENS`.
3. **A built-in "same set of names" rule.** Three of our five rules extract
   names from a block in one file and compare them with names in another. A rule
   configured with a pattern and an optional section for each side would replace
   them without any Python.
4. **A TypeScript syntax tree in the worker.** The rules read object and array
   literals with regular expressions. `common.py` counts lines so that an entry
   in an unknown shape stops the run.
5. **Optional patterns in test cases.** Each pattern of a set must match a file,
   so a case needs filler files that have nothing to do with it.
6. **A readable format for test cases.** 22 cases take 574 lines of JSON with
   file contents as escaped strings. YAML block strings or fixture directories
   would be easier to review. We generated the file with a script.
7. **A smaller baseline.** Six accepted findings in three files take 15 KB.
8. **A suppression for a paragraph.** mdformat reflows text, so
   `omnicaliber-disable-next-line` stops matching when the path wraps to a later
   line. We used a `disable` and `enable` pair.
9. **Ship uv with the hook, or document it.** The guide recommends a uv script
   but says only to make sure that uv is on `PATH`. We added
   `additional_dependencies: ["uv==…"]`, so that a clean CI environment has it.

## Ergonomics

Good:

- The built-in link rule gave useful findings within minutes, from about ten
  lines of configuration. `site_routes` fits a Starlight site well.
- A file-set rule needs little code. The framework finds files, maps positions,
  and prints the related line.
- `Incomplete` and the `stop` test case make it easy to write a rule that can't
  pass by accident, and to prove it.
- `unused-suppression` told us at once that our first suppression didn't work.

Could be better:

- A passing `stop` case prints "fixture failed" under its `ok` line. It reads
  like a failure.
- If uv is missing, each rule lists each of its sets. One message for the worker
  would do.
- The site says that 0.12.0 features are "Unreleased" and shows 0.11.0 in its
  examples, although 0.12.0 is out.

## Performance

Median of three runs on one computer, one at a time, with the uv environment
cached.

| Run                   |   Time |
| --------------------- | -----: |
| Whole repository      | 0.38 s |
| One Markdown file     | 0.21 s |
| Rule tests (22 cases) |  3.3 s |

The whole-repository run is fast enough for every commit, so we don't need a
changed-files hook. The tests take almost nine times as long as the real check.
