# Schema

For the default Drift implementation, design tables from the actual models. Do not invent unused entities.

## Business tables

Each synced entity table should usually include:

- Local ID (client UUID)
- Server ID, nullable until first successful sync
- Business fields
- `createdAt` / `updatedAt` in UTC
- `deletedAt` or tombstone flag when deletes sync
- Local dirty/sync state when useful for UI

Store relationships with foreign keys when the data is relational.

## Sync queue

| Column | Purpose |
|---|---|
| operationId | Unique ID and idempotency key |
| entityType | Table or domain name |
| entityId | Local entity ID |
| operationType | create, update, delete, upload |
| payload | JSON body needed to replay the call |
| retryCount | Attempts so far |
| status | Pending, Processing, Synced, Failed, Conflict |
| createdAt | Queue time |
| lastAttemptAt | Last try |
| lastError | Redacted error text |

## Sync metadata

- Last successful sync time
- Current sync status
- Server cursor, version, or page token when the API has one
- Last sync error, redacted

## Transactions

Any operation that changes a business row and its queue entry must use one database transaction.

## Coalescing

- Repeated updates for the same unsynced entity may collapse to the latest payload
- Delete after unsynced create can drop both remote calls and remove the local row, or keep a tombstone if the create may already have reached the server
- Preserve create → update → delete order per entity when earlier operations may already be in flight

## Migrations

Bump schema version. Describe additive steps. Never drop user data as the default upgrade path. Test upgrade from the previous local schema.
