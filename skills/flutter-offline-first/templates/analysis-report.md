# Offline-first analysis

**Project:** `<name>`
**Command:** `/offline-analyze`
**Tools run:** `<scanners, flutter analyze, ...>`
**Tools skipped:** `<reason>`

## Executive summary

One paragraph: current architecture, whether the app is online-only, and the recommended next step.

## Current architecture

| Area | Finding | Evidence |
|---|---|---|
| SDK / platforms | | |
| State management | | |
| Network | | |
| Repositories | | |
| Local storage | | |
| Auth / tokens | | |
| Background work | | |

## Endpoint scope

| Operation | Class | Notes |
|---|---|---|
| `<GET /items>` | Cacheable read | |
| `<POST /items>` | Queueable write / Online-only | |

## Offline-readiness

| Category | Score | Evidence |
|---|---|---|
| Data locality | `NN/100` | |
| Write safety | `NN/100` | |
| Sync readiness | `NN/100` | |
| Conflict readiness | `NN/100` | |
| Auth safety | `NN/100` | |
| Platform coverage | `NN/100` | |
| Overall | `NN/100` | |

Scores come from confirmed evidence. If a scanner did not run, say so.

## Limitations

- ...

## Recommended next step

Run `/offline-plan`. Do not implement yet.
