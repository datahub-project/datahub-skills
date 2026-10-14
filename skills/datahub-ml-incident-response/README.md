# DataHub ML Incident Response

Investigate ML data incidents with verified DataHub metadata and lineage, then prepare a safe, owner-ready remediation.

## What it does

1. Classifies six common ML incidents: freshness, feature desync, duplicate replay, partial backfill, late events, and stale lineage.
2. Verifies entity URNs, reads bounded downstream lineage, and enriches the graph with schema and ownership evidence.
3. Explains the specific model, feature, and transformation impact.
4. Produces remediation, validation, rollback, and a dry-run report envelope that must not be sent directly to an API.
5. Previews requested live operations and hands off to DataHub Quality or Enrich only within explicit authorization for the verified target and operation.

## Usage

```text
/datahub-ml-incident-response payment authorizations are 132 minutes late
/datahub-ml-incident-response offline velocity is 18 but online is 7
/datahub-ml-incident-response the pipeline serves fraud_risk_v3 but the catalog says v2
```
