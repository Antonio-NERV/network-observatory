# When one transport stalls, how many flows wait?

**English** · [中文](#中文)

Across six batches of four flows per mode, one delayed return path pushed **24/24** TrustTunnel H2 flows above 500 ms. The corresponding counts for AnyTLS and Shadowsocks 2022 were **6/24 each**. Every batch had a slow flow in all three modes. Looking only at the slowest flow would hide this difference.

Run `python3 -B analyze.py` from this folder. The [offline analysis](analyze.py) reads two independent historical loopback experiments on one Mac. It writes JSON to standard output. No traffic generator or proxy setup is included.

## A. Reuse and closure

Each of five trials per mode began with fresh processes. Eight sequential echo flows were followed by two groups of 12 concurrent flows. The second group started roughly 100 ms after the first closed. For the TCP modes, the most recently opened underlying connection was closed during the second group. Rechecks began about 350 ms later, with a two-second per-flow timeout. The counts below were identical in all five trials per mode.

| Mode | After 8 | Added in first 12 | Added in next 12 | Cumulative | Missed recheck |
|---|---:|---:|---:|---:|---:|
| TrustTunnel H2 | 1 | 2 | 0 | 3 TCP connections | 5/12 |
| AnyTLS | 1 | 11 | 0 | 12 TCP connections | 1/12 |
| VLESS REALITY Vision, no added multiplexing | 8 | 12 | 12 | 32 TCP connections | 1/12 |
| TrustTunnel H3, Hysteria2, TUIC v5, each | 1 | 0 | 0 | 1 UDP source port | Unmeasured |

[reuse.csv](reuse.csv) has 30 rows. `trial` identifies a repetition within a mode. `mode` names the implementation path. `unit` distinguishes accepted TCP connections from observed UDP source ports. `serial8`, `batch1_new`, `batch2_new`, `cumulative` and `missed_of_12` follow the table. Blank rechecks mean no closure experiment. A UDP port can carry multiple QUIC connections.

This experiment used TrustTunnel endpoint 1.3.1 with client 1.3.0 and sing-box 1.14.10 for the other four modes. Counts are cumulative over 32 flows. Which transport was closed and how the client assigned flows both matter. The misses do not estimate a disconnection probability.

## B. Delay and shared impact

A separate experiment used Mihomo at both ends and a local echo service. A loopback relay modeled a 124 ms round trip with a 124 ms setup wait per fresh TCP connection and 62 ms per direction for data. Each duration runs from opening the local SOCKS connection through receiving a matching 512-byte echo.

Within a trial, a single seed flow preceded three four-flow batches, with 350 ms pauses. The final batch delayed the first returning data on one underlying transport by an extra 500 ms, once. The order of modes rotated across trials. The stages within each trial always followed the same order.

| Mode | Warm batch max, ms | Pooled batch max, ms | Delayed batch max, ms | Pooled flows >500 ms | Delayed flows >500 ms |
|---|---:|---:|---:|---:|---:|
| TrustTunnel H2 | 129.680 | 129.075 | 630.795 | 0/24 | 24/24 |
| AnyTLS | 383.725 | 128.880 | 629.305 | 0/24 | 6/24 |
| Shadowsocks 2022 | 257.080 | 257.325 | 757.810 | 0/24 | 6/24 |

Each time column reports the **median of six batch maxima**. The original measurements have 0.01 ms resolution. Three decimal places preserve the midpoint of the two central observations. Pooled means the second batch in the sequence, regardless of actual reuse. That batch opened zero new TCP connections for H2 and AnyTLS and four for Shadowsocks 2022 in every trial.

[delay.csv](delay.csv) has 72 rows. Each combination of `trial` and `mode` has four `stage` rows in order, `seed`, `warm`, `pooled` and `delayed`. `new_tcp` counts TCP connections opened in that stage. `flow1_ms` through `flow4_ms` are per-flow durations in launch order. The seed has only one flow. Flow positions do not identify persistent transports.

**Limits.** The 24 flows share six trial environments. A fixed delay does not model congestion, packet loss or an Internet path. Implementation, pooling policy and experimental order can influence the results. Do not combine the two experiments into a protocol ranking.

## 中文

### 一条底层连接卡住，多少条业务流会跟着等？

在每种模式各 6 批、每批 4 条业务流的历史回环实验里，给某一条底层回程额外增加一次 500 毫秒延迟后，TrustTunnel H2 有 **24/24** 条业务流超过 500 毫秒，AnyTLS 与 Shadowsocks 2022 各为 **6/24**。三种模式每批都出现了慢流。只看每批最慢值，就会错过影响范围的差别。

在本目录运行 `python3 -B analyze.py`。[离线脚本](analyze.py)仅读取两组相互独立的历史数据，将结果以 JSON 输出到终端。项目不含网络测试或代理部署程序。

### A. 连接复用与关闭

各模式独立重复 5 轮，每轮重新启动实验进程。先依次完成 8 条回声业务流，再开两批各 12 条并发流。第一批关闭约 100 毫秒后启动第二批。对于 TCP 模式，在第二批中关闭最新建立的底层连接，约 350 毫秒后开始逐条复查，每条最多等待 2 秒。

上方 A 表中各模式的计数在 5 轮中一致。32 条业务流累计使用的底层 TCP 连接数分别为 TrustTunnel H2 的 3 条、AnyTLS 的 12 条和未额外复用的 VLESS REALITY Vision 的 32 条。复查未通过的分别为 5/12、1/12、1/12。关闭哪条连接和业务流分配都会影响结果，无法推算实际断线率。

[复用记录](reuse.csv)共 30 行。`trial` 为轮次，`mode` 为模式，`unit` 为计数单位。`serial8` 是前 8 条的累计数，`batch1_new`、`batch2_new` 是两批新增数，`cumulative` 是合计，`missed_of_12` 为 12 条流中复查未通过的数量。TrustTunnel H3、Hysteria2、TUIC v5 各观测到一个 UDP 来源端口，无法由此推算 QUIC 连接数。未做关闭试验的单元格留空。本组使用 TrustTunnel 服务端 1.3.1、客户端 1.3.0，其余四种模式使用 sing-box 1.14.10。

### B. 延迟及其影响范围

这组独立实验使用 Mihomo 两端和本地回声服务。回环中继给新 TCP 连接增加 124 毫秒建立等待，两个数据传输方向各增加 62 毫秒延迟。每条流从打开本地 SOCKS 连接计时，到收到完整匹配的 512 字节回声为止。

[延迟记录](delay.csv)共 72 行。每个轮次 `trial`、模式 `mode` 有四个阶段 `stage`，依次为单流预热、第一批四流、第二批四流、额外延迟批。阶段间隔约 350 毫秒。最后一批只对首个回传数据所在的底层连接增加一次 500 毫秒等待。各轮轮换模式顺序，阶段顺序固定。`new_tcp` 是本阶段新增 TCP 连接数，`flow1_ms` 至 `flow4_ms` 按启动次序记录毫秒耗时，单流预热只填第一列。列序不追踪底层连接。

上方 B 表先取每批最慢值，再取 6 轮中位数。原始精度为 0.01 毫秒，中位数可能多一位小数。第二批中 H2 与 AnyTLS 每轮均无新增底层 TCP，Shadowsocks 2022 每轮新增 4 条。该阶段三种模式均无超过 500 毫秒的流。

每种模式的 24 条流只来自 6 轮，批内观测相关。回环环境未模拟公网拥塞和丢包。实现、连接池和阶段顺序都可能影响结果，两组实验不能合并用于协议排名。
