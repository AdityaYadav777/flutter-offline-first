#!/usr/bin/env python3
"""Self-check scanners, skill metadata, and fixture leads."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
FIXTURE = SCRIPTS / "fixtures" / "sample_app"


def run_scanner(name: str, target: Path) -> dict:
    completed = subprocess.run(
        [sys.executable, str(SCRIPTS / name), str(target)],
        capture_output=True,
        text=True,
        check=False,
        cwd=str(SCRIPTS),
    )
    if completed.returncode != 0:
        raise SystemExit(f"{name} failed ({completed.returncode}):\n{completed.stderr or completed.stdout}")
    return json.loads(completed.stdout)


def ids(payload: dict) -> set[str]:
    return {item["id"] for item in payload["findings"]}


def check_skill_md() -> None:
    skill_md = SKILL_ROOT / "SKILL.md"
    text = skill_md.read_text(encoding="utf-8")
    assert text.startswith("---"), "SKILL.md must start with YAML frontmatter"
    assert "name: flutter-offline-first" in text
    assert "description:" in text
    body_lines = text.splitlines()
    assert len(body_lines) <= 500, f"SKILL.md has {len(body_lines)} lines; keep it under 500"
    description = ""
    for line in body_lines:
        if line.startswith("description:"):
            description = line.split(":", 1)[1].strip()
            break
    assert 1 <= len(description) <= 1024, "description must be 1-1024 characters"
    assert "offline" in description.lower()
    required = [
        SKILL_ROOT / "references" / "analysis.md",
        SKILL_ROOT / "references" / "database.md",
        SKILL_ROOT / "references" / "architecture.md",
        SKILL_ROOT / "references" / "schema.md",
        SKILL_ROOT / "references" / "sync.md",
        SKILL_ROOT / "references" / "conflicts.md",
        SKILL_ROOT / "references" / "platforms.md",
        SKILL_ROOT / "references" / "approval.md",
        SKILL_ROOT / "references" / "implementation.md",
        SKILL_ROOT / "references" / "testing.md",
        SKILL_ROOT / "references" / "security.md",
        SKILL_ROOT / "references" / "rollback.md",
        SKILL_ROOT / "templates" / "analysis-report.md",
        SKILL_ROOT / "templates" / "implementation-plan.md",
        SKILL_ROOT / "templates" / "final-report.md",
    ]
    missing = [str(path) for path in required if not path.is_file()]
    assert not missing, f"Missing skill files: {missing}"


def main() -> int:
    check_skill_md()
    project = run_scanner("scan_project.py", FIXTURE)
    storage = run_scanner("scan_storage.py", FIXTURE)

    assert project["stats"]["flutter_project"] is True, project
    assert "Riverpod" in project["stats"]["state_management"], project
    assert "Dio" in project["stats"]["network"], project
    assert "OFFLINE-NO-BUSINESS-DB" in ids(project), project
    assert "UI-REMOTE-SOURCE" in ids(project), project
    assert "SEC-TOKEN-PREFS" in ids(project), project
    assert project["stats"]["offline_readiness_overall"] < 70, project

    assert "STORE-NO-BUSINESS-DB" in ids(storage), storage
    assert "SEC-SECRET-IN-PREFS" in ids(storage), storage
    assert storage["stats"]["settings_only"] is True, storage

    refused = subprocess.run(
        [sys.executable, str(SCRIPTS / "scan_project.py"), str(SKILL_ROOT)],
        capture_output=True,
        text=True,
        check=False,
        cwd=str(SCRIPTS),
    )
    assert refused.returncode == 2, refused.stdout + refused.stderr

    print("self_check: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
