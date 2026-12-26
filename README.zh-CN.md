# Network Observatory · 单机网络观测研究集

[English](README.md) · **简体中文** · [下载 v1.1.0](https://github.com/Antonio-NERV/network-observatory/releases/tag/v1.1.0) · [复算结果](results.json) · [引用信息](CITATION.cff) · [项目索引](#研究项目索引)

[DOI 10.5281/zenodo.25657153](https://doi.org/10.5281/zenodo.25657153) · [v1.0.0 · DOI 10.5281/zenodo.25653143](https://doi.org/10.5281/zenodo.25653143) · [在 Hugging Face 浏览 18 张表](https://huggingface.co/datasets/Antonio-Nerv/network-observatory)

**AI 开始响应后，还要等多久才能收到第一个字？** 668 次符合条件的调用中，233 次在两秒内收到了流式数据行，收到非空文本的却是 0 次。逐笔计算，两者的间隔中位数为 **1.811 秒**。评估等待体验时，建议同时记录首事件、首文本和最终完成状态。这里没有测量屏幕绘制时间。

十一项研究来自同一台 Mac 在不同时段的记录。每个专题均含双语说明、字段定义、脱敏表格与离线 Python 脚本。本次整理没有发起新的网络实验。

**v1.1 新增**　保留 v1.0 的 15 张表，新增[独立 DNS 批次](studies/dns/followup.csv)、[同连接传输](studies/transfer/)和[监控缺测](studies/telemetry/)。后续 20 对 DNS 测量中，直接传域名有 19 对更早收到响应，仅 4 对返回 HTTP 200。两个 DNS 批次单独计算。

![四项对照，分别展示两秒内收到的内容、选线建议变化、慢流数量及入口组的集中失败。](figures/overview.svg)

## 从问题进入数据

| 专题 | 记录中看到了什么 | 证据边界 |
|---|---|---|
| [01 · Codex 首文本](studies/latency/) | 路径标记一致的 182 组配置中，144 组在较大请求下更晚收到首文本。 | 历史合成负载。请求体积和输入词元数同时变化。 |
| [02 · LinkScope 选线](studies/selection/) | 102 次比较中，追快、综合评分和可用就保留三种策略分别改变建议 81、5、1 次。 | 网页检查离线回放。下一轮双项通过数仅相差一次。 |
| [03 · 备用路径](studies/failover/) | 同一服务商的两个入口组在末轮双项通过数为 0/31 与 11/11。 | 事后选组。另有同机多协议共同失败记录，须分开分析。 |
| [04 · 多路复用](studies/multiplexing/) | 给一条回程增加等待后，TrustTunnel H2 有 24/24 条流超过 500 毫秒，AnyTLS 和 Shadowsocks 2022 各 6/24。 | 历史本地回环实验。三种模式各自的 6 批里，每批都有慢流。 |
| [05 · TCP 突发](studies/bursts/) | 突发前后至少缺少一次 TCP 计时的窗口分别为 1/13 和 12/13。 | 阈值与窗口为事后选择。823 行峰值发生在另一阶段。 |
| [06 · DNS 路径](studies/dns/) | 64 对中有 58 对直接传域名更早收到响应，显式 DoH 路径多耗时的中位数为 105.085 毫秒。 | 包含非 2xx 响应，测试先后和连接复用会影响差值。 |
| [07 · 网关错误](studies/diagnostics/) | 一次事故中，本地 502 有 9/21 记录了上游 200。另一天的 4,260 条 HTTP 200 中有 12 条应用错误。 | 事故统计包含重试。日汇总只覆盖部分有效配对计时。 |
| [08 · Magpie 路由](studies/routing/) | 本地模拟中，旧流仍在 A 时，新的组请求已经通过 B 完成。 | 六步摘要转录。脚本只能核对摘要是否自洽。 |
| [09 · 监控内存](studies/monitor/) | 隐藏约 130 秒后，LinkScope 旧版与新版的相关进程合计占用为 363.16 与 185.21 MiB。 | 各测一轮。进程退出和内存回收也会影响结果。 |
| [10 · 同连接传输](studies/transfer/) | 8 条连接中，7 条的末块传输速率高于首块。 | 阶段顺序固定，两种内层协议共用外层路径。 |
| [11 · 监控缺测](studies/telemetry/) | 430 条进程记录全部缺少精确的文件描述符计数，另一次检查中两种读数均为 380。 | 两份摘要，无法估计长期告警漏报率。 |

### 823、195 和 510 各指什么

[前一项 Shadowrocket 研究](https://doi.org/10.5281/zenodo.25651829)记录了三个整秒桶内的 **823 条路由日志**、Codex 执行通道 **194.787 秒的恢复间隔**，以及另一个较晚时段 **510 条筛选后的已建立套接字峰值**。突发专题沿用部分相同资料。这些记录无法证明固定连接上限、整机持续断网或另一款客户端能否扛住同样的突发。尚无条件匹配的协议栈对照。

## 离线复算

需要 Python 3.9 或更新版本，仅使用标准库。在项目根目录按需运行。

```sh
python3 -B verify.py
python3 -B verify.py --json
python3 -B studies/bursts/analyze.py
python3 -B plot.py
```

第一条命令执行十一项分析并检查各表结构、行数和关键结果。第二条输出全部结果。第三条单独查看突发专题及其敏感性分析。只有最后一条会重新生成[概览图](figures/overview.svg)。[校验清单](SHA256SUMS)覆盖数据、脚本、概览图和结果。18 张表共 17,500 行，其中包括分组汇总，不能把各行相加当作独立样本数。

## 复用与隐私

- 公开表格支持复算统计结果。无法独立还原私有日志提取、原始时钟对齐和现场网络条件。相邻观测可能共享连接、故障或服务器。研究未经同行评审。
- 排除原始日志、绝对观测时间、网络地址、订阅链接、口令、请求内容、原始配置名和本地路径。代号仅在各专题内有效。持有原始记录的人仍可能通过相对时间和罕见模式匹配样本。发布账号公开可见。
- 原创脚本、说明和公开表格采用 [MIT 许可](LICENSE)。引用时请注明 **Network Observatory（2026），Network Observatory: Eleven studies of AI streaming and network reliability on macOS，v1.1.0** 以及具体专题和表名。Network Observatory 为项目署名。OpenAI Codex 协助处理数据、编写代码、核验、绘图、撰稿和翻译。

## 研究项目索引

点击项目名查看代码，数据链接固定到本次提交。引用时请选择实际使用的版本，并注明表名。

| 项目 | 适用问题 | 数据版本 | 引用 |
|---|---|---|---|
| [网络观测研究集](https://github.com/Antonio-NERV/network-observatory/blob/main/README.zh-CN.md) | 11 个专题、18 张表 | [数据表](https://huggingface.co/datasets/Antonio-Nerv/network-observatory/tree/0a3363a66808ed69cc5e66ae92e5d826b3cd6cf9) | [10.5281/zenodo.25657153](https://doi.org/10.5281/zenodo.25657153) |
| [Shadowrocket 连接数平台现象](https://github.com/Antonio-NERV/shadowrocket-tcp-plateau/blob/main/README.zh-CN.md) | 套接字快照与较早的突发事件 | [数据表](https://huggingface.co/datasets/Antonio-Nerv/shadowrocket-tcp-plateau/tree/4a97d417cc1ead3fd1031d23221b1c3eb884d39f) | [10.5281/zenodo.25651829](https://doi.org/10.5281/zenodo.25651829) |
| [AI 编程网络测量](https://github.com/Antonio-NERV/ai-coding-network-bench/blob/main/README.zh-CN.md) | 上传超时与首文本计时覆盖率 | [数据表](https://huggingface.co/datasets/Antonio-Nerv/ai-coding-network-bench/tree/48fbca543b367f9183245ae8237208fae3293cfe) | [10.5281/zenodo.25657158](https://doi.org/10.5281/zenodo.25657158) |
| [智能体网络故障案例库](https://github.com/Antonio-NERV/agent-network-incidents/blob/main/README.zh-CN.md) | 五次历史事件和一项断流对照 | [数据表](https://huggingface.co/datasets/Antonio-Nerv/agent-network-incidents/tree/23790a9066418b3bc301979c708243be962e4c39) | [10.5281/zenodo.25657155](https://doi.org/10.5281/zenodo.25657155) |
| [macOS 多任务内存工具](https://github.com/Antonio-NERV/macos-memory-guard/blob/main/README.zh-CN.md) | 内存压力建议与模拟测试 | 内置合成样例 | [10.5281/zenodo.25657160](https://doi.org/10.5281/zenodo.25657160) |

**跨项目复用。** 突发专题与 Shadowrocket 案例共享部分记录。事故库 B1、B2 使用同机协议表中的 31 轮，其中第 884 轮未进入本研究的主路由子集。基准项目的分层计数也有重叠。不能把这些表的行数相加当作独立样本。
