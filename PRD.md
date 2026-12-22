# Product Requirements Document (PRD)
## Flutter Offline-First Migration Skill

**Product Name:** Flutter Offline-First Migration Skill  
**Version:** 1.1  
**Product Type:** AI-powered developer skill  
**Target Platforms:** Cursor, Claude Code, Codex, GitHub Copilot, Windsurf, Antigravity, Gemini CLI, Continue, OpenCode, and other Agent Skills IDEs  
**Primary Technology:** Flutter / Dart  
**Default Database Recommendation:** Drift (SQLite)

---

## 1. Product Overview

The Flutter Offline-First Migration Skill analyzes existing Flutter applications and incrementally upgrades them to an offline-first architecture.

The skill is the operator. The Flutter app is the runtime product. The skill understands the existing codebase before proposing architectural changes, evaluates architecture, state management, API integration, data models, repositories, and dependencies, then recommends a local database and sync strategy.

**Critical requirement:** The skill must never modify existing source code, install packages, or change project architecture without explicit user approval.

**Product principle:** Analyze first → Recommend → Ask → Plan → Get approval → Implement one slice → Test → Report.

---

## 2. Product Objectives

1. Convert existing Flutter applications into offline-first applications, one approved slice at a time.
2. Preserve existing application functionality and UI.
3. Analyze existing architecture before implementation.
4. Recommend suitable local database packages from project evidence.
5. Implement local-first data access.
6. Synchronize local and remote data reliably.
7. Support offline CRUD operations.
8. Handle network failures and synchronization conflicts.
9. Minimize unnecessary code modifications.
10. Provide production-ready implementation and testing.
11. Install into every supported IDE with one command.

---

## 3. Target Users

- Flutter developers
- Senior Flutter engineers
- Developers maintaining existing Flutter applications
- Teams upgrading online-only applications
- Developers using AI coding assistants

---

## 4. Core Functional Requirements

### FR-00: One-click install

The skill must install with one command into all detected Agent Skills IDEs.

```bash
npx skills add AdityaYadav777/flutter-offline-first --skill flutter-offline-first -g --agent '*' -y --copy
npx flutter-offline-skill
```

A Python fallback installer must exist for machines without Node. The agent must not claim the IDE installed the skill automatically.

### FR-01: Existing codebase analysis

The skill must scan the Flutter project before suggesting changes and identify SDK versions, architecture, state management, API packages, repositories, local storage, models, auth, endpoints, error handling, and background work.

**Expected output:** analysis report with current architecture, limitations, endpoint classification, and offline-readiness scores.

Default command: `/offline-analyze`. Analyze mode writes no app source.

### FR-02: Database package recommendation

Evaluate packages from actual requirements.

| Package | Recommended usage |
|---|---|
| Drift | Relational business data, transactions, complex queries, web |
| hive_ce | Simple keyed cache; maintained Hive continuation |
| hive / isar | Existing apps only; do not start new work on unmaintained packages |
| isar_community | Existing Isar apps |
| ObjectBox | High-performance object persistence, no web |
| sqflite | Existing mobile-only SQL apps |
| sembast | Pure Dart document store |
| shared_preferences | Application settings only |
| flutter_secure_storage | Tokens and secrets |

Default recommendation: Drift. The user must select or approve the database before implementation. If a local store already holds business data, reuse or import it. Do not introduce a second source of truth without a migration plan.

### FR-03: Architecture proposal

Presentation → existing state management → repository → local database / remote API → sync engine.

Adapt to the existing project. The reference `lib/core` + `lib/features` tree is not a mandatory rewrite.

### FR-04: User approval workflow

Before changes, present current architecture, proposed architecture, database, dependencies, files to create, files to modify, affected features, risks, and stages. Require explicit approval of the written plan. Partial approval implements only the approved slice.

### FR-04b: Scope selection

Classify features as cache-only, queueable writes, online-only, or out of scope. Default first slice is one feature. Login, payments, OTP, and similar operations stay online-only unless the user decides otherwise.

### FR-05: Local-first data access

Read local data immediately, display cache without internet, refresh from the API when appropriate, persist successful responses, and update UI through the existing state-management solution. Show stale/offline state when refresh fails.

### FR-06: Offline CRUD

Support create, read, update, and delete offline. Persist modifications locally. Record pending operations as Pending, Processing, Synced, Failed, or Conflict. Use client UUIDs, nullable server IDs, tombstones for deletes, and per-entity operation order.

