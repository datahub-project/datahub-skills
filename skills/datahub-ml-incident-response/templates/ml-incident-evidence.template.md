# ML incident evidence report

## Incident

| Field                     | Value                                                                                       |
| ------------------------- | ------------------------------------------------------------------------------------------- |
| Type                      | `<freshness, desync, replay, partial-backfill, late-event, stale-lineage, or unclassified>` |
| Confidence                | `<verified, degraded, or incomplete>`                                                       |
| Affected event-time range | `<start to end>`                                                                            |
| Source evidence           | `<redacted excerpt or protected source reference>`                                          |

**Observed at / timezone:** `<timestamp and timezone>`

**Comparison identity:** `<entity reference, feature version, window, as-of time, and tolerance; or not applicable>`

## Verified DataHub context

| Asset     | URN              | Type                                | Owner                | Hop   | Evidence                                    |
| --------- | ---------------- | ----------------------------------- | -------------------- | ----- | ------------------------------------------- |
| `<asset>` | `<verified URN>` | `<dataset, feature, model, or job>` | `<owner or missing>` | `<n>` | `<schema, lineage, or deployment evidence>` |

## What breaks and why

1. `<asset>` - `<failure mode and supporting evidence>`
2. `<asset>` - `<failure mode and supporting evidence>`

**Incomplete or stale evidence:** `<none, or what must be re-read before a conclusion>`

**Graph coverage:** `<requested direction/depth/entity budget, returned count, caps/truncation, and remaining frontier>`

**Verified serving state:** `<deployment evidence and observation time, or unverified>`

## Remediation and controlled resume

- **Fix first:** `<bounded remediation>`
- **Owner route:** `<team or missing-owner escalation>`
- **Validate:** `<specific verification>`
- **Rollback:** `<reversal or publication pause>`
- **Resume only when:** `<objective condition>`

## Dry-run writeback

```json
{
  "dry_run": true,
  "target": "<DataHub entity or GitHub issue>",
  "incident_type": "<type>",
  "verified_urns": ["<URN>"],
  "owner_route": ["<owner>"],
  "remediation": "<bounded fix>",
  "validation": ["<check>"],
  "rollback": "<condition>"
}
```

This JSON is a report envelope, not a DataHub or GitHub API request. Do not submit it to a mutation endpoint or rely on `dry_run` to prevent a write. For an authorized live write, preview a separate exact API payload with its verified target, deployment tier, operation, rollback, and post-write checks; use the specialized tools only within that authorization.
