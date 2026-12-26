# Hidden dashboard memory in LinkScope Monitor

**English** · [中文](#中文)

On one Mac, the sum of the monitored processes' physical memory footprints was **363.16 MiB** with the old build after 127 s hidden and **185.21 MiB** with the new build after 129 s hidden. The observed difference was 177.95 MiB, or **49.0%** relative to the old build. Both starting measurements were close to 373 MiB.

Run `python3 -B analyze.py` from this folder. The [offline script](analyze.py) reads [footprint.csv](footprint.csv) and prints JSON.

## What changed

The older build retained its web view while hidden. The newer design allowed the dashboard to release its web view after a grace period, keeping the monitoring service separate from the display. Showing the dashboard again required rebuilding the view. A small in-memory state snapshot could restore navigation without replaying actions.

| Target elapsed time | Old sample | New sample | Old minus new |
|---|---:|---:|---:|
| 0 s | 372.80 MiB at 0 s | 372.49 MiB at 0 s | 0.31 MiB |
| 30 s | 357.80 MiB at 27 s | 295.94 MiB at 27 s | 61.86 MiB |
| 65 s | 358.82 MiB at 62 s | 200.86 MiB at 64 s | 157.96 MiB |
| 100 s | 359.80 MiB at 97 s | 185.24 MiB at 99 s | 174.56 MiB |
| 130 s | 363.16 MiB at 127 s | 185.21 MiB at 129 s | 177.95 MiB |

**Method.** Each row is a historical observation. `build` labels the run, `elapsed_s` is elapsed time in seconds during the hidden period, and `total_mib` is the sum of process footprints in MiB. The scope covers the application, its monitoring workers and associated WebKit processes. The table holds five old and seven new observations. For each descriptive target, take the nearest observation within three seconds per build, choosing the earlier sample in a tie. A missing match gives JSON null. Do not interpolate between readings.

**Limits.** One run per build, one machine, no randomized order. Samples from the same run share conditions. Process lifetimes, background activity and memory reclamation can vary. These numbers cannot quantify system-wide free memory, visible-window costs, network performance or the effect of a single code change.

## A portable boundary for monitoring software

1. Keep collection independent of the window. Give the renderer a small, read-only snapshot.
2. Release hidden UI resources after a delay, cancelling the release if the user returns. Preserve only view state. Never replay writes or uploads when rebuilding the UI.
3. Share only relative times and totals. Keep process identifiers, credentials, privileged helpers, local endpoints and raw telemetry outside the release. This package contains an offline comparison tool. The installed application and live collectors remain private.

## 中文

### LinkScope 隐藏面板后还占多少内存？

同一台 Mac 上，旧版隐藏 127 秒时计入范围的进程物理内存占用合计为 **363.16 MiB**，新版隐藏 129 秒时为 **185.21 MiB**。两次读数相差 177.95 MiB，以旧版为基准下降 **49.0%**。两次起始读数都接近 373 MiB。

旧版隐藏后保留网页视图。新版把监控服务与面板分离，允许在隐藏一段时间后释放网页视图。再次打开时需要重建页面，少量内存状态用于恢复浏览位置，避免重复执行操作。

在本目录运行 `python3 -B analyze.py`。[离线脚本](analyze.py)读取[占用记录](footprint.csv)，打印 JSON。

- `build` 标记旧版和新版各一次运行。`elapsed_s` 是隐藏期间相对秒数。`total_mib` 是应用、监控子进程及所属 WebKit 进程的物理内存占用合计，单位 MiB。
- 旧版 5 次、新版 7 次采样。上表在 0、30、65、100、130 秒附近分别选取前后 3 秒内最近的读数，等距取较早者。窗口内缺测时返回空值，不插值。
- 同一轮内的采样相关。单机前后各一轮，缺少随机化。后台活动、进程退出和系统内存回收都可能影响读数。不能据此推算系统空闲内存增量、前台占用、网络加速效果或单项代码改动的因果效应。

### 可以复用的拆分方式

让采集独立运行，渲染端只读最小快照。延后释放隐藏界面，快速重开时取消释放。恢复界面仅需视图状态，不能重放写入或上传。本项目仅公开相对时间、合计值与离线比较工具，不含完整应用、实时采集器、进程标识、凭据、提权组件、本机端点或原始遥测。