### FR-07: Synchronization engine

Detect connectivity restoration, process pending operations, retry temporary failures, prevent duplicate submissions with idempotency keys, keep required order, recover Processing items after interruption, and support automatic plus manual sync. Never mark Synced without server confirmation. Use a single-flight lock.

### FR-08: Conflict resolution

Support server wins, client wins, last-write-wins, field-level merge, and manual resolution. Choose from business rules and backend capability. Prefer version, ETag, or `If-Match`. Do not treat client timestamps as sufficient.

### FR-09: Network and error handling

Handle no internet, slow network, timeout, server errors, auth expiry, refresh failure, partial sync, duplicate requests, and app termination during sync. Keep showing local data when remote requests fail.

### FR-10: Background synchronization

Evaluate Android, iOS, desktop, and web separately. Support foreground, manual, resume, and OS-permitted background sync. Do not assume periodic execution is guaranteed.

### FR-11: Media, auth, and accounts

Queue attachment uploads separately. Keep tokens in secure storage. Pause sync on refresh failure. Apply the approved logout and account-switch policy.

### FR-12: Existing local data migration

Detect existing Hive/Isar/sqflite/Drift data, propose import, preserve data, and keep a backup until the user confirms.

---

## 5. Implementation Workflow

1. Discovery: scan, analyze, report
2. Technology selection: compare databases, user selects
3. Scope selection: classify operations
4. Architecture design: schema, repositories, sync flow
5. Approval: dependencies, files, risks
6. Implementation: one slice at a time
7. Verification: analyze, tests, offline CRUD, sync, existing behavior
8. Final report: files, results, limitations, rollback

Commands: `/offline-analyze`, `/offline-plan`, `/offline-implement`, `/offline-audit`, `/offline-test`, `/offline-status`, `/offline-rollback`.

---

## 6. Proposed Technical Architecture

Reference structure only:

```text
lib/
├── core/database|network|sync|errors
├── features/feature_name/data|domain|presentation
└── main.dart
```

---

## 7. Database Design Requirements

Business tables store entities, relationships, local IDs, server IDs, and timestamps. Sync queue stores operation ID, entity type, entity ID, operation type, payload, retry count, status, timestamps, and error details. Sync metadata stores last success, status, cursor/version, and last error. Business writes and queue writes share a transaction.

---

## 8. Non-Functional Requirements

Cached data displays without waiting for the API. Avoid unnecessary DB work, paginate large sets, and keep heavy work off the UI isolate. Persist pending changes across restarts. Do not store secrets in ordinary tables. Follow existing conventions. Keep DB and sync layers testable.

---

## 9. Testing Requirements

Cover offline open, offline CRUD, restore sync, crash recovery, timeout, duplicate sync, token expiry, conflicts, fresh install offline, schema migration, delete-after-update, Processing recovery, logout policy, and fresh install online.

Skill checks: analyze writes nothing, non-Flutter folders are rejected, implementation waits for approval, installer copies `SKILL.md`.

---

## 10. Constraints and Safety Rules

1. Never rewrite the complete application unnecessarily.
2. Never replace existing state management without approval.
3. Never change backend API contracts without approval.
4. Never install unapproved dependencies.
5. Never delete existing database data during migration.
6. Never overwrite existing files without understanding their purpose.
7. Never assume all API operations can be queued offline.
8. Never claim successful synchronization without server confirmation.
9. Never expose sensitive information in logs.
10. Always provide a change summary.
11. Never queue online-only operations such as login or payments.
12. Never use device timestamps as the only conflict authority.
13. Never promise guaranteed periodic background execution.

---

## 11. Acceptance Criteria

The skill is complete when it analyzes a Flutter project, identifies architecture, recommends a database, waits for approval, implements incrementally, preserves functionality, supports offline CRUD and recoverable sync, handles conflicts and network failures, verifies with tests, produces a migration report, and installs with one npx command into supported IDEs.

---

## 12. Expected Final Deliverable

1. Existing architecture analysis
2. Database selection report
3. Proposed offline-first architecture
4. Approved implementation plan
5. Modified and created files
6. Dependency changes
7. Database schema and migrations
8. Synchronization implementation
9. Test results
10. Final migration and rollback report
11. One-click IDE install path

The AI agent must behave as a senior Flutter architect and migration engineer, not an autonomous code modifier.
