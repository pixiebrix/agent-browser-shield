# Copyright (c) 2026 PixieBrix, Inc.
# Licensed under PolyForm Shield 1.0.0 — see LICENSE.

# /// script
# requires-python = ">=3.14"
# dependencies = ["omnicaliber-worker==0.12.0"]
# ///
"""OmniCaliber rules for this repository. README.md says what each one checks."""

from adr_index import collect_adr_index, compare_adr_index
from documented_names import (
    collect_markers,
    collect_rule_ids,
    compare_markers,
    compare_rule_ids,
)
from omnicaliber_worker import FileSetRule, Worker
from rule_catalog import collect_catalog, compare_catalog
from site_rule_types import collect_site_rule_types, compare_site_rule_types

if __name__ == "__main__":
    Worker(
        "abs",
        "1.0.0",
        {
            "rule-catalog-parity": FileSetRule(collect_catalog, compare_catalog),
            "site-rule-types-parity": FileSetRule(collect_site_rule_types, compare_site_rule_types),
            "known-rule-ids": FileSetRule(collect_rule_ids, compare_rule_ids),
            "known-dom-markers": FileSetRule(collect_markers, compare_markers),
            "adr-index-parity": FileSetRule(collect_adr_index, compare_adr_index),
        },
    ).serve()
