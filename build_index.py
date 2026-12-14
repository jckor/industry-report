#!/usr/bin/env python3
"""Rebuild index.html from reports/industry-report-YYYY-MM-DD.html files.

Each report may carry a one-line summary in
<meta name="summary" content="...">; it is shown under the date.
Run from the repository root: python3 build_index.py
"""
import html
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
DAYS = "월화수목금토일"
NAME = re.compile(r"industry-report-(\d{4})-(\d{2})-(\d{2})\.html$")
SUMMARY = re.compile(r'<meta\s+name="summary"\s+content="([^"]*)"', re.I)


def entries():
    items = []
    for f in REPORTS.glob("industry-report-*.html"):
        m = NAME.search(f.name)
        if not m:
            continue
        d = date(int(m[1]), int(m[2]), int(m[3]))
        s = SUMMARY.search(f.read_text(encoding="utf-8", errors="ignore"))
        items.append((d, f.name, html.unescape(s[1]) if s else ""))
    return sorted(items, reverse=True)


def render(items):
    rows = []
    month = None
    for d, name, summary in items:
        if (d.year, d.month) != month:
            month = (d.year, d.month)
            rows.append(f'<h2>{d.year}년 {d.month}월</h2>')
        label = f"{d.month}월 {d.day}일 ({DAYS[d.weekday()]})"
        sub = f'<span class="sum">{html.escape(summary)}</span>' if summary else ""
        rows.append(f'<a class="item" href="reports/{name}"><span class="date">{label}</span>{sub}</a>')
    latest = ""
    if items:
        d, name, summary = items[0]
        latest = (f'<a class="latest" href="reports/{name}"><span class="tag">최신</span>'
                  f'<strong>{d.month}월 {d.day}일 ({DAYS[d.weekday()]}) 리포트</strong>'
                  f'<span class="sum">{html.escape(summary)}</span></a>')
    body = "\n".join(rows) if rows else '<p class="empty">아직 게시된 리포트가 없습니다.</p>'
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>산업 동향 리포트</title>
<style>
:root{{color-scheme:light;--paper:#f6f2ea;--card:#fffdf8;--ink:#2b2a27;--muted:#7a756b;--line:#e4ddd0;--accent:#8a5a2b}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 -apple-system,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif}}
main{{max-width:760px;margin:0 auto;padding:40px 20px 64px}}
h1{{font-size:28px;margin:0 0 4px;word-break:keep-all}}
.lead{{color:var(--muted);margin:0 0 28px}}
h2{{font-size:15px;color:var(--muted);font-weight:600;margin:32px 0 10px;letter-spacing:.02em}}
a{{color:inherit;text-decoration:none}}
.latest{{display:block;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:18px 20px}}
.latest strong{{display:block;font-size:19px;margin:4px 0;word-break:keep-all}}
.tag{{font-size:12px;color:var(--accent);font-weight:700}}
.item{{display:block;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin:8px 0}}
.item:hover,.latest:hover{{border-color:var(--accent)}}
.date{{font-weight:600;display:block}}
.sum{{display:block;color:var(--muted);font-size:14px;word-break:keep-all}}
.empty{{color:var(--muted)}}
</style>
</head>
<body>
<main>
<h1>산업 동향 리포트</h1>
<p class="lead">석유화학 · 에너지 · 선박/해운 데일리 동향과 효동 시사점</p>
{latest}
{body}
</main>
</body>
</html>
"""


if __name__ == "__main__":
    REPORTS.mkdir(exist_ok=True)
    items = entries()
    (ROOT / "index.html").write_text(render(items), encoding="utf-8")
    print(f"index.html rebuilt with {len(items)} report(s)")
