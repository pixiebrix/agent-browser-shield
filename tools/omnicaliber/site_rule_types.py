# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.

import re

from common import declared_literal, markdown_section, strings
from omnicaliber_worker import Incomplete

SKILL_ENTRY = re.compile(r"^- \*\*`([a-z0-9-]+)`\*\*", re.MULTILINE)
BULLET = re.compile(r"^- ", re.MULTILINE)


def collect_site_rule_types(member, _options):
    member.declare_dependencies({})
    if member.set == "schema":
        declared = declared_literal(member, "SITE_DATA_RULE_IDS", "array")
        entries = strings(declared[1].get(declared[0].id, [])) if declared else None
        facts = [member.declaration_fact(part.evidence, rule) for part, rule in entries or []]
    else:
        source = member.source
        section = markdown_section(source, "## Rule types")
        entries = list(SKILL_ENTRY.finditer(source, *section)) if section else []
        if section and len(entries) != len(BULLET.findall(source, *section)):
            entries = []
        facts = [member.source_fact(*entry.span(1), entry[1]) for entry in entries]
    if not facts:
        yield Incomplete("Could not read the list of rule types.")
    yield from facts


def compare_site_rule_types(sets, _options):
    sets.declare_dependencies({})
    schema, skill = (
        {fact.value: fact for fact in sets[name].facts} for name in ("schema", "skill")
    )
    for rule in schema.keys() - skill.keys():
        yield schema[rule].finding(f"{rule} is missing from Rule types in the site-rules skill.")
    for rule in skill.keys() - schema.keys():
        yield skill[rule].finding(f"{rule} is not in SITE_DATA_RULE_IDS.")
