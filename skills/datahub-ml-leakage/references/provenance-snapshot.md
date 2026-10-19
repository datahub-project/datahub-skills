# Provenance Snapshot Contract

The evaluator consumes normalized evidence, not raw DataHub CLI output. Acquire and validate the model, feature associations, column edges, and field labels first. Never invent an edge or set a completeness flag because no results were returned.

## Input

```json
{
  "policy": {
    "forbidden_tags": ["urn:li:tag:post_outcome"],
    "forbidden_terms": [],
    "max_hops": 6
  },
  "provenance_complete": true,
  "roots": {
    "urn:li:mlFeature:customer_score": [
      "urn:li:schemaField:(urn:li:dataset:(urn:li:dataPlatform:test,features,PROD),score)"
    ]
  },
  "nodes": {
    "urn:li:schemaField:(urn:li:dataset:(urn:li:dataPlatform:test,features,PROD),score)": {
      "labels_resolved": true,
      "upstreams_resolved": true,
      "tags": [],
      "terms": [],
      "upstreams": []
    }
  }
}
```

This synthetic example represents an explicitly verified source leaf. It is not evidence about a real model.

## Acquisition obligations

- Set `provenance_complete` to `true` only when every model feature and its column-level sources were acquired. Missing features, dataset-only sources, pagination gaps, denied reads, and timeouts cannot establish completeness.
- Key `roots` by actual `mlFeature` URNs and list their source `schemaField` URNs. An empty root map or feature with no sources blocks.
- Key `nodes` by `schemaField` URN. `upstreams` lists immediate upstream fields, not datasets or downstream edges. Resolve labels and upstream edges independently.
- Set `labels_resolved` to `true` only after both field tags and glossary terms are known. Use empty arrays only for a successful read with no labels.
- Set `upstreams_resolved` to `true` only when column-level acquisition is complete. An empty `upstreams` list then asserts a verified source leaf. An absent aspect alone does not prove a leaf. If a response was capped or paginated, finish acquisition or leave this flag false.
- Resolve policy identifiers before evaluation. Use full tag and glossary-term URNs. Dataset-level tags may be reported as context, but must not be copied onto field nodes.
- Keep the original responses for review. The helper checks identifier prefixes and data shapes, but cannot verify catalog authenticity or whether completeness flags are truthful.

## Evaluation and output

```bash
python3 <skill-directory>/scripts/evaluate_provenance.py < snapshot.json
```

Hop zero is a source field. Breadth-first traversal retains one deterministic shortest field path per feature and finding. It does not enumerate all alternative paths through a diamond. Shared upstream nodes remain attributable to each feature. Cycles terminate through visited-node tracking.

The JSON report contains `verdict`, `reason_code`, and `findings`. Each graph finding includes `feature` and `path`; violations include matching `labels`, and hop truncations include the `unexplored` field. Findings are retained even when another failure has higher summary precedence. Normal graph results also report unique `visited_count` and `max_hop_reached`.

| Exit | Meaning                                                                          |
| ---- | -------------------------------------------------------------------------------- |
| `0`  | `approved` / `NO_VIOLATION`: all reachable evidence within the bound is resolved |
| `1`  | `blocked`: leakage, incomplete lineage, or unexplored nodes beyond the hop bound |
| `2`  | `blocked` / `INVALID_INPUT`, or `unusable` / `POLICY_EMPTY`                      |

Treat missing output, a process failure, or any nonzero exit as non-approval. Do not parse the presence of an empty findings array as approval: an empty policy also has no findings.

## Write boundary

The evaluator has no write-back function, approval flag, network client, or mutation command. Extra descriptive fields do not affect its verdict. Report the result before proposing catalog changes. Exact mutations and explicit approval remain required by Step 7; mutation success or failure must not change the verdict.

## Offline verification

From the repository root:

```bash
python3 -m unittest discover -s tests -p 'test_ml_leakage.py' -v
```

These tests exercise the evaluator. They do not validate live DataHub acquisition, agent routing, or whether an agent follows the approval instructions.
