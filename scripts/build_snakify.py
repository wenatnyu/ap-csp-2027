"""Generate the offline-friendly directory of optional Python practice links."""
from html import escape
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'Snakify_Practice.html'

CSS = """
:root { --accent:#344ec1; --muted:#566173; --line:#e0e4eb; --ink:#1c2431; --teal:#007466; --heading:#182d54; }
* { box-sizing:border-box; }
body { margin:0; color:var(--ink); background:white; font:400 16px/1.5 Inter,-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC",sans-serif; font-variant-numeric:tabular-nums; }
main, .bar { width:min(1016px,91%); margin-inline:auto; }
main { padding-bottom:64px; }
a { color:var(--accent); text-decoration:none; text-underline-offset:4px; }
a:hover { text-decoration:underline; }
:is(a,select,summary):focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
header { border-bottom:1px solid var(--line); }
.bar, .brand, .tools, .local, .problem { display:flex; align-items:center; }
.bar, .tools { justify-content:space-between; gap:16px; }
.bar { min-height:65px; }
.brand { gap:13px; font-size:17px; font-weight:650; letter-spacing:-.02em; }
.brand, h1, .subject { color:var(--heading); }
.theory, .theory svg { color:var(--teal); }
.brand span { padding-left:14px; border-left:1px solid #d3d8e3; color:var(--muted); font-size:17px; font-weight:500; letter-spacing:-.015em; }
svg { color:var(--accent); flex:none; }
.back { min-height:44px; display:inline-flex; align-items:center; gap:8px; color:#3e4960; font-weight:550; }
.tools { padding-top:28px; }
h1 { font-size:25px; font-weight:650; line-height:1.3; letter-spacing:-.025em; margin:0; }
select { max-width:100%; font:inherit; color:var(--accent); border:0; border-bottom:1px solid var(--line); padding:9px 4px; background:white; cursor:pointer; }
.intro { margin:13px 0 8px; color:var(--muted); max-width:87ch; }
.guide { margin-bottom:18px; }
summary { cursor:pointer; list-style:none; }
summary::-webkit-details-marker { display:none; }
summary svg { color:var(--muted); transition:transform .14s ease; }
details[open] > summary svg { color:var(--accent); transform:rotate(90deg); }
.guide summary { display:flex; align-items:center; gap:8px; min-height:46px; color:var(--accent); font-weight:550; }
.guide ol { margin:4px 0 26px; padding-left:28px; }
.guide li { padding:5px 0; }
.guide p { margin-block:12px; }
code { font: .94em/1.45 ui-monospace,Menlo,monospace; overflow-wrap:anywhere; }
#lessons { border-top:1px solid var(--line); }
.lesson { border-bottom:1px solid var(--line); scroll-margin-top:14px; }
.lesson summary { display:grid; grid-template-columns:20px 66px 1fr auto; align-items:center; gap:18px; padding:14px 16px 14px 8px; min-height:70px; }
.lesson[open] summary { background:#f6f8fb; }
.number { color:var(--accent); font-weight:600; }
.subject { font-size:20px; line-height:1.35; font-weight:600; letter-spacing:-.018em; }
.count { color:var(--muted); font-size:15px; }
.lesson ul { list-style:none; margin:0; padding:0 16px 0 46px; }
.lesson li { display:grid; grid-template-columns:minmax(0,1fr) auto; align-items:center; gap:5px 24px; padding:15px 0; }
.lesson li[hidden] { display:none; }
.lesson li+li { border-top:1px solid #eceef4; }
.problem { font-size:18px; font-weight:600; gap:6px; width:fit-content; min-height:32px; }
.lesson p { margin:4px 0; color:#424d63; max-width:70ch; }
.theory { display:inline-flex; align-items:center; gap:7px; font-size:15px; min-height:34px; }
.local { gap:4px 16px; flex-wrap:wrap; justify-content:flex-end; }
.local a { display:inline-flex; align-items:center; gap:6px; color:#424d63; min-height:44px; font-size:15px; font-weight:550; }
footer { padding-top:22px; color:var(--muted); font-size:14px; }
footer a { margin-right:22px; }
@media (hover:hover) { .lesson:not([open]) summary:hover { background:#f8f9fd; } }
@media (max-width:900px) { .lesson li { grid-template-columns:1fr; } .local { justify-content:flex-start; gap:0 20px; } }
@media (max-width:690px) {
  main,.bar { width:calc(100% - 32px); }
  .bar { min-height:64px; } .brand { font-size:18px; gap:9px; } .brand span { display:none; }
  .back { font-size:14px; } .tools { flex-direction:column; align-items:flex-start; gap:12px; padding-top:22px; }
  h1 { font-size:22px; } select { width:100%; min-height:44px; }
  .lesson summary { grid-template-columns:1fr auto 18px; gap:3px 10px; padding:15px 7px; }
  .lesson summary svg { grid-column:3; grid-row:1 / 3; }
  .number,.count { font-size:14px; } .subject { grid-row:2; grid-column:1 / 3; font-size:18px; }
  .lesson ul { padding-inline:7px; } .lesson li { padding:12px 0 5px; gap:0; }
  .problem { font-size:17px; } .theory,.local a { min-height:44px; font-size:14px; }
  .local { gap:0 15px; }
}
@media (prefers-reduced-motion:reduce) { summary svg { transition:none; } }
"""

