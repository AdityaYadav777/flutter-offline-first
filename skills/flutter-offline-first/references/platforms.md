# Platforms

Match sync promises to the OS.

| Platform | Local DB | Foreground sync | Background sync |
|---|---|---|---|
| Android | Yes | Yes | Best-effort with WorkManager or equivalent |
| iOS | Yes | Yes | Best-effort; OS decides when work runs |
| Windows / macOS / Linux | Yes | Yes | Usually resume/manual only |
| Web | Drift wasm or hive_ce | Yes | Do not promise background sync |

## Rules

- Periodic execution is never guaranteed
- Always keep a manual Sync action
- Run a sync attempt on resume when online
- Request only the platform permissions and background modes the approved plan needs
- On web, account for storage quotas and private-mode limits
- Keep database work off the UI isolate when the package supports it

## Packages

Evaluate existing project packages first. Common options: `connectivity_plus`, `workmanager`. Add them only after approval.
