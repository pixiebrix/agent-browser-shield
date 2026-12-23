# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.
"""Readers that several rules share. Each returns None for a file it can't read."""

import re


def declared_literal(member, name, kind):
    """Return the literal's (root, children) if `name` is declared once as a `kind`.

    `children` maps the id of an array or object to its direct members.
    """
    found = [item for item in member.declarations.declarations if item.name == name]
    if len(found) != 1 or not found[0].parts or found[0].parts[0].kind != kind:
        return None
    root, *parts = found[0].parts
    children = {}
    for part in parts:
        children.setdefault(part.parent, []).append(part)
    return root, children


def literal(part, kind):
    """Return the value of a leaf of this kind, or None."""
    if part is None or part.value is None or part.value.kind != kind:
        return None
    return part.value.value


def strings(parts):
    """Return [(part, string)], or None if the list is empty or holds anything else."""
    items = [(part, literal(part, "string")) for part in parts]
    return items if items and all(value is not None for _, value in items) else None


def rule_defaults(member):
    """Return [(part, id, is on by default)] from rule-metadata.ts."""
    declared = declared_literal(member, "RULE_DEFAULTS", "object")
    if declared is None:
        return None
    root, children = declared
    entries = [(part, part.key, literal(part, "boolean")) for part in children.get(root.id, [])]
    # An entry in another shape must stop the check, not drop out of it.
    if not entries or any(rule is None or on is None for _, rule, on in entries):
        return None
    return entries


def markdown_section(source, heading):
    """Return the span of the text below `heading`, up to the next heading of its level."""
    level = heading.split(" ")[0]
    start = re.search(rf"^{re.escape(heading)}$", source, re.MULTILINE)
    if start is None:
        return None
    end = re.compile(rf"^{level} ", re.MULTILINE).search(source, start.end())
    return start.end(), end.start() if end else len(source)
