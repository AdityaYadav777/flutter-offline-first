# Approval

Show the plan and wait. Package installation and source edits happen only after explicit approval.

## Plan contents

1. Current architecture
2. Proposed offline-first architecture
3. Recommended database and alternatives
4. Feature scope: cache-only, queueable, online-only
5. Required dependencies
6. Files to create
7. Files to modify
8. Existing features affected
9. Migration risks
10. Implementation stages

## Gates

1. Approve analysis, or request more inspection
2. Approve database and scope
3. Approve files, dependencies, and stages
4. Approve each implementation slice
5. Approve destructive steps: data import, logout wipe, schema rewrite

## Not approval

- "Make it offline"
- "Looks interesting"
- "Continue"
- Silence after the report

## Approval examples

- "Approve the plan. Use Drift. Start with orders read + outbox."
- "Yes, install the listed packages and implement slice 1."

If approval is partial, implement only the approved slice.
