# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.

# pyright: strict
"""Tests for `check_cla_signoff`, against real commits in a temporary repository."""

from __future__ import annotations

import subprocess
from pathlib import Path

from check_cla_signoff import unsigned_commits


def git(repo: Path, *args: str) -> None:
    identity = ["-c", "user.name=Ada", "-c", "user.email=ada@example.com"]
    subprocess.run(
        ["git", *identity, "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def commit(repo: Path, message: str, *args: str) -> None:
    git(repo, "commit", "--allow-empty", "--no-verify", "-m", message, *args)


def make_repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-b", "main")
    commit(tmp_path, "Base without a sign-off")
    git(tmp_path, "switch", "-c", "topic")
    return tmp_path


def subjects(repo: Path) -> list[str]:
    return [subject for _, subject, _ in unsigned_commits("main", "topic", repo)]


def test_signed_commits_pass(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    commit(repo, "One", "--signoff")
    commit(repo, "Two\n\nBody.\n\nCo-Authored-By: Bob <bob@example.com>", "--signoff")
    assert subjects(repo) == []


def test_each_unsigned_commit_is_reported(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    commit(repo, "Unsigned")
    commit(repo, "Signed", "--signoff")
    assert subjects(repo) == ["Unsigned"]


def test_sign_off_by_someone_else_does_not_count(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    commit(repo, "Theirs\n\nSigned-off-by: Bob <bob@example.com>")
    assert subjects(repo) == ["Theirs"]


def test_sign_off_outside_the_trailers_does_not_count(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    commit(repo, "Quoted\n\nSigned-off-by: Ada <ada@example.com>\n\nMore text.")
    assert subjects(repo) == ["Quoted"]


def test_email_case_and_second_signer_are_accepted(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    trailers = "Signed-off-by: Ada <Ada@Example.com>\nSigned-off-by: Bob <bob@example.com>"
    commit(repo, f"Both\n\n{trailers}")
    assert subjects(repo) == []


def test_clean_merge_commits_are_skipped(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    commit(repo, "Signed", "--signoff")
    git(repo, "switch", "main")
    commit(repo, "Later on main")
    git(repo, "switch", "topic")
    git(repo, "merge", "--no-ff", "--no-edit", "main")
    assert subjects(repo) == []


def test_merge_commit_with_its_own_changes_is_reported(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    commit(repo, "Signed", "--signoff")
    git(repo, "switch", "main")
    commit(repo, "Later on main")
    git(repo, "switch", "topic")
    git(repo, "merge", "--no-ff", "--no-commit", "main")
    (repo / "extra.py").write_text("x = 1\n")
    git(repo, "add", "extra.py")
    commit(repo, "Merge with an extra file")
    assert subjects(repo) == ["Merge with an extra file"]


def test_the_author_address_is_returned(tmp_path: Path) -> None:
    repo = make_repo(tmp_path)
    commit(repo, "Other", "--signoff", "--author=Ada <ada@users.noreply.example.com>")
    assert [author for _, _, author in unsigned_commits("main", "topic", repo)] == [
        "ada@users.noreply.example.com"
    ]