ICONS = {
    'chevron': 'm9 6 6 6-6 6',
    'slides': 'M3 4h18v13H3zM12 17v4m-5 0h10M10 8l5 2.5-5 2.5z',
    'book': 'M12 6C9 4 5 4 2 5v14c3-1 7-1 10 1 3-2 7-2 10-1V5c-3-1-7-1-10 1v14',
    'question': 'M9 4H5v17h14V4h-4M9 2h6v4H9zM8.5 13l2.5 2.5 5-5',
    'out': 'M6 18 18 6M7 6h11v11',
    'back': 'M20 12H4m7-7-7 7 7 7',
}


def icon(name):
    return (f'<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" '
            f'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{ICONS[name]}"/></svg>')


GUIDE = """
<ol>
<li><strong>Input and output.</strong> Follow the type in the AP question. Python <code>input()</code> reads text. Use <code>int(input())</code> for a whole number and <code>print()</code> for output.</li>
<li><strong>Assignment and tests.</strong> AP uses <code>←</code> for assignment and <code>=</code> for equality. Python uses <code>=</code> and <code>==</code> respectively.</li>
<li><strong>Loops.</strong> AP <code>REPEAT UNTIL(done)</code> checks before each pass and stops when the test is true. Python <code>while not done:</code> continues while the test is false. Both can run zero times. For a fixed count, <code>range(n)</code> runs from 0 through n − 1 for positive n.</li>
<li><strong>Positions.</strong> The first AP list item is <code>a[1]</code>. The first Python item is <code>a[0]</code>. The stop position in a Python slice is excluded.</li>
<li><strong>List copies.</strong> AP <code>b ← a</code> copies the list. Python <code>b = a</code> gives the same list a second name. For the flat lists used here, use <code>b = a.copy()</code> to edit a separate copy.</li>
</ol>
<p lang="zh-CN">课件和作业按题意使用 AP 伪代码。点击英文题名在 Snakify 用 Python 练习相近技能，点击章节名查看对应讲解。两套题的输入、输出和测试条件可能不同。练习需要联网，另行安排，不占正式 Create 专用课时。</p>
<p lang="zh-CN">Python 的 <code>input()</code> 返回字符串，读整数时要转换类型。AP 的 <code>REPEAT UNTIL</code> 写停止条件，Python 的 <code>while</code> 写继续条件。AP 列表从 1 开始，Python 从 0 开始。AP 列表赋值会复制列表，Python 直接赋值会共享同一个列表。对本课的一维列表可用 <code>copy()</code> 另建副本。</p>
"""

