#!/usr/bin/env python3
"""Smoke-test a synthetic architecture fixture without AutoCAD or private files."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


DEFAULT_FIXTURE = Path("tests/fixtures/cad-parser-smoke/layouts.json")
DEFAULT_REPORT = Path("reports/cad-fixture-parser-smoke.json")


@dataclass(frozen=True)
class Finding:
    rule: str
    severity: str
    entity_id: str
    message: str
    recommendation: str


def distance(start: dict[str, float], end: dict[str, float]) -> float:
    return math.hypot(end["x"] - start["x"], end["y"] - start["y"])


def count_by_type(entities: Iterable[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for entity in entities:
        entity_type = str(entity["type"])
        counts[entity_type] = counts.get(entity_type, 0) + 1
    return counts


def validate_layout(layout: dict[str, Any], rules: dict[str, float]) -> list[Finding]:
    findings: list[Finding] = []

    for entity in layout["entities"]:
        entity_type = entity["type"]
        entity_id = entity["id"]

        if entity_type == "ramp":
            run = distance(entity["start"], entity["end"])
            rise = float(entity["rise_in"])
            slope_ratio = run / rise if rise else float("inf")
            if slope_ratio < rules["min_ramp_slope_ratio"]:
                target_run = rise * rules["min_ramp_slope_ratio"]
                findings.append(
                    Finding(
                        rule="ramp_slope",
                        severity="error",
                        entity_id=entity_id,
                        message=(
                            f"Ramp slope is 1:{slope_ratio:.2f}; required "
                            f"minimum is 1:{rules['min_ramp_slope_ratio']:.0f}."
                        ),
                        recommendation=(
                            f"Increase the ramp run to at least {target_run:.1f} in "
                            "or reduce the rise before release."
                        ),
                    )
                )

        if entity_type == "egress_path":
            width = float(entity["width_in"])
            if width < rules["min_egress_width_in"]:
                findings.append(
                    Finding(
                        rule="egress_width",
                        severity="error",
                        entity_id=entity_id,
                        message=(
                            f"Egress width is {width:.1f} in; required minimum is "
                            f"{rules['min_egress_width_in']:.1f} in."
                        ),
                        recommendation=(
                            f"Widen the path to at least {rules['min_egress_width_in']:.1f} "
                            "in and re-run the smoke fixture."
                        ),
                    )
                )

        if entity_type == "room":
            label = str(entity.get("label", "")).strip()
            if not label:
                findings.append(
                    Finding(
                        rule="room_label",
                        severity="warning",
                        entity_id=entity_id,
                        message="Room has no label.",
                        recommendation="Add a public-safe room label before downstream parsing.",
                    )
                )

    return findings


def run_smoke(fixture_path: Path, report_path: Path) -> tuple[dict[str, Any], str]:
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    rules = fixture["rules"]
    layouts = fixture["layouts"]
    results: list[dict[str, Any]] = []
    passed = 0
    expected_failures = 0
    failed = 0
    unexpected_passes = 0

    for layout in layouts:
        counts = count_by_type(layout["entities"])
        findings = validate_layout(layout, rules)
        expected_status = layout["expected"]["status"]
        actual_status = "pass" if not findings else "fail"
        matched = actual_status == expected_status

        if matched and actual_status == "pass":
            passed += 1
        elif matched and actual_status == "fail":
            expected_failures += 1
        elif actual_status == "fail":
            failed += 1
        else:
            unexpected_passes += 1

        expected_counts = layout["expected"]["entity_counts"]
        count_match = counts == expected_counts
        expected_rules = sorted(layout["expected"].get("finding_rules", []))
        actual_rules = sorted({finding.rule for finding in findings})
        rule_match = actual_rules == expected_rules

        if not count_match or not rule_match:
            failed += 1
            matched = False

        results.append(
            {
                "layout_id": layout["id"],
                "description": layout["description"],
                "entity_counts": counts,
                "expected_entity_counts": expected_counts,
                "status": actual_status,
                "expected_status": expected_status,
                "matched_expectation": matched and count_match and rule_match,
                "findings": [finding.__dict__ for finding in findings],
            }
        )

    total = len(layouts)
    summary = (
        "CAD fixture parser smoke: "
        f"{total} layouts checked, {passed} passed, "
        f"{expected_failures} expected failure, {failed} failed, "
        f"{unexpected_passes} unexpected passes"
    )

    report = {
        "schema_version": 1,
        "fixture": fixture["fixture_name"],
        "public_safety": {
            "uses_private_drawings": False,
            "requires_autocad": False,
            "requires_credentials": False,
            "uses_live_services": False,
        },
        "summary": {
            "layouts_checked": total,
            "passed": passed,
            "expected_failures": expected_failures,
            "failed": failed,
            "unexpected_passes": unexpected_passes,
            "line": summary,
        },
        "results": results,
    }

    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_bytes((json.dumps(report, indent=2) + "\n").encode("utf-8"))
    return report, summary


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run a public-safe CAD parser fixture smoke test."
    )
    parser.add_argument("--fixture", type=Path, default=DEFAULT_FIXTURE)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args()

    report, summary = run_smoke(args.fixture, args.report)
    print(summary)
    return 0 if report["summary"]["failed"] == 0 and report["summary"]["unexpected_passes"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
