# Does a fast web check predict the first text from Codex?

[中文说明](#中文说明) · [Measurements](observations.csv) · [Separate capped pairs](capped_pairs.csv) · [Analysis](analyze.py)

Of 668 eligible model calls, **233** received a server-sent event (SSE) data line within two seconds. **Zero** received a nonempty text delta that quickly. The median gap, computed within each request, was **1,811 ms**. A stream can start well before answer text arrives.

## Reproduce the numbers

Run `python3 -B analyze.py` here with Python 3.9 or later. The program reads two local CSV files and prints JSON. It makes no requests. The historical timings are measured data from one Mac. The inputs were synthetic images with a short, fixed output task. No user prompts or outputs are distributed.

### Which observations count?

The uncapped study screened 267 configurations in serial trials using a common model and high reasoning effort. Some configurations received extra trials after initial screening. S and M approximate two historical request sizes. The upstream requests used uncompressed JSON. U was a separate upload check. Its records preserve coverage only.

| Workload | Payload bytes | Input tokens | Records | Model submissions | Successes | Unflagged successes |
|---|---:|---:|---:|---:|---:|---:|
| S | 356,365 | 171 | 386 | 351 | 347 | 339 |
| M | 1,879,025 | 358 | 403 | 366 | 358 | 329 |
| U | 5,600,000 | — | 320 | 0 | 203 | 170 |

Of 1,109 records, 789 were model-path attempts. Of these, 717 reached submission, 705 completed successfully and 37 successes had an interference flag. The latency analysis uses the remaining 668. Missing timing values are never filled with zeros. This selection excludes some of the slowest or least usable paths.

### How well did the short web check rank paths?

Each configuration contributes its median for each workload. Tied observations receive average ranks for Spearman correlation. The top group includes ties at the tenth smallest value.

| Measure | S | M |
|---|---:|---:|
| Eligible configurations | 233 | 225 |
| Only one eligible observation | 206 | 198 |
| Spearman correlation of web and text latency | 0.4746 | 0.2142 |
| Spearman correlation of write and text latency | 0.6562 | 0.8811 |
| Overlap between fastest web and text groups | 2 of 10 and 10 | 0 of 11 and 10 |

The web measurement timed a small GET up to the response headers over an existing TLS connection. The model POST then reused the connection. This differs from an ICMP ping. The write interval largely overlaps the model timer, so their correlation cannot isolate an upload effect. These rankings describe this sample, with many single observations and no held-out validation.

### What changed with a larger request?

Of 221 configurations with results at both sizes, 174 had higher median text latency at M. Requiring a single observed path class across all eligible trials left **182** configurations. In **144** of those, M was slower. The median of within-configuration differences (M minus S) was **+1,281 ms** for text, **+902 ms** for relay writing and **−1.5 ms** for the short GET.

Path matching reduces one source of variation. A shared address can serve many configurations, matching edge labels can hide routing changes and the GET exit may differ from the model exit. Input token counts, time, network conditions and server load could also change. The payload effect is not causally identified. A configuration is not an independent physical route.

## Data dictionary

[observations.csv](observations.csv) has one row per screening or repeat attempt, including pre-submission failures. All times are durations rounded to integer milliseconds before analysis. The rows are shuffled.

| Field | Definition |
|---|---|
| `config` | Randomly reassigned configuration number local to this table. |
| `workload` | S or M for the model, U for the independent upload. |
| `submitted` | 1 if the collector reached its model submission marker, 0 otherwise. No guarantee the server received a full request. |
| `success` | 1 for a completed model response with nonempty text and positive input and output usage, or a successful upload for U. Otherwise 0. |
| `flagged` | 1 for possible shared traffic, monitoring uncertainty or a protective stop. Fallible flag. |
| `path_class` | Random number **within a configuration** for the observed entry address and port, GET exit address and model edge code tuple. Equal numbers across configurations have no meaning. |
| `web_ms` | Elapsed time from short GET start to response headers. |
| `write_ms` | From the start of body writing to the relay's last observed outgoing write. Remote receipt time is unknown. |
| `event_ms` | From model POST start to the first SSE data line, including possible metadata. |
| `text_ms` | From model POST start to the first nonempty output text delta. Client rendering was unobserved. |

The last five columns are populated only for unflagged successful S/M trials. Source ordering, original identifiers, dates, network addresses, operator names and response contents are withheld. Rounding and shuffling reduce identifiability. Repeated patterns can still be matched against an original trace.

## Separate capped comparison

[capped_pairs.csv](capped_pairs.csv) contains ten matched comparisons of two selected paths from an earlier experiment, in shuffled order. The workload used 10,000,268 bytes per request and a 1.5 MiB/s per-path cap. Five pairs ran concurrently (`parallel=1`), five serially (`0`). Prefixes `a_` and `b_` denote fixed paths unrelated to the configuration numbers above. The `text_ms` clock in this earlier experiment **includes connection setup**. The `write_ms` definition is unchanged.

Path B reached text sooner in 9 of 10 pairs. Median A minus B was 3,144 ms for text and 2,896.5 ms for writing. The pair extract covers selected successful comparisons only. Keep this result separate from the uncapped sample. Different timing origins, rate limits, schedules and workloads prevent pooling.

---

## 中文说明

### 网页测速快，Codex 就能更早收到文字吗？

在 668 笔符合条件的模型请求中，**233 笔**在两秒内收到第一条 SSE 数据行，**0 笔**在两秒内收到首个非空文本增量。逐笔相减后，二者的间隔中位数为 **1,811 毫秒**。流已启动时，回答正文可能还没到。

在本目录用 Python 3.9 或更高版本执行 `python3 -B analyze.py` 即可打印 JSON 结果。脚本只读两份本地 CSV，无需联网。所有时延来自单台 Mac 的历史实测。输入使用合成图片，要求模型输出固定的简短内容，公开包不含用户提问或回答。

### 样本如何筛选

在 267 组候选配置上，以相同模型和高推理强度串行测量，不设置应用层限速。初筛后部分配置进行了更多复测。S 和 M 是依据历史请求大小选择的两档未压缩 JSON 负载。U 是独立上传检查，只保留覆盖和成败标记。

| 档位 | 负载字节数 | 输入 Token 数 | 记录数 | 模型提交数 | 成功数 | 未标记干扰的成功数 |
|---|---:|---:|---:|---:|---:|---:|
| S | 356,365 | 171 | 386 | 351 | 347 | 339 |
| M | 1,879,025 | 358 | 403 | 366 | 358 | 329 |
| U | 5,600,000 | — | 320 | 0 | 203 | 170 |

1,109 条记录中有 789 次模型路径尝试，717 次进入提交阶段，705 次完整成功。其中 37 次带干扰标记，余下 668 次用于计时分析。缺测不补零。仅分析成功请求可能漏掉一些最慢或最难使用的路径。

### 网页测速选出的线路是否也能更快收到文字

在各档位内，每组配置取各项指标的中位数。Spearman 相关系数对并列值取平均秩。前十名保留第十名的全部并列项。

| 指标 | S | M |
|---|---:|---:|
| 有效配置数 | 233 | 225 |
| 仅有一次有效记录的配置数 | 206 | 198 |
| 网页首响与首文本的秩相关 | 0.4746 | 0.2142 |
| 外层写入与首文本的秩相关 | 0.6562 | 0.8811 |
| 网页和首文本最快两组的交集 | 各 10 组，重合 2 组 | 分别 11、10 组，重合 0 组 |

网页指标测量在已建 TLS 连接上发起短 GET 到收到响应头的时间，随后模型 POST 复用该连接。未测 ICMP Ping。外层写入与首文本的计时区间大幅重叠，无法用相关系数分离上传的影响。大量配置只有单次样本，也未进行独立时段预测验证。

### 请求变大后的差异

两档均有结果的 221 组配置中，174 组的 M 档首文本中位耗时更长。进一步限定同一配置在所有有效测量中的路径标记一致，保留 **182 组**，其中 **144 组**在 M 档更慢。每组先计算 M 减 S，再对差值取中位数，首文本为 **+1,281 毫秒**，外层写入为 **+902 毫秒**，短 GET 为 **−1.5 毫秒**。

不同配置可共享相同入口，边缘标签相同也可能发生路由变化。短 GET 出口未必等同于模型实际出口。输入 Token 数、测量时间、网络和服务端负载也可能影响结果。不能将上述差异全部归因于请求体大小，也不能将各配置视作相互独立的物理线路。

### 字段说明

[观测表](observations.csv)每行对应一次初筛或复测，包含提交前失败。所有耗时先四舍五入至整数毫秒，随后复算，行顺序已打乱。

| 字段 | 含义 |
|---|---|
| `config` | 仅在本表内有效的随机重编号。 |
| `workload` | S、M 为模型请求，U 为独立上传。 |
| `submitted` | 1 表示到达模型提交标记，0 表示未到达。无法确认服务端收齐请求。 |
| `success` | 模型完整结束、收到非空文本且输入输出用量都为正，或 U 上传检查成功时为 1，否则为 0。 |
| `flagged` | 1 代表可能存在共享流量、监测不确定或保护中止，标记可能有误。 |
| `path_class` | 根据入口地址和端口、短 GET 出口地址、模型边缘代码组合，在每个配置内部单独随机编号。跨配置的相同编号没有关联。 |
| `web_ms` | 短 GET 发起至收到响应头。 |
| `write_ms` | 开始写入请求体至中继最后一次观测到上行写入。无法确定对端实际收齐时间。 |
| `event_ms` | 模型 POST 开始至首条 SSE 数据行，可能只含元信息。 |
| `text_ms` | 模型 POST 开始至首个非空输出文本增量。未测客户端绘制时间。 |

末五列只为未标记干扰、成功的 S 和 M 样本保留。已剔除原始顺序、原始标识、日期、网络地址、运营者名称及响应内容。持有原记录的人仍可能通过重复模式匹配到样本。

### 独立的限速对照

[限速配对表](capped_pairs.csv)保留另一轮较早实验中两条选定路径的 10 组配对，已打乱行序。每个请求体 10,000,268 字节，每条路径限速 1.5 MiB/s。5 组并行（`parallel=1`），5 组串行（`0`）。前缀 `a_` 和 `b_` 表示两条固定路径，与上表配置编号无关。这里的 `text_ms` **包含建连阶段**，`write_ms` 定义不变。

10 组中有 9 组 B 先收到文本。逐对计算 A 减 B，首文本差值中位数为 3,144 毫秒，外层写入为 2,896.5 毫秒。只收录选定的成功配对。两次研究的计时起点、限速、调度方式与负载都不同，需要分开报告。
