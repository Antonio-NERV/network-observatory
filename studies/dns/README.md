# How much did an explicit DNS lookup add?

[中文](#中文) · [64 pairs](pairs.csv) · [Code](analyze.py)

Passing the hostname directly to a SOCKS5 proxy returned the first HTTP response byte earlier in **58 of 64** historical pairs. The median paired difference (explicit DNS over HTTPS path minus hostname path) was **+105.085 ms**. These observations include error responses. They describe elapsed time to a response, regardless of HTTP success.

Both arms used the same local proxy. One passed a hostname. The other requested an IPv4 address through the same proxy using Cloudflare DNS over HTTPS (DoH), then passed the first returned address. Both established a fresh target TLS connection with the original hostname, certificate verification and HTTP/1.1 HEAD. These were unauthenticated requests. Address selection, cache state and time order could differ.

| Order or resolver connection | Pairs | Median paired difference (ms) |
|---|---:|---:|
| Hostname first | 32 | +180.865 |
| DoH first | 32 | +79.255 |
| New DoH connection | 17 | +225.710 |
| Reused DoH connection | 47 | +75.170 |

Read the first two and last two rows as separate partitions. Subtracting the measured resolver time from each paired difference gives a median residual of −9.150 ms. This calculation cannot simulate an actual cache hit. Reuse still involved a query. The sample cannot establish a universal resolver ranking or the DNS behavior of any particular application.

Run `python3 -B analyze.py` in this directory. Each `pair` belongs to one of 16 blocks (`block`) with one pair per `target` A–D. `doh_first` and `new_doh` are binary indicators for order and a new DoH connection. Both arms returned the same `http` status in each pair. A, B, C and D returned 200, 401, 403 and 421 respectively. `proxy_ms` and `doh_path_ms` measure elapsed time to first byte, with the latter including `resolver_ms`. Medians use integer microseconds and may have greater displayed precision than the source.

## 中文

64 对历史测量中，直接把域名交给 SOCKS5 代理的路径有 **58 对**更早收到 HTTP 响应首字节。每对用显式 DoH 路径用时减去传域名路径用时，差值中位数为 **+105.085 毫秒**。计时包含错误响应，不能当作成功率或模型首文本延迟。

两组共用同一本地代理。一组传域名，另一组经相同代理向 Cloudflare 发起 HTTPS DNS 查询，再传入返回的首个 IPv4 地址。两组都新建目标 TLS 连接，保留原域名和证书验证，发送未登录的 HTTP/1.1 HEAD 请求。两组可能命中不同目标地址或缓存。

上表前两行按顺序分组，先传域名和先查 DoH 时的差值中位数分别为 +180.865、+79.255 毫秒。后两行独立按 DoH 连接是否新建分组。复用连接仍需发送 DNS 查询。逐对扣除解析耗时，剩余差值中位数为 −9.150 毫秒。这种扣减无法模拟真实缓存命中，也不能据此给解析服务排名或判断其他应用的实际行为。

在本目录运行 `python3 -B analyze.py`。每个 `pair` 是一组配对。16 个 `block` 各包含四个目标 `target` 各一对。`doh_first` 为 1 表示先查 DoH，`new_doh` 为 1 表示新建 DoH 连接。每对两组的 `http` 状态相同，A、B、C、D 分别为 200、401、403、421。`proxy_ms` 和 `doh_path_ms` 是两组到首字节的毫秒耗时，后者已包含解析耗时 `resolver_ms`。脚本先换算为整数微秒，取中位数时可能多出一位小数。

## Follow-up on a second route · 第二条线路的独立批次

The [follow-up table](followup.csv) adds four blocks of five targets on a Mac via an AnyTLS path. Passing the hostname produced the earlier first HTTP byte in **19/20** comparisons. The median paired difference was **+132.225 ms**. The two arms agreed on status within every pair. Only four pairs returned HTTP 200. Eight returned 404, four 401 and four 403. This describes time to a response. It cannot show which path was more likely to deliver useful content.

Each block contains each target once. Target codes T1–T5 apply only to this table. The request order alternated for each target across blocks. The shared columns use the definitions above. The release omits the original times, execution order and resolver connection state. The analysis reports this batch separately under `followup`. Differences in endpoints, route and time preclude a pooled speed estimate or a claim about phone behavior.

[后续批次](followup.csv)由 Mac 经一条 AnyTLS 路径测量，五个目标各四轮。20 对中 19 对直接传域名先收到 HTTP 首字节，显式 DoH 路径减传域名路径的配对差值中位数为 **+132.225 毫秒**。每对的两种路径状态码一致，其中 4 对返回 200、8 对返回 404、4 对返回 401、4 对返回 403。响应较早不能代表获得有效内容的概率更高。

每轮每目标一对，各目标两种请求的先后顺序逐轮交替。T1 至 T5 仅在本表内有效。其余同名列沿用上文定义。公开表不含原始时间、实际执行顺序和解析器连接状态。脚本在 `followup` 下独立输出本批次。线路、目标和时段均有变化，故不合并估计提速效果，也不据此推断手机表现。
