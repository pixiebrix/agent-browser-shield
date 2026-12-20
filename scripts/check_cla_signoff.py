#!/usr/bin/env -S uv run --script
# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.

# pyright: strict

# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Check that each commit has a `Signed-off-by` line from its author.

The sign-off records agreement to `.github/CLA.md` (ADR-0021). A merge commit needs
one only if it changes something that Git's automatic merge doesn't.

Usage:
  uv run scripts/check_cla_signoff.py <base-ref> <head-ref>
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

# Fields end with NUL because a trailer can contain any other separator.
LOG_FORMAT = "%h%x00%p%x00%s%x00%ae%x00%(trailers:key=Signed-off-by,valueonly,separator=%x0A)%x00"
REPOSITORY = "https://github.com/pixiebrix/agent-browser-shield"
EMAIL = re.compile(r"<([^<>]+)>\s*$", re.MULTILINE)


def git(repo: Path | None, *args: str) -> str:
    return subprocess.run(
        ["git", *args], capture_output=True, text=True, check=True, cwd=repo
    ).stdout


def unsigned_commits(base: str, head: str, repo: Path | None = None) -> list[tuple[str, str, str]]:
    """Return (hash, subject, author email) for each commit its author didn't sign off."""
    fields = git(repo, "log", f"--format={LOG_FORMAT}", f"{base}..{head}").split("\0")[:-1]
    unsigned: list[tuple[str, str, str]] = []
    for index in range(0, len(fields), 5):
        commit, parents, subject, author, trailers = fields[index : index + 5]
        commit = commit.strip()
        signers = {email.lower() for email in EMAIL.findall(trailers)}
        if author.lower() in signers:
            continue
        is_merge = " " in parents
        if is_merge and not git(repo, "show", "--remerge-diff", "--format=", commit).strip():
            continue
        unsigned.append((commit, subject, author))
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
    for commit, subject, author in unsigned:
        print(f"  {commit} {subject} (author: {author})")
    print(
        "\nSigning off means that you agree to the PixieBrix Contributor License Agreement"
        " (.github/CLA.md).\nIf you agree, sign off your own commits:\n"
        f"  git fetch {REPOSITORY} {base.removeprefix('origin/')}\n"
        "  git rebase --signoff FETCH_HEAD\n"
        "  git push --force-with-lease\n"
        "\nGit signs with your user.email setting, which must be the author address above."
        " If it isn't, run\n`git config user.email <author address>` first."
        "\nDon't sign off for someone else: each author must agree."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
