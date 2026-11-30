import copy
import importlib.util
import json
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts"/"audit-candidate-execution-request.py"
SPEC=importlib.util.spec_from_file_location("candidate_execution_request",SCRIPT)
MODULE=importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)
P0=json.loads((ROOT/"formal/fixtures/candidate-execution-request.example.json").read_text())


def valid_p2():
    r=copy.deepcopy(P0)
    r.update({
        "requestId":"fixture:candidate-execution:p2",
        "requestedProfile":"P2-disposable-worker",
        "effectiveProfile":"P2-disposable-worker",
        "operatorConsent":True,
        "network":{"mode":"proxy-allowlist","allowedDestinations":["packages.example.invalid:443"],"proxyDigest":"c"*64},
        "filesystem":{"candidateSnapshotReadOnly":True,"hostMounts":[],"runtimeSockets":[],"writableScratch":{"path":"/tmp/govcheck","sizeLimitBytes":104857600}},
        "command":{"executable":"test-runner","argv":["--no-network"],"workingDirectory":"/candidate","executableDigest":"d"*64},
        "worker":{"backendId":"test-vm","backendVersion":"fixture-1","ephemeral":True,"imageDigest":"e"*64},
        "authorization":{"authorizationId":"auth-fixture","authorityId":"maintainer-fixture","decisionId":"decision-fixture","scope":"synthetic candidate fixture","expiresAt":"2026-11-30T13:00:00Z"}
    })
    return r


class CandidateExecutionRequestTests(unittest.TestCase):
    def test_p0_fixture_is_valid_but_never_executes(self):
        report=MODULE.audit(P0)
        self.assertEqual(report["status"],"valid-envelope-only",report["findings"])
        self.assertFalse(report["executionPerformed"])
        self.assertFalse(report["executionAuthorizedByAuditor"])

    def test_p2_disposable_proxy_allowlist_request_is_valid_envelope(self):
        report=MODULE.audit(valid_p2())
        self.assertEqual(report["status"],"valid-envelope-only",report["findings"])
        self.assertFalse(report["executionPerformed"])

    def test_silent_profile_downgrade_is_rejected(self):
        r=valid_p2();r["effectiveProfile"]="P1-local-restricted"
        report=MODULE.audit(r)
        self.assertIn("profile-downgrade",{x["code"] for x in report["findings"]})

    def test_malformed_profile_types_fail_closed_without_crashing(self):
        for value in ([], {}, True, None):
            with self.subTest(field="requestedProfile", value=value):
                r=valid_p2();r["requestedProfile"]=value
                report=MODULE.audit(r)
                self.assertEqual(report["status"],"invalid")
                self.assertIn("profile-unknown",{x["code"] for x in report["findings"]})
                self.assertFalse(report["executionPerformed"])
            with self.subTest(field="effectiveProfile", value=value):
                r=valid_p2();r["effectiveProfile"]=value
                report=MODULE.audit(r)
                self.assertEqual(report["status"],"invalid")
                self.assertIn("profile-unknown",{x["code"] for x in report["findings"]})
                self.assertFalse(report["executionPerformed"])

    def test_boolean_scratch_limit_is_not_accepted_as_positive_integer(self):
        r=valid_p2();r["filesystem"]["writableScratch"]["sizeLimitBytes"]=True
        self.assertIn("scratch-unbounded",{x["code"] for x in MODULE.audit(r)["findings"]})

    def test_candidate_secrets_are_rejected(self):
        r=valid_p2();r["secretExposure"]="forge-token"
        self.assertIn("secret-exposure",{x["code"] for x in MODULE.audit(r)["findings"]})

    def test_non_ephemeral_p2_worker_is_rejected(self):
        r=valid_p2();r["worker"]["ephemeral"]=False
        self.assertIn("worker-not-ephemeral",{x["code"] for x in MODULE.audit(r)["findings"]})

    def test_host_mount_and_runtime_socket_are_rejected(self):
        r=valid_p2();r["filesystem"]["hostMounts"]=["/home/runner"]
        r["filesystem"]["runtimeSockets"]=["/var/run/docker.sock"]
        codes={x["code"] for x in MODULE.audit(r)["findings"]}
        self.assertIn("host-mounts",codes)
        self.assertIn("runtime-sockets",codes)

    def test_wildcard_network_allowlist_is_rejected(self):
        r=valid_p2();r["network"]["allowedDestinations"]=["*"]
        self.assertIn("network-allowlist-broad",{x["code"] for x in MODULE.audit(r)["findings"]})

    def test_unbounded_or_missing_resource_budget_is_rejected(self):
        r=valid_p2();del r["budgets"]["memoryBytes"]
        self.assertIn("budget-missing-or-unbounded",{x["code"] for x in MODULE.audit(r)["findings"]})

    def test_p0_cannot_include_a_command_or_scratch(self):
        r=copy.deepcopy(P0);r["command"]={"executable":"sh","argv":["-c","true"],"workingDirectory":"/"}
        report=MODULE.audit(r)
        self.assertIn("p0-execution-fields",{x["code"] for x in report["findings"]})

    def test_p1_requires_explicit_consent_and_no_network(self):
        r=valid_p2();r["requestedProfile"]="P1-local-restricted";r["effectiveProfile"]="P1-local-restricted"
        r["worker"]={"backendId":"local-restricted","backendVersion":"test","ephemeral":False}
        r["network"]={"mode":"disabled","allowedDestinations":[]}
        r["operatorConsent"]=False
        codes={x["code"] for x in MODULE.audit(r)["findings"]}
        self.assertIn("operator-consent-required",codes)

    def test_invalid_root_fails_closed(self):
        self.assertEqual(MODULE.audit([])["status"],"invalid")


if __name__=="__main__":
    unittest.main()
