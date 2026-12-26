"""Render the bilingual summary from four offline studies. Python 3.9+."""
from html import escape
from pathlib import Path

from studies.failover.analyze import entry_summary
from studies.latency.analyze import analyze as latency_summary
from studies.multiplexing.analyze import delay_summary
from studies.selection.analyze import evaluate, read_segments


ROOT = Path(__file__).resolve().parent
INK, MUTED = "#112e42", "#446074"
BLUE, ORANGE, TEAL = "#006aae", "#ad4315", "#007664"
RULE, PALE = "#ccdae4", "#e8eff4"


class Drawing:
    def __init__(self):
        self.parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="956" '
            'viewBox="0 0 1120 956" role="img" '
            'font-family="Arial, Hiragino Sans GB, PingFang SC, Noto Sans CJK SC, sans-serif">',
            '<title>Network observations on one Mac · 单机网络观测</title>',
            '<desc>Four historical summaries with separate denominators. '
            '模型首文本、选线变化、回环延迟和双项通过数分别统计。</desc>',
            '<rect width="1120" height="956" fill="white"/>',
        ]

    def text(self, x, y, value, size=19, color=INK, bold=False, anchor="start"):
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">'
            f'{escape(str(value))}</text>'
        )

    def box(self, x, y, w, h, color):
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" fill="{color}"/>'
        )

    def heading(self, x, y, number, title, subtitle):
        self.text(x, y, number, 24, TEAL, True)
        self.text(x + 48, y, title, 24, INK, True)
        self.text(x, y + 34, subtitle, 20, MUTED)

    def bar(self, x, y, name, count, total, color):
        if not 0 <= count <= total or total <= 0:
            raise ValueError("Invalid fraction")
        self.text(x, y, name, 18, INK, True)
        self.box(x + 186, y - 15, 204, 16, PALE)
        if count:
            self.box(x + 186, y - 15, 204 * count / total, 16, color)
        self.text(x + 480, y, f"{count}/{total}", 19, color, True, "end")

    def render(self):
        return "\n".join(self.parts + ["</svg>", ""])


def render():
    stream = latency_summary()["uncapped_model"]
    measurements = ROOT / "studies" / "selection" / "measurements.csv"
    routes = evaluate(read_segments(measurements))["policies"]
    delays = delay_summary()
    groups = entry_summary()
    fig = Drawing()
    left, right = 40, 600
    fig.text(left, 55, "Network observations on one Mac", 34, INK, True)
    fig.text(1080, 55, "单机网络观测", 30, INK, True, "end")
    fig.text(left, 94, "Four historical comparisons with separate samples", 21, MUTED)
    fig.text(1080, 94, "四项历史对照，分母分别计算", 20, MUTED, False, "end")
    fig.box(left, 118, 1040, 2, RULE)
    fig.box(559, 146, 2, 705, RULE)
    fig.box(left, 497, 1040, 2, RULE)

    fig.heading(left, 171, "01", "What arrived within two seconds?",
                "两秒内收到什么？同一批有效模型请求")
    for y, label, key in [(275, "SSE data  流事件", "event_within_2s"),
                          (343, "First text  首文本", "text_within_2s")]:
        fig.bar(left, y, label, stream[key], stream["n"], BLUE)
    gap = stream["median_text_minus_event_ms"] / 1000
    fig.text(left, 420, f"Median event-to-text gap  +{gap:.2f} s per call", 20, BLUE, True)
    fig.text(left, 456, f"逐笔间隔中位数 {gap:.2f} 秒，未测屏幕渲染。", 18, MUTED)

    fig.heading(right, 171, "02", "How often did the choice change?",
                "相邻建议发生变化的次数，按段重置")
    for index, (key, label) in enumerate([
            ("fastest", "Fastest  追快"),
            ("composite", "Composite  综合"),
            ("hold_1", "Hold  保留")]):
        row = routes[key]
        fig.bar(right, 265 + 53 * index, label, row["changes"], row["pairs"], TEAL)
    fig.text(right, 420, "Web checks replayed offline. No live switching.", 19, MUTED)
    fig.text(right, 456, "网页检查离线回放，未实际切换或测量断流。", 18, MUTED)

    fig.heading(left, 552, "03", "Flows taking more than 500 ms",
                "单条回程加延迟后，耗时超过 500 毫秒的流数")
    for i, (key, label) in enumerate([
            ("trusttunnel_h2", "TrustTunnel H2"),
            ("anytls", "AnyTLS"),
            ("ss2022", "Shadowsocks 2022")]):
        row = delays[key]["delayed"]
        fig.bar(left, 648 + i * 53, label, row["over_500_ms"], row["flows"], ORANGE)
    fig.text(left, 807, "Loopback, +500 ms on one return path. 6 × 4 flows.", 19, MUTED)
    fig.text(left, 843, "单条回程加 500 毫秒，每种模式六批，每批四条。", 18, MUTED)

    fig.heading(right, 552, "04", "Dual passes by entry group",
                "同一服务商下两个入口组，每轮双项通过的标签数")
    fig.text(right, 642, "Round  轮次", 17, MUTED, True)
    for k in range(7):
        fig.text(right + 157 + k * 50, 642, k + 1, 18, MUTED, True, "middle")
    if groups["largest"]["provider"] != groups["runner_up"]["provider"]:
        raise ValueError("Expected two groups at the same provider")
    for i, (key, label) in enumerate([("largest", "A"), ("runner_up", "B")]):
        data = groups[key]["rounds"]
        if len(data) != 7 or len({r["n"] for r in data}) != 1:
            raise ValueError("Unexpected group coverage")
        y = 690 + i * 53
        fig.text(right, y, f"{label}    n = {data[0]['n']}", 19, INK, True)
        for j, r in enumerate(data):
            x = right + 157 + j * 50
            color = ORANGE if r["both"] == 0 else PALE
            fig.box(x - 22, y - 25, 44, 36, color)
            fig.text(x, y, r["both"], 19, "white" if color == ORANGE else INK, True, "middle")
    fig.text(right, 807, "Same provider. Top two by size in round 7, post hoc.", 19, MUTED)
    fig.text(right, 843, "事后选取第七轮标签数最多的两组。", 18, MUTED)

    fig.box(left, 875, 1040, 2, RULE)
    fig.text(left, 922, "Repeated observations can share the same underlying path.", 18, MUTED)
    fig.text(1080, 922, "重复观测可能共用底层路径。", 18, MUTED, False, "end")
    return fig.render()


if __name__ == "__main__":
    output = ROOT / "figures" / "overview.svg"
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(render().encode("utf-8"))
