"""Shared helpers for Flutter Offline-First scanners. Stdlib only."""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Iterator

SKIP_DIRS = {
    ".git",
    ".dart_tool",
    ".idea",
    ".vscode",
    "build",
    "Pods",
    ".symlinks",
    "node_modules",
    ".pub-cache",
    "coverage",
    ".gradle",
    ".offline-first",
}

GENERATED_SUFFIXES = (".g.dart", ".freezed.dart", ".gr.dart", ".config.dart", ".mocks.dart")


@dataclass
class Finding:
    id: str
    severity: str
    confidence: str
    category: str
    title: str
    file: str
    line: int
    evidence: str
    recommendation: str


def project_root_from_argv(argv: list[str]) -> Path:
    root = Path(argv[1] if len(argv) > 1 else ".").resolve()
    if not root.exists():
        raise SystemExit(f"Project root does not exist: {root}")
    return root


def rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def is_generated(path: Path) -> bool:
    return path.name.endswith(GENERATED_SUFFIXES)


def iter_files(root: Path, suffixes: Iterable[str] | None = None) -> Iterator[Path]:
    allowed = set(suffixes) if suffixes is not None else None
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for filename in filenames:
            path = Path(dirpath) / filename
            if is_generated(path):
                continue
            if allowed is not None and path.suffix.lower() not in allowed and path.name not in allowed:
                continue
            yield path


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        try:
            return path.read_text(encoding="latin-1")
        except OSError:
            return None


def line_at(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def snippet_for_line(text: str, line: int) -> str:
    lines = text.splitlines()
    if 1 <= line <= len(lines):
        return lines[line - 1].strip()[:240]
    return ""


def emit(scanner: str, root: Path, findings: list[Finding], stats: dict) -> None:
    payload = {
        "scanner": scanner,
        "root": str(root),
        "finding_count": len(findings),
        "stats": stats,
        "findings": [asdict(item) for item in findings],
    }
    json.dump(payload, sys.stdout, indent=2)
    sys.stdout.write("\n")


def parse_pubspec_deps(text: str) -> dict[str, list[str]]:
    sections = {"dependencies": [], "dev_dependencies": []}
    current = None
    for raw in text.splitlines():
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        if raw.startswith("dependencies:"):
            current = "dependencies"
            continue
        if raw.startswith("dev_dependencies:"):
            current = "dev_dependencies"
            continue
        if raw.endswith(":") and not raw.startswith(" ") and not raw.startswith("\t"):
            current = None
            continue
        if current and (raw.startswith("  ") or raw.startswith("\t")):
            name = raw.strip().split(":", 1)[0].strip()
            if name and name not in {"sdk", "flutter"}:
                sections[current].append(name)
    return sections


def find_pubspec(root: Path) -> Path | None:
    direct = root / "pubspec.yaml"
    if direct.is_file():
        return direct
    matches = list(root.glob("*/pubspec.yaml"))
    return matches[0] if matches else None


SDK_RE = re.compile(r"sdk:\s*[\"']?([^\"'\n]+)")
FLUTTER_SDK_RE = re.compile(r"flutter:\s*[\"']?([^\"'\n]+)")
