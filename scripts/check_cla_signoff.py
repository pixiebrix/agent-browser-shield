#!/usr/bin/env -S uv run --script
# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.

# pyright: strict

# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Check that each commit has a `Signed-off-by` line from its author.

The sign-off records agreement to `.github/CLA.md` (ADR-0021). Merge commits
are skipped.

Usage:
  uv run scripts/check_cla_signoff.py <base-ref> <head-ref>
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

# Fields end with NUL because a trailer can contain any other separator.
LOG_FORMAT = "%h%x00%s%x00%ae%x00%(trailers:key=Signed-off-by,valueonly,separator=%x0A)%x00"
EMAIL = re.compile(r"<([^<>]+)>\s*$", re.MULTILINE)


def unsigned_commits(base: str, head: str, repo: Path | None = None) -> list[str]:
    """Return `<hash> <subject>` for each commit that its author didn't sign off."""
    log = subprocess.run(
        ["git", "log", "--no-merges", f"--format={LOG_FORMAT}", f"{base}..{head}"],
        capture_output=True,
        text=True,
        check=True,
        cwd=repo,
    ).stdout
    fields = log.split("\0")[:-1]
    unsigned: list[str] = []
    for index in range(0, len(fields), 4):
        commit, subject, author, trailers = fields[index : index + 4]
        signers = {email.lower() for email in EMAIL.findall(trailers)}
        if author.lower() not in signers:
            unsigned.append(f"{commit.strip()} {subject}")
    return unsigned


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: check_cla_signoff.py <base-ref> <head-ref>", file=sys.stderr)
        return 2
    base, head = argv[1:]
    unsigned = unsigned_commits(base, head)
    if not unsigned:
        return 0
    print("These commits have no Signed-off-by line that matches their author:")
    for commit in unsigned:
        print(f"  {commit}")
    print(
        "\nSigning off means that you agree to the PixieBrix Contributor License Agreement"
        " (.github/CLA.md).\nIf you agree, run these commands:\n"
        f"  git rebase --signoff {base}\n  git push --force-with-lease"
    )
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
