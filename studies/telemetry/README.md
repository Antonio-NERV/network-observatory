# What did the monitor miss?

**English** · [中文](#中文) · [Counts](checks.csv) · [Offline summary](analyze.py)

In one review, **all 430 process samples lacked an exact file descriptor (FD) count** for the monitored service. Meanwhile the logging stream was marked connected in **8,449 of 8,451** recorded snapshots. A connected stream cannot certify the completeness of individual metrics.

## Two historical summaries

| Evidence | Observation | Interpretation |
|---|---|---|
| Recorded coverage | 2 snapshots lacked a connected flag. A separate sampling gap was reported between collector starts. | The fraction uses recorded snapshots. No rows were reconstructed for the gap. |
| General reachability | 24 routine and 5 alert rounds, 29 successful DNS checks and 116 passing path checks. | Each round checked four paths sequentially. One control counted an expected HTTP 404 as evidence of reachability. These checks do not establish application health. |
| Extra checks | An application reconnect and a separate HTTP 499 record were visible in other evidence. Neither triggered additional checks. | Two selected examples cannot estimate the detection rate. A 499 may involve cancellation. Five alert rounds were reported separately. |
| Access diagnostic | Two controls returned 3 and 9 descriptors. Reading the service directly was denied. | A missing count cannot be interpreted as zero or replaced by the system-wide count. |
| Follow-up validation | A dedicated reader and an immediately following independent enumeration both counted 380 descriptors. A separate display reading was 387. | Compare the first two readings only. The display sample came from a different moment. |
| Follow-up coverage | 7 valid process samples, 0 reported FD read failures and 0 reported collection errors. | A short acceptance check does not establish continuous coverage or a change in reliability. |

## Reuse and limits

Run `python3 -B analyze.py` in this directory with Python 3.9+. The output is JSON. The script only reads the transcribed aggregates. It cannot reconstruct individual events, verify the underlying logs or inspect any process.

In [checks.csv](checks.csv), `series` separates the coverage review from the validation report. `metric` names the quantity. `count` stores a nonnegative integer. The two `*_extra_check` fields are binary flags for additional checks on those specific events. Zero means no extra check was reported. The `*_fd` fields are descriptor counts for the indicated observations. Remaining fields count snapshots, samples, checks, rounds or reported errors. The two reports have different observation windows and denominators. Never pool their samples.

A useful dashboard should expose metric availability, freshness and read errors separately. A reachability probe, a successful request and a completed stream answer different questions. No raw logs, timestamps, identities, service locations or live collection software are included.

## 中文

一份历史核查摘要里，记录到的 8,451 份快照有 8,449 份标记为日志流已连接，但 **430 次进程采样全部缺少被监控服务的精确文件描述符（FD）计数**。判断监控是否有效，需要分别检查每个指标。

| 证据 | 记录 | 解读 |
|---|---|---|
| 采集覆盖 | 2 份快照缺少已连接标记。两次启动之间另有采样空档。 | 分母只含已有快照，空档未补行。 |
| 通用可达性 | 常规 24 轮、告警 5 轮，DNS 检查通过 29 次，路径检查通过 116 次。 | 每轮顺序检查四条路径，一项对照以预期的 HTTP 404 表示可达。无法据此判断应用功能正常。 |
| 加测触发 | 其他资料记录了一次应用重连和另一次 HTTP 499，两者均未触发加测。 | 两个事后选择的例子无法推算检出率。499 可能与取消有关。另有 5 轮告警加测。 |
| 读取对照 | 自身和同类可读进程分别读到 3、9 个描述符，直接读取目标服务时被拒绝。 | 缺失不能填零，也不能用系统总量替代。 |
| 后续计数核对 | 专用读取器与紧接着的独立枚举结果均为 380。另一次面板显示为 387。 | 前两项构成一对，面板读数来自另一次采样。 |
| 后续采集 | 7 次有效进程采样，摘要报告 FD 读取失败 0 次、进程采集异常 0 次。 | 验收样本较少，不能据此推算长期覆盖率或可靠性改善。 |

在本目录运行 `python3 -B analyze.py`，使用 Python 3.9 或更高版本即可输出 JSON。脚本只复算两份历史摘要中的汇总数，无法还原逐次事件或复核底层日志，也不读取系统状态。

[数据表](checks.csv)中，`series` 区分覆盖核查与后续验收，`metric` 为指标名，`count` 为非负整数。两项 `*_extra_check` 是对应事件是否触发加测的二值标记，0 表示未观察到加测。`*_fd` 是对应观察的描述符数量，其余字段为快照、采样、检查、轮次或异常计数。两份摘要的观察窗口与分母不同，不能合并。

建议分别展示指标是否可用、数据新鲜度和采集错误。通用路径可达、请求成功和响应流完整结束是三个不同的问题。此处不包含原始日志、时间戳、身份、服务位置或实际采集程序。
