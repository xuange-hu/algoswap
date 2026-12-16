"""algoswap - crypto-agility and algorithm hardcoding auditor.

Zero dependency. Distinct detector; shared evidence-first report core.
Every finding carries source, line, rule id and a truncated raw evidence line.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ._core import (SEVERITIES, SEV_ORDER, Finding, Report, Rule, build_report,
                    make, passes, render_json, render_text)

RULES: tuple[Rule, ...] = (
    Rule("AS001", 'algorithm literal in business logic', "high", 'algorithm name is hardcoded outside a config block'),
    Rule("AS002", 'magic key size', "high", 'a raw key size literal appears in business code'),
    Rule("AS003", 'no crypto abstraction', "medium", 'source has no provider, config or abstraction indirection'),
    Rule("AS004", 'hardcoded key or certificate path', "medium", 'a key/certificate path is embedded in source'),
)
RULE_BY_ID = {r.id: r for r in RULES}


ALGO_LITERAL = re.compile(r"\b(?:RSA[-_ ]?\d*|P-?256|P-?384|ECDSA|AES[-_ ]?\d*|SHA[-_ ]?\d*|ML-KEM[-_ ]?\d*)\b", re.I)
MAGIC_SIZE = re.compile(r"\b(?:1024|2048|3072|4096)\b")
KEY_PATH = re.compile(r"(?:/etc/|\.pem|\.key|\.crt|\.pfx)", re.I)
ABSTRACTION = re.compile(r"(?:CryptoProvider|crypto_config|key_provider|from crypto|import crypto|cryptography)", re.I)


def audit_text(text: str, source: str = "algoswap.src") -> Report:
    findings = []
    lines = text.splitlines()
    in_config = False
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
        if (stripped.startswith("[crypto") or stripped.startswith("CONFIG")
                or stripped.lower().startswith("# config")):
            in_config = True
            continue
        if in_config and (stripped.lower().startswith("# end")
                          or stripped.startswith("]") or stripped.startswith("[/")):
            in_config = False
            continue
        if in_config or not stripped or stripped.startswith("#"):
            continue
        if ALGO_LITERAL.search(line):
            findings.append(make(RULE_BY_ID, source, idx, "AS001", stripped[:120]))
        if MAGIC_SIZE.search(line):
            findings.append(make(RULE_BY_ID, source, idx, "AS002", stripped[:120]))
        if KEY_PATH.search(line):
            findings.append(make(RULE_BY_ID, source, idx, "AS004", stripped[:120]))
    if lines and not ABSTRACTION.search(text):
        findings.append(make(RULE_BY_ID, source, 1, "AS003",
                             "no CryptoProvider/crypto_config/key_provider/import crypto token"))
    return build_report(findings, scanned=len(lines))


def audit_file(path, *extra):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        report = Report()
        report.errors.append(str(exc))
        return report
    return audit_text(text, path.replace("\\", "/").split("/")[-1], *extra)
