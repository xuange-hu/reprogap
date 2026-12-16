"""reprogap - reproducible build anti-pattern auditor.

Zero dependency. Distinct detector; shared evidence-first report core.
Every finding carries source, line, rule id and a truncated raw evidence line.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ._core import (SEVERITIES, SEV_ORDER, Finding, Report, Rule, build_report,
                    make, passes, render_json, render_text)

RULES: tuple[Rule, ...] = (
    Rule("RP001", 'latest base image', "critical", 'FROM uses the latest tag, so builds are not reproducible'),
    Rule("RP002", 'unpinned dependency install', "high", 'a package install command has no version constraint'),
    Rule("RP003", 'build timestamp baked in', "medium", 'build time or a clock value is written into the artifact'),
    Rule("RP004", 'non-deterministic file order', "medium", 'ls output is used without an explicit sort'),
)
RULE_BY_ID = {r.id: r for r in RULES}


LATEST_IMAGE = re.compile(r"^\s*FROM\s+\S+:latest\b", re.I)
INSTALL = re.compile(r"\b(?:apt(?:[- ]get)?\s+install|npm\s+i(?:nstall)?|pip\s+install)\b", re.I)
VERSIONED = re.compile(r"(?:==|=|@|>=|~>)\s*[0-9]|\b[0-9]+\.[0-9]+")
CLOCK = re.compile(r"(?:\$\(date|\bdate\s|\$NOW|\$BUILD_TIME|build[_ -]?timestamp)", re.I)
UNSORTED_LS = re.compile(r"\bls\b(?!.*\|\s*sort)", re.I)


def audit_text(text: str, source: str = "Dockerfile") -> Report:
    findings = []
    lines = text.splitlines()
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if LATEST_IMAGE.search(line):
            findings.append(make(RULE_BY_ID, source, idx, "RP001", stripped[:120]))
        if INSTALL.search(line) and not VERSIONED.search(line):
            findings.append(make(RULE_BY_ID, source, idx, "RP002", stripped[:120]))
        if CLOCK.search(line):
            findings.append(make(RULE_BY_ID, source, idx, "RP003", stripped[:120]))
        if UNSORTED_LS.search(line):
            findings.append(make(RULE_BY_ID, source, idx, "RP004", stripped[:120]))
    return build_report(findings, scanned=len(lines))


def audit_file(path, *extra):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        report = Report()
        report.errors.append(str(exc))
        return report
    return audit_text(text, path.replace("\\", "/").split("/")[-1], *extra)
