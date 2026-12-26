# How often should a route recommendation change?

[中文说明](#选线建议应该多久变一次) · [Trace](measurements.csv) · [Replay](analyze.py)

**Keeping a working route produced one change in 102 comparisons. Chasing the fastest response produced 81.** This was a retrospective replay on one Mac. No route actually switched as part of this analysis.

| Policy | Recommendation changes | Both checks passed next round | Target A times observed | A median (ms) | A P95 (ms) |
|---|---:|---:|---:|---:|---:|
| Fastest this round | 81 | 100/102 | 100 | 346.5 | 830 |
| LinkScope composite | 5 | 101/102 | 101 | 397 | 1,469 |
| Composite without earlier model benchmark | 2 | 101/102 | 101 | 396 | 718 |
| Keep while both pass, start at rank 1 | 1 | 101/102 | 101 | 357 | 719 |

## How to replay

Run `python3 -B analyze.py` in this directory. Python 3.9+ prints one JSON document. For another trace with the same columns and assumptions, import `read_segments` and `evaluate`, then call `evaluate(read_segments(path))`. No network, proxy client, system logs or additional packages are required.

- The frozen recording contains 117 complete rounds on one local network label with the same 118 route labels across four providers. The 13,806 rows include unsuccessful checks. The usual interval was about 30 minutes. We reset history across incomplete rounds or gaps over 50 minutes. The three runs contain 72, 27 and 18 rounds.
- Each run starts with five observations. The first decision uses rounds 1–5. Round 6 evaluates that choice and produces the next one. This gives 67 + 22 + 13 comparisons. We count each change between consecutive recommendations, including the final recommendation in each run. Initial choices and resets do not count as changes.
- The original monitor made two short HTTPS checks per route in sequence. A requested a public robots file and required HTTP 200 with the expected content marker. B required HTTP 204. The checks had a four-second connection timeout and a six-second total timeout. Routes within a round were sampled at different instants.
- `both_passed` counts the rounds with valid times for both targets. Latencies summarize all observed A times for the previous choice. The nearest-rank P95 is sorted position ceil(0.95 × n), starting at one. Empty times never become zero.

## Fields in measurements.csv

| Column | Definition |
|---|---|
| `segment`, `round` | Run and chronological observation number within a run, both starting at 1. |
| `route`, `entry` | Randomly reassigned integer labels for a candidate configuration and its observed entry group. The entry changed for 16 routes. No physical independence is assumed. |
| `a_ms`, `b_ms` | Target-specific time to first byte in milliseconds. A blank means the collector recorded no valid positive time. Failure and missing coverage can both produce blanks. |
| `prior_milli` | Earlier model benchmark quality transformed to a 0–1 scale, multiplied by 1,000 and rounded. Zero with zero support indicates no usable prior. |
| `support` | Number of earlier successful medium-payload samples, capped at 10. |
| `age_h` | Age of the earlier benchmark at this round in rounded hours. Absolute dates are withheld. |

## Rules and checks

**Fastest** chooses the lowest A time among candidates passing both checks. B breaks ties. **Hold** starts with the candidate at a specified rank in that ordering and changes to the fastest only after a failed or missing check. Varying the initial rank from 1 through 10 in each run produced 1–3 changes, 99–101 dual passes and P95 values of 634–1,791 ms. The low number of changes was more consistent than the tail result.

**Composite** screens the last 20 rounds for failures, slow checks and concentrated entry failures. Its score combines a stability term (68%) and web latency (32%), blends in a fading historical estimate and penalizes slow responses. An eligible incumbent yields only after the same challenger leads by at least five points in two consecutive decisions. The [implementation](analyze.py) specifies all cutoffs. The replay omits account quotas, application feedback, live selections and auxiliary path caches.

The historical estimate uses earlier median times in seconds to first text for medium and large requests. For a median `x` and scale `s`, quality is `1 / (1 + (x/s)²)`. Use scale 5 for medium and 16 for large. When both are available the blend is 65% medium and 35% large. Otherwise only the medium benchmark contributes. The weight starts at up to 12% and halves every seven days. These estimates predate the replay. Their underlying private route mapping is withheld. The two original policies reproduce the archived aggregate results after rounding the prior and its age. The comparison without a prior sets its weight to zero.

**Limits.** This selected window has only three runs, few failures and serially correlated observations. Hold and the comparison without a prior were added retrospectively. A difference of one success cannot establish superior reliability. Check times measure short web traffic. They cannot establish the impact of actual switches on long streams, model latency or future outages. Route identities are local to this table. A party holding the source observations may still recognize timing patterns.

---

# 选线建议应该多久变一次

[原始记录的脱敏投影](measurements.csv) · [离线回放脚本](analyze.py)

**在 102 次相邻轮次的比较中，保持可用线路的策略只改选了 1 次，每轮追求最快响应的策略改选了 81 次。** 这是单台 Mac 上既有记录的回放，分析期间没有实际切换线路。

| 策略 | 建议变化次数 | 下一轮双项通过 | 目标 A 有效耗时数 | A 中位数（毫秒） | A P95（毫秒） |
|---|---:|---:|---:|---:|---:|
| 本轮最快 | 81 | 100/102 | 100 | 346.5 | 830 |
| LinkScope 综合评分 | 5 | 101/102 | 101 | 397 | 1,469 |
| 综合评分，去掉历史模型基准 | 2 | 101/102 | 101 | 396 | 718 |
| 从最快开始，双项通过就保留 | 1 | 101/102 | 101 | 357 | 719 |

## 如何复算

在本目录运行 `python3 -B analyze.py`，使用 Python 3.9 或更高版本即可输出 JSON。其他满足相同字段和条件的记录可通过 `evaluate(read_segments(path))` 回放。无需联网、读取系统日志、使用代理客户端或安装额外包。

- 冻结样本覆盖同一本地网络标签下的 117 个完整轮次。每轮候选名单相同，共四家服务的 118 个配置，保留未通过记录，总计 13,806 行。通常约半小时一轮。遇到不完整轮次或间隔超过 50 分钟就重置历史，得到 72、27、18 轮的三段记录。
- 每段用第 1 至 5 轮形成首次建议。第 6 轮检查上次建议，同时产生新建议。三段分别有 67、22、13 次可比较。相邻建议不同就记一次变化，每段末轮仍计变化，初选和跨段重置均不计。
- 历史程序依次检查两个 HTTPS 目标。目标 A 请求公开的 robots 文件，要求 HTTP 200 且内容符合预期，目标 B 要求 HTTP 204。连接超时 4 秒，总超时 6 秒。同轮不同配置的采样时刻有差异。
- `both_passed` 统计两个目标均有有效耗时的轮次。延迟仅使用上轮所选配置的目标 A 有效观测。P95 取升序第 ceil(0.95 × n) 个值，从 1 开始。空值不补零。

## 字段说明

| 列名 | 含义 |
|---|---|
| `segment`、`round` | 段号和段内轮序，均从 1 开始。 |
| `route`、`entry` | 分别代表配置和观测入口组，均已随机重新编号。有 16 个配置曾变更入口。不同编号不保证物理路径独立。 |
| `a_ms`、`b_ms` | 两个目标的首字节耗时，单位为毫秒。空白表示没有有效正数，可能是检查失败或缺测。 |
| `prior_milli` | 历史模型测速转换为 0 至 1 的质量分，乘 1,000 再取整。与样本数同时为零表示无可用历史基准。 |
| `support` | 历史中等请求体成功样本数，上限 10。 |
| `age_h` | 该轮距历史基准的时间，取整到小时，不保留绝对日期。 |

## 策略与证据边界

**追快**在双通过配置中选 A 耗时最短的，并列时比较 B。**保留**仅在当前线路任一项失败或缺测时改选当轮最快。把每段首次选择从第 1 名改到第 10 名，十种初选结果中，建议变化 1–3 次，双通过 99–101 次，P95 在 634–1,791 毫秒之间。少改选的结果较稳定，尾延迟则受初选影响较大。

**综合评分**最多回看 20 轮，排除近期不稳定、慢响应过多和入口集中失败的候选。按稳定性 68%、网页延迟 32% 合成，再混入随时间衰减的历史分，扣除慢响应罚分。当前线路仍符合条件时，仅当同一候选连续两轮领先至少 5 分才改选。完整阈值见[脚本](analyze.py)。回放未使用套餐信息、应用反馈、实际选择或其他路径缓存。

历史分基于更早的中等和大请求体首文本中位耗时。以秒为单位，耗时为 `x`，尺度为 `s`，换算公式为 `1 / (1 + (x/s)²)`。两档尺度分别为 5 和 16。两档齐全时按中等 65%、大包 35% 混合，只有中等档时用该档。历史权重最多 12%，每七天减半。未公开基准与原始配置的对应关系。使用取整后的先验和时间仍能复算原有综合与追快策略的汇总结果。去除先验的对照将其权重设为零。

**限制。** 三段观测之间有空档，段内各轮相互关联，失败样本少。保留策略和去除先验的对照均为事后补充。多成功一次不足以判定可靠性占优。短网页请求不能衡量实际切换对长流、模型首文本或未来故障的影响。匿名编号仅在本表内有意义，持有原始观测的人仍可能通过时序识别样本。
