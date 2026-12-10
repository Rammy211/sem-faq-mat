import html
import time

from src.config import CONFIDENCE_THRESHOLD, HIGH_CONFIDENCE

ANSWER_PREVIEW_LIMIT = 5


def esc(x):
    return html.escape(str(x))


def level(score):
    if score >= HIGH_CONFIDENCE:
        return "high"
    if score >= CONFIDENCE_THRESHOLD:
        return "med"
    return "low"


def ago(ts):
    s = int(time.time() - ts)
    if s < 60:
        return "just now"
    if s < 3600:
        return f"{s // 60} min ago"
    return f"{s // 3600}h ago"


def kpi(icon, label, value, sub, cls=""):
    return (f'<div class="kpi"><div class="kpi-icon">{icon}</div><div>'
            f'<div class="kpi-label">{label}</div><div class="kpi-value">{value}</div>'
            f'<div class="kpi-sub {cls}">{sub}</div></div></div>')


def title(text, sub="", small=False):
    size = " sm" if small else ""
    out = f'<div class="panel-title{size}">{text}</div>'
    if sub:
        out += f'<div class="panel-sub">{sub}</div>'
    return out


def perf_header(sub):
    chips = ('<div class="legend">'
             '<span class="chip"><span class="dot high"></span>High confidence</span>'
             '<span class="chip"><span class="dot med"></span>Medium</span>'
             '<span class="chip"><span class="dot low"></span>Low</span></div>')
    return f'<div class="perf-head"><div>{title("Semantic Match Performance", sub)}</div>{chips}</div>'


def area_chart(lo, hi, counts, threshold, marks=()):
    W, H, L, R, T, B = 640, 240, 46, 14, 16, 34
    ymax = max(max(counts) * 1.12, 1)
    X = lambda s: L + (W - L - R) * (s - lo) / (hi - lo)
    Y = lambda v: T + (H - T - B) * (1 - v / ymax)
    w = (hi - lo) / len(counts)
    pts = [(X(lo + (i + 0.5) * w), Y(c)) for i, c in enumerate(counts)]
    line = " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    base = Y(0)
    area = f"M{pts[0][0]:.1f},{base:.1f} L{line} L{pts[-1][0]:.1f},{base:.1f} Z"
    g = ""
    for k in range(5):
        v = ymax * k / 4
        g += (f'<line class="gl" x1="{L}" x2="{W - R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>'
              f'<text class="gt" x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{round(v)}</text>')
    for k in range(int(round((hi - lo) / 0.1)) + 1):
        s = lo + 0.1 * k
        g += f'<text class="gt" x="{X(s):.1f}" y="{H - 10}" text-anchor="middle">{s:.1f}</text>'
    dots = "".join(f'<circle class="pt" cx="{x:.1f}" cy="{y:.1f}" r="3"/>' for x, y in pts)
    tx = X(threshold)

    pins = ""
    for s, cls in list(marks)[-12:]:  # your most recent queries
        px = X(min(max(s, lo), hi))
        pins += (f'<line class="pin {cls}" x1="{px:.1f}" x2="{px:.1f}" y1="{T}" y2="{base:.1f}"/>'
                 f'<circle class="pind {cls}" cx="{px:.1f}" cy="{base:.1f}" r="6"/>')

    return (f'<svg viewBox="0 0 {W} {H}" style="width:100%;height:auto;display:block">'
            '<defs><linearGradient id="ga" x1="0" x2="0" y1="0" y2="1">'
            '<stop offset="0" style="stop-color:var(--accent);stop-opacity:.5"/>'
            '<stop offset="1" style="stop-color:var(--accent);stop-opacity:.02"/>'
            '</linearGradient></defs>'
            f'{g}<path d="{area}" fill="url(#ga)"/><path class="ln" d="M{line}"/>{dots}'
            f'<line class="thr" x1="{tx:.1f}" x2="{tx:.1f}" y1="{T}" y2="{H - B}"/>'
            f'<text class="gt" x="{tx + 6:.1f}" y="{T + 10}" style="fill:var(--warn)">'
            f'threshold {threshold}</text>{pins}</svg>')


def level_stats(lv, total):
    def block(cls, label, n):
        return (f'<div><div class="lab"><span class="dot {cls}"></span>{label}</div>'
                f'<div class="val">{n:,} ({n / total * 100:.1f}%)</div></div>')
    return ('<div class="stat3">'
            + block("high", f"High (≥ {HIGH_CONFIDENCE:.2f})", lv["high"])
            + block("med", "Medium", lv["medium"])
            + block("low", "Low / no match", lv["low"]) + "</div>")


def match_rows(history, limit=5):
    if not history:
        return '<div class="empty">No queries yet. Run a match on the right and it will appear here.</div>'
    out = ""
    for h in reversed(history[-limit:]):
        cls = level(h["score"])
        out += (f'<div class="row"><span class="pill {cls}">{round(h["score"] * 100)}%</span>'
                f'<div class="row-main"><div class="row-q">{esc(h["question"])}</div>'
                f'<div class="row-sub">You asked: {esc(h["query"])} · Matched to: {esc(h["intent"])}</div></div>'
                f'<span class="tag">{esc(h["category"])}</span><span class="ago">{ago(h["ts"])}</span></div>')
    return out


def result_card(last):
    if not last:
        return ('<div class="result"><div class="muted">Top match result</div>'
                '<div class="hint">Type a question above and press Run Match.</div></div>')
    ok = last["confident"]
    cls = level(last["score"]) if ok else "low"
    head = last["question"] if ok else "No confident match found"
    note = "" if ok else f'<div class="hint">Closest FAQ: {esc(last["question"])}</div>'
    width = max(0, min(100, last["score"] * 100))
    return (f'<div class="result"><div class="muted">You asked: {esc(last["query"])}</div>'
            f'<div class="result-head"><div class="check {cls}">{"✓" if ok else "!"}</div>'
            f'<div><div class="row-q">{esc(head)}</div>'
            f'<div class="muted">Confidence: {last["score"] * 100:.1f}%</div></div></div>'
            f'<div class="meter"><div style="width:{width:.1f}%"></div></div>'
            f'<div class="muted">Semantic similarity: {last["score"]:.3f} cosine · {last["ms"]:.0f} ms</div>'
            f'{note}</div>')


def answer_results(last, show_more=False):
    if not last or not last["results"]:
        return '<div class="empty">Run a match to see related answers here.</div>'

    results = (last["results"] if show_more
               else last["results"][:ANSWER_PREVIEW_LIMIT])
    out = f'<div class="muted">Answers for: {esc(last["query"])}</div>'
    for rank, result in enumerate(results, start=1):
        cls = level(result["score"])
        out += (
            f'<div class="answer-item"><div class="answer-result-head">'
            f'<span class="answer-rank">{rank}</span>'
            f'<span class="pill {cls}">{round(result["score"] * 100)}%</span></div>'
            f'<div class="answer-content"><div class="row-q">{esc(result["question"])}</div>'
            f'<div class="answer">{esc(result["answer"])}</div></div></div>'
        )
    return out


def session_stats(history):
    if not history:
        return ('<div class="hint" style="text-align:center">'
                'Run a query and your score will appear on the chart as a dot.</div>')
    c = {"high": 0, "med": 0, "low": 0}
    for h in history:
        c[level(h["score"])] += 1
    return ('<div class="hint" style="text-align:center">'
            f'This session ({len(history)} queries): {c["high"]} high · '
            f'{c["med"]} medium · {c["low"]} low</div>')