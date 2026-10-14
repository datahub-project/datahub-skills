---
name: using-datahub
description: |
  This skill provides routing guidance for all DataHub interaction skills. It is injected at session start and helps map user intent to the correct skill. Do not invoke this skill directly — it is loaded automatically.
---

# Using DataHub Skills

Use this guide to route the user's request to the appropriate DataHub catalog interaction skill.

---

## Skill Routing Table

| User Intent                                                                                                                         | Skill                    | Command                         |
| ----------------------------------------------------------------------------------------------------------------------------------- | ------------------------ | ------------------------------- |
| **Find or discover entities** (search, browse, filter, list)                                                                        | **Search**               | `/datahub-search`               |
| **Answer a question** about the catalog ("who owns X?", "how many X?")                                                              | **Search**               | `/datahub-search`               |
| **Update metadata** (descriptions, tags, glossary terms, ownership, deprecation)                                                    | **Enrich**               | `/datahub-enrich`               |
| **Explore lineage** (upstream, downstream, impact, root cause, dependencies)                                                        | **Lineage**              | `/datahub-lineage`              |
| **Investigate an observed ML data incident** (feature skew, replay, failed backfill, late events, freshness or deployment mismatch) | **ML incident response** | `/datahub-ml-incident-response` |
| **Data quality** (assertions, incidents, health checks)                                                                             | **Quality**              | `/datahub-quality`              |
| **Notifications** (subscribe to assertion failures, incidents)                                                                      | **Quality**              | `/datahub-quality`              |
| **Install CLI, authenticate, verify connection**                                                                                    | **Setup**                | `/datahub-setup`                |
| **Configure default scopes and profiles**                                                                                           | **Setup**                | `/datahub-setup`                |

---

## Disambiguation Rules

When the intent is ambiguous, use these rules:

### ML incident response vs. Lineage and Quality

- An observed ML data incident requiring affected assets, owner routing, remediation, validation, and rollback uses **ML incident response** (`/datahub-ml-incident-response`).
- General dependency or impact questions without incident evidence use **Lineage**.
- Assertion management and native incident operations use **Quality**. ML incident response may use Search and Lineage reads as supporting evidence, and hand off an authorized write to Quality or Enrich.

### "Tag" requests

- **All tag operations** (PII, sensitive, important, reviewed, team-x) → **Enrich** (general metadata)

### "Domain" requests

- **Filter search to a domain** → **Search** (scoped search)
- **Configure default domain** → **Setup** (profile configuration)

### "Quality" or "health" requests

- **Failing assertions, active incidents, health status** → **Quality**
- **Create assertions, run quality checks, raise incidents** → **Quality**
- **Subscribe to assertion failures or incidents** → **Quality**
- **Metadata quality/documentation/ownership coverage** → Use **Search** to gather the data and synthesize the answer

### Lineage vs. Search

- **"What feeds into X" / "what depends on X" / "impact of changing X"** → **Lineage**
- **"What dashboards use table X"** → **Lineage** (relationship traversal)
- **"Who owns X" / "what is X"** → **Search** (metadata lookup)

### Setup vs. other skills

- **"Set up" / "install" / "authenticate" / "verify connection"** → **Setup**
- **"Configure defaults" / "set default platform" / "create profile"** → **Setup**
- **"Check if DataHub is working"** → **Setup** (connectivity verification)

---

## CLI Attribution

When running `datahub` CLI commands, pass `-C skill=<name>` on the root command so usage can be attributed:

```bash
datahub -C skill=datahub-search search "revenue"
datahub -C skill=datahub-enrich graphql --query '...'
datahub -C skill=datahub-lineage lineage --urn "..."
```

Use the skill name from the YAML frontmatter. If `-C` is not recognized, omit it — the command works the same without it.

---

## Critical Rules

1. **Never guess the skill.** If the intent is genuinely ambiguous, ask the user to clarify.
2. **Use one primary skill per request.** ML incident response may compose Search and Lineage reads for its investigation; an authorized metadata or quality write is handed off to the corresponding specialized skill.
3. **Lineage is for lineage only** — not for general "what is this entity?" questions (that's Search).
4. **Search handles ad-hoc questions.** "Who owns X?" and "what columns does X have?" are Search questions, not Lineage.
5. **Enrich handles all metadata writes** — descriptions, tags, glossary terms, ownership, deprecation.
6. **Quality handles data quality** — assertions, incidents, health checks, subscriptions.
7. **Setup handles environment and configuration** — CLI install, auth, connectivity, default scopes.
