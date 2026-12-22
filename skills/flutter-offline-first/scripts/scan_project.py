#!/usr/bin/env python3
"""Scan a Flutter project for architecture, networking, and offline-readiness leads."""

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

STATE_PACKAGES = {
    "flutter_riverpod": "Riverpod",
    "hooks_riverpod": "Riverpod",
    "riverpod": "Riverpod",
    "flutter_bloc": "Bloc",
    "bloc": "Bloc",
    "provider": "Provider",
    "get": "GetX",
    "get_it": "get_it",
    "mobx": "MobX",
}

NETWORK_PACKAGES = {
    "dio": "Dio",
    "http": "http",
    "chopper": "Chopper",
    "retrofit": "Retrofit",
    "graphql_flutter": "GraphQL",
    "graphql": "GraphQL",
    "ferry": "Ferry",
    "firebase_core": "Firebase",
    "cloud_firestore": "Cloud Firestore",
    "supabase_flutter": "Supabase",
}

AUTH_PACKAGES = {
    "flutter_secure_storage": "flutter_secure_storage",
    "firebase_auth": "Firebase Auth",
    "google_sign_in": "Google Sign-In",
}

BACKGROUND_PACKAGES = {
    "workmanager": "workmanager",
    "flutter_background_service": "flutter_background_service",
    "background_fetch": "background_fetch",
}

CONNECTIVITY_PACKAGES = {
    "connectivity_plus": "connectivity_plus",
    "internet_connection_checker": "internet_connection_checker",
    "internet_connection_checker_plus": "internet_connection_checker_plus",
}

HTTP_CALL_RE = re.compile(
    r"(?:Dio\s*\(|\bdio\.(?:get|post|put|patch|delete)\s*\(|\bhttp\.(?:get|post|put|patch|delete)\s*\(|FirebaseFirestore|Supabase\.instance)"
)
DIRECT_UI_FETCH_RE = re.compile(r"\b(FutureBuilder|StreamBuilder)\b")
TOKEN_IN_PREFS_RE = re.compile(
    r"(SharedPreferences|prefs)\b[\s\S]{0,160}(token|refreshToken|accessToken|jwt)",
    re.IGNORECASE,
)
REPOSITORY_RE = re.compile(r"class\s+\w+Repository\b")


def detect_from_map(deps: list[str], mapping: dict[str, str]) -> list[str]:
    found = []
    for dep in deps:
        if dep in mapping and mapping[dep] not in found:
            found.append(mapping[dep])
    return found


def scan_dart(root: Path, findings: list[Finding], stats: dict) -> None:
    dart_files = 0
    repositories = 0
    http_calls = 0
    ui_fetches = 0
    for path in iter_files(root, {".dart"}):
        text = read_text(path)
        if text is None:
            continue
        dart_files += 1
        relative = rel(path, root)
        if REPOSITORY_RE.search(text):
            repositories += 1
        for match in HTTP_CALL_RE.finditer(text):
            http_calls += 1
            if http_calls <= 12:
                line = line_at(text, match.start())
                findings.append(
                    Finding(
                        id="NET-DIRECT-CALL",
                        severity="Medium",
                        confidence="Likely",
                        category="Network",
                        title="Network or backend call found",
                        file=relative,
                        line=line,
                        evidence=snippet_for_line(text, line),
                        recommendation="Confirm whether this read can be served from local storage and whether this write can be queued.",
                    )
                )
        if DIRECT_UI_FETCH_RE.search(text) and HTTP_CALL_RE.search(text):
            ui_fetches += 1
            line = line_at(text, DIRECT_UI_FETCH_RE.search(text).start())
            findings.append(
                Finding(
                    id="UI-REMOTE-SOURCE",
                    severity="High",
                    confidence="Likely",
                    category="Architecture",
                    title="UI appears to wait on a remote source",
                    file=relative,
                    line=line,
                    evidence=snippet_for_line(text, line),
                    recommendation="Serve cached local data first, then refresh from the API.",
                )
            )
        token_match = TOKEN_IN_PREFS_RE.search(text)
        if token_match:
            line = line_at(text, token_match.start())
            findings.append(
                Finding(
                    id="SEC-TOKEN-PREFS",
                    severity="High",
                    confidence="Likely",
                    category="Security",
                    title="Auth token may be stored in SharedPreferences",
                    file=relative,
                    line=line,
                    evidence=snippet_for_line(text, line),
                    recommendation="Keep tokens in flutter_secure_storage. Do not copy them into the local business database.",
                )
            )
    stats["dart_files"] = dart_files
    stats["repository_classes"] = repositories
    stats["network_call_leads"] = http_calls
    stats["ui_remote_source_leads"] = ui_fetches


