# Switching a route while a response is still streaming

**English** · [中文](#中文)

The historical Magpie 0.1.7483 isolation check described one stream staying with mock member A while a new group request finished through B. A separate ordered retry succeeded after A returned a simulated 502 before output. The two observations answer different questions about route selection.

**Evidence level.** [scenarios.csv](scenarios.csv) is a six-step transcription of the earlier validation summary and test assertions. It contains no captured request logs. The table combines shared expectations across two ways of changing the preferred member. It supplies neither a count of independent runs nor a success rate.

## Historical scenario

The original check used a temporary profile, a local gateway, two local mock responders and a shared synthetic session with session affinity off. No real model or external provider handled the requests.

| Launch step | Action | Reported behavior |
|---|---|---|
| 1 | Start a group request with A preferred | A emitted an initial part and the mock held the stream open |
| 2 | Prefer B and start a second group request | B completed while the first request thread was still active. The first stream was then released and finished |
| 3 | Request the group again | B answered |
| 4 | Address A directly while B was preferred | A answered |
| 5 | Restore A as preferred and request the group | A answered |
| 6 | Set ordered routing. Simulate A returning 502 before streaming | A was attempted first, B then completed |

The initial selection changed by explicitly picking a group member or reordering members. Both variants used ordered routing for step 6. The last step cannot establish how manual selection handles an error. The original completion check looked for HTTP 200 and a completion marker in the response body. It did not validate semantic equivalence or screen rendering.

## Reuse the offline check

Run `python3 -B analyze.py` in this folder to check the supplied summary. The [checker](analyze.py) prints JSON. A consistent summary only shows that its fields agree with the six-step contract. The checker never starts a gateway, modifies routes or replays requests.

For a separate sanitized summary of the same scenario, map the two members to A and B, follow the columns below, and call `check_scenario(path)` with a Python `pathlib.Path`. An invalid setup raises `ValueError`. Unexpected outputs are identified by step and column without echoing supplied field values.

| Column | Meaning |
|---|---|
| `step` | Launch order, 1 through 6. Completion order differs for the first two |
| `selection` | `either` for the common summary of steps 1–5. For a single variant use `pick` or `order`. Step 6 always uses `order` |
| `preferred`, `target` | Preferred member and request target, either `group` or direct member A |
| `first_error` | Deliberately simulated upstream 502 in step 6. Otherwise blank |
| `attempts` | Ordered member labels. `A>B` means A followed by B |
| `client_status`, `completion_marker` | Final HTTP status and presence of the completion marker, encoded as 1 when present |
| `first_still_open` | 1 if the first request thread was still active when step 2 finished. Blank elsewhere |

No assertion demonstrates migration of an existing stream, recovery after partial output, provider cache reuse, continuity of remote state or production reliability.

## 中文

### 一条流还没结束，切换路由后新请求去哪？

历史 Magpie 0.1.7483 隔离验证记录了两个场景。模拟成员 A 的第一条流仍在途中时，新的组请求经 B 先完成。另一次按序选择中，A 在开始输出之前模拟返回 502，随后 B 完成请求。

**证据范围。** [六步场景表](scenarios.csv)由既有验证摘要和脚本断言转录，无逐笔原始日志。前五步合并了点选成员和调整顺序两种操作的共同预期。行数不能当作独立试验次数或成功率。

原验证使用临时用户目录、本机网关、两个模拟成员和同一模拟会话，关闭会话保持。没有真实模型或外部服务商参与。前两步中，A 发出首段后暂缓结束，B 的第二笔请求先完成。此时第一笔请求线程仍活跃，随后释放等待并完成。第三笔仍由 B 接收。第四笔直接指定 A，绕过组选择。第五笔把首选改回 A 后请求组，由 A 接收。第六笔统一改用顺序模式，模拟 A 在流开始前返回 502，随后由 B 完成。

原断言检查最终 HTTP 200 及响应体含完成标记。第六步没有验证手动模式发生错误时的行为。现有结果也不能证明已有流能迁移、部分输出后可无损续传、跨站缓存与远程状态可复用，或生产环境具有相同可靠性。

### 离线复核

在本目录运行 `python3 -B analyze.py`。[检查器](analyze.py)只检查场景表和六步约定是否一致，输出 JSON，不启动网关、不改路由、不重放请求。结果一致只表明摘要内部自洽。

若有同样六步的其他脱敏摘要，将两个成员重编码为 A 和 B，按表头填写，用 Python 的 `pathlib.Path` 调用 `check_scenario(path)`。设置不符合约定时抛出 `ValueError`，结果偏离时只返回步号和列名。

- `step` 为启动次序。`selection` 前五步的共同摘要用 `either`，单一分支可用 `pick` 或 `order`，第六步固定为 `order`。
- `preferred` 是首选成员，`target` 为组或直指 A。`first_error` 仅在第六步填模拟的 502。`attempts` 记录尝试顺序，`A>B` 表示先 A 后 B。
- `client_status` 为客户端最终状态码，`completion_marker` 为是否含完成标记，存在记 1。`first_still_open` 仅在第二步记录第一笔线程是否仍活跃，其余留空。
