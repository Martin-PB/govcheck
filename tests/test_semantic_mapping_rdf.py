import json
import tempfile
import unittest
from pathlib import Path

from govcheck.semantic_mapping_rdf import PROJECTION_ID, project_file, render_profile

class SemanticMappingRdfTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).resolve().parents[1]
        self.fixture = self.root / "formal/fixtures/semantic-mapping-profile.example.json"
        self.profile = json.loads(self.fixture.read_text(encoding="utf-8"))

    def test_projection_preserves_source_and_candidate_identity_without_expansion(self):
        rdf = render_profile(self.profile)
        self.assertIn('"prov:wasDerivedFrom"', rdf)
        self.assertIn('"govcheck.provenance.was-derived-from"', rdf)
        self.assertIn('"traceability-only"', rdf)
        self.assertIn('"prov:Entity"', rdf)
        self.assertIn("gc:SemanticMappingProfile", rdf)
        self.assertIn("gc:sourceCardinalityMinimum", rdf)
        self.assertIn("gc:sourceCardinalityMaximumUnbounded", rdf)
        self.assertNotIn("owl:sameAs", rdf)
        self.assertNotIn("owl:equivalentProperty", rdf)

    def test_projection_refuses_adopted_or_unpreserved_profiles(self):
        unsupported = json.loads(json.dumps(self.profile))
        unsupported["schemaVersion"] = 2
        with self.assertRaisesRegex(ValueError, "schema version"):
            render_profile(unsupported)
        adopted = json.loads(json.dumps(self.profile))
        adopted["authority"]["adoptionStatus"] = "adopted"
        with self.assertRaisesRegex(ValueError, "non-adopted"):
            render_profile(adopted)
        lossy = json.loads(json.dumps(self.profile))
        lossy["mapping"]["sourceNativePayloadPreserved"] = False
        with self.assertRaisesRegex(ValueError, "preservation"):
            render_profile(lossy)

    def test_projection_manifest_binds_source_and_output_digests(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "profile.ttl"
            manifest = project_file(self.fixture, out)
            self.assertEqual(manifest["projection"], PROJECTION_ID)
            self.assertEqual(manifest["source_sha256"], __import__("hashlib").sha256(self.fixture.read_bytes()).hexdigest())
            self.assertEqual(manifest["output_sha256"], __import__("hashlib").sha256(out.read_bytes()).hexdigest())
            vocabulary = Path(manifest["vocabulary"])
            self.assertTrue(vocabulary.is_file())
            self.assertEqual(manifest["vocabulary_sha256"], __import__("hashlib").sha256(vocabulary.read_bytes()).hexdigest())
            self.assertEqual(manifest["adoption_status"], "not-adopted")
            self.assertIn("metadata-only", manifest["semantic_claim"])

if __name__ == "__main__":
    unittest.main()
