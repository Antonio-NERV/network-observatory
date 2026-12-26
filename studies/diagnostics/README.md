# Where did the 502 appear, and did the stream finish?

[中文说明](#中文说明) · [Two incidents](errors.csv) · [A separate day](day.csv) · [Offline summary](analyze.py)

A local gateway can report HTTP 502 after an upstream response has already started. In incident B, **9 of 21 local 502 attempts** had an upstream status field of 200. In a separate 24-hour window, **12 of 4,260 HTTP 200 calls** carried an application error. Record the client status, upstream status and stream completion separately.

## Two historical incidents on one Mac

| Incident | Local 502 attempts | What the local evidence showed |
|---|---:|---|
| A · CC Switch | 40 | 34 connection errors, 4 broken pipes and 2 client records without a matching relay record |
| B · Magpie | 21 | 9 interrupted responses with an upstream 200 field and 12 POST end-of-file errors with upstream status unknown |

In A, 32 attempts preceded the observed changes. Four broken pipes fell in the second of a route change. Two connection errors and two unmatched client records fell in the second of a subscription change. In B, five interruptions occurred in the first wave, twelve POST failures during retries and four interruptions in the second of a route change.

The client and gateway logs were aligned by timing. In B, estimated end times came from recorded start times plus durations. Simultaneous retries can be ambiguous. These counts include repeat attempts during two selected incidents. No denominator of successful traffic is available here. A change in the same second cannot establish event ordering or the initial cause. Neither the component responsible nor an upstream 502 can be inferred from the local status alone.

### Fields in [errors.csv](errors.csv)

- `incident` groups a single episode under a short anonymous code. A and B mark distinct episodes.
- `period` assigns a relative phase. `before` precedes observed changes, `initial` denotes the first wave and `retry` denotes its retry phase. `route_second` and `subscription_second` mark a shared clock second with the indicated change.
- `category` records the local classification. `connect` means a connection error, `broken_pipe` a write failure and `no_relay_match` an unmatched client record. `interrupted` means an interrupted stream and `post_eof` an end-of-file error during POST.
- `upstream_status` preserves the recorded upstream HTTP code when available. `unknown` includes cases where this field was absent from the extract.
- `count` is the number of local 502 attempts in the cell. Each attempt appears once.

## A separate 24-hour sample

The [daily counts](day.csv) cover regular Codex calls in local relay telemetry that started within a fixed 24-hour window and finished by its end. Title generation, input prediction and other auxiliary categories were excluded. This window has a separate denominator from the incident tables.

| Coverage | Count |
|---|---:|
| Regular records | 4,482 |
| HTTP 200 | 4,260 |
| Confirmed complete with HTTP 200 | 4,247 |
| Complete with valid first timing | 4,245 |
| Complete with both timings | 756 |
| Paired gap at least 10 seconds | 144 |
| Paired gap at least 30 seconds, included in the previous row | 77 |

The relay's first timing and first text timing were equal in 412 of 756 pairs. The paired median gap is therefore zero, despite a long upper tail. Most completions have no usable paired text timing. Tool activity can occur without text, and missingness may be selective. The relay's first timing can differ from the first SSE data line measured in the separate synthetic workload study. Neither measures screen rendering.

### Fields in [day.csv](day.csv)

- `outcome` assigns each record to one cell. `not_200` includes all records outside HTTP 200. Among HTTP 200 records, application errors take priority (`api_error`), a completion marker yields `complete`, and the remaining unclassified record is `unknown`.
- `gap` is `excluded` outside the completed subset. Each timing must be positive and no greater than total elapsed time plus 2 ms. An invalid or absent first timing gives `invalid_first`. A valid first timing without usable text timing gives `no_text_timing`.
- For valid pairs, subtract the relay's first timing (`ttft_ms`) from its first text timing (`first_text_ms`). No negative gaps occurred. `same` means zero, `lt10` means greater than zero and below 10 seconds, `10to30` means 10 to less than 30 seconds and `ge30` means at least 30 seconds.
- `count` is the number of records in that cell. Data are grouped before publication. The tables cannot reconstruct individual requests, verify raw event alignment or identify a failed network hop.

## Reproduce or summarize your own counts

From this directory, use Python 3.9 or later. With no arguments, the program reads both bundled tables and prints one JSON object. Supplying one or both options uses only the named local files. Match the CSV column order, labels and nonnegative integer counts. Use one to three uppercase letters for each incident code. Rows sharing a category are added. Avoid double counting and keep raw logs private.

```sh
python3 -B analyze.py
python3 -B analyze.py --errors errors.csv
python3 -B analyze.py --day day.csv
```

---

## 中文说明

### 502 出现在哪一层，响应流最终完成了吗？

本地网关可能在上游响应已经开始后报告 502。事件 B 的 21 次本地 502 中，**9 次的上游状态字段为 200**。另一段 24 小时的观察中，**4,260 笔 HTTP 200 中有 12 笔记录应用错误**。诊断时应分开记录客户端状态、上游状态和响应流完成情况。

### 同一台 Mac 的两次历史事件

| 事件 | 本地 502 尝试次数 | 本地证据 |
|---|---:|---|
| A · CC Switch | 40 | 34 次连接错误、4 次写入管道断开、2 条客户端记录未匹配到网关记录 |
| B · Magpie | 21 | 9 次上游状态字段为 200 后断流，12 次 POST 提前读到文件结束且上游状态未知 |

事件 A 中有 32 次先于所观察到的切换。4 次写入管道断开与节点切换同秒，2 次连接错误和 2 条未匹配记录与订阅切换同秒。事件 B 中首波有 5 次断流，重试期间有 12 次 POST 失败，另有 4 次断流与换线同秒。

客户端与网关日志按时间对齐。事件 B 根据开始时间加持续时长估计结束时刻，同时重试可能造成配对歧义。两次事件均为事后选取，计数包含重试，缺少同期全部请求分母。同一秒无法判定先后顺序，也无法说明切换引发了最初故障。只凭本地状态无法判断责任方或确认上游返回过 502。

### [事件表](errors.csv) 字段

- `incident` 为匿名事件代号，A、B 各自代表一次事件。
- `period` 为相对阶段。`before` 表示观察到切换前，`initial` 表示首波，`retry` 表示重试期间，`route_second` 和 `subscription_second` 分别表示与节点、订阅切换同秒。
- `category` 为本地分类。`connect` 表示连接错误，`broken_pipe` 表示写入管道断开，`no_relay_match` 表示仅有客户端记录，`interrupted` 表示断流，`post_eof` 表示 POST 时提前读到文件结束。
- `upstream_status` 保留已记录的上游 HTTP 状态。原摘录无该字段时也记为 `unknown`。
- `count` 为该组合下本地 502 的尝试次数，每次尝试只计一次。

### 独立的 24 小时观察

[日汇总表](day.csv)选取一个固定的 24 小时窗口，统计窗口内开始、截至窗口末已结束的本地转发记录，仅含 Codex 常规调用。标题生成、输入预测等辅助调用已排除，分母与上面的历史事件分开。

| 观察范围 | 笔数 |
|---|---:|
| 常规调用记录 | 4,482 |
| HTTP 200 | 4,260 |
| HTTP 200 且有明确完成标记 | 4,247 |
| 完成且首项计时有效 | 4,245 |
| 完成且首项与首文本两项计时均有效 | 756 |
| 配对间隔至少 10 秒 | 144 |
| 配对间隔至少 30 秒，已包含在上一行 | 77 |

756 对中有 412 对两项计时相同，因此逐笔差值中位数为零，仍有部分请求等待很久。大部分完成记录没有可用的成对首文本时间。工具调用可能没有文本输出，缺测也可能有选择性。网关首项计时与合成请求实验中首条 SSE 数据行的定义可能不同，两者均未测量屏幕绘制时间。

### [日汇总表](day.csv) 字段

- `outcome` 为互斥结果分类。未记录为 HTTP 200 的归入 `not_200`。在 HTTP 200 中，优先识别应用错误 `api_error`，有明确完成标记者记为 `complete`，其余未明确者记为 `unknown`。
- `gap` 对未确认完成的记录填 `excluded`。每项计时必须为正，且不超过总时长加 2 毫秒。首项计时无效或缺失时为 `invalid_first`，首项有效但无可用首文本计时时为 `no_text_timing`。
- 有效配对的间隔为网关首文本计时 `first_text_ms` 减首项计时 `ttft_ms`，本批未出现负值。`same` 为零，`lt10` 为大于零且小于 10 秒，`10to30` 为至少 10 秒且小于 30 秒，`ge30` 为至少 30 秒。
- `count` 为该组合的记录数。公开前已经分组，无法从表中还原单条请求、独立核验原始时间对齐或定位具体故障跳点。

### 离线复算

在本目录使用 Python 3.9 及以上版本运行 `python3 -B analyze.py`，默认读取两份表格并打印一份 JSON。指定 `--errors` 或 `--day` 时只读传入的本地 CSV，可同时指定。请沿用表头、列顺序及类别，事件代号限定为一至三个大写英文字母，次数填非负整数。相同分类的记录会相加，请避免重复统计。原始日志保留在本地。
