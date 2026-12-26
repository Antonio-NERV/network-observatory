# Does a first block predict later transfers on the same connection?

[中文](#中文) · [Eight connections](blocks.csv) · [Offline analysis](analyze.py)

The final 256 KiB block arrived faster than the first on **7 of 8 connections**. The other connection started at 16.760 Mbps and finished at 16.734 Mbps. A short block's effective rate includes the wait for the first byte. A single early observation gives limited information about sustained throughput.

## Historical sequence

Four pairs of runs used the same test host. Each pair included one inner Hysteria2 run and one inner AnyTLS run. Pairs 1 and 3 started with Hysteria2. Pairs 2 and 4 started with AnyTLS. The runs were sequential, with a programmed pause of 0.6 s after each run. Each started a fresh Mihomo process. Each used one application stream for a status query, four small echoes and all four download stages in **fixed order**.

Routing records associated all eight connections with an outer AnyTLS path. The match used destination, port, transport and the connection-start second plus or minus one second. A virtual interface was observed for TCP. The UDP socket interface was not independently confirmed. Timing matches cannot establish packet-level attribution. The two inner protocols shared an outer route and were not tested as two independent direct paths.

| Download stage | Payload | Hysteria2 median Mbps | AnyTLS median Mbps |
|---|---:|---:|---:|
| First | 256 KiB | 3.340 | 6.1525 |
| Next | 256 KiB | 6.481 | 16.524 |
| Train | 4 × 256 KiB | 18.885 | 31.275 |
| Last | 256 KiB | 12.114 | 16.142 |

Each table cell uses four runs. For each connection subtract the first rate from the last, then take the median of those four differences per protocol. The median increases were **8.686 Mbps** for Hysteria2 (4/4 positive) and **9.700 Mbps** for AnyTLS (3/4 positive). Subtracting the stage medians generally gives a different result.

## Fields and reuse

Run `python3 -B analyze.py` here. The script also accepts a local table with the same structure through `summarize(path)`. It checks pair order and whether recorded rates and durations agree with the payload sizes at their published precision.

- `pair` is the chronological pair number. `order` is the position within the pair. `protocol` identifies the inner protocol. Each row describes one connection.
- `first`, `next`, `train` and `last` are the four stage prefixes. For each stage, `_ttfb_ms` measures time to first byte and `_ms` time to the full payload, both from just before sending the download command or command batch. Earlier connection setup, query and echoes are excluded.
- `_Mbps` is payload bits divided by elapsed seconds and one million. The train sends four commands together and measures the combined transfer. Rates were rounded to 0.001 Mbps, first-byte times to 0.1 ms and elapsed times to 0.01 ms independently. Medians may show an additional digit.

Block order was fixed, so elapsed time, prior activity, changing congestion and buffering are confounded. The train also changes the byte count and command pattern. These measurements cannot isolate a warming mechanism, establish a bandwidth ceiling, rank standalone protocols or predict model response time. No model calls were involved. Only relative order and derived measurements are released.

## 中文

同一条连接上比较等大的首块与末块，**8 条连接中有 7 条末块更快**。另一条从 16.760 降至 16.734 Mbps。小块下载的有效速率包含等待首字节的时间，仅凭开始的一块很难判断持续吞吐量。

### 实验顺序

同一台测试主机共记录 4 对、8 次串行运行，每对内层 Hysteria2 和 AnyTLS 各一次。第 1、3 对先测 Hysteria2，第 2、4 对先测 AnyTLS。每次结束后程序安排 0.6 秒间隔。每次运行独立启动 Mihomo，在同一应用流上读取状态、完成四次小回声，再按**固定顺序**依次下载 256 KiB、256 KiB、连续四块共 1 MiB、256 KiB。

按目标、端口、传输类型、建连所在秒及前后各一秒匹配分流记录，8 条连接均指向外层 AnyTLS。TCP 观测到虚拟接口，UDP 套接字接口未经独立确认。时序匹配无法做到逐包归属。两种内层共用外层路径，缺少各自独立直连的对照。

上表每个数是同协议四次读数的中位数。逐条连接用末块速率减去首块速率，再分别取中位数，Hysteria2 为 **+8.686 Mbps**（4/4 提高），AnyTLS 为 **+9.700 Mbps**（3/4 提高）。直接用上表同一列的末块中位数减去首块中位数会得到不同结果。

### 字段与复算

在本目录运行 `python3 -B analyze.py` 可得到 JSON。另可调用 `summarize(path)` 传入结构相同的本地表。脚本核对配对顺序，并在原始精度允许的误差内检查速率和耗时是否符合载荷大小。

- `pair` 为按时间排列的组号，`order` 为组内顺序，`protocol` 为内层协议。每行记录一条连接。
- `first`、`next`、`train`、`last` 分别代表首块、第二块、连续四块和末块。`_ttfb_ms` 为首字节耗时，`_ms` 为收齐本阶段数据的耗时，均从发送本阶段下载命令前开始计时。此前建连、状态查询和回声不计入。
- `_Mbps` 为有效载荷比特数除以耗时秒数再除以一百万。连续四块一次发送四条命令并整体计时。速率、首字节和总耗时分别独立保留至 0.001 Mbps、0.1 毫秒和 0.01 毫秒，中位数可能多一位小数。

阶段顺序固定，经过时间、此前传输、拥塞变化与缓冲等因素混在一起。连续四块还改变了数据量和命令发送方式。记录无法确定预热机制、带宽上限、独立协议优劣或模型响应速度。历史测量没有发起模型请求。公开表仅保留相对顺序和派生指标。
