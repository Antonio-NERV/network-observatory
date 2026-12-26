# Network Observatory

**English** · [简体中文](README.zh-CN.md) · [Version 1.1.0](https://github.com/Antonio-NERV/network-observatory/releases/tag/v1.1.0) · [Results](results.json) · [Citation](CITATION.cff) · [Project index](#project-index)

[DOI 10.5281/zenodo.25657153](https://doi.org/10.5281/zenodo.25657153) · [v1.0.0 · DOI 10.5281/zenodo.25653143](https://doi.org/10.5281/zenodo.25653143) · [Browse 18 tables on Hugging Face](https://huggingface.co/datasets/Antonio-Nerv/network-observatory)

**How long does it take to see the first words of an AI response?** In 668 eligible calls, 233 streams produced a data line within two seconds. None delivered nonempty answer text that early. The median gap within a call was **1.811 seconds**. For a useful latency measure, record both events and check whether the stream finishes.

These eleven studies follow different parts of the request path on one Mac. Each directory contains a bilingual guide, a field dictionary, de-identified tables and offline Python code. No new network tests were run to prepare this release.

**New in v1.1** · All 15 original tables are unchanged. The release adds [20 more DNS pairs](studies/dns/followup.csv), [within-connection transfers](studies/transfer/) and [monitor coverage](studies/telemetry/). In the follow-up, the hostname path returned a response earlier in 19 of 20 pairs. Only four pairs returned HTTP 200. The two DNS batches are analyzed separately.

![Four comparisons. Arrival by two seconds, recommendation changes, delayed flows and clustered failures by entry group.](figures/overview.svg)

## Explore the evidence

| Study | What the records show | What limits the comparison |
|---|---|---|
| [01 · Codex latency](studies/latency/) | Of 182 configurations with consistent path indicators, 144 had slower first text with the larger request. | Historical synthetic workload. Payload size and token count both changed. |
| [02 · LinkScope selection](studies/selection/) | In 102 comparisons the fastest policy changed recommendations 81 times, the composite 5 and the hold policy 1. | Offline replay of short web checks. Next-round dual passes differed by just one. |
| [03 · Backup paths](studies/failover/) | Two entry groups at one provider passed both checks for 0/31 and 11/11 labels in the last round. | Groups selected after inspection. A separate same-server protocol series measures shared failures. |
| [04 · Multiplexing](studies/multiplexing/) | Delaying one return path left 24/24 TrustTunnel H2 flows above 500 ms versus 6/24 each for AnyTLS and Shadowsocks 2022. | Historical loopback experiment. All six batches per mode contained a slow flow. |
| [05 · TCP bursts](studies/bursts/) | At least one check lacked a TCP timing in 1/13 windows before and 12/13 after a burst. | Post hoc windows. The 823-row incident occurred in a different phase. |
| [06 · DNS](studies/dns/) | Passing a hostname returned a response earlier in 58/64 pairs. The median extra time with explicit DoH was 105.085 ms. | Includes non-2xx responses. Order and connection reuse mattered. |
| [07 · Gateway errors](studies/diagnostics/) | In one incident 9/21 local 502 attempts had an upstream 200 field. In a separate day 12/4,260 HTTP 200 calls had an application error. | Aggregated retry attempts and incomplete timing coverage. |
| [08 · Magpie routing](studies/routing/) | A local mock kept a stream on A while a subsequent group request finished through B. | Six-step scenario summary. The script checks consistency only. |
| [09 · Dashboard memory](studies/monitor/) | Hidden LinkScope process footprints totaled 363.16 and 185.21 MiB near 130 seconds. | One run per build. Memory reclamation and process lifetimes can vary. |
| [10 · Transfer sequence](studies/transfer/) | On 7 of 8 connections the last block had a higher effective rate than the first. | Fixed sequence, shared outer path. |
| [11 · Monitor coverage](studies/telemetry/) | All 430 process samples lacked exact descriptor counts. A separate paired check read 380 in both tools. | Two summaries cannot estimate long-run alert coverage. |

### Three numbers with three different units

The [earlier Shadowrocket study](https://doi.org/10.5281/zenodo.25651829) reports **823 routing rows over three clock seconds**, a **194.787-second executor gap** and a **later peak of 510 filtered established sockets**. These observations do not show a fixed limit, total machine outage or which client would survive a repeat. The burst analysis reuses some of those records. No matched stack comparison is available.

## Reproduce locally

Use Python 3.9 or later with the standard library. From the project root, run any of the following.

```sh
python3 -B verify.py
python3 -B verify.py --json
python3 -B studies/bursts/analyze.py
python3 -B plot.py
```

The first command runs all eleven analyses and checks table shapes, counts and selected results. The second prints all results. The third shows one study and its sensitivity analysis. Only the last command rewrites the [overview](figures/overview.svg). [SHA256SUMS](SHA256SUMS) covers the data, analysis scripts, figure and results. The 18 CSV files contain 17,500 rows in different units, including aggregates. Do not combine them into a sample size.

## Scope, privacy and reuse

- Calculations can be reproduced from the published tables. Private-log extraction, original clock alignment and live conditions cannot be reconstructed. The findings have not been peer reviewed. Neighbouring observations may share a connection, failure or server.
- Raw logs, exact wall times, network addresses, subscription links, credentials, request content, profile names and local paths are excluded. Codes are local to each study. Relative timing and rare patterns could still be matched against original records. The publishing accounts are public.
- [MIT license](LICENSE) for the original code, documentation and released tables. Cite **Network Observatory (2026), Network Observatory: Eleven studies of AI streaming and network reliability on macOS, v1.1.0**, with the study and table used. Network Observatory is a project pseudonym. OpenAI Codex assisted with data preparation, code, checks, graphics, writing and translation.

## Project index

Project names link to code. The data links pin the exact Hub revisions. Cite the version and table you use.

| Project | Focus | Data revision | Citation |
|---|---|---|---|
| [Network Observatory](https://github.com/Antonio-NERV/network-observatory) | 11 studies · 18 tables | [Tables](https://huggingface.co/datasets/Antonio-Nerv/network-observatory/tree/0a3363a66808ed69cc5e66ae92e5d826b3cd6cf9) | [10.5281/zenodo.25657153](https://doi.org/10.5281/zenodo.25657153) |
| [Shadowrocket TCP plateau](https://github.com/Antonio-NERV/shadowrocket-tcp-plateau) | Socket snapshots and a separate incident | [Tables](https://huggingface.co/datasets/Antonio-Nerv/shadowrocket-tcp-plateau/tree/4a97d417cc1ead3fd1031d23221b1c3eb884d39f) | [10.5281/zenodo.25651829](https://doi.org/10.5281/zenodo.25651829) |
| [AI Coding Network Bench](https://github.com/Antonio-NERV/ai-coding-network-bench) | Uploads and timing coverage | [Tables](https://huggingface.co/datasets/Antonio-Nerv/ai-coding-network-bench/tree/48fbca543b367f9183245ae8237208fae3293cfe) | [10.5281/zenodo.25657158](https://doi.org/10.5281/zenodo.25657158) |
| [Agent Network Incidents](https://github.com/Antonio-NERV/agent-network-incidents) | Five cases and one comparison | [Tables](https://huggingface.co/datasets/Antonio-Nerv/agent-network-incidents/tree/23790a9066418b3bc301979c708243be962e4c39) | [10.5281/zenodo.25657155](https://doi.org/10.5281/zenodo.25657155) |
| [macOS Memory Guard](https://github.com/Antonio-NERV/macos-memory-guard) | Advisory logic and simulated tests | Bundled synthetic examples | [10.5281/zenodo.25657160](https://doi.org/10.5281/zenodo.25657160) |

**Shared observations.** The burst analysis overlaps the Shadowrocket case. Incident windows B1 and B2 reuse 31 protocol rounds, including round 884 outside the main-route subset here. The benchmark includes overlapping cohorts. Row counts across tables are not an independent sample size.
