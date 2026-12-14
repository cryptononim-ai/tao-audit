# Benchmark sebelum bangun (aturan Jendral: bandingkan entry dulu)

Dicek 14 Des 2026 dari halaman resmi HackQuest + pencarian publik.
**Entry list HackQuest tidak tampil publik di teks halaman** (433+ peserta
terdaftar menurut snippet pencarian; daftar project per track tidak terbuka
tanpa login) — jadi perbandingan memakai entry yang terlihat publik +
tool eksisting yang akan jadi pembanding juri. Ini batas jujurnya.

## Kriteria judging (halaman resmi)
Market relevance 15% · **Incentive mechanism robustness vs gaming/collusion
30%** · Suitability for Bittensor 10% · Technical execution 25% ·
Scalability/sustainability 10% · GTM 10%. Catatan resmi: kriteria per-track
ada di Judging page terpisah (tidak terbuka di fetch publik).
Track 2 bullet resmi termasuk: *"Monitoring and analytics: real-time
visibility into subnet health, emissions, rankings, and consensus anomalies"*
dan *"Testing frameworks: simulate network conditions locally"*.
Syarat submit: overview+track, repo GitHub open-source + prototype jalan,
demo video/walkthrough, pitch deck/ringkasan GTM. Track 2 TIDAK wajib testnet
NetUID (itu Track 1 saja). Tim 1–5, roster lock 12 Jan 2027 23:59 UTC+8.

## Pembanding terlihat
| Pembanding | Apa | Kelemahan/celah |
|---|---|---|
| **Subnet Sentinel** (entry Track 2 terlihat publik, YouTube demo) | Toolkit stress-test: simulasi miner/validator reproduksibel, incentive scoring, 11/11 assertion lolos | Hasilnya synthetic, "live RPC connectivity remains under validation" — simulasi, bukan audit state konsensus nyata; tidak ada CI gate |
| **metagraphed / metagraph.sh** (eksisting, bukan entry) | Explorer + registry 128 subnet, REST/MCP/SDK, health probe | Skala produksi — dashboard/explorer kloningan pasti kalah; bukan auditor anomali |
| **Taosis** (eksisting) | Screener 128 subnet: harga, pool, emission, yield | Analytics harga, bukan deteksi gaming/kolusi |
| **AuroraSubnet** (entry terlihat, condong Track 1) | Subnet DeFi+AI bonding curve + validator quality metrics | Bukan dev tool Track 2 |

## Keputusan konsep
**TaoAudit** — auditor anomali konsensus offline/CI: deteksi klaster
weight-copying (cosine + union-find), konsentrasi stake/emission (HHI),
validator inactive/frozen, hotkey replacement, risiko deregistrasi, health
score 0–100 yang bisa dijelaskan, exit code untuk CI gate.
Alasan menang peluang: (1) menyasar bobot kriteria terbesar 30%
(gaming/collusion) dari sisi dev-tool; (2) bullet resmi "consensus
anomalies" persis; (3) beda dari Sentinel (audit state nyata vs simulasi)
dan dari dashboard (keputusan/gate vs tampilan); (4) realistis selesai +
terbukti test, tanpa dana/KYC/testnet.
Risiko jujur: exporter SDK nyata belum terverifikasi live (sketsa adapter,
field bisa beda antar versi SDK) — ini pekerjaan sisa #1 sebelum submit,
karena juri teknis (Bitstarter/Yuma/subnet owners) akan menanyakannya.
