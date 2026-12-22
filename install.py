#!/usr/bin/env python3
"""Install Flutter Offline-First into supported IDE skill directories."""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

SKILL_NAME = "flutter-offline-first"
IGNORE_NAMES = {".git", "__pycache__", ".DS_Store", ".gitignore", "node_modules"}

GLOBAL_TARGETS = [
    ("Cursor", Path.home() / ".cursor" / "skills"),
    ("Claude Code", Path.home() / ".claude" / "skills"),
    ("Agent Skills / Codex / Antigravity App", Path.home() / ".agents" / "skills"),
    ("OpenAI Codex", Path.home() / ".codex" / "skills"),
    ("GitHub Copilot / VS Code", Path.home() / ".copilot" / "skills"),
    ("Antigravity canonical", Path.home() / ".gemini" / "config" / "skills"),
    ("Antigravity IDE legacy", Path.home() / ".gemini" / "antigravity" / "skills"),
    ("Antigravity CLI", Path.home() / ".gemini" / "antigravity-cli" / "skills"),
    ("Gemini CLI", Path.home() / ".gemini" / "skills"),
    ("Windsurf", Path.home() / ".windsurf" / "skills"),
    ("Windsurf / Codeium", Path.home() / ".codeium" / "windsurf" / "skills"),
    ("Devin / Windsurf", Path.home() / ".config" / "devin" / "skills"),
    ("Continue", Path.home() / ".continue" / "skills"),
    ("OpenCode", Path.home() / ".config" / "opencode" / "skills"),
    ("Cline / shared agents", Path.home() / ".agents" / "skills"),
    ("Kiro", Path.home() / ".kiro" / "skills"),
    ("Trae", Path.home() / ".trae" / "skills"),
    ("Roo Code", Path.home() / ".roo" / "skills"),
    ("Goose", Path.home() / ".config" / "goose" / "skills"),
]

PROJECT_TARGETS = [
    ("Cursor", Path(".cursor") / "skills"),
    ("Claude Code", Path(".claude") / "skills"),
    ("Agent Skills / Antigravity / Codex", Path(".agents") / "skills"),
    ("OpenAI Codex", Path(".codex") / "skills"),
    ("GitHub Copilot / VS Code", Path(".github") / "skills"),
    ("Windsurf", Path(".windsurf") / "skills"),
    ("Gemini / Antigravity extra", Path(".gemini") / "skills"),
]


def repo_root() -> Path:
    return Path(__file__).resolve().parent


def skill_root() -> Path:
    root = repo_root() / "skills" / SKILL_NAME
    if not (root / "SKILL.md").is_file():
        raise SystemExit(f"SKILL.md not found at {root}")
    return root


def ignore_copy(_directory: str, names: list[str]) -> set[str]:
    skipped = set()
    for name in names:
        if name in IGNORE_NAMES or name.endswith(".pyc"):
            skipped.add(name)
    return skipped


def copy_skill(src: Path, dest: Path) -> str:
    src = src.resolve()
    dest_resolved = dest.resolve() if dest.exists() else dest
    if src == dest_resolved:
        return "skipped-source"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() or dest.is_symlink():
        if dest.is_dir() and not dest.is_symlink():
            shutil.rmtree(dest)
        else:
            dest.unlink()
    shutil.copytree(src, dest, ignore=ignore_copy)
    if not (dest / "SKILL.md").is_file():
        raise SystemExit(f"Install failed, SKILL.md missing at {dest}")
    return "installed"


def remove_skill(dest: Path) -> str:
    if not dest.exists() and not dest.is_symlink():
        return "missing"
    if dest.is_dir() and not dest.is_symlink():
        shutil.rmtree(dest)
    else:
        dest.unlink()
    return "removed"


def install_project_adapters(src: Path, project: Path) -> list[tuple[str, Path, str]]:
    results = []
    cursor_rule_src = src / "adapters" / "cursor.mdc"
    if cursor_rule_src.is_file():
        dest = project / ".cursor" / "rules" / f"{SKILL_NAME}.mdc"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(cursor_rule_src, dest)
        results.append(("Cursor rule", dest, "installed"))
    copilot_src = src / "adapters" / "copilot-instructions.md"
    if copilot_src.is_file():
        dest = project / ".github" / "copilot-instructions.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            existing = dest.read_text(encoding="utf-8")
            incoming = copilot_src.read_text(encoding="utf-8")
            if incoming.strip() not in existing:
                dest.write_text(existing.rstrip() + "\n\n" + incoming, encoding="utf-8")
                results.append(("Copilot instructions", dest, "updated"))
            else:
                results.append(("Copilot instructions", dest, "already-present"))
        else:
            shutil.copy2(copilot_src, dest)
            results.append(("Copilot instructions", dest, "installed"))
    return results


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Install Flutter Offline-First into supported IDE skill folders."
    )
    parser.add_argument("--project", nargs="?", const=".", help="Also install into a project.")
    parser.add_argument("--project-only", action="store_true", help="Install only into the project.")
    parser.add_argument("--uninstall", action="store_true", help="Remove the skill from the same folders.")
    parser.add_argument("--dry-run", action="store_true", help="Print target folders without copying.")
    parser.add_argument("--list", action="store_true", help="List install targets and exit.")
    return parser.parse_args(argv)


def collect_targets(args: argparse.Namespace) -> list[tuple[str, Path]]:
    targets: list[tuple[str, Path]] = []
    seen: set[Path] = set()
    source_targets = []
    if not args.project_only:
        source_targets.extend(GLOBAL_TARGETS)
    if args.project is not None or args.project_only:
        project = Path(args.project or ".").resolve()
        for label, relative in PROJECT_TARGETS:
            source_targets.append((f"{label} project", project / relative))
    for label, root in source_targets:
        resolved = (root / SKILL_NAME)
        key = resolved if not resolved.exists() else resolved.resolve()
        if key in seen:
            continue
        seen.add(key)
        targets.append((label, root))
    return targets


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    src = skill_root()
    targets = collect_targets(args)

    if args.list:
        for label, root in targets:
            print(f"{label}: {root / SKILL_NAME}")
        return 0

    print("Flutter Offline-First installer")
    print(f"Source: {src}")
    print(f"Mode: {'uninstall' if args.uninstall else 'install'}{' (dry-run)' if args.dry_run else ''}")
    print()

    failures = 0
    for label, root in targets:
        dest = root / SKILL_NAME
        if args.dry_run:
            print(f"[dry-run] {label}: {dest}")
            continue
        try:
            status = remove_skill(dest) if args.uninstall else copy_skill(src, dest)
            print(f"[{status}] {label}: {dest}")
        except OSError as exc:
            failures += 1
            print(f"[error] {label}: {dest} ({exc})")

    if args.project is not None or args.project_only:
        project = Path(args.project or ".").resolve()
        rule = project / ".cursor" / "rules" / f"{SKILL_NAME}.mdc"
        if args.dry_run:
            print(f"[dry-run] Cursor rule: {rule}")
        elif args.uninstall:
            status = remove_skill(rule) if rule.exists() else "missing"
            print(f"[{status}] Cursor rule: {rule}")
        else:
            for label, dest, status in install_project_adapters(src, project):
                print(f"[{status}] {label}: {dest}")

    print()
    if failures:
        print(f"Finished with {failures} error(s).")
        return 1
    if args.uninstall:
        print("Uninstall complete. Restart the IDE if the skill is still listed.")
    else:
        print("Install complete. Restart the IDE or start a new agent chat so it can discover the skill.")
        print("Then open a Flutter project and run /offline-analyze.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
