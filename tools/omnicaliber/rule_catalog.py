# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.

import re

from common import markdown_section, rule_defaults, string_list
from omnicaliber_worker import Incomplete

GROUP = re.compile(r'label: "([^"]+)",\s*ruleIds: \[(.*?)\]', re.DOTALL)
GROUP_LIST = re.compile(r"\bruleIds: (?!readonly\b)")
OFF_MARKER = re.compile(r"\*\*(?:experimental, )?off by default\.\*\*")
OFF_WORDING = re.compile(r"\b(?:off|disabled) by default\b")
SKILL_ENTRY = re.compile(r"^- `([a-z0-9-]+)` — (.*?)(?=^- |\Z)", re.DOTALL | re.MULTILINE)
DOCS_LINE = re.compile(
    r"^(?:## (?P<group>.+)|- \*\*ID:\*\* `(?P<id>[a-z0-9-]+)`\n- \*\*Default:\*\* (?P<default>on|off)\b.*)$",
    re.MULTILINE,
)
COPIES = {"skill": "the agent-browser-shield-config skill", "docs": "the docs Rules page"}


def collect_catalog(member, _options):
    member.declare_dependencies({})
    source = member.source
    facts = []
    if member.set == "catalog":
        facts = [(span, [rule, on]) for span, rule, on in rule_defaults(source) or []]
    elif member.set == "groups":
        groups = [
            (group[1], string_list(source, *group.span(2))) for group in GROUP.finditer(source)
        ]
        if len(groups) == len(GROUP_LIST.findall(source)) and all(rules for _, rules in groups):
            facts = [(rule.span(1), [rule[1], label]) for label, rules in groups for rule in rules]
    elif member.set == "skill":
        section = markdown_section(source, "## Rule IDs")
        for entry in SKILL_ENTRY.finditer(source, *section) if section else ():
            text = " ".join(entry[2].split()).lower()
            off = OFF_MARKER.search(text) is not None
            if not off and OFF_WORDING.search(text):
                yield Incomplete(f"{entry[1]} must say **off by default.** if it is off.")
            facts.append((entry.span(1), [entry[1], not off]))
    else:
        group = None
        for line in DOCS_LINE.finditer(source):
            if line["group"]:
                group = line["group"]
            else:
                facts.append((line.span("id"), [line["id"], line["default"] == "on", group]))
        if len(facts) != source.count("\n- **ID:** "):
            facts = []
    if not facts:
        yield Incomplete("Could not read every rule in this file.")
    for span, value in facts:
        yield member.source_fact(*span, value)


def compare_catalog(sets, _options):
    sets.declare_dependencies({})
    catalog = {fact.value[0]: fact for fact in sets["catalog"].facts}
    groups = {fact.value[0]: fact for fact in sets["groups"].facts}
    for name, title in COPIES.items():
        copies = {}
        for fact in sets[name].facts:
            rule = fact.value[0]
            if rule in copies:
                yield fact.finding(f"{rule} is listed twice.", related=[copies[rule]])
            else:
                copies[rule] = fact
        for rule, fact in catalog.items():
            if rule not in copies:
                yield fact.finding(f"{rule} is missing from {title}.")
        for rule, fact in copies.items():
            if rule not in catalog:
                yield fact.finding(f"{rule} is not in RULE_DEFAULTS.")
            elif fact.value[1] != catalog[rule].value[1]:
                here, there = (
                    "on" if value else "off" for value in (fact.value[1], catalog[rule].value[1])
                )
                yield fact.finding(
                    f"{rule} is {here} by default here and {there} in RULE_DEFAULTS.",
                    related=[catalog[rule]],
                )
    for fact in sets["docs"].facts:
        rule, _, heading = fact.value
        group = groups.get(rule)
        if group and group.value[1] != heading:
            yield fact.finding(
                f"{rule} is under {heading!r} here and in the {group.value[1]!r} group in the UI.",
                related=[group],
            )
