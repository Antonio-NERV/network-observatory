# Do backup paths fail together?

**English** · [中文](#中文)

A different label, address or protocol can still share part of a path. Two historical recordings show how to count cases where an alternative worked during a failed check. Neither recording measures how fast a live session could switch.

Run `python3 -B analyze.py` in this directory. The [offline script](analyze.py) reads the two CSV files and prints JSON. The studies have different targets, time windows, group definitions and denominators. Keep their results separate.

## A. Different entries at the same provider

Seven complete rounds on the same local network included 97 labels per round across three providers. Two incomplete rounds were excluded. Grouping used the observed entry IPv4 address for each check. The comparison below takes the two largest provider and address groups in round 7. They happened to share a provider. This comparison was chosen after inspecting the data.

| Group | Both checks passed in rounds 1–6 | Both passed in round 7 | Neither passed in round 7 |
|---|---:|---:|---:|
| 31 labels per round | 161/186 | 0/31 | 31/31 |
| 11 labels per round | 66/66 | 11/11 | 0/11 |

A round lasted 76–174 seconds. To check temporal proximity, take the 31 observations with neither check passing in the larger group in round 7. Count how many had a different entry pass both checks within the same round, using absolute differences in recorded start offsets.

| Start offset difference | Any other entry | Other entry at same provider |
|---|---:|---:|
| ≤1 s | 13/31 | 4/31 |
| ≤5 s | 30/31 | 16/31 |
| ≤10 s | 31/31 | 25/31 |

A passing observation can match multiple failures, and either can start first. The two columns overlap. A wider window makes matches easier to find. Close start times cannot establish exact simultaneity, independent paths or a guaranteed recovery.

[entry.csv](entry.csv) has 679 label observations. `round` is ordinal, with irregular gaps between rounds. `offset_s` is the integer start offset in seconds within the round. `provider` and `entry` are randomly reassigned group codes scoped to this table. Individual label identities are withheld, so repeated rows can be distinct observations. `web_a_ok` and `web_b_ok` indicate whether a successful timing was recorded for a public robots file and a separate HTTP 204 endpoint, respectively. One means yes, zero means no. Neither check ran a model.

## B. Three protocols on a shared server

A separate monitor recorded 1,067 rounds with three protocol paths to the same server. The main comparison holds the most frequent local route label fixed, retaining 1,048 rounds. A check passed when the expected HTTP 204 response was recorded. Counts for the other route are shown because mixing the two changes the pattern.

| AnyTLS | Hysteria2 | VLESS | Main route | Other route |
|---|---|---|---:|---:|
| Pass | Pass | Pass | 1,007 | 4 |
| Pass | Miss | Pass | 22 | 0 |
| Pass | Pass | Miss | 1 | 13 |
| Miss | Miss | Miss | 18 | 2 |
| All patterns combined | | | 1,048 | 19 |

On the main route, at least one other protocol passed in **22/40** rounds with a Hysteria2 miss, **1/19** with a VLESS miss, and **0/18** with an AnyTLS miss. Those denominators overlap because several paths can fail in one round. Including the other route changes the VLESS figure to 14/34.

[protocol.csv](protocol.csv) has one row per monitoring round. `round` gives order only. `main_route` is 1 for the modal route label and 0 for the other label. `anytls_ok`, `hy2_ok` and `vless_ok` are success indicators in that order. The JSON uses that bit order, so `101` means only Hysteria2 missed.

**Limits.** Rounds may cluster around one disruption. A common address can represent multiple machines, while distinct addresses may share infrastructure. The route label does not describe the entire path. A missing response can have several causes. These observations do not isolate a provider fault, estimate outage probabilities or establish a protocol ranking. Group sizes and patterns may remain recognizable to someone with the original records.

## 中文

### 备用路径会和主路径一起失效吗？

节点名称、地址或协议不同，仍可能共用某段网络。这两组历史记录用来观察某条路径检查未通过时，其他路径是否仍有成功记录。两组的时间、目标和分母都不同，应分开解读。它们都没有测量真实会话切换耗时。

在本目录运行 `python3 -B analyze.py`。[离线脚本](analyze.py)仅读取两份 CSV，向终端输出 JSON。

### A. 同一服务的两个入口

保留同一本地网络分组、三家服务均在场的 7 个完整轮次，每轮 97 个标签。另两轮缺少部分服务，未纳入。按每次检查实际观察到的入口 IPv4 地址分组。查看数据后，选择第 7 轮中规模最大的两个服务与入口组合进行比较，恰好属于同一服务。

上方 A 表中，31 个标签这一组前六轮双项通过 161/186，第七轮 31 次两项都未通过。另一个入口的 11 个标签前六轮双项通过 66/66，第七轮仍为 11/11。

每轮持续 76–174 秒。对第七轮的 31 次双项未通过记录，若允许前后 5 秒内启动的检查配对，其中 30 次能找到其他入口双通过，16 次能找到同服务其他入口双通过。把窗口缩小到 1 秒，两项分别降至 13 次和 4 次。成功记录可以重复匹配，两列互有重叠，配对也允许成功先发生。相近的启动时间无法证明完全同步或保证切换成功。

[入口观测表](entry.csv)共 679 行。`round` 是轮次序号，各轮间隔不固定，`offset_s` 是轮内启动偏移整秒。`provider`、`entry` 是仅在本表内使用的随机分组代号。单个节点标签已去除，数值相同的行可能来自不同观测。`web_a_ok` 与 `web_b_ok` 分别代表公开的机器人访问规则文件及另一 HTTP 204 端点是否记录到成功耗时，1 表示有，0 表示没有。这些检查均未调用模型。

### B. 同机三种协议

另一组监控共 1,067 轮，三种协议路径使用同一台服务器。主分析保留出现最多的本地路由标签，共 1,048 轮，以记录到预期 HTTP 204 为通过。上方 B 表同时保留另一标签的 19 轮，方便检查筛选的影响。

主分析中，三路全通过 1,007 轮，仅 Hysteria2 未通过 22 轮，仅 VLESS 未通过 1 轮，三路均未通过 18 轮。分别以各协议未通过的轮次为分母，至少有另一协议通过的轮次为 Hysteria2 的 **22/40**、VLESS 的 **1/19** 和 AnyTLS 的 **0/18**。这些分母存在重叠。若纳入另一路由标签，VLESS 的数字变为 14/34。

[协议观测表](protocol.csv)每轮一行。`round` 仅代表顺序，`main_route` 对主路由标签记为 1，另一标签记为 0。`anytls_ok`、`hy2_ok`、`vless_ok` 依次表示三路是否通过。JSON 也按这一顺序编码，例如 `101` 代表仅 Hysteria2 未通过。

相邻轮次可能来自同一次故障。同地址可能有多台机器，不同地址也可能共享基础设施。路由标签只能反映部分路径。未拿到预期响应可能有多种原因，不能据此认定服务商责任、推算断网概率或给协议排名。持有原始记录的人仍可能通过分组规模和观测模式识别数据。
