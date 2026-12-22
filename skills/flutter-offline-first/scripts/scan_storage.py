#!/usr/bin/env python3
"""Detect existing local storage, caches, and unsafe secret persistence."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from _common import (
    Finding,
    emit,
    find_pubspec,
    iter_files,
    line_at,
    parse_pubspec_deps,
    project_root_from_argv,
    read_text,
    rel,
    snippet_for_line,
)

STORAGE_PACKAGES = {
    "drift": "Drift / SQLite",
    "sqlite3": "sqlite3",
    "sqflite": "sqflite",
    "sqflite_common_ffi": "sqflite FFI",
    "hive": "Hive (legacy)",
    "hive_flutter": "Hive Flutter (legacy)",
    "hive_ce": "Hive CE",
    "hive_ce_flutter": "Hive CE Flutter",
    "isar": "Isar (unmaintained)",
    "isar_flutter_libs": "Isar libs (unmaintained)",
    "isar_community": "Isar Community",
    "objectbox": "ObjectBox",
    "objectbox_flutter_libs": "ObjectBox libs",
    "sembast": "Sembast",
    "shared_preferences": "SharedPreferences",
    "flutter_secure_storage": "Secure storage",
}

USAGE_PATTERNS = [
    ("drift", re.compile(r"package:drift/|@DriftDatabase|GeneratedDatabase")),
    ("hive", re.compile(r"package:hive/|package:hive_flutter/|Hive\.(openBox|box)")),
    ("hive_ce", re.compile(r"package:hive_ce")),
    ("isar", re.compile(r"package:isar/|Isar\.open")),
    ("objectbox", re.compile(r"package:objectbox/|Store\(")),
    ("sqflite", re.compile(r"package:sqflite/|openDatabase\(")),
    ("sembast", re.compile(r"package:sembast/")),
    ("shared_preferences", re.compile(r"package:shared_preferences/|SharedPreferences")),
    ("secure_storage", re.compile(r"package:flutter_secure_storage/|FlutterSecureStorage")),
]

SECRET_KEY_RE = re.compile(
    r"""['\"][^'\"]*(token|refresh_token|password|secret|api[_-]?key)[^'\"]*['\"]""",
    re.IGNORECASE,
)


def main(argv: list[str]) -> int:
    root = project_root_from_argv(argv)
    findings: list[Finding] = []
    stats: dict = {"flutter_project": False}
    pubspec = find_pubspec(root)
    if pubspec is None:
        emit("scan_storage", root, findings, stats)
        return 2

    project = pubspec.parent
    text = read_text(pubspec) or ""
    deps = parse_pubspec_deps(text)
    all_deps = deps["dependencies"] + deps["dev_dependencies"]
    declared = {name: STORAGE_PACKAGES[name] for name in all_deps if name in STORAGE_PACKAGES}
    stats["flutter_project"] = True
    stats["declared_storage"] = declared
    usage: dict[str, list[str]] = {key: [] for key, _ in USAGE_PATTERNS}

    for path in iter_files(project, {".dart"}):
        source = read_text(path)
        if source is None:
            continue
        relative = rel(path, root)
        for key, pattern in USAGE_PATTERNS:
            match = pattern.search(source)
            if match:
                usage[key].append(relative)
                line = line_at(source, match.start())
                findings.append(
                    Finding(
                        id=f"STORE-{key.upper()}",
                        severity="Low",
                        confidence="Confirmed",
                        category="Storage",
                        title=f"{key} usage detected",
                        file=relative,
                        line=line,
                        evidence=snippet_for_line(source, line),
                        recommendation="Reuse this store when it already holds business data. Do not add a second source of truth without a migration plan.",
                    )
                )
        if "SharedPreferences" in source and SECRET_KEY_RE.search(source):
            match = SECRET_KEY_RE.search(source)
            assert match is not None
            line = line_at(source, match.start())
            findings.append(
                Finding(
                    id="SEC-SECRET-IN-PREFS",
                    severity="High",
                    confidence="Likely",
                    category="Security",
                    title="Possible secret stored with SharedPreferences",
                    file=relative,
                    line=line,
                    evidence=snippet_for_line(source, line),
                    recommendation="Move credentials to flutter_secure_storage. Keep SharedPreferences for settings only.",
                )
            )

    stats["usage_files"] = {key: files for key, files in usage.items() if files}
    business = [
        name
        for name in declared
        if name not in {"shared_preferences", "flutter_secure_storage", "sqlite3"}
    ]
    stats["existing_business_store"] = business
    stats["legacy_hive"] = "hive" in declared or "hive_flutter" in declared
    stats["legacy_isar"] = "isar" in declared or "isar_flutter_libs" in declared
    stats["settings_only"] = "shared_preferences" in declared
    stats["secure_storage"] = "flutter_secure_storage" in declared

    if stats["legacy_hive"]:
        findings.append(
            Finding(
                id="STORE-HIVE-LEGACY",
                severity="Medium",
                confidence="Confirmed",
                category="Storage",
                title="Legacy Hive dependency declared",
                file=rel(pubspec, root),
                line=1,
                evidence="hive / hive_flutter in pubspec.yaml",
                recommendation="Prefer hive_ce for keyed caches, or migrate relational business data to Drift after approval.",
            )
        )
    if stats["legacy_isar"]:
        findings.append(
            Finding(
                id="STORE-ISAR-LEGACY",
                severity="Medium",
                confidence="Confirmed",
                category="Storage",
                title="Unmaintained Isar dependency declared",
                file=rel(pubspec, root),
                line=1,
                evidence="isar in pubspec.yaml",
                recommendation="Keep existing data, then evaluate isar_community or a Drift migration. Do not start a new Isar implementation.",
            )
        )
    if not business:
        findings.append(
            Finding(
                id="STORE-NO-BUSINESS-DB",
                severity="High",
                confidence="Confirmed",
                category="Storage",
                title="No business database package declared",
                file=rel(pubspec, root),
                line=1,
                evidence="Only settings or no local storage packages found",
                recommendation="Recommend Drift by default for structured offline business data after the analysis report.",
            )
        )

    emit("scan_storage", root, findings, stats)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