def readiness_score(stats: dict) -> dict[str, int]:
    scores = {
        "data_locality": 35,
        "write_safety": 40,
        "sync_readiness": 30,
        "conflict_readiness": 25,
        "auth_safety": 70,
        "platform_coverage": 60,
    }
    storage = set(stats.get("local_storage") or [])
    if storage & {"drift", "sqflite", "isar", "isar_community", "objectbox", "hive", "hive_ce", "sembast"}:
        scores["data_locality"] += 25
        scores["write_safety"] += 10
    if stats.get("repository_classes"):
        scores["data_locality"] += 10
        scores["sync_readiness"] += 10
    if stats.get("connectivity"):
        scores["sync_readiness"] += 15
    if stats.get("background"):
        scores["sync_readiness"] += 10
    if "flutter_secure_storage" in (stats.get("auth") or []):
        scores["auth_safety"] += 20
    if stats.get("token_in_prefs"):
        scores["auth_safety"] -= 30
    if stats.get("ui_remote_source_leads"):
        scores["data_locality"] -= 15
    platforms = stats.get("platforms") or []
    if "web" in platforms:
        scores["platform_coverage"] -= 10
    if not platforms:
        scores["platform_coverage"] = 40
    return {key: max(0, min(100, value)) for key, value in scores.items()}


def detect_platforms(root: Path) -> list[str]:
    platforms = []
    for name in ("android", "ios", "web", "windows", "macos", "linux"):
        if (root / name).exists():
            platforms.append(name)
    return platforms


def main(argv: list[str]) -> int:
    root = project_root_from_argv(argv)
    findings: list[Finding] = []
    stats: dict = {"flutter_project": False}
    pubspec = find_pubspec(root)
    if pubspec is None:
        emit("scan_project", root, findings, stats)
        print("Not a Flutter project: pubspec.yaml not found.", file=sys.stderr)
        return 2

    project = pubspec.parent
    text = read_text(pubspec) or ""
    deps = parse_pubspec_deps(text)
    all_deps = deps["dependencies"] + deps["dev_dependencies"]
    stats["flutter_project"] = "flutter:" in text or "sdk: flutter" in text
    stats["pubspec"] = rel(pubspec, root)
    stats["direct_dependencies"] = deps["dependencies"]
    stats["dev_dependencies"] = deps["dev_dependencies"]
    stats["state_management"] = detect_from_map(all_deps, STATE_PACKAGES)
    stats["network"] = detect_from_map(all_deps, NETWORK_PACKAGES)
    stats["auth"] = detect_from_map(all_deps, AUTH_PACKAGES)
    stats["background"] = detect_from_map(all_deps, BACKGROUND_PACKAGES)
    stats["connectivity"] = detect_from_map(all_deps, CONNECTIVITY_PACKAGES)
    stats["platforms"] = detect_platforms(project)
    stats["has_analysis_options"] = (project / "analysis_options.yaml").is_file()

    scan_dart(project, findings, stats)
    stats["token_in_prefs"] = any(item.id == "SEC-TOKEN-PREFS" for item in findings)

    storage_packages = [
        name
        for name in (
            "drift",
            "sqflite",
            "isar",
            "isar_community",
            "objectbox",
            "hive",
            "hive_ce",
            "sembast",
            "shared_preferences",
        )
        if name in all_deps
    ]
    stats["local_storage"] = storage_packages
    if not (set(storage_packages) - {"shared_preferences"}):
        findings.append(
            Finding(
                id="OFFLINE-NO-BUSINESS-DB",
                severity="High",
                confidence="Confirmed",
                category="Offline readiness",
                title="No local business database detected",
                file=rel(pubspec, root),
                line=1,
                evidence="pubspec.yaml has no drift/sqflite/hive/isar/objectbox/sembast dependency",
                recommendation="Recommend a local database after analysis. Default to Drift unless the project already has a better fit.",
            )
        )

    if not stats["state_management"]:
        stats["state_management"] = ["setState or mixed / not declared in pubspec"]

    scores = readiness_score(stats)
    stats["offline_readiness"] = scores
    stats["offline_readiness_overall"] = round(sum(scores.values()) / len(scores))
    emit("scan_project", root, findings, stats)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
