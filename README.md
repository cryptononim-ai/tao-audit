# TaoAudit — Bittensor Subnet Consensus-Anomaly Auditor

**2026 Bittensor Global Hackathon · Track 2: Developer Tools & Infrastructure**
Deadline: 12 Jan 2027, 23:59 UTC+8 (22:59 WIB) · Prize pool track: $3,000
(1st $1,500 · 2nd $1,000 · 5 × $100 community) · Payout USDC, KYC at payout only.
Official page: https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon

> Status: MVP + live-verified SDK exporter. Built fresh for this hackathon (no pre-existing code).

## The problem

Subnet dashboards show price, emission and rankings. They do not answer the
question subnet owners and validators actually lose money on:

> *Is consensus on my subnet being gamed — weight-copying, coordinated
> validator clusters, frozen weights, slot takeovers — and can I gate a
> deploy on it in CI?*

Weight-copying and collusion are the named adversarial behaviours in the
hackathon's own judging criteria (incentive-mechanism robustness, 30%), and
"consensus anomalies" is an explicit Track 2 bullet. TaoAudit turns a
metagraph snapshot into an explainable health score + findings, offline and
deterministically, with a CI exit code.

## What it detects

| Signal | Method |
|---|---|
| Weight-copying clusters | Pairwise cosine similarity of validator weight vectors (≥0.98 default), union-find clustering; ≥3 = high, ≥4 = critical |
| Stake / emission concentration | Herfindahl–Hirschman Index + top-10 share |
| Inactive / weightless validators | Permit holders not active or publishing no weights |
| Slot takeover / churn | Hotkey replacement per UID, joined/left UIDs between snapshots |
| Frozen weights | Validator weight vector identical to previous snapshot |
| Deregistration risk | Miners ranked by incentive → trust (next to be deregistered) |
| Emission movers | Largest per-UID emission deltas between snapshots |

Every finding is a **signal, not a verdict** — the report says so, and small
miner sets can legitimately produce similar weight vectors.

## Quickstart (stdlib only, Python ≥3.10, zero dependencies)

```bash
cd bittensor-track2
python3 -m tao_audit sample                      # labelled SYNTHETIC demo pair
python3 -m tao_audit audit examples/sample_snapshot.json \
        --prev examples/sample_snapshot_prev.json
python3 -m tao_audit audit examples/sample_snapshot.json --format json
python3 -m tao_audit audit snapshot.json --fail-on high   # CI gate: exit 2
python3 -m unittest discover -s tests -v         # 13 tests
```

The synthetic demo plants a 3-validator copy cluster (UIDs 2–4), an inactive
validator, concentrated stake, one hotkey replacement (UID 40) and frozen
weights — the audit must find all of them, and the test suite asserts it does.

## Real chain data

`examples/export_snapshot.py` is a read-only adapter for the official
`bittensor` SDK **v11** (`pip install bittensor`, no wallet/signing/funds):
`sub.subnets.metagraph(netuid)` + `sub.weights.weights(netuid)`.
**Verified live 2026-12-14** on testnet netuid 1 (block 8659795, 256 UIDs,
129 validator permits): `examples/live_testnet_snapshot.json` audits to
health 80/100, stake HHI 0.247, top-10 emission share 90.8%. Finney uses the
same code path (pass `--network finney` or a `wss://` endpoint). Any other
exporter works if it emits the same schema — the auditor itself never touches
the network, which is what makes it CI-safe and reproducible.

## Why not another dashboard / simulator?

- **Explorers/dashboards** (e.g. metagraph.sh, Taosis) already cover subnet
  browsing, prices and rankings at production scale — a hackathon clone loses.
- **Stress-test simulators** already exist in this track (e.g. Subnet Sentinel,
  synthetic simulation assertions). TaoAudit is complementary: it audits
  *observed* consensus state, not simulated miners.
- **Gap filled:** an offline, dependency-free, CI-gateable anomaly auditor a
  subnet team can run on every weight update / deploy.

## Go-to-market (short pitch)

- **Users:** subnet owners, validator operators, Bitstarter-style incubators
  doing due diligence on subnet health before listing/funding.
- **Wedge:** free open-source CLI (this repo) → hosted scheduled audits +
  alerting (Telegram/Discord) per subnet as the paid tier.
- **Roadmap:** ① SDK exporter verified on testnet ✓ → ② scheduled snapshot
  diffing + alerts → ③ commit-reveal-aware weight analysis → ④ public
  per-subnet health index.

## Layout

```
tao_audit/core.py    analytics (HHI, cosine clusters, drift, scoring, report)
tao_audit/cli.py     audit / sample commands, --fail-on CI gate
tao_audit/sample.py  deterministic synthetic demo data (labelled synthetic)
examples/            SDK exporter sketch + generated sample snapshots
tests/test_core.py   unittest suite
BENCHMARK.md         competitor/entry comparison done before building
PITCH.md             one-page pitch / GTM summary for the submission form
```
