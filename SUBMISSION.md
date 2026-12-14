# HackQuest submission pack — TaoAudit (ready to paste)

Event: https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon
Track: **Track 2: Tools and Infrastructure**
Deadline: 12 Jan 2027 23:59 UTC+8 (22:59 WIB). Entry free; KYC only at
payout (official page: USDC within 30 days, standard KYC/sanctions check).
Team: solo (1 member). Pre-existing project: **No** — built fresh during
the hackathon (14 Dec 2026).

## Project name
TaoAudit — Bittensor Consensus-Anomaly Auditor

## Short description (one line)
Offline, CI-gateable CLI that audits a Bittensor metagraph snapshot for
weight-copying clusters, stake/emission concentration, frozen/inactive
validators and slot takeovers — explainable 0–100 health score, JSON +
Markdown reports, `--fail-on` exit code for deploy pipelines.

## Overview
Every Bittensor dashboard shows emissions. None tells a subnet owner whether
consensus on their subnet is being gamed — or stops a deploy when it is.
TaoAudit turns a metagraph snapshot into findings: pairwise cosine-similarity
clustering of validator weight vectors (weight-copying / coordinated voting),
Herfindahl–Hirschman stake & emission concentration, inactive and
weightless validators, frozen weights, hotkey-replacement churn between
snapshots, and deregistration risk. Every finding is labelled a signal, not
a verdict. Zero dependencies (Python stdlib), deterministic, runs offline in
under a minute — reproducible in a judge's terminal and safe to gate CI on.

The SDK exporter (`examples/export_snapshot.py`, bittensor SDK v11,
`sub.subnets.metagraph` + `sub.weights.weights`, read-only, no wallet) was
verified live on testnet netuid 1 at block 8659795 (256 UIDs, 129 validator
permits): health 80/100, stake HHI 0.247, top-10 emission share 90.8%.
The captured live snapshot ships in the repo
(`examples/live_testnet_snapshot.json`) so judges can reproduce the audit
without network access. Finney uses the same code path.

Differentiation: explorers (metagraph.sh, Taosis) browse prices/rankings;
simulators (e.g. Subnet Sentinel) stress-test synthetic miners. TaoAudit
audits observed consensus state and gates pipelines — the exact
"gaming/collusion/weight-copying" robustness the judging criteria weight at
30%, delivered as a Track 2 monitoring/analytics dev tool ("consensus
anomalies" is an explicit Track 2 bullet).

## Links
- GitHub (open source, MIT): https://github.com/cryptononim-ai/tao-audit
- Demo video: `demo.mp4` in repo root (37s terminal walkthrough:
  synthetic copy-cluster detection → live testnet audit → CI gate exit 2 →
  13/13 tests). Upload this file where the form asks for demo video.
- Pitch / GTM: `PITCH.md` in repo. Competitor benchmark: `BENCHMARK.md`.

## How to run (for judges)
```bash
git clone https://github.com/cryptononim-ai/tao-audit && cd tao-audit
python3 -m tao_audit audit examples/sample_snapshot.json --prev examples/sample_snapshot_prev.json
python3 -m tao_audit audit examples/live_testnet_snapshot.json
python3 -m unittest discover -s tests   # 13 tests
```

## GTM summary
Free OSS CLI → hosted scheduled audits + Telegram/Discord alerts per subnet
(paid tier) → due-diligence health index for incubators/investors. First
customers: subnet owners and validator operators. Roadmap: scheduled
snapshot diffing + alerts → commit-reveal-aware weight analysis → public
per-subnet health index.
