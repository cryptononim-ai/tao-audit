"""Export a real metagraph snapshot for TaoAudit (bittensor SDK v11).

    pip install bittensor          # v11.x, verified live 2026-12-14
    python3 examples/export_snapshot.py --netuid 1 --network test > snapshot.json
    python3 -m tao_audit audit snapshot.json

Read-only: no wallet, no signing, no funds. Uses the v11 typed reads:
``sub.subnets.metagraph(netuid)`` for per-neuron records and
``sub.weights.weights(netuid)`` for validator weight rows
({validator_uid: {miner_uid: fraction}}).
Verified live on testnet (netuid 1, block 8659786, 256 UIDs, 129 validator
permits, 7 weight rows). Finney uses the same code path; if the public
finney WebSocket endpoint is unreachable from your network, pass another
endpoint via --network wss://...
"""
import argparse, datetime, json, sys

def _f(v):
    # SDK v11 Balance: float() is not meaningful; .amount is the decimal value.
    if hasattr(v, "amount"):
        try: return float(v.amount)
        except Exception: return 0.0
    try: return float(v)
    except Exception: return 0.0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--netuid", type=int, required=True)
    ap.add_argument("--network", default="finney",
                    help="finney | test | local | wss://endpoint")
    args = ap.parse_args()
    try:
        import bittensor as bt
    except ImportError:
        sys.exit("bittensor SDK not installed: pip install bittensor")
    sub = bt.Subtensor(network=args.network)
    mg = sub.subnets.metagraph(netuid=args.netuid)
    weights = sub.weights.weights(netuid=args.netuid) or {}
    neurons = []
    for n in mg:
        row = weights.get(n.uid) or weights.get(str(n.uid)) or {}
        w = {str(k): float(v) for k, v in row.items() if float(v) > 0}
        neurons.append({
            "uid": int(n.uid), "hotkey": str(n.hotkey),
            "stake": _f(n.total_stake), "emission": _f(n.emission),
            "incentive": _f(n.incentive), "trust": _f(n.trust),
            "validator_trust": _f(n.consensus),
            "active": bool(n.active),
            "is_validator": bool(n.validator_permit),
            **({"weights": w} if w else {}),
        })
    json.dump({
        "netuid": args.netuid, "block": int(mg.block),
        "captured_at": datetime.datetime.now(datetime.timezone.utc)
                           .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "synthetic": False, "network": args.network,
        "neurons": neurons,
    }, sys.stdout, indent=1)

if __name__ == "__main__":
    main()
