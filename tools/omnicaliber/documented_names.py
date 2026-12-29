# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.

import re

from common import literal, rule_defaults
from omnicaliber_worker import Incomplete

# An ID in inline code, a data-abs-rule selector, or a JSON key. The suffixes are the
# verbs of ADR-0002, plus the two that predate or sit outside it.
RULE_ID = re.compile(
    r'(?:`|data-abs-rule="|"(?=[a-z0-9-]+":))(?!abs-)'
    r"([a-z0-9]+(?:-[a-z0-9]+)*-(?:annotate|hide|redact|sanitize|strip|helper|flag))"
    r'(?:`|")'
)
# A trailing `-*` documents a family of markers.
MARKER = re.compile(r"(?<![\w-])(data-abs-[a-z-]*[a-z])(-\*)?")


def collect_rule_ids(member, _options):
    member.declare_dependencies({})
    if member.set == "catalog":
        defaults = rule_defaults(member)
        if defaults is None:
            yield Incomplete("Could not read RULE_DEFAULTS.")
        for part, rule, _ in defaults or []:
            yield member.declaration_fact(part.key_evidence or part.evidence, rule)
    else:
        for match in RULE_ID.finditer(member.source):
            yield member.source_fact(*match.span(1), match[1])


def compare_rule_ids(sets, _options):
    sets.declare_dependencies({})
    known = {fact.value for fact in sets["catalog"].facts}
    for fact in sets["documents"].facts:
        if fact.value not in known:
            yield fact.finding(f"No rule is called {fact.value}.")


def collect_markers(member, _options):
    member.declare_dependencies({})
    if member.set == "registry":
        markers = [
            item
            for item in member.declarations.declarations
            if (literal(item, "string") or "").startswith("data-abs-")
        ]
        if not markers:
            yield Incomplete("Could not find any markers.")
        for marker in markers:
            yield member.declaration_fact(marker.evidence, marker.value.value)
    else:
        for match in MARKER.finditer(member.source):
            yield member.source_fact(*match.span(), [match[1], bool(match[2])])


def compare_markers(sets, _options):
    sets.declare_dependencies({})
    known = {fact.value for fact in sets["registry"].facts}
    for fact in sets["documents"].facts:
        name, family = fact.value
        if name not in known and not (family and any(m.startswith(f"{name}-") for m in known)):
            yield fact.finding(f"dom-markers.ts does not declare {name}{'-*' if family else ''}.")
