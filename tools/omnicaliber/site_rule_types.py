# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.

import re

from common import markdown_section, string_list
from omnicaliber_worker import Incomplete

SKILL_ENTRY = re.compile(r"^- \*\*`([a-z0-9-]+)`\*\*", re.MULTILINE)
BULLET = re.compile(r"^- ", re.MULTILINE)
SCHEMA = re.compile(
    r"^export const SITE_DATA_RULE_IDS = \[(.*?)\] as const;", re.DOTALL | re.MULTILINE
)


def collect_site_rule_types(member, _options):
    member.declare_dependencies({})
    source = member.source
    if member.set == "schema":
        block = SCHEMA.search(source)
        entries = string_list(source, *block.span(1)) if block else None
    else:
        section = markdown_section(source, "## Rule types")
        entries = list(SKILL_ENTRY.finditer(source, *section)) if section else []
        if section and len(entries) != len(BULLET.findall(source, *section)):
            entries = None
    if not entries:
        yield Incomplete("Could not read the list of rule types.")
    for match in entries or []:
        yield member.source_fact(*match.span(1), match[1])


def compare_site_rule_types(sets, _options):
    sets.declare_dependencies({})
    schema, skill = (
        {fact.value: fact for fact in sets[name].facts} for name in ("schema", "skill")
    )
    for rule in schema.keys() - skill.keys():
        yield schema[rule].finding(f"{rule} is missing from Rule types in the site-rules skill.")
    for rule in skill.keys() - schema.keys():
        yield skill[rule].finding(f"{rule} is not in SITE_DATA_RULE_IDS.")
