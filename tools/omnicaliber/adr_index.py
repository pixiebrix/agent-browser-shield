# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.

import re
from pathlib import PurePosixPath

from omnicaliber_worker import Incomplete

ROW = re.compile(
    r"^\| \[\d{4}\]\(\./(?P<file>[^)]+)\) *\|.*\| *(?P<status>[^|]+?) *\|$", re.MULTILINE
)

LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
NOTE = re.compile(r" \((?!.*superseded by).*\)$")


def same_status(index, record):
    """Compare without case, links, and a note such as "(supersedes the earlier design)"."""
    index, record = (LINK.sub(r"\1", status).lower() for status in (index, record))
    return record in (index, NOTE.sub("", index))


def collect_adr_index(member, _options):
    member.declare_dependencies({})
    if member.set == "records":
        status = (member.front_matter or {}).get("status")
        if not isinstance(status, str):
            yield Incomplete("The record has no status in its frontmatter.")
            return
        yield member.field_fact("/status", [PurePosixPath(member.path).name, status])
        return
    rows = list(ROW.finditer(member.source))
    if not rows:
        yield Incomplete("Could not find the index table.")
    for row in rows:
        yield member.source_fact(*row.span("status"), [row["file"], row["status"]])


def compare_adr_index(sets, _options):
    sets.declare_dependencies({})
    index = {fact.value[0]: fact for fact in sets["index"].facts}
    # references-exist reports a row whose record is missing.
    for record in sets["records"].facts:
        file, status = record.value
        row = index.get(file)
        if row is None:
            yield record.finding(f"{file} is missing from the index in decisions/README.md.")
        elif not same_status(row.value[1], status):
            yield row.finding(
                f"The index says {row.value[1]!r} and the record says {status!r}.",
                related=[record],
            )
