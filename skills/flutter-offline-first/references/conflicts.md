# Conflict resolution

Pick a strategy from business rules and backend capability. Ask when the product rule is unclear.

## Strategies

| Strategy | Use when |
|---|---|
| Server wins | Server is authoritative; local edit can be replaced |
| Client wins | Offline edit must override, and the backend allows it |
| Last-write-wins | Backend provides a trusted version or timestamp |
| Field-level merge | Independent fields can combine safely |
| Manual | User must choose; keep both payloads |

## Rules

- Prefer server version, ETag, revision, or `If-Match`
- Device clocks are not a reliable authority
- If the API has no version field, say so and choose a conservative default, usually server wins for shared records
- Store conflict payloads until resolved
- Never silently drop a Failed or Conflict item

## Detection

A conflict exists when the server rejects a write because the remote record changed, or when a pull returns a newer remote version of a dirty local row.

## After resolution

Update the local row, clear or rewrite the queue item, and record the outcome in sync metadata.
