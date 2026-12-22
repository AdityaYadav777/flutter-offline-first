<div align="center">

# Flutter Offline-First Migration Skill

**Analyze an existing Flutter app and migrate it to offline-first architecture with Drift, local cache, outbox sync, and conflict handling.**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Flutter](https://img.shields.io/badge/Flutter-Dart-02569B?logo=flutter&logoColor=white)](https://flutter.dev)
[![Database](https://img.shields.io/badge/Default%20DB-Drift%20SQLite-0175C2)](https://drift.simonbinder.eu)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-Cursor%20%7C%20Claude%20Code-111111)](https://agentskills.io)
[![Version](https://img.shields.io/badge/version-1.1.0-blue.svg)](PRD.md)

One-click install for Cursor, Claude Code, Codex, GitHub Copilot, Windsurf, Antigravity, Gemini CLI, and other Agent Skills IDEs.

```bash
npx skills add AdityaYadav777/flutter-offline-first --skill flutter-offline-first -g --agent '*' -y --copy
```

</div>

---

## Table of contents

- [What is the Flutter Offline-First Migration Skill?](#what-is-the-flutter-offline-first-migration-skill)
- [Why use this Flutter offline-first skill?](#why-use-this-flutter-offline-first-skill)
- [One-click install for all IDEs](#one-click-install-for-all-ides)
- [Quick start](#quick-start)
- [Commands](#commands)
- [How the offline-first migration works](#how-the-offline-first-migration-works)
- [Supported Flutter local databases](#supported-flutter-local-databases)
- [Features](#features)
- [Safety rules](#safety-rules)
- [Project scanners](#project-scanners)
- [Repository layout](#repository-layout)
- [FAQ](#faq)
- [License](#license)

---

## What is the Flutter Offline-First Migration Skill?

The **Flutter Offline-First Migration Skill** is an AI agent skill for Flutter and Dart projects. It inspects your current architecture, state management, API layer, and local storage, then upgrades the app to an **offline-first Flutter architecture**.

The skill behaves like a senior Flutter architect:

1. Analyze the existing codebase
2. Recommend a local database and sync strategy
3. Ask for approval
4. Implement one feature slice at a time
5. Test offline CRUD, sync recovery, and existing UI behavior

It is built for developers who want a Flutter app to **work without internet**, keep a **local cache**, queue writes, and **sync with a backend API**.

> Analyze first. Recommend. Ask. Plan. Get approval. Implement. Test. Report.

---

## Why use this Flutter offline-first skill?

Most Flutter apps fetch data from the network on every screen. When the device is offline, the UI waits, fails, or shows an empty state.

This skill helps you move to a local-first model:

- Show cached business data immediately
- Save create, update, and delete actions while offline
- Sync pending operations when connectivity returns
- Recover if the app closes during synchronization
- Keep the current UI, routes, and state management unless you approve a change

Default local database: **Drift (SQLite)**.

---

## One-click install for all IDEs

Install the skill globally for every detected Agent Skills IDE:

```bash
npx skills add AdityaYadav777/flutter-offline-first --skill flutter-offline-first -g --agent '*' -y --copy
```

This installs `flutter-offline-first` from [AdityaYadav777/flutter-offline-first](https://github.com/AdityaYadav777/flutter-offline-first) for Cursor, Claude Code, Codex, GitHub Copilot, Windsurf, Antigravity, Gemini CLI, Continue, OpenCode, and the shared `.agents/skills` path.

From a local clone:

```bash
npx skills add . --skill flutter-offline-first -g --agent '*' -y --copy
npx flutter-offline-skill
```

Restart the IDE, or start a new agent chat, after installing.

### Other install options

```bash
npx flutter-offline-skill --project .
npx flutter-offline-skill --project-only --project .
npx flutter-offline-skill --dry-run
npx flutter-offline-skill --list
npx flutter-offline-skill --uninstall
npx flutter-offline-skill --fallback
```

Python fallback when Node.js is unavailable:

```bash
python3 install.py
```

Windows:

```bat
install.cmd
```

```powershell
py -3 install.py
```

Run the installer yourself. An AI agent should not claim the IDE installed the skill automatically.

---

## Quick start

1. Install the skill with the GitHub command above.
2. Open your Flutter project in Cursor, Claude Code, or another supported IDE.
3. Start a new agent chat.
4. Run:

```text
Analyze this Flutter app for offline-first with /offline-analyze
```

The default command is analysis only. Packages stay uninstalled and source files stay unchanged until you approve a written plan.

---

## Commands

| Command | What it does | Changes code? |
|---|---|---|
| `/offline-analyze` | Scan the Flutter app and write an offline-readiness report. Default command. | No |
| `/offline-plan` | Recommend a database, scope, schema, files, and migration risks. | No |
| `/offline-implement` | Implement the approved offline-first plan, one feature slice at a time. | Yes, after approval |
| `/offline-audit` | Review an existing cache, local database, or sync layer. | No |
| `/offline-test` | Add and run offline CRUD and sync tests. | Tests only, after approval |
| `/offline-status` | Resume from `.offline-first/session.json`. | No |
| `/offline-rollback` | Revert a staged migration. | Yes, after approval |

---

## How the offline-first migration works

The skill follows a gated workflow. Analysis and planning stay read-only. Code changes start only after you approve the written plan.

```mermaid
flowchart TD
    A[Open Flutter project] --> B{pubspec.yaml found?}
    B -->|No| C[Stop: not a Flutter project]
    B -->|Yes| D["/offline-analyze"]
    D --> E[Scan architecture, APIs, storage, auth]
    E --> F[Write readiness report]
    F --> G["/offline-plan"]
    G --> H[Recommend database]
    H --> I[Classify cache-only, queueable, online-only]
    I --> J[Show files, risks, and stages]
    J --> K{Plan approved?}
    K -->|No| G
    K -->|Yes| L["/offline-implement slice 1"]
    L --> M[Local DB + local-first reads]
    M --> N[Outbox writes + sync engine]
    N --> O["/offline-test"]
    O --> P{Slice verified?}
    P -->|No| L
    P -->|Yes| Q[Final report + rollback notes]
    Q --> R{More features?}
    R -->|Yes| L
    R -->|No| S[Done]
```

| Phase | Result |
|---|---|
| Discovery | Architecture, APIs, storage, auth, and readiness scores |
| Technology selection | Drift by default, or a better fit for the current project |
| Scope selection | Cache-only reads, queueable writes, and online-only operations |
| Approval | Dependencies, files, risks, and stages shown before any edit |
| Implementation | Local-first reads, outbox writes, and recoverable sync |
| Verification | Offline CRUD, reconnect sync, crash recovery, and existing UI checks |

After migration, the Flutter app uses this runtime flow:

```mermaid
flowchart LR
    UI[Presentation / UI] --> SM[Existing state management]
    SM --> R[Repository]
    R --> LDB[(Local database)]
    R --> API[Remote API]
    LDB --> Q[(Sync queue)]
    Q --> SE[Sync engine]
    SE --> API
    API --> SE
    SE --> LDB
    NET[Connectivity] --> SE
    LDB --> SM
```

1. The UI reads cached business data from the local database immediately.
2. When online, the repository refreshes from the API and saves the response locally.
3. Offline writes update local rows and enqueue a pending operation in the same transaction.
4. The sync engine pushes the queue when connectivity returns and marks a record synced only after server confirmation.
5. If the network fails, the UI keeps showing local data.

The skill adapts to Riverpod, Bloc, Provider, GetX, Dio, `http`, GraphQL, Firebase, and Supabase. It extends the current project structure and keeps the existing layout.

---

## Supported Flutter local databases

| Package | Best for |
|---|---|
| **Drift** | Relational business data, queries, transactions, migrations, and web |
| **hive_ce** | Simple keyed cache and lightweight local storage |
| **sqflite** | Existing mobile-only SQL apps |
| **isar_community** | Apps that already use Isar |
| **ObjectBox** | High-performance object persistence when web support is not required |
| **sembast** | Pure Dart document storage |
| **shared_preferences** | App settings only |
| **flutter_secure_storage** | Access tokens, refresh tokens, and secrets |

The skill recommends a database from project evidence. You must approve the choice before implementation.

---

## Features

- Flutter project analysis for architecture, state management, APIs, auth, and storage
- Offline-readiness scores backed by file evidence
- Local-first reads: show cached data before waiting for the network
- Offline CRUD with a durable sync queue
- Status tracking: Pending, Processing, Synced, Failed, Conflict
- Retry, idempotency, and crash recovery for interrupted sync
- Conflict strategies: server wins, client wins, last-write-wins, field merge, and manual review
- Connectivity restore, app resume, and manual sync
- Preservation of existing UI and state management
- Test scenarios for offline use, reconnect, timeout, duplicate sync, and token expiry
- Rollback notes after each migration slice

---

## Safety rules

The skill requires explicit approval before it:

- Modifies source code, installs packages, or changes architecture
- Deletes existing local data during migration
- Stores auth tokens anywhere except secure storage
- Queues login, payment, OTP, or other online-only operations
- Marks a record as synced, which happens only after server confirmation
- Describes background execution as guaranteed on Android, iOS, desktop, or web

Background sync is best-effort. Manual sync and cached reads remain available when the network fails.

---

## Project scanners

These Python helpers produce leads for the agent. They are analysis aids, not a certification.

```bash
python skills/flutter-offline-first/scripts/scan_project.py <project-root>
python skills/flutter-offline-first/scripts/scan_storage.py <project-root>
python skills/flutter-offline-first/scripts/self_check.py
```

On Windows, use `py -3` if `python` is not on PATH.

---

## Repository layout

```text
skills/flutter-offline-first/   Agent skill copied into each IDE
bin/cli.mjs                     npx one-click installer
install.py                      Python fallback installer
PRD.md                          Product requirements
README.md                       Project documentation
```

Read [PRD.md](PRD.md) for the full product requirements.

---

## FAQ

### How do I make a Flutter app offline-first?

Install this skill, open the Flutter project, and run `/offline-analyze`. Review the report, approve a plan, then implement one feature at a time with local storage and sync.

### What is the best local database for Flutter offline-first apps?

For structured business data, queries, and migrations, **Drift** is the default recommendation. If the app already uses Hive, Isar, or sqflite, the skill evaluates that store first.

### Does this work with Cursor and Claude Code?

Yes. The skill follows the Agent Skills format and installs into Cursor, Claude Code, Codex, GitHub Copilot, Windsurf, and other compatible IDEs with one `npx` command.

### Will the skill rewrite my Flutter application?

The skill analyzes the current architecture first, preserves UI and state management, and implements only the slice you approve.

### Can users create and edit records while offline?

Yes, for operations you approve as queueable. Those writes are stored locally and synchronized when the device is online. Login, payments, and similar actions stay online-only unless you decide otherwise.

### How do I uninstall the skill?

```bash
npx skills remove flutter-offline-first -g
```

---

## License

This project is licensed under the [MIT License](LICENSE).

---

<div align="center">

**Flutter offline-first skill for local cache, Drift, sync, and AI coding agents.**

If this project helps, star the repository and share it with Flutter teams migrating online-only apps.

</div>
