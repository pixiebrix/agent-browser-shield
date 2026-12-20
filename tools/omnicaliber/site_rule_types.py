# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.

import re

from common import markdown_section
from omnicaliber_worker import Incomplete

SCHEMA = re.compile(
    r"^export const SITE_DATA_RULE_IDS = \[(.*?)\] as const;", re.DOTALL | re.MULTILINE
)


def collect_site_rule_types(member, _options):
    member.declare_dependencies({})
    source = member.source
    if member.set == "schema":
        block = SCHEMA.search(source)
        section, entry = block and block.span(1), r'"([^"]+)"'
    else:
        section, entry = markdown_section(source, "## Rule types"), r"^- \*\*`([a-z0-9-]+)`\*\*"
    entries = list(re.compile(entry, re.MULTILINE).finditer(source, *section)) if section else []
    if not entries:
        yield Incomplete("Could not find the list of rule types.")
    for match in entries:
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
