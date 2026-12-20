# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.
"""Readers that several rules share. Each returns None for a file it can't read."""

import re

DEFAULTS = re.compile(
    r"^export const RULE_DEFAULTS = \{\n(.*?)^\} as const", re.DOTALL | re.MULTILINE
)
DEFAULT = re.compile(r'^ *"([a-z0-9-]+)": (true|false),$', re.MULTILINE)


def rule_defaults(source):
    """Return [(span of the id, id, is on by default)] from rule-metadata.ts."""
    block = DEFAULTS.search(source)
    if block is None:
        return None
    entries = list(DEFAULT.finditer(source, *block.span(1)))
    lines = [line.strip() for line in block[1].splitlines()]
    # An entry in a shape that DEFAULT misses must stop the check, not drop out of it.
    if not entries or len(entries) != sum(
        bool(line) and not line.startswith("//") for line in lines
    ):
        return None
    return [(entry.span(1), entry[1], entry[2] == "true") for entry in entries]


def markdown_section(source, heading):
    """Return the span of the text below `heading`, up to the next heading of its level."""
    level = heading.split(" ")[0]
    start = re.search(rf"^{re.escape(heading)}$", source, re.MULTILINE)
    if start is None:
        return None
    end = re.compile(rf"^{level} ", re.MULTILINE).search(source, start.end())
    return start.end(), end.start() if end else len(source)