# Keep every resource visible without JavaScript. With JavaScript, a lesson link
# always resets the chapter filter so a previously hidden lesson remains reachable.
JS = """
const filter = document.querySelector('#chapter');
const lessons = [...document.querySelectorAll('.lesson')];
filter.hidden = false;
function showChapter(chapter, id) {
  filter.value = chapter;
  for (const lesson of lessons) {
    let count = 0;
    for (const item of lesson.querySelectorAll('li')) {
      item.hidden = Boolean(chapter && chapter !== item.dataset.chapter);
      if (!item.hidden) count++;
    }
    lesson.hidden = count === 0;
    lesson.open = Boolean(count && (chapter || lesson.id === id));
    lesson.querySelector('.count').textContent = count + (count === 1 ? ' exercise' : ' exercises');
  }
}
function followLocation() {
  const id = location.hash.slice(1);
  const target = lessons.find(el => el.id === id);
  showChapter('', (target || lessons[0]).id);
  if (target) target.scrollIntoView({block:'start'});
}
filter.addEventListener('change', () => {
  if (location.hash) history.replaceState(null, '', location.href.split('#')[0]);
  showChapter(filter.value, lessons[0].id);
});
window.addEventListener('hashchange', followLocation);
followLocation();
"""


def exercise(lesson, filename, item):
    problem = escape(item['problem'])
    chapter = item['chapter']
    slides = ''.join(
        f'<a href="{filename}#slide-{n}" aria-label="{lesson} slide {n}">{icon("slides")}Slide {n}</a>'
        for n in item['slides'])
    questions = ''.join(
        f'<a href="{filename}#homework-{q}" aria-label="{lesson} homework {q}">{icon("question")}{q}</a>'
        for q in item['questions'])
    return f"""<li data-chapter="{chapter}">
<div><a class="problem" href="{escape(item['url'])}" target="_blank" rel="noopener">{problem}{icon('out')}</a>
<p>{escape(item['why'])}</p>
<a class="theory" href="{escape(item['chapterUrl'])}" target="_blank" rel="noopener">{icon('book')}Snakify {chapter} · {escape(item['chapterTitle'])}</a></div>
<nav class="local" aria-label="{lesson} materials for {problem}">{slides}{questions}</nav></li>"""


def build():
    data = json.loads((ROOT / 'scripts/snakify.json').read_text())
    chapters = {}
    sections = []
    for lesson, items in sorted(data.items()):
        meta = json.loads((ROOT / 'lessons' / lesson / 'meta.json').read_text())
        for item in items:
            chapters[item['chapter']] = item['chapterTitle']
        links = ''.join(exercise(lesson, escape(meta['filename']), row) for row in items)
        count = f"{len(items)} exercise" + ('s' if len(items) != 1 else '')
        sections.append(f"""<details class="lesson" id="{lesson}" open>
<summary>{icon('chevron')}<span class="number">{lesson}</span>
<span class="subject">{escape(meta['shortTitle'])}</span><span class="count">{count}</span></summary>
<ul>{links}</ul></details>""")
    options = ''.join(f'<option value="{n}">{n}. {escape(title)}</option>'
                      for n, title in sorted(chapters.items()))
    total = sum(len(items) for items in data.values())
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Snakify Python practice · AP CSP</title><style>{CSS}</style></head>
<body id="top"><header><div class="bar">
<div class="brand">AP CSP <span>Computer Science Principles</span></div><a class="back" href="index.html">{icon('back')}Course directory</a>
</div></header>
<main><div class="tools"><h1>Snakify Python practice</h1>
<select id="chapter" hidden aria-label="Filter by Snakify chapter"><option value="">All Snakify chapters</option>{options}</select></div>
<p class="intro">{total} optional exercises for {len(data)} AP CSP lessons. Open a problem to practise in Python or select a chapter for the theory. Snakify links open in a new tab and require internet access.</p>
<p class="intro">Use AP pseudocode when requested. Schedule these exercises outside formal Create time.</p>
<details class="guide"><summary>{icon('chevron')}AP pseudocode and Python <span lang="zh-CN">· 中英对照</span></summary>{GUIDE}</details>
<div id="lessons">{''.join(sections)}</div>
<footer><a href="#top">Back to top ↑</a><a href="index.html">Course directory</a></footer></main>
<script>{JS}</script></body></html>"""
    OUTPUT.write_text(page)
    print(f'Built {OUTPUT.name} for {len(data)} lessons and {total} Python exercises')


if __name__ == '__main__':
    build()
