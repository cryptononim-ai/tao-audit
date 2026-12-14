# TaoAudit — one-page pitch (Track 2)

**Hook:** Every Bittensor dashboard shows you emissions. None of them tells
you whether consensus on your subnet is being gamed — or stops your deploy
when it is.

**Problem.** Weight-copying and coordinated validator voting quietly drain
emissions from honest miners and destroy subnet credibility. Owners discover
it late, by eyeballing explorers built for prices, not anomalies.

**Product.** TaoAudit: a zero-dependency CLI that audits a metagraph snapshot
— weight-copy clusters (cosine similarity + clustering), stake/emission
concentration (HHI), frozen/inactive validators, hotkey-replacement churn,
deregistration risk — and emits an explainable 0–100 health score, a Markdown
report for humans, JSON for machines, and a `--fail-on` exit code for CI.

**Why Bittensor-native.** It operationalises the exact adversarial behaviours
Bittensor's incentive design must resist (gaming, collusion, weight-copying)
as a developer tool any subnet can run on every weight update.

**Differentiation.** Explorers (metagraph.sh, Taosis) browse; simulators
stress-test synthetic miners. TaoAudit audits observed consensus state and
gates pipelines — offline, deterministic, reproducible in a judge's terminal
in under a minute.

**GTM.** Free OSS CLI → hosted scheduled audits + Telegram/Discord alerts per
subnet (paid tier) → due-diligence health index for incubators/investors.
First customers: subnet owners and validator operators; channel: subnet
Discords, Bitstarter/Yuma ecosystem, HackQuest alumni.

**Roadmap.** SDK exporter verified on testnet → scheduled diffing + alerts →
commit-reveal-aware analysis → public per-subnet health index.

**Ask.** Track 2 prize + ecosystem feedback from subnet-owner judges.
