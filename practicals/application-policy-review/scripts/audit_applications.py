#!/usr/bin/env python3
"""Read-only validation for Argo CD Application YAML files."""
import argparse
from pathlib import Path
import sys

try:
    import yaml
except ImportError:
    sys.exit("Missing PyYAML. Install dependencies from requirements.txt.")


def inspect_application(doc, protected_namespaces=()):
    errors, warnings = [], []
    if not isinstance(doc, dict):
        return ["Document must be a YAML mapping"], warnings
    if doc.get("kind") != "Application":
        errors.append("kind must be Application")
    meta = doc.get("metadata") or {}
    spec = doc.get("spec") or {}
    if not isinstance(meta, dict) or not isinstance(spec, dict):
        return ["metadata and spec must be mappings"], warnings
    if not meta.get("name"):
        errors.append("metadata.name is missing")
    if not meta.get("namespace"):
        errors.append("metadata.namespace is missing")
    source = spec.get("source") or {}
    dest = spec.get("destination") or {}
    if not isinstance(source, dict) or not isinstance(dest, dict):
        return ["spec.source and spec.destination must be mappings"], warnings
    for key in ("repoURL", "targetRevision", "path"):
        if not source.get(key):
            errors.append(f"spec.source.{key} is missing")
    if not dest.get("server") and not dest.get("name"):
        errors.append("destination cluster server/name is missing")
    namespace = dest.get("namespace")
    if not namespace:
        errors.append("spec.destination.namespace is missing")
    policy = spec.get("syncPolicy") or {}
    if not isinstance(policy, dict):
        errors.append("spec.syncPolicy must be a mapping")
        return errors, warnings
    automated = policy.get("automated")
    # An empty 'automated: {}' still enables auto-sync.
    auto_enabled = automated is not None and automated is not False
    if auto_enabled and namespace in protected_namespaces:
        errors.append(f"automated sync is prohibited for protected namespace {namespace}")
    if auto_enabled and isinstance(automated, dict) and automated.get("prune") is True:
        warnings.append("automated prune enabled: review potential deletions")
    opts = policy.get("syncOptions") or []
    if isinstance(opts, list) and "CreateNamespace=true" in opts:
        warnings.append("CreateNamespace=true: confirm namespace creation is intended")
    return errors, warnings


def audit_paths(paths, protected_namespaces=()):
    results = []
    for path in paths:
        filename = Path(path)
        try:
            with filename.open(encoding="utf-8") as handle:
                documents = list(yaml.safe_load_all(handle))
        except (OSError, yaml.YAMLError) as exc:
            results.append((str(filename), ["could not read/parse YAML: " + str(exc)], []))
            continue
        if not documents or all(doc is None for doc in documents):
            results.append((str(filename), ["YAML file has no Application document"], []))
            continue
        for idx, document in enumerate(documents, 1):
            errors, warnings = inspect_application(document, protected_namespaces)
            results.append((f"{filename} [document {idx}]", errors, warnings))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manual-namespace", action="append", default=[],
                        help="Namespace requiring manual (non-automated) sync; repeatable")
    parser.add_argument("files", nargs="+", help="Argo CD Application YAML paths")
    args = parser.parse_args()
    results = audit_paths(args.files, set(args.manual_namespace))
    errors_found = False
    for filename, errors, warnings in results:
        print(filename)
        for issue in errors:
            print(f"  ERROR: {issue}")
        for issue in warnings:
            print(f"  WARNING: {issue}")
        if not errors and not warnings:
            print("  PASS")
        errors_found = errors_found or bool(errors)
    print(f"Reviewed {len(results)} YAML document(s).")
    return 1 if errors_found else 0


if __name__ == "__main__":
    raise SystemExit(main())
