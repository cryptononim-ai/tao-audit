"""Core analytics for TaoAudit. Stdlib only, deterministic, offline-first.

Input snapshot schema (JSON):
{
  "netuid": 1, "block": 123456, "captured_at": "2026-12-14T00:00:00Z",
  "neurons": [{"uid":0,"hotkey":"5...","stake":1000.0,"emission":0.5,
               "incentive":0.1,"trust":0.9,"validator_trust":0.9,
               "active":true,"is_validator":true,
               "weights":{"3":0.6,"7":0.4}}]   # uid -> weight, validators only
}
Any exporter (btcli / bittensor SDK / Taostats dump) can emit this shape;
see examples/export_snapshot.py for the SDK adapter sketch.
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field

@dataclass
class Finding:
    severity: str  # info|low|medium|high|critical
    code: str
    message: str
    evidence: dict = field(default_factory=dict)

SEV_ORDER = {"info":0,"low":1,"medium":2,"high":3,"critical":4}
SEV_PENALTY = {"info":0,"low":2,"medium":6,"high":14,"critical":30}

def _neurons(snap): return snap.get("neurons", [])
def _validators(snap): return [n for n in _neurons(snap) if n.get("is_validator")]

def hhi(values):
    """Herfindahl-Hirschman Index in [0,1]; 1 = fully concentrated."""
    total = sum(values)
    if total <= 0: return 0.0
    return sum((v/total)**2 for v in values)

def cosine(a: dict, b: dict) -> float:
    keys = set(a) | set(b)
    if not keys: return 0.0
    dot = sum(float(a.get(k,0))*float(b.get(k,0)) for k in keys)
    na = math.sqrt(sum(float(v)**2 for v in a.values()))
    nb = math.sqrt(sum(float(v)**2 for v in b.values()))
    return dot/(na*nb) if na and nb else 0.0

def weight_copy_pairs(snap, threshold=0.98):
    """Validator pairs whose weight vectors are near-identical (copying signal)."""
    vals = [v for v in _validators(snap) if v.get("weights")]
    pairs = []
    for i in range(len(vals)):
        for j in range(i+1, len(vals)):
            sim = cosine(vals[i]["weights"], vals[j]["weights"])
            if sim >= threshold:
                pairs.append({"a_uid": vals[i]["uid"], "b_uid": vals[j]["uid"],
                              "cosine": round(sim, 6),
                              "a_stake": vals[i].get("stake",0), "b_stake": vals[j].get("stake",0)})
    return sorted(pairs, key=lambda p: -p["cosine"])

def collusion_clusters(pairs):
    """Union-find clusters from copy pairs; size>=3 is a stronger signal."""
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for p in pairs:
        parent[find(p["a_uid"])] = find(p["b_uid"])
    groups = {}
    for uid in list(parent): groups.setdefault(find(uid), []).append(uid)
    return sorted([sorted(g) for g in groups.values() if len(g) >= 2], key=len, reverse=True)

def concentration(snap):
    neurons = _neurons(snap)
    return {
        "stake_hhi": round(hhi([n.get("stake",0) for n in neurons]), 6),
        "emission_hhi": round(hhi([n.get("emission",0) for n in neurons]), 6),
        "top10_stake_share": round(_top_share([n.get("stake",0) for n in neurons], 10), 6),
        "top10_emission_share": round(_top_share([n.get("emission",0) for n in neurons], 10), 6),
    }

def _top_share(values, k):
    total = sum(values)
    return sum(sorted(values, reverse=True)[:k])/total if total > 0 else 0.0

def deregistration_risk(snap, bottom_n=8):
    """Miners closest to deregistration: lowest incentive, then lowest trust."""
    miners = [n for n in _neurons(snap) if not n.get("is_validator")]
    ranked = sorted(miners, key=lambda n: (n.get("incentive",0), n.get("trust",0)))
    return [{"uid": n["uid"], "incentive": n.get("incentive",0),
             "trust": n.get("trust",0), "emission": n.get("emission",0),
             "active": bool(n.get("active", True))} for n in ranked[:bottom_n]]

def drift(prev, curr):
    """Snapshot-to-snapshot changes: churn, emission movers, weight drift."""
    p = {n["uid"]: n for n in _neurons(prev)}; c = {n["uid"]: n for n in _neurons(curr)}
    joined = sorted(set(c)-set(p)); left = sorted(set(p)-set(c))
    movers = []
    for uid in set(p) & set(c):
        d = c[uid].get("emission",0) - p[uid].get("emission",0)
        if abs(d) > 1e-12:
            movers.append({"uid": uid, "emission_delta": round(d,6),
                           "hotkey_changed": p[uid].get("hotkey") != c[uid].get("hotkey")})
    movers.sort(key=lambda m: -abs(m["emission_delta"]))
    wdrift = []
    for uid in set(p) & set(c):
        if p[uid].get("weights") and c[uid].get("weights"):
            wdrift.append({"uid": uid, "weight_cosine_vs_prev":
                           round(cosine(p[uid]["weights"], c[uid]["weights"]),6)})
    return {"joined_uids": joined, "left_uids": left,
            "hotkey_replacements": sorted(uid for uid in set(p) & set(c)
                                           if p[uid].get("hotkey") != c[uid].get("hotkey")),
            "top_emission_movers": movers[:10],
            "validator_weight_drift": sorted(wdrift, key=lambda w: w["weight_cosine_vs_prev"])}

def audit(snap, prev=None, copy_threshold=0.98):
    findings = []
    neurons, vals = _neurons(snap), _validators(snap)
    conc = concentration(snap)
    pairs = weight_copy_pairs(snap, copy_threshold)
    clusters = collusion_clusters(pairs)
    for cl in clusters:
        sev = "critical" if len(cl) >= 4 else "high" if len(cl) == 3 else "medium"
        findings.append(Finding(sev, "WEIGHT_COPY_CLUSTER",
            f"{len(cl)} validators share near-identical weight vectors (cosine>={copy_threshold}): UIDs {cl}. "
            "Consistent with weight-copying / coordinated voting; verify before accusing — small miner sets can coincide.",
            {"uids": cl}))
    if conc["stake_hhi"] >= 0.25:
        findings.append(Finding("high","STAKE_CONCENTRATION",
            f"Stake HHI {conc['stake_hhi']:.3f} (>=0.25): consensus is dominated by few holders.", conc))
    elif conc["stake_hhi"] >= 0.15:
        findings.append(Finding("medium","STAKE_CONCENTRATION",
            f"Stake HHI {conc['stake_hhi']:.3f} (>=0.15): moderately concentrated stake.", conc))
    if conc["top10_emission_share"] >= 0.8 and len(neurons) > 20:
        findings.append(Finding("medium","EMISSION_CONCENTRATION",
            f"Top-10 neurons take {conc['top10_emission_share']:.1%} of emission.", conc))
    inactive_vals = [v["uid"] for v in vals if not v.get("active", True)]
    if inactive_vals:
        findings.append(Finding("medium","INACTIVE_VALIDATORS",
            f"Inactive validators still holding stake: UIDs {inactive_vals}.", {"uids": inactive_vals}))
    zero_weight = [v["uid"] for v in vals if not v.get("weights")]
    if zero_weight:
        findings.append(Finding("low","VALIDATOR_NO_WEIGHTS",
            f"Validators publishing no weights: UIDs {zero_weight}.", {"uids": zero_weight}))
    d = drift(prev, snap) if prev else None
    if d and d["hotkey_replacements"]:
        findings.append(Finding("high","HOTKEY_REPLACEMENT",
            f"UIDs changed hotkey between snapshots (slot takeover / deregistration churn): {d['hotkey_replacements']}.",
            {"uids": d["hotkey_replacements"]}))
    if d:
        frozen = [w["uid"] for w in d["validator_weight_drift"] if w["weight_cosine_vs_prev"] >= 0.999999]
        if frozen and len(vals) > 3:
            findings.append(Finding("low","FROZEN_WEIGHTS",
                f"Validators with byte-identical weights vs previous snapshot: UIDs {frozen}.", {"uids": frozen}))
    score = max(0, 100 - sum(SEV_PENALTY[f.severity] for f in findings))
    return {
        "netuid": snap.get("netuid"), "block": snap.get("block"),
        "captured_at": snap.get("captured_at"),
        "neurons": len(neurons), "validators": len(vals),
        "health_score": score,
        "concentration": conc,
        "weight_copy_pairs": pairs, "collusion_clusters": clusters,
        "deregistration_risk": deregistration_risk(snap),
        "drift": d,
        "findings": [f.__dict__ for f in sorted(findings, key=lambda f: -SEV_ORDER[f.severity])],
    }

def render_markdown(report):
    lines = [f"# TaoAudit — subnet {report['netuid']} @ block {report['block']}",
             f"\n**Health score: {report['health_score']}/100** · {report['neurons']} neurons · "
             f"{report['validators']} validators · captured {report['captured_at']}\n",
             "## Findings"]
    if not report["findings"]: lines.append("\nNo findings above info level.")
    for f in report["findings"]:
        lines.append(f"\n- **[{f['severity'].upper()}] {f['code']}** — {f['message']}")
    c = report["concentration"]
    lines += ["\n## Concentration",
              f"\n| metric | value |\n|---|---|\n| stake HHI | {c['stake_hhi']} |"
              f"\n| emission HHI | {c['emission_hhi']} |\n| top-10 stake share | {c['top10_stake_share']:.1%} |"
              f"\n| top-10 emission share | {c['top10_emission_share']:.1%} |",
              "\n## Deregistration risk (lowest incentive miners)\n",
              "| uid | incentive | trust | emission | active |\n|---|---|---|---|---|"]
    for r in report["deregistration_risk"]:
        lines.append(f"| {r['uid']} | {r['incentive']} | {r['trust']} | {r['emission']} | {r['active']} |")
    lines.append("\n_Signals, not verdicts: every finding needs human verification against chain state._")
    return "\n".join(lines) + "\n"
