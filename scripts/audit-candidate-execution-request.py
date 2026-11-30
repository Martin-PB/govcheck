#!/usr/bin/env python3
"""Audit a proposed candidate-execution envelope; never execute the candidate."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PROFILES = {"P0-no-execution", "P1-local-restricted", "P2-disposable-worker", "P3-high-risk-vm"}
DIGEST = re.compile(r"^[0-9a-f]{64}$")
POSITIVE_BUDGETS = ("wallTimeSeconds", "cpuMillis", "memoryBytes", "processes", "fileDescriptors", "diskBytes", "outputBytes")


def audit(request: Any) -> dict[str, Any]:
    findings: list[dict[str, str]] = []
    def add(code: str, location: str, message: str) -> None:
        findings.append({"code": code, "location": location, "message": message})
    if not isinstance(request, dict):
        return {"status":"invalid","findings":[{"code":"root-type","location":"/","message":"request root must be an object"}],"executionPerformed":False,"executionAuthorizedByAuditor":False}
    requested=request.get("requestedProfile")
    effective=request.get("effectiveProfile")
    if (
        not isinstance(requested, str) or requested not in PROFILES
        or not isinstance(effective, str) or effective not in PROFILES
    ):
        add("profile-unknown","/effectiveProfile","requested and effective profile must be strings in the declared candidate vocabulary")
    if requested != effective:
        add("profile-downgrade","/effectiveProfile","requested and effective profiles differ; silent downgrade is forbidden")
    profile=effective
    if request.get("secretExposure") != "none":
        add("secret-exposure","/secretExposure","candidate workloads must receive no secrets in this proposed profile")
    network=request.get("network")
    if not isinstance(network,dict):
        add("network-type","/network","network policy must be an object")
        network={}
    mode=network.get("mode")
    destinations=network.get("allowedDestinations")
    if not isinstance(destinations,list):
        add("network-destinations-type","/network/allowedDestinations","allowedDestinations must be an array")
        destinations=[]
    if mode=="disabled":
        if destinations:
            add("network-disabled-with-destinations","/network/allowedDestinations","disabled network mode must not declare destinations")
    elif mode=="proxy-allowlist":
        if not destinations:
            add("network-allowlist-empty","/network/allowedDestinations","proxy allowlist mode requires at least one destination")
        if not DIGEST.fullmatch(str(network.get("proxyDigest",""))):
            add("network-proxy-unbound","/network/proxyDigest","proxy policy must be bound by a SHA-256 digest")
        forbidden={"*","0.0.0.0/0","::/0"}
        if any(str(d).strip() in forbidden or str(d).strip().startswith("*.") for d in destinations):
            add("network-allowlist-broad","/network/allowedDestinations","wildcard or unrestricted destination is forbidden")
    else:
        add("network-mode-unknown","/network/mode","network mode must be disabled or proxy-allowlist")

    filesystem=request.get("filesystem")
    if not isinstance(filesystem,dict):
        add("filesystem-type","/filesystem","filesystem policy must be an object")
        filesystem={}
    if filesystem.get("candidateSnapshotReadOnly") is not True:
        add("candidate-writable","/filesystem/candidateSnapshotReadOnly","candidate snapshot must be read-only")
    if filesystem.get("hostMounts") != []:
        add("host-mounts","/filesystem/hostMounts","host mounts are forbidden in this proposed envelope")
    if filesystem.get("runtimeSockets") != []:
        add("runtime-sockets","/filesystem/runtimeSockets","runtime/control sockets are forbidden")
    scratch=filesystem.get("writableScratch")
    if profile=="P0-no-execution":
        if scratch is not None:
            add("p0-scratch","/filesystem/writableScratch","P0 has no workload and therefore no writable scratch")
    elif (
        not isinstance(scratch,dict)
        or not isinstance(scratch.get("sizeLimitBytes"),int)
        or isinstance(scratch.get("sizeLimitBytes"),bool)
        or scratch.get("sizeLimitBytes",0)<=0
    ):
        add("scratch-unbounded","/filesystem/writableScratch","executing profiles require a bounded writable scratch directory")

    budgets=request.get("budgets")
    if not isinstance(budgets,dict):
        add("budgets-type","/budgets","budgets must be an object")
        budgets={}
    for key in POSITIVE_BUDGETS:
        value=budgets.get(key)
        if not isinstance(value,int) or isinstance(value,bool) or value<=0:
            add("budget-missing-or-unbounded",f"/budgets/{key}",f"{key} must be a positive integer")

    command=request.get("command")
    worker=request.get("worker")
    authorization=request.get("authorization")
    consent=request.get("operatorConsent")
    if profile=="P0-no-execution":
        if consent is not False:
            add("p0-consent","/operatorConsent","P0 no-execution does not require or permit an execution consent flag")
        if command is not None or worker is not None or authorization is not None:
            add("p0-execution-fields","/","P0 must not carry a command, worker or execution authorization")
        if mode!="disabled":
            add("p0-network","/network/mode","P0 must have network disabled")
    elif profile=="P1-local-restricted":
        if consent is not True:
            add("operator-consent-required","/operatorConsent","P1 requires explicit operator consent")
        if not isinstance(command,dict) or not isinstance(worker,dict) or not isinstance(authorization,dict):
            add("execution-fields-missing","/","P1 requires command, worker and authorization records")
        else:
            if worker.get("backendId")!="local-restricted" or worker.get("ephemeral") is not False:
                add("p1-backend-profile-mismatch","/worker","P1 requires the declared local-restricted backend and non-ephemeral marker")
        if mode!="disabled":
            add("p1-network-not-allowed","/network/mode","P1 local-restricted profile requires network disabled")
    elif isinstance(profile,str) and profile in {"P2-disposable-worker","P3-high-risk-vm"}:
        if consent is not True:
            add("operator-consent-required","/operatorConsent","P2/P3 requires explicit execution authorization")
        if not isinstance(command,dict) or not isinstance(worker,dict) or not isinstance(authorization,dict):
            add("execution-fields-missing","/","P2/P3 requires command, worker and authorization records")
        else:
            if worker.get("ephemeral") is not True:
                add("worker-not-ephemeral","/worker/ephemeral","P2/P3 requires a disposable worker")
            if not DIGEST.fullmatch(str(worker.get("imageDigest",""))):
                add("worker-image-unbound","/worker/imageDigest","P2/P3 worker image must be bound by SHA-256 digest")
        if mode=="proxy-allowlist" and not destinations:
            add("network-allowlist-empty","/network/allowedDestinations","network exceptions require a non-empty allowlist")
    report={
        "format":"govcheck.candidate-execution-request-audit/v1",
        "status":"invalid" if findings else "valid-envelope-only",
        "findingCount":len(findings),
        "findings":findings,
        "executionPerformed":False,
        "executionAuthorizedByAuditor":False,
        "limits":[
            "This tool validates a proposed request envelope only and never launches a command.",
            "A valid envelope does not prove that the declared backend enforces its profile.",
            "Authority, authorization freshness, sandbox effectiveness and acceptance must be verified by a separate trusted controller."
        ]
    }
    return report


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request",type=Path)
    parser.add_argument("--pretty",action="store_true")
    args=parser.parse_args()
    try:
        request=json.loads(args.request.read_text(encoding="utf-8"))
    except (OSError,UnicodeDecodeError,json.JSONDecodeError) as exc:
        print(json.dumps({"status":"setup-error","message":str(exc)}),file=sys.stderr)
        return 2
    report=audit(request)
    print(json.dumps(report,indent=2 if args.pretty else None,sort_keys=True))
    return 0 if report["status"]=="valid-envelope-only" else 1


if __name__=="__main__":
    raise SystemExit(main())
