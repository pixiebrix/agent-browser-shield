---
status: accepted
date: 2026-12-19
---

# Sign the CLA with a commit sign-off

## Context and Problem Statement

[ADR-0001](./0001-source-available-license-and-cla.md) requires contributors to
sign a Contributor License Agreement (CLA), because PixieBrix needs the right to
relicense contributions. The signing form was never set up: its links pointed to
a placeholder. `.github/CLA.md` described a third method, a pull request
comment, that nothing recorded.

## Considered Options

- Set up the signing form.
- Use a CLA bot that records a pull request comment.
- Replace the CLA with the Developer Certificate of Origin (DCO).
- Keep the CLA, and sign it with a `Signed-off-by` line in each commit.

## Decision Outcome

Chosen option: **keep the CLA and sign it with a `Signed-off-by` line**. This
changes how contributors sign, not what they agree to. ADR-0001 still applies.

### Consequences

- Good, because `git commit -s` needs no form, account, or third-party service.
- Good, because the agreement is recorded with the contribution.
- Bad, because `Signed-off-by` usually refers to the DCO. `CONTRIBUTING.md`, the
  pull request template, and the failing check all say that it means the CLA
  here.
- Bad, because a squash merge with a blank message drops the line from `main`.
  The repository setting must keep commit messages.

### Confirmation

The *CLA sign-off* workflow checks each commit in a pull request from a fork. It
skips branches in this repository, because only PixieBrix employees and
Dependabot can push them. If someone outside PixieBrix gets write access, they
must agree to the CLA first.

The workflow helps honest contributors. It isn't a security control, so
reviewers check what it can't:

- A pull request can edit the workflow or `scripts/check_cla_signoff.py`,
  because GitHub runs the pull request's own copy. The job has a read-only token
  and no secrets.
- An employee can push an outside contributor's commits to a branch here, which
  the workflow skips.
- The script checks a commit's author, not its co-authors.

## Pros and Cons of the Options

### Signing form

- Bad, because someone must keep the signatures and compare them with each pull
  request.

### CLA bot

- Good, because the comment is an explicit signature.
- Bad, because it adds a third-party service or an action with write access.

### DCO only

- Good, because contributors know it.
- Bad, because it certifies the origin of the code and gives PixieBrix no right
  to relicense it.

## More Information

- [`.github/CLA.md`](../.github/CLA.md)
- [`CONTRIBUTING.md`](../CONTRIBUTING.md) §"Legal: license and CLA"
