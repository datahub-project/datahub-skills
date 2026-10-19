"""Evaluate an acquired column-provenance snapshot without network or write access."""

import json
import sys
from collections import deque


def _urns(value, prefix):
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item.startswith(prefix) or item == prefix
        for item in value
    ):
        raise ValueError(f"expected a list of {prefix} URNs")
    return sorted(set(value))


def _finding(reason, feature=None, path=None, **details):
    return {"reason_code": reason, "feature": feature, "path": path or [], **details}


def evaluate(snapshot):
    """Return a stable verdict; completeness is asserted by the acquisition layer."""
    try:
        return _evaluate(snapshot)
    except (ValueError, TypeError, KeyError) as exc:
        return {
            "verdict": "blocked",
            "reason_code": "INVALID_INPUT",
            "findings": [_finding("INVALID_INPUT", detail=str(exc))],
        }


def _evaluate(snapshot):
    if not isinstance(snapshot, dict):
        raise TypeError("snapshot must be an object")
    policy = snapshot["policy"]
    tags = set(_urns(policy["forbidden_tags"], "urn:li:tag:"))
    terms = set(_urns(policy["forbidden_terms"], "urn:li:glossaryTerm:"))
    limit = policy["max_hops"]
    if type(limit) is not int or limit < 0:
        raise ValueError("max_hops must be a nonnegative integer")
    if not tags and not terms:
        return {"verdict": "unusable", "reason_code": "POLICY_EMPTY", "findings": []}
    roots = snapshot["roots"]
    nodes = snapshot["nodes"]
    if not isinstance(roots, dict) or not isinstance(nodes, dict):
        raise TypeError("roots and nodes must be objects")

    findings = []
    visited = set()
    deepest = 0
    if snapshot.get("provenance_complete") is not True or not roots:
        findings.append(_finding("INCOMPLETE_LINEAGE"))
    for feature in sorted(roots):
        _urns([feature], "urn:li:mlFeature:")
        sources = _urns(roots[feature], "urn:li:schemaField:")
        if not sources:
            findings.append(_finding("INCOMPLETE_LINEAGE", feature))
        # BFS discovers every node at its shortest distance for this feature.
        # A shared node is evaluated again for other features to retain their paths.
        paths = {source: [source] for source in sources}
        frontier = deque(sources)
        while frontier:
            urn = frontier.popleft()
            path = paths[urn]
            depth = len(path) - 1
            deepest = max(deepest, depth)
            visited.add(urn)
            node = nodes.get(urn)
            if not isinstance(node, dict):
                findings.append(
                    _finding("INCOMPLETE_LINEAGE", feature, path, missing="field")
                )
                continue
            if node.get("labels_resolved") is not True:
                findings.append(
                    _finding("INCOMPLETE_LINEAGE", feature, path, missing="labels")
                )
            else:
                matches = sorted(
                    tags.intersection(_urns(node["tags"], "urn:li:tag:"))
                    | terms.intersection(_urns(node["terms"], "urn:li:glossaryTerm:"))
                )
                if matches:
                    findings.append(
                        _finding("TARGET_LEAKAGE", feature, path, labels=matches)
                    )
            if node.get("upstreams_resolved") is not True:
                findings.append(
                    _finding("INCOMPLETE_LINEAGE", feature, path, missing="upstreams")
                )
                continue
            upstreams = _urns(node["upstreams"], "urn:li:schemaField:")
            for upstream in upstreams:
                if upstream in paths:
                    continue
                if depth == limit:
                    findings.append(
                        _finding(
                            "TRUNCATED_LINEAGE", feature, path, unexplored=upstream
                        )
                    )
                else:
                    paths[upstream] = [*path, upstream]
                    frontier.append(upstream)

    priority = {"TARGET_LEAKAGE": 0, "INCOMPLETE_LINEAGE": 1, "TRUNCATED_LINEAGE": 2}
    findings.sort(
        key=lambda item: (
            priority[item["reason_code"]],
            item["feature"] or "",
            item["path"],
            item.get("unexplored", ""),
        )
    )
    return {
        "verdict": "blocked" if findings else "approved",
        "reason_code": findings[0]["reason_code"] if findings else "NO_VIOLATION",
        "findings": findings,
        "visited_count": len(visited),
        "max_hop_reached": deepest,
    }


def main():
    try:
        result = evaluate(json.load(sys.stdin))
    except (ValueError, UnicodeError) as exc:
        result = {
            "verdict": "blocked",
            "reason_code": "INVALID_INPUT",
            "findings": [_finding("INVALID_INPUT", detail=str(exc))],
        }
    print(json.dumps(result, sort_keys=True, indent=2))
    if result["verdict"] == "approved":
        return 0
    return 2 if result["reason_code"] in {"INVALID_INPUT", "POLICY_EMPTY"} else 1


if __name__ == "__main__":
    sys.exit(main())
