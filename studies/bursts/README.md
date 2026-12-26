# What did the monitor record around TCP bursts?

[中文](#中文) · [Rolling counts](peaks.csv) · [Checks](checks.csv) · [Phases](phases.csv) · [Code](analyze.py)

In the first configuration period, **1 of 13** windows before a burst and **12 of 13** windows after one contained at least one fixed-address TCP check with no timing. Each side contained at least five checks. These are paired windows in one historical recording, with thresholds chosen after inspection.

## How to reproduce

Run `python3 -B analyze.py` in this folder. All times use elapsed seconds on one clock. Only the following derived values are released.

1. We counted Shadowrocket TCP routing log rows for one HTTPS destination in integer seconds. `rows_3s` sums the second ending at index `end_s` and its two predecessors. We kept all 64 windows with at least 250 rows. Lower counts are censored. Overlapping sums must never be added.
2. Select ends with at least 300 rows. Join consecutive selected ends at most 10 seconds apart. Anchor each cluster on the **first** selected end. This yields 23 clusters across 15,536 seconds. In `phases.csv`, 0 denotes the initial configuration, 1 a change, and 2 a return to the initial configuration. The bounds include the start and exclude the end.
3. Keep anchors whose two 150-second windows fit inside phase 0. Check times `t_s` are truncated to seconds. Compare [−150, −5) and [+5, +150) seconds relative to each anchor. Require at least one check on each side. Count a side once if any of its checks has `tcp_missing=1` (the monitor recorded no TCP duration). A 0 means a timing was recorded. One adjacent pair of anchors has overlapping windows.
4. At 250 rows with the same windows the result is 2/15 before and 12/15 after. The script also varies the cutoff and window length. Selection, shared paths, probe cadence, background activity and retries can all affect these counts. Missing timings alone cannot identify the failure point or show the entire machine was offline.

## Where do 823, 195 and 510 fit?

The **823** peak lies in phase 1, **outside the 13 pairs**. The [earlier case study](https://doi.org/10.5281/zenodo.25651829) documents 325 + 47 + 451 routing rows. The last bucket shares a clock second with the first recorded executor failure. The executor gap was **194.787 s**. One of six independent TCP checks during recovery succeeded. The later peak of **510** counted filtered, established sockets in a different observation period. The studies share source material and are not independent replications. Neither a fixed connection ceiling nor the chance of a repeat under another client or TUN stack can be estimated here.

## 中文

初始配置阶段的 13 组配对中，突发前 **1 组**、突发后 **12 组**至少有一次固定地址 TCP 检查缺少计时。两侧各至少有 5 次检查。阈值是查看数据后选择的。运行本目录的 `python3 -B analyze.py` 可离线复算。

- 时间统一换成相对秒。对同一 HTTPS 目标的 Shadowrocket TCP 路由日志按整秒计数，`rows_3s` 为 `end_s` 所在秒与前两秒之和。公开全部达到 250 行的 64 个滚动窗口。低于该值的计数未公开。重叠窗口不能相加。
- 主分析保留至少 300 行的窗口。相邻入选窗口的结束秒相差不超过 10 秒时合并，取组内**首次**越过或达到阈值的结束秒为锚点。15,536 秒内共得到 23 组。`phase` 为 0、1、2 时分别表示初始配置、更换配置、恢复初始配置。起点包含在内，终点不含。
- 保留前后各 150 秒都在阶段 0 内的锚点。检查时间 `t_s` 向下取整。比较相对锚点的 [−150, −5) 与 [+5, +150) 秒，两侧都须有检查。每侧只要出现过一次 `tcp_missing=1` 就计入，0 表示有计时。有一对相邻锚点的观察窗重叠。
- 把阈值降至 250 行，前后分别为 2/15 与 12/15。脚本另列不同阈值和窗长的结果。采样间隔、共同路径、后台活动和重试均可影响结果。缺少计时无法定位故障，也不能认定全机断网。

**823 行峰值在阶段 1，未计入上述 13 组。** [前一项研究](https://doi.org/10.5281/zenodo.25651829)记录到连续三秒共 325 + 47 + 451 条路由日志，最后一秒也记下了首次执行通道失败，秒内先后不明。执行通道恢复间隔为 **194.787 秒**，期间 6 次独立 TCP 检查仍有 1 次成功。**510** 来自另一个较晚时段按特定口径筛选的已建立套接字快照。两项研究共享部分来源，无法视作独立重复，也无法用来确定硬上限或预测换客户端、换协议栈后的复发概率。
