import tempfile, unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch
from govcheck.open_ontologies import evaluate, parse_scope

class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.source = Path(self.tmp.name) / "ontology.ttl"
        self.source.write_text("@prefix ex: <https://example.test/> .\n", encoding="utf-8")
    def tearDown(self):
        self.tmp.cleanup()
    def evaluate_with_pinned_test_binaries(self):
        with patch("govcheck.open_ontologies.binary_digest", return_value="a" * 64):
            return evaluate(self.source, engine="fake", checker="fake",
                            expected_engine_sha256="a" * 64,
                            expected_checker_sha256="a" * 64)
    @patch("govcheck.open_ontologies.shutil.which", return_value="/usr/bin/fake")
    @patch("govcheck.open_ontologies.run")
    def test_incomplete_scope_is_unknown(self, mocked, _which):
        def fake(cmd, **kw):
            if cmd[-1] == "--version": return CompletedProcess(cmd, 0, "open-ontologies 2.1.0", "")
            if cmd[-2:] == ["batch", "-"]:
                cert = Path(kw["stdin"].split('--certificate "', 1)[1].split('"', 1)[0])
                cert.mkdir(parents=True)
                (cert / "scope.tsv").write_text("oo-scope/1\\ncomplete\\tfalse\\n", encoding="utf-8")
                (cert / "asserted.tsv").write_text("<s> <p> <o> .\\n", encoding="utf-8")
                (cert / "derivations.tsv").write_text("rdfs9\\t<s>\\t<p>\\t<o> .\\n", encoding="utf-8")
                return CompletedProcess(cmd, 0, "ok", "")
            return CompletedProcess(cmd, 0, '{"ok":true}', "")
        mocked.side_effect = fake
        result = self.evaluate_with_pinned_test_binaries()
        self.assertEqual(result["result"], "unknown")
        self.assertIn("scope", result["error"])
    @patch("govcheck.open_ontologies.shutil.which", return_value="/usr/bin/fake")
    @patch("govcheck.open_ontologies.run")
    def test_only_independently_checked_complete_certificate_passes(self, mocked, _which):
        def fake(cmd, **kw):
            if cmd[-1] == "--version": return CompletedProcess(cmd, 0, "open-ontologies 2.1.0", "")
            if cmd[-2:] == ["batch", "-"]:
                cert = Path(kw["stdin"].split('--certificate "', 1)[1].split('"', 1)[0])
                cert.mkdir(parents=True)
                (cert / "scope.tsv").write_text("oo-scope/1\nselector\twhole-store\ncomplete\ttrue\ngraph\t*\n", encoding="utf-8")
                (cert / "asserted.tsv").write_text("<s> <p> <o> .\n", encoding="utf-8")
                (cert / "derivations.tsv").write_text("rdfs9\t<s>\t<p>\t<o> .\n", encoding="utf-8")
                return CompletedProcess(cmd, 0, "reasoned", "")
            return CompletedProcess(cmd, 0, '{"ok":true,"theorem":"OOCert.certificate_sound"}', "")
        mocked.side_effect = fake
        result = self.evaluate_with_pinned_test_binaries()
        self.assertEqual(result["result"], "pass")
        self.assertEqual(result["certificate"]["status"], "certificate_accepted")
    @patch("govcheck.open_ontologies.shutil.which", return_value="/usr/bin/fake")
    @patch("govcheck.open_ontologies.run")
    def test_checker_refusal_is_failure(self, mocked, _which):
        def fake(cmd, **kw):
            if cmd[-1] == "--version": return CompletedProcess(cmd, 0, "open-ontologies 2.1.0", "")
            if cmd[-2:] == ["batch", "-"]:
                cert = Path(kw["stdin"].split('--certificate "', 1)[1].split('"', 1)[0])
                cert.mkdir(parents=True)
                (cert / "scope.tsv").write_text("oo-scope/1\nselector\twhole-store\ncomplete\ttrue\ngraph\t*\n", encoding="utf-8")
                (cert / "asserted.tsv").write_text("<s> <p> <o> .\n", encoding="utf-8")
                (cert / "derivations.tsv").write_text("forged\t<s>\t<p>\t<o> .\n", encoding="utf-8")
                return CompletedProcess(cmd, 0, "reasoned", "")
            return CompletedProcess(cmd, 1, '{"ok":false}', "")
        mocked.side_effect = fake
        result = self.evaluate_with_pinned_test_binaries()
        self.assertEqual(result["result"], "fail")
        self.assertEqual(result["certificate"]["status"], "certificate_refused")
    def test_scope_parser_rejects_duplicate_and_unscoped_records(self):
        scope_file = Path(self.tmp.name) / "scope.tsv"
        scope_file.write_text("oo-scope/1\\nselector\\twhole-store\\ncomplete\\ttrue\\ncomplete\\tfalse\\ngraph\\t*\\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "repeats"):
            parse_scope(scope_file)
        scope_file.write_text("oo-scope/1\\nselector\\twhole-store\\ncomplete\\ttrue\\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "graph"):
            parse_scope(scope_file)
        scope_file.write_text("oo-scope/1\\nselector\\twhole-store\\ncomplete\\ttrue\\ndefault_graph\\ttrue\\n", encoding="utf-8")
        self.assertEqual(parse_scope(scope_file)[0]["default_graph"], "true")

    def test_engine_digest_mismatch_is_unknown(self):
        with patch("govcheck.open_ontologies.shutil.which", return_value="/usr/bin/fake"), patch(
            "govcheck.open_ontologies.binary_digest", side_effect=["b" * 64, "a" * 64]):
            result = evaluate(self.source, engine="fake", checker="fake",
                              expected_engine_sha256="a" * 64,
                              expected_checker_sha256="a" * 64)
        self.assertEqual(result["result"], "unknown")
        self.assertIn("digest", result["error"])

    def test_checker_digest_mismatch_is_unknown(self):
        with patch("govcheck.open_ontologies.shutil.which", return_value="/usr/bin/fake"), patch(
            "govcheck.open_ontologies.binary_digest", side_effect=["a" * 64, "b" * 64]):
            result = evaluate(self.source, engine="fake", checker="fake",
                              expected_engine_sha256="a" * 64,
                              expected_checker_sha256="a" * 64)
        self.assertEqual(result["result"], "unknown")
        self.assertIn("checker binary digest", result["error"])

    def test_packaged_example_fixture_validates(self):
        import json
        from jsonschema import Draft202012Validator
        root = Path(__file__).resolve().parents[1]
        schema = json.loads((root / "govcheck/formal/schemas/open-ontologies-evaluation-v1.schema.json").read_text())
        fixture = json.loads((root / "govcheck/formal/fixtures/open-ontologies-evaluation.example.json").read_text())
        Draft202012Validator(schema).validate(fixture)

if __name__ == "__main__":
    unittest.main()
