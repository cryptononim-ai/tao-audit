"""CLI: python3 -m tao_audit audit snapshot.json [--prev old.json] [--format md|json] [--fail-on high]"""
import argparse, json, sys
from .core import audit, render_markdown, SEV_ORDER
from .sample import make_sample

def main(argv=None):
    ap = argparse.ArgumentParser(prog="tao-audit", description="Bittensor subnet consensus-anomaly auditor (offline, CI-friendly).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("audit"); a.add_argument("snapshot")
    a.add_argument("--prev"); a.add_argument("--format", choices=["md","json"], default="md")
    a.add_argument("--copy-threshold", type=float, default=0.98)
    a.add_argument("--fail-on", choices=list(SEV_ORDER), default=None,
                   help="exit 2 if any finding >= this severity (CI gate)")
    s = sub.add_parser("sample", help="write a labelled SYNTHETIC demo snapshot pair")
    s.add_argument("--out", default="examples/sample_snapshot.json")
    s.add_argument("--prev-out", default="examples/sample_snapshot_prev.json")
    args = ap.parse_args(argv)
    if args.cmd == "sample":
        prev, curr = make_sample()
        for path, data in [(args.prev_out, prev), (args.out, curr)]:
            with open(path, "w") as fh: json.dump(data, fh, indent=1)
            print(f"wrote {path} (SYNTHETIC demo data, not chain state)")
        return 0
    with open(args.snapshot) as fh: snap = json.load(fh)
    prev = None
    if args.prev:
        with open(args.prev) as fh: prev = json.load(fh)
    report = audit(snap, prev, copy_threshold=args.copy_threshold)
    print(json.dumps(report, indent=1) if args.format == "json" else render_markdown(report))
    if args.fail_on and any(SEV_ORDER[f["severity"]] >= SEV_ORDER[args.fail_on] for f in report["findings"]):
        print(f"CI GATE: finding >= {args.fail_on}", file=sys.stderr); return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
