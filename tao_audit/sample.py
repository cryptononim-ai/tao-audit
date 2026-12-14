"""Deterministic SYNTHETIC snapshots for demo/tests. Not chain data.
Plants: a 3-validator weight-copy cluster, concentrated stake, one hotkey
replacement and one frozen validator between prev -> curr."""
import random

def _snap(block, rng, copy_weights, hotkey_suffix, frozen):
    neurons = []
    for uid in range(64):
        is_val = uid < 10
        n = {"uid": uid, "hotkey": f"5Synthetic{uid:03d}{hotkey_suffix if uid==40 else ''}",
             "stake": round(50000/(uid+1) if is_val else rng.uniform(0, 50), 2),
             "emission": round(rng.uniform(0.01, 1.0) if uid > 20 else rng.uniform(0.5, 2.0), 4),
             "incentive": round(rng.uniform(0, 0.02) if uid > 55 else rng.uniform(0.02, 0.2), 4),
             "trust": round(rng.uniform(0.5, 1.0), 3),
             "validator_trust": round(rng.uniform(0.8, 1.0), 3) if is_val else 0,
             "active": uid != 9, "is_validator": is_val}
        if is_val:
            if uid in (2, 3, 4):  # planted copy cluster
                n["weights"] = dict(copy_weights)
            elif uid == 5 and frozen:
                n["weights"] = {"20": 0.5, "21": 0.5}
            else:
                picks = rng.sample(range(10, 64), 6)
                raw = [rng.random() for _ in picks]; tot = sum(raw)
                n["weights"] = {str(p): round(r/tot, 4) for p, r in zip(picks, raw)}
        neurons.append(n)
    return {"netuid": 999, "block": block, "captured_at": "SYNTHETIC-DEMO",
            "synthetic": True, "neurons": neurons}

def make_sample():
    copy_w = {"20": 0.40, "21": 0.30, "22": 0.20, "23": 0.10}
    prev = _snap(100000, random.Random(7), copy_w, "A", frozen=True)
    curr = _snap(100360, random.Random(8), copy_w, "B", frozen=True)
    # uid 5 frozen across snapshots; uid 40 hotkey replaced (suffix A->B)
    return prev, curr
