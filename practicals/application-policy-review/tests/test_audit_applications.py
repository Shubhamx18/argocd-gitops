import importlib.util
from pathlib import Path
import tempfile
import unittest

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "argocd_policy_review", root / "scripts" / "audit_applications.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def manifest(namespace="promotion-dev", auto=None):
    data = {
        "kind": "Application",
        "metadata": {"name": "demo", "namespace": "argocd"},
        "spec": {
            "source": {"repoURL": "https://example.invalid/repo", "targetRevision": "main", "path": "base"},
            "destination": {"server": "https://kubernetes.default.svc", "namespace": namespace}
        }
    }
    if auto is not None:
        data["spec"]["syncPolicy"] = {"automated": auto}
    return data


class ApplicationAuditTests(unittest.TestCase):
    def test_manual_production_passes(self):
        errors, _ = module.inspect_application(manifest("promotion-prod"), {"promotion-prod"})
        self.assertEqual(errors, [])

    def test_automated_production_rejected(self):
        errors, _ = module.inspect_application(
            manifest("promotion-prod", {"selfHeal": True}), {"promotion-prod"})
        self.assertTrue(any("prohibited" in error for error in errors))

    def test_empty_auto_object_is_enabled(self):
        errors, _ = module.inspect_application(manifest("promotion-prod", {}), {"promotion-prod"})
        self.assertTrue(errors)

    def test_automated_prune_warns(self):
        errors, warnings = module.inspect_application(manifest(auto={"prune": True}))
        self.assertEqual(errors, [])
        self.assertTrue(any("prune" in warning for warning in warnings))

    def test_missing_source_path_fails(self):
        data = manifest()
        del data["spec"]["source"]["path"]
        errors, _ = module.inspect_application(data)
        self.assertTrue(any("source.path" in e for e in errors))

    def test_unsafe_fixture_is_rejected(self):
        path = root / "fixtures" / "unsafe-production.yaml"
        results = module.audit_paths([path], {"promotion-prod"})
        self.assertEqual(len(results), 1)
        self.assertTrue(results[0][1])

    def test_existing_development_and_production_manifests(self):
        apps = root.parent / "kustomize-environment-promotion" / "applications"
        if not (apps / "dev.yaml").exists():
            self.skipTest("Existing repository Application manifests not available in ZIP-only test")
        results = module.audit_paths([apps / "dev.yaml", apps / "prod.yaml"], {"promotion-prod"})
        self.assertEqual(len(results), 2)
        self.assertFalse(any(errors for _, errors, _ in results))


if __name__ == "__main__":
    unittest.main()
