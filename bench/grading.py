"""Blind grade sheet, label loading and label validation."""

import hashlib
import json
import random
import re
from pathlib import Path

from bench.config import BLIND_SEED, LABELS, ROOT
from bench.ledger import parse_id
from bench.match import suggest


REDACT = re.compile(r"(greptile|proofline|coderabbit|code ?rabbit|gemini)[\w.-]*", re.I)


def redact(text):
    """Hide provider names and domains. Formatting can still reveal a provider."""
    return REDACT.sub("[reviewer]", text)


def blind_code(provider, seed=BLIND_SEED):
    return "P-" + hashlib.sha1(f"{seed}|{provider}".encode()).hexdigest()[:6]


def grade_sheet(claims, key, seed=BLIND_SEED, with_suggestions=False):
    """Claims with provider names replaced by codes, in a fixed shuffled order."""
    rows = []
    for claim in claims:
        meta = parse_id(claim["attempt"])
        row = {"claim_id": claim["claim_id"], "case": meta["case"], "condition": meta["condition"],
               "reviewer": blind_code(meta["provider"], seed), "path": claim.get("path"),
               "line": claim.get("line"), "body": redact(claim["body"])}
        if with_suggestions:
            row["suggested"] = suggest(claim, key["cases"][meta["case"]])
        rows.append(row)
    rows.sort(key=lambda r: r["claim_id"])
    random.Random(seed).shuffle(rows)
    return rows


def load_labels(path):
    path = Path(path)
    if not path.exists():
        return []
    rows = []
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if line.strip() and not line.lstrip().startswith("//"):
            row = json.loads(line)
            row["_line"] = number
            rows.append(row)
    return rows


def validate_labels(labels, claims_by_id, key, root=ROOT):
    """Return a list of problems. An empty list means the labels are usable."""
    problems, seen = [], set()
    for row in labels:
        where = f"labels line {row.get('_line')}"
        cid = row.get("claim_id")
        if cid not in claims_by_id:
            problems.append(f"{where}: unknown claim_id {cid!r}")
            continue
        part = row.get("part", 0)
        if (cid, part) in seen:
            problems.append(f"{where}: claim {cid} part {part} labelled twice")
        seen.add((cid, part))
        label = row.get("label")
        if label not in LABELS:
            problems.append(f"{where}: unknown label {label!r}")
            continue
        if not row.get("reason"):
            problems.append(f"{where}: every label needs a reason")
        case = parse_id(claims_by_id[cid]["attempt"])["case"]
        defect_ids = {d["id"] for d in key["cases"][case]["defects"]}
        if label in ("hit", "partial") and row.get("defect") not in defect_ids:
            problems.append(f"{where}: {label} must name a defect of case {case}: {sorted(defect_ids)}")
        if label == "valid_extra":
            probe = row.get("probe")
            module = root / (probe.replace(".", "/") + ".py") if isinstance(probe, str) else None
            if module is None or not probe.startswith("probes.extra.") or not module.exists():
                problems.append(f"{where}: valid_extra needs an existing probe under probes/extra/, got {probe!r}")
    return problems
